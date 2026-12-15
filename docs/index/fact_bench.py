"""Score how well a plain question finds the fact that answers it: the fact-store benchmark.

    python3 docs/index/fact_bench.py                            # the held-out fact questions on this tree
    python3 docs/index/fact_bench.py --probes F --engine DIR    # another probe file, or another copy of the engine
    python3 docs/index/fact_bench.py --json                     # the scores as JSON
    python3 docs/index/fact_bench.py --overlap                  # prove no probe was used to write the facts' asks

A probe is ``{id, q, lang, domain, fact}``: ``fact`` is the id of the entry in ``facts.jsonl`` that answers ``q``.
A tool probe (``fact-probes-tools.json``) is ``{id, q, lang, kind, op}``, written from the operations' names and the
grids only, never from the tool cards: it is right when a fact of that operation of a fitting kind is found
(``bad``: what it is not for or its limits; ``setup``: its steps, checks or uses; ``fails``: its pitfalls or limits).
Questions were written by an agent that saw only the facts, never this search's output. The held-out file is
never used to tune or train anything; ``--overlap`` fails when a probe shares a run of six words with any fact's
written asks (five-word runs are common phrasing: "how do I check that"), or appears in the tuning file.

Two scores per probe, first answer and within three:

- ``fact``: the facts the answer carries (``answer["facts"]``), in order. Right when the probe's fact is there, or a
  fact whose text is word for word the same (the same lesson written under two entries).
- ``page``: the ranked matches as served. Right when the probe's fact's page is there. On a tree without fact
  entries this is the only way a fact can be found: the agent then reads the page.

``best`` counts a probe right when either is. Standard library only; the same tree gives the same numbers.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib
import importlib.machinery
import importlib.util
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ENGINE = HERE.parents[1]
PROBES = HERE / "fact-probes-heldout.json"
TUNING = HERE / "fact-probes-tuning.json"
FACTS = HERE / "facts.jsonl"
#: An operation's ``choice`` fact states what it is best for, what not and its limits, so it answers ``bad`` and ``fails``.
TOOL_KINDS = {"bad": {"bad", "limit", "choice", "review"}, "setup": {"step", "check", "good", "about"},
              "fails": {"pitfall", "limit", "bad", "choice"}}


def load_guides(engine: Path):
    name = "fact_bench_engine_" + hashlib.sha256(str(engine.resolve()).encode()).hexdigest()[:8]
    if name not in sys.modules:
        spec = importlib.machinery.ModuleSpec(name, None, is_package=True)
        spec.submodule_search_locations = [str(engine)]
        sys.modules[name] = importlib.util.module_from_spec(spec)
    writes, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        return importlib.import_module(name + ".guides")
    finally:
        sys.dont_write_bytecode = writes


def _words(text: str) -> list[str]:
    return re.findall(r"[^\W_]+", text.casefold())


def grams(text: str, n: int = 6) -> set[tuple[str, ...]]:
    w = _words(text)
    return {tuple(w[i:i + n]) for i in range(len(w) - n + 1)}


def overlap(probes: list[dict[str, Any]], facts: list[dict[str, Any]], tuning: list[dict[str, Any]]) -> list[str]:
    """Every probe that shares a run of six words with a written ask, or whose question is also a tuning one."""
    asked: set[tuple[str, ...]] = set()
    for fact in facts:
        for ask in fact.get("asks", ()):
            asked |= grams(ask)
    tuned = {" ".join(_words(p["q"])) for p in tuning}
    return [p["id"] for p in probes if grams(p["q"]) & asked or " ".join(_words(p["q"])) in tuned]


def score(engine: Path, probes: list[dict[str, Any]], facts: dict[str, dict[str, Any]]) -> dict[str, Any]:
    guides = load_guides(engine).GUIDES
    same_text: dict[str, set[str]] = defaultdict(set)
    for fid, fact in facts.items():
        same_text[" ".join(_words(fact["text"]))].add(fid)
    rows = []
    for probe in probes:
        if "op" in probe:
            golds = {fid for fid, f in facts.items() if f.get("entry") == "op:" + probe["op"]
                     and f.get("kind") in TOOL_KINDS[probe["kind"]]}
            gold_page, domain = f"docs/graph/nodes/op/{probe['op']}.md", "tool:" + probe["kind"]
        else:
            gold = facts[probe["fact"]]
            golds = same_text[" ".join(_words(gold["text"]))] | {probe["fact"]}
            gold_page, domain = gold["page"], probe["domain"]
        answer = guides.listing(None, probe["q"])
        found_facts = [f.get("id") for f in answer.get("facts", ())]
        pages = [m["path"] for m in answer.get("matches", ())]
        fact_rank = next((i for i, fid in enumerate(found_facts, 1) if fid in golds), None)
        page_rank = next((i for i, path in enumerate(pages, 1) if path == gold_page), None)
        rows.append({"id": probe["id"], "domain": domain, "lang": probe["lang"],
                     "fact": fact_rank, "page": page_rank})
    return {"n": len(rows), "rows": rows}


def table(rows: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        groups["all"].append(row)
        groups["domain:" + row["domain"]].append(row)
        groups["lang:" + ("en" if row["lang"] == "en" else "zh" if row["lang"] == "zh" else "other")].append(row)
    for name, group in sorted(groups.items()):
        n = len(group)

        def at(key: str, k: int) -> float:
            return round(sum(1 for r in group if _rank(r, key) and _rank(r, key) <= k) / n, 3)
        out[name] = {"n": n, **{f"{key}@{k}": at(key, k) for key in ("fact", "page", "best") for k in (1, 3)}}
    return out


def _rank(row: dict[str, Any], key: str) -> int | None:
    if key == "best":
        ranks = [r for r in (row["fact"], row["page"]) if r]
        return min(ranks) if ranks else None
    return row[key]


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--probes", type=Path, default=PROBES)
    ap.add_argument("--facts", type=Path, default=FACTS)
    ap.add_argument("--engine", type=Path, default=ENGINE)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--overlap", action="store_true")
    args = ap.parse_args(argv)
    probes = json.loads(args.probes.read_text(encoding="utf-8"))
    facts = {f["id"]: f for f in map(json.loads, args.facts.read_text(encoding="utf-8").splitlines()) if f}
    if args.overlap:
        tuning = json.loads(TUNING.read_text(encoding="utf-8")) if TUNING.is_file() else []
        bad = overlap(probes, list(facts.values()), tuning if args.probes != TUNING else [])
        print(f"{len(bad)} of {len(probes)} probes overlap the written asks or the tuning set", *bad[:20], sep="\n")
        return 1 if bad else 0
    result = score(args.engine, probes, facts)
    summary = table(result["rows"])
    if args.json:
        print(json.dumps({"summary": summary, "rows": result["rows"]}, ensure_ascii=False))
        return 0
    print(f"{'group':18} {'n':>4}  fact@1 fact@3  page@1 page@3  best@1 best@3")
    for name, s in summary.items():
        print(f"{name:18} {s['n']:>4}  {s['fact@1']:6.3f} {s['fact@3']:6.3f}  {s['page@1']:6.3f} {s['page@3']:6.3f}"
              f"  {s['best@1']:6.3f} {s['best@3']:6.3f}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
