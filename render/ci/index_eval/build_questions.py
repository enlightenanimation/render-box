"""Writes ``questions.jsonl``, the knowledge-index eval set, from structure the engine keeps and the hand files beside it.

Run from the repository root: ``python3 execution/video/render/ci/index_eval/build_questions.py``. The output is
deterministic (fixed seed, stable ids), so a rerun on unchanged inputs writes the same file.

Each question names its right pages as graph ids (``skill:<name>``, ``style:<slug>``, ``system:<slug>``,
``op:<name>``); ``main`` is the one page that must come first, ``right`` every page the asker needs. A question of
kind ``none`` asks for something Render Box does not do: its right answer is no page at all.

Kinds, and where each comes from:
  grid1-brief      every look brief of the first grid (``grid-briefs.jsonl``): its goal and look lines as the ask;
                   right = the project's skill, the style's page and the operations its cell's route names
  grid1-cell       a seeded sample of first-grid cells asked by two aliases (never the row's or column's own name)
  grid2-cell       the same for the second grid (project type for a system); right = skill, system page, route ops
  grid-zh          cells asked in Chinese, from the hand-written phrases of ``grid_zh.tsv``
  need-en, need-zh an operation's job asked without its name (``hand_needs.tsv``)
  twin             one of two near-twin operations, asked so only one fits (``hand_twins.tsv``); the twin is a
                   ``wrong`` page that must not come above the right one
  loop             the takes the working loop ran for real, asked as the brief was (``hand_loop.tsv``): right = the
                   operations the take ran, and the page that teaches that kind of take (a skill or system page,
                   written ``skill:<name>``), since a brief asks for a whole take and the skill lists its operations
  none             things Render Box does not do, English and Chinese (``hand_none.tsv``)

Held out: every question whose id hashes to 0 modulo 5 (``split: heldout``), about a fifth of each kind, and every
question of ``heldout_loop.tsv`` and ``heldout_none.tsv`` (written before any tuning, so those two kinds have 60
held-out questions each). A search may be tuned on ``split: dev`` only.
"""
from __future__ import annotations

import hashlib
import json
import random
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
RENDER = HERE.parents[1]
INDEX = RENDER / "docs" / "index"
GRAPH = json.loads((RENDER / "docs" / "graph" / "graph.json").read_text(encoding="utf-8"))
NODES = {n["id"] for n in GRAPH["nodes"]}
OPS = sorted((n["name"] for n in GRAPH["nodes"] if n["type"] == "op"), key=len, reverse=True)
GRID = json.loads((INDEX / "grid.json").read_text(encoding="utf-8"))
GRID2 = json.loads((INDEX / "grid2.json").read_text(encoding="utf-8"))
CELLS_PER_GRID = 150
ZH_CELLS = (80, 60)


def jsonl(name: str) -> list[dict]:
    return [json.loads(line) for line in (INDEX / name).read_text(encoding="utf-8").splitlines() if line.strip()]


def tsv(name: str) -> list[list[str]]:
    return [line.split("\t") for line in (HERE / name).read_text(encoding="utf-8").splitlines() if line.strip()]


def route_ops(route: str) -> list[str]:
    """The operations a route names, longest name first so ``video.lip_sync.sharp`` is not read as its prefix."""
    found, text = [], f" {route} "
    for name in OPS:
        pattern = re.compile(rf"(?<![\w.]){re.escape(name)}(?![\w])")
        if pattern.search(text):
            found.append(f"op:{name}")
            text = pattern.sub(" ", text)
    return sorted(found)


def bare(text: str) -> str:
    """Letters and digits only, so an alias that respells a title (``sci-fi and hard surface``) is seen as it."""
    return re.sub(r"[^0-9a-z]", "", text.casefold())


def split(qid: str) -> str:
    return "heldout" if int(hashlib.sha1(qid.encode()).hexdigest(), 16) % 5 == 0 else "dev"


def question(qid: str, kind: str, lang: str, q: str, main: str | None, right: list[str], held: bool = False,
             **extra) -> dict:
    right = list(dict.fromkeys(right))
    for page in [*right, *(extra.get("wrong") or ())]:
        if page not in NODES:
            raise SystemExit(f"{qid}: {page} is not a graph node")
    return {"id": qid, "kind": kind, "lang": lang, "split": "heldout" if held else split(qid), "q": q, "main": main, "right": right, **extra}


