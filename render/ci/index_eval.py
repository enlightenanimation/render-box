"""Scores a knowledge-index search against the eval set in ``index_eval/``: is the right page first, in five, in ten,
at what cost in tokens and time. In-process, no server.

Run from the repository root:
  python3 execution/video/render/ci/index_eval.py                       # today's docs search (render_docs {q})
  python3 execution/video/render/ci/index_eval.py --search mod:func     # another search, same questions
  python3 execution/video/render/ci/index_eval.py --split dev --json out.json --misses misses.txt

A search is any callable ``func(q: str) -> dict | list``. A dict is read as the docs list answer
(``matches``, then ``skills``, then the pages the grid lookup named); a list is the ranked pages themselves (graph
ids or paths). Paths are mapped to graph ids by the graph's ``page`` and ``locator`` fields, so a skill's
``SKILL.md``, its graph page and its id are one page.

Measures, per kind and split (``questions.jsonl``; ``build_questions.py`` writes it):
  R@1        the first page is a right page
  R@5, R@10  right pages in the first k, over min(k, number of right pages): 1.0 when every page that fits is there
  main@5     the question's main page (the skill for a cell, the operation for a need) is in the first five
  MRR        1 / rank of the first right page (0 when none is in the list)
  in@1/3/5   a right page is within the first 1, 3, 5 pages (what an agent reads inside a card budget)
  tok        tokens the answer returns, as characters / 4 of its JSON (the agent reads all of it)
  ms         milliseconds a question, after one warm-up call
For kind ``none`` the right answer is nothing: R@1 there is the share of questions answered with no page at all.
For kind ``twin`` ``twin<`` is the share where the wrong twin ranks above the right operation (lower is better).

Briefs (``briefs.jsonl``): a scripted agent searches up to three times, the brief's own three queries in order, and
keeps the first five pages of each answer. ``held all`` is the share of briefs where it then holds every page the
brief needs; ``cover`` the mean share of needed pages held; ``tok`` the tokens of all three answers together.
"""
from __future__ import annotations

import argparse
import importlib
import json
import statistics
import sys
import time
import types
from pathlib import Path
from typing import Any, Callable

HERE = Path(__file__).resolve().parent
DATA = HERE / "index_eval"
RENDER = HERE.parent
GRAPH = json.loads((RENDER / "docs" / "graph" / "graph.json").read_text(encoding="utf-8"))
TO_ID: dict[str, str] = {}
for node in GRAPH["nodes"]:
    for key in ("page", "locator", "locator_note"):
        if isinstance(node.get(key), str) and not node[key].startswith("http"):
            TO_ID.setdefault(node[key], node["id"])


def canon(page: Any) -> str:
    if isinstance(page, dict):
        return page.get("node") or TO_ID.get(page.get("path", ""), page.get("path", ""))
    return TO_ID.get(page, page)


def ranked(answer: Any) -> list[str]:
    if isinstance(answer, list):
        items = answer
    elif "short_list" in answer and "matches" not in answer:  # the short list the card view answers with
        items = [item["id"] for item in answer["short_list"]["items"]]
    elif "cards" in answer:  # the short-card answer: its cards in order, then the pages its plan names
        plan = answer.get("plan") or {}
        items = [c["path"] for c in answer["cards"]]
        items += [plan[k] for k in ("skill", "style", "system") if plan.get(k)]
        items += [f"op:{name}" for name in plan.get("ops", ())]
    else:
        items = [*answer.get("matches", ()), *answer.get("skills", ())]
        for key in ("grid", "sim_grid"):
            for side in (answer.get(key) or {}).values():
                if isinstance(side, dict) and side.get("path"):
                    items.append(side["path"])
    return list(dict.fromkeys(canon(item) for item in items))


def docs_search(budget: int | None = None) -> Callable[[str], Any]:
    """Today's search behind ``render_docs {q}`` / ``docs_list {q}``: the engine's own guide listing; with ``budget``
    the short cards an agent reads instead (``render_docs {q, budget}``)."""
    engine = types.ModuleType("_render_eval_engine")
    engine.__path__ = [str(RENDER)]
    sys.modules.setdefault(engine.__name__, engine)
    guides = importlib.import_module("_render_eval_engine.guides").GUIDES
    if budget:
        return lambda q: guides.answer(None, q, budget)
    return lambda q: guides.listing(None, q)


def load_search(spec: str | None, budget: int | None = None) -> Callable[[str], Any]:
    if not spec:
        return docs_search(budget)
    module, _, name = spec.partition(":")
    return getattr(importlib.import_module(module), name or "search")


def ask(search: Callable[[str], Any], q: str) -> tuple[list[str], int, float]:
    start = time.perf_counter()
    answer = search(q)
    ms = (time.perf_counter() - start) * 1000
    return ranked(answer), len(json.dumps(answer, ensure_ascii=False)) // 4, ms


def score(row: dict, order: list[str]) -> dict[str, float]:
    if row["kind"] == "none":
        return {"R@1": float(not order)}
    right = set(row["right"])
    # A sub-style page (``style:glass-and-liquid-gloss/liquid-chrome``) is a section of its style's page and links to
    # it: where the style is right, its sub-styles are right too.
    order = [page.split("/")[0] if page.startswith("style:") and page.split("/")[0] in right else page
             for page in order]
    order = list(dict.fromkeys(order))
    first = next((i for i, page in enumerate(order) if page in right), None)
    got = {"R@1": float(first == 0), "MRR": 0.0 if first is None else 1 / (first + 1),
           "main@5": float(row["main"] in order[:5])}
    for k in (1, 3, 5):
        got[f"in@{k}"] = float(first is not None and first < k)
    for k in (5, 10):
        got[f"R@{k}"] = len(right & set(order[:k])) / min(k, len(right))
    if row.get("wrong"):
        main = order.index(row["main"]) if row["main"] in order else len(order) + 1
        got["twin<"] = float(any(w in order and order.index(w) < main for w in row["wrong"]))
    return got


def table(groups: dict[str, list[dict]]) -> list[str]:
    cols = ("R@1", "in@3", "in@5", "R@5", "R@10", "main@5", "MRR", "twin<", "tok", "ms")
    lines = ["| Kind | n | " + " | ".join(cols) + " |", "|" + " --- |" * (len(cols) + 2)]
    for name, rows in groups.items():
        cells = []
        for c in cols:
            values = [r[c] for r in rows if c in r]
            cells.append("-" if not values else f"{statistics.fmean(values):.0f}" if c in ("tok", "ms")
                         else f"{statistics.fmean(values):.3f}")
        lines.append(f"| {name} | {len(rows)} | " + " | ".join(cells) + " |")
    return lines


def briefs(search: Callable[[str], Any], keep: int = 5) -> dict[str, Any]:
    rows = []
    for brief in (json.loads(line) for line in (DATA / "briefs.jsonl").read_text(encoding="utf-8").splitlines() if line):
        held, tokens = set(), 0
        for q in brief["queries"][:3]:
            order, tok, _ = ask(search, q)
            held |= set(order[:keep])
            tokens += tok
        need = set(brief["need"])
        rows.append({"id": brief["id"], "lang": brief["lang"], "cover": len(need & held) / len(need),
                     "all": float(need <= held), "tok": tokens, "missing": sorted(need - held)})
    out: dict[str, Any] = {"rows": rows}
    for lang in ("all", "en", "zh"):
        part = [r for r in rows if lang == "all" or r["lang"] == lang]
        out[lang] = {"n": len(part), "held_all": statistics.fmean(r["all"] for r in part),
                     "cover": statistics.fmean(r["cover"] for r in part), "tok": statistics.fmean(r["tok"] for r in part)}
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--search", help="module:function to score instead of today's docs search")
    parser.add_argument("--split", choices=("all", "dev", "heldout"), default="all")
    parser.add_argument("--json", help="write every per-question result and the summary here")
    parser.add_argument("--misses", help="write the questions whose first page is wrong here")
    parser.add_argument("--budget", type=int, help="score the short-card answer cut to this many tokens (600 is the "
                        "default an agent reads) instead of the full listing")
    args = parser.parse_args()
    search = load_search(args.search, args.budget)
    search("warm up")
    questions = [json.loads(line) for line in (DATA / "questions.jsonl").read_text(encoding="utf-8").splitlines() if line]
    results, groups = [], {}
    for row in questions:
        if args.split != "all" and row["split"] != args.split:
            continue
        order, tok, ms = ask(search, row["q"])
        got = {**score(row, order), "tok": tok, "ms": ms}
        results.append({"id": row["id"], "top": order[:10], **got})
        for name in (row["kind"], f"split {row['split']}", f"lang {row['lang']}", "ALL"):
            groups.setdefault(name, []).append(got)
    tail = [g for g in groups if g.startswith(("split ", "lang ")) or g == "ALL"]
    groups = {g: groups[g] for g in [*(g for g in groups if g not in tail), *sorted(tail, key=lambda g: g == "ALL")]}
    print("\n".join(table(groups)))
    b = briefs(search)
    print("\n| Briefs (3 searches, top 5 kept) | n | held all | cover | tok |\n| --- | --- | --- | --- | --- |")
    for lang in ("all", "en", "zh"):
        print(f"| {lang} | {b[lang]['n']} | {b[lang]['held_all']:.3f} | {b[lang]['cover']:.3f} | {b[lang]['tok']:.0f} |")
    if args.json:
        summary = {name: {c: statistics.fmean(r[c] for r in rows if c in r)
                          for c in ("R@1", "in@1", "in@3", "in@5", "R@5", "R@10", "main@5", "MRR", "twin<",
                                    "tok", "ms")
                          if any(c in r for r in rows)} | {"n": len(rows)} for name, rows in groups.items()}
        Path(args.json).write_text(json.dumps({"summary": summary, "briefs": b, "questions": results},
                                              ensure_ascii=False, indent=1), encoding="utf-8")
    if args.misses:
        by_id = {r["id"]: r for r in questions}
        Path(args.misses).write_text("".join(
            f"{r['id']}\t{by_id[r['id']]['q']}\tgot {r['top'][:3]}\twant {by_id[r['id']]['main']}\n"
            for r in results if r["R@1"] < 1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