def grids():
    side = {1: "style", 2: "system"}
    for number, data, routes_file, column_key in ((1, GRID, "grid-routes.jsonl", "style"),
                                                  (2, GRID2, "grid2-routes.jsonl", "column")):
        skills = {r["slug"]: r["skill"] for r in data["rows"]}
        routes = {(r["project"], r[column_key]): r for r in jsonl(routes_file)}
        yield number, data, skills, routes, side[number]


def build() -> list[dict]:
    rng = random.Random(21)
    out: list[dict] = []
    tables = {number: (data, skills, routes, side) for number, data, skills, routes, side in grids()}

    data, skills, routes, side = tables[1]
    for i, brief in enumerate(jsonl("grid-briefs.jsonl")):
        route = routes.get((brief["project"], brief["style"]))
        look = ", ".join(brief.get("look", [])[:3])
        q = f"{brief['goal']} {look}".strip()
        main = f"skill:{skills[brief['project']]}"
        out.append(question(f"g1b-{i:03d}", "grid1-brief", "en", q, main,
                            [main, f"style:{brief['style']}", *route_ops(route["route"] if route else "")]))

    for number, (data, skills, routes, side) in tables.items():
        join = "{} in a {} look" if number == 1 else "{} for a {}"
        entries = {e["slug"]: e for e in [*data["rows"], *data["columns"]]}
        usable = {slug: [a for a in e["aliases"] if bare(e["name"]) not in bare(a)] for slug, e in entries.items()}
        cells = [cell for cell in sorted(routes) if usable[cell[0]] and usable[cell[1]]]  # no alias: the cell waits
        for row, column in rng.sample(cells, min(CELLS_PER_GRID, len(cells))):
            main = f"skill:{skills[row]}"
            q = join.format(rng.choice(usable[row]), rng.choice(usable[column]))
            out.append(question(f"g{number}c-{row}--{column}", f"grid{number}-cell", "en", q,
                                main, [main, f"{side}:{column}", *route_ops(routes[(row, column)]["route"])]))

    zh = {(int(g), slug): phrase for g, slug, phrase in tsv("grid_zh.tsv")}
    for number, count in zip((1, 2), ZH_CELLS):
        data, skills, routes, side = tables[number]
        for row, column in rng.sample(sorted(routes), count):
            q = f"用{zh[(1, column)]}风格做{zh[(1, row)]}" if number == 1 else f"{zh[(2, row)]}，对象是{zh[(2, column)]}"
            main = f"skill:{skills[row]}"
            out.append(question(f"gz{number}-{row}--{column}", "grid-zh", "zh", q, main,
                                [main, f"{side}:{column}", *route_ops(routes[(row, column)]["route"])]))

    for lang, op, q in tsv("hand_needs.tsv"):
        out.append(question(f"need-{lang}-{op}", f"need-{lang}", lang, q, f"op:{op}", [f"op:{op}"]))
    for op, twin, q in tsv("hand_twins.tsv"):
        out.append(question(f"twin-{op}--{twin}", "twin", "en", q, f"op:{op}", [f"op:{op}"], wrong=[f"op:{twin}"]))
    for name, prefix, held in (("hand_loop.tsv", "loop", False), ("heldout_loop.tsv", "loop-h", True)):
        for i, (pages, q) in enumerate(tsv(name)):
            right = [page if ":" in page else f"op:{page}" for page in pages.split(",")]
            out.append(question(f"{prefix}-{i:02d}", "loop", "en", q, right[0], right, held))
    for name, prefix, held in (("hand_none.tsv", "none", False), ("heldout_none.tsv", "none-h", True)):
        for i, (lang, q) in enumerate(tsv(name)):
            out.append(question(f"{prefix}-{lang}-{i:02d}", "none", lang, q, None, [], held))
    return out


def main() -> int:
    rows = build()
    (HERE / "questions.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    kinds: dict[str, list[int]] = {}
    for r in rows:
        kinds.setdefault(r["kind"], [0, 0])[r["split"] == "heldout"] += 1
    print(f"{len(rows)} questions; heldout {sum(v[1] for v in kinds.values())}")
    for kind, (dev, held) in kinds.items():
        print(f"  {kind}: {dev + held} ({held} held out)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
