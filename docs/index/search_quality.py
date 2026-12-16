"""How often the guide search puts the right page first. In-process: the search behind ``render_docs``, no server.

Run from the repository root: ``PYTHONPATH=. python3 execution/video/render/docs/index/search_quality.py``.

Three sets of requests:
  cells     every cell of both grids asked in plain words, twice: by the two names, and by each side's first cue
  heldout   ``grid-probes-heldout.json``, split by position: four fifths to tune on, every fifth probe never tuned on
  stumbles  the requests two fresh agents made while walking the grids (waves eight and nine)
  frozen    ``search-asks-frozen.json``: 120 plain asks written before the concept lexicon, never edited

"First" is the first page the answer names (``matches[0]``); "in five" is its first five. The right page is the
project type's skill when the request names one, else the style's or system's page. ``cell`` is whether the grid
lookup named both sides of the cell.
"""
from __future__ import annotations

import importlib
import json
import sys
import types
from pathlib import Path

INDEX = Path(__file__).resolve().parent
# The engine as a private package rooted at its own folder, so this runs in either layout (as build_index.py does).
_ENGINE = types.ModuleType("_render_search_engine")
_ENGINE.__path__ = [str(INDEX.parents[1])]
sys.modules.setdefault(_ENGINE.__name__, _ENGINE)
GUIDES = importlib.import_module("_render_search_engine.guides").GUIDES
GRID = json.loads((INDEX / "grid.json").read_text(encoding="utf-8"))
GRID2 = json.loads((INDEX / "grid2.json").read_text(encoding="utf-8"))

STUMBLES = (  # request, grid (1 or 2), row slug, column slug
    ("animated logo intro with kinetic typography", 1, "title-and-logo-sting", "kinetic-typography"),
    ("low poly forest scene diorama", 1, "environment-and-diorama", "low-poly-voxel-and-ps1-retro"),
    ("animated chart video of rainfall data in flat design", 1, "data-and-documentary-story", "flat-vector"),
    ("photorealistic 3d product commercial for a perfume bottle", 1, "product-ad", "photoreal-3d"),
    ("lyric video for my song with a glitchy crt look", 1, "audio-visualizer-and-lyric-video", "glitch-crt-and-y2k-screen"),
    ("pixel art browser mini game", 1, "interactive-piece", "pixel-art"),
    ("slide deck presentation with motion graphics", 1, "slide-deck-and-presentation", "motion-graphics"),
    ("rig my character and make a walk cycle with face expressions, cel shaded", 1, "rigged-character-and-motion-cycle", "toon-and-cel"),
    ("add a 3d monster to my phone video", 1, "vfx-shot-on-footage", "footage-with-vfx"),
    ("seamless loop shader art", 1, "seamless-loop-and-generative-artwork", "shader-and-generative"),
    ("isometric room walkthrough interior render", 1, "architecture-and-interior-walkthrough", "isometric-and-miniature"),
    ("smoke simulation, oddly satisfying soft bodies", 1, "simulation-study", "abstract-3d-motion-design"),
    ("a tabletop scene where a robot arm picks up a cube", 2, "scene-and-task-environment", "fixed-base-arm-and-gripper"),
    ("train a quadruped robot dog to walk with reinforcement learning", 2, "reinforcement-learning-policy", "quadruped-and-legged-robot"),
    ("a wheeled robot that maps two rooms with lidar and navigates between them", 2, "mapping-localisation-and-navigation", "wheeled-and-tracked-robot"),
    ("evaluate a driving controller on a road with two other cars", 2, "policy-or-controller-evaluation", "road-vehicle-and-driving"),
    ("benchmark task: fold a cloth, with a verifier", 2, "benchmark-task-with-verifier", "cloth-rope-and-thin-shells"),
    ("imitation learning for a dexterous hand opening a door", 2, "imitation-learning-and-small-vision-language-action-policies", "dexterous-hand"),
    ("record demonstrations for a two-arm ALOHA transfer task", 2, "teleoperation-and-demonstration-data", "bimanual-and-mobile-manipulator"),
    ("reconstruct my kitchen cabinet from a scan so the door and drawer open in simulation", 2, "real-to-sim-reconstruction-and-scene-capture", "articulated-objects-and-furniture"),
)


def pages(grid: int, row: str | None, column: str | None) -> tuple[str | None, str | None]:
    data = GRID if grid == 1 else GRID2
    skill = {r["slug"]: r["skill"] for r in data["rows"]}
    folder = "docs/styles" if grid == 1 else "docs/systems"
    return (f"skills/{skill[row]}/SKILL.md" if row else None), (f"{folder}/{column}.md" if column else None)


def cell_requests():
    for number, data, join in ((1, GRID, "{} in the {} style"), (2, GRID2, "{} for a {}")):
        for row in data["rows"]:
            for column in data["columns"]:
                yield f"cells grid {number} by name", join.format(row["name"], column["name"]), number, row["slug"], column["slug"]
                yield (f"cells grid {number} by first cue", f"{(row['aliases'] or [row['name']])[0]}, {(column['aliases'] or [column['name']])[0]}", number,
                       row["slug"], column["slug"])


def requests():
    yield from cell_requests()
    probes = json.loads((INDEX / "grid-probes-heldout.json").read_text(encoding="utf-8"))["probes"]
    for i, probe in enumerate(probes):
        yield ("heldout, kept fifth" if i % 5 == 4 else "heldout, tuning four fifths"), probe["q"], 1, probe["project"], probe["style"]
    for q, grid, row, column in STUMBLES:
        yield f"stumbles grid {grid}", q, grid, row, column


def judge(q: str, grid: int, row: str | None, column: str | None) -> dict[str, bool]:
    answer = GUIDES.listing(None, q)
    project, side = pages(grid, row, column)
    want = project or side
    order = [m["path"] for m in answer.get("matches", ())]
    found = answer.get("grid" if grid == 1 else "sim_grid") or {}
    named = ((found.get("project") or {}).get("path"), (found.get("style" if grid == 1 else "system") or {}).get("path"))
    return {"first": order[:1] == [want], "five": want in order[:5],
            "cell": (not project or named[0] == project) and (not side or named[1] == side),
            "both": all(p in order[:2] for p in (project, side) if p)}


def frozen():
    """The 120 plain asks frozen before the concept lexicon was written: each wants one page first."""
    asks = json.loads((INDEX / "search-asks-frozen.json").read_text(encoding="utf-8"))["asks"]
    for ask in asks:
        want = ask.get("want") or [pages(int(ask["set"][-1]), ask["row"], None)[0]]
        order = [m.get("node") or m["path"] for m in GUIDES.listing(None, ask["q"]).get("matches", ())]
        yield f"frozen asks, {ask['set']}", ask["q"], order[:1] != [] and order[0] in want, any(p in want for p in order[:5])


def main() -> int:
    totals: dict[str, dict[str, int]] = {}
    misses: dict[str, list[str]] = {}
    unnamed: dict[str, int] = {}
    for name, q, grid, row, column in requests():
        if not (row or column):
            continue
        got = judge(q, grid, row, column)
        total = totals.setdefault(name, {"n": 0, "first": 0, "five": 0, "cell": 0, "both": 0})
        total["n"] += 1
        for key, value in got.items():
            total[key] += value
        if not got["first"]:
            misses.setdefault(name, []).append(q)
        if not got["cell"] and name.startswith("cells"):
            unnamed[f"{name}: {row}"] = unnamed.get(f"{name}: {row}", 0) + 1
            unnamed[f"{name}: {column}"] = unnamed.get(f"{name}: {column}", 0) + 1
    print("| Set | Requests | Right page first | In the first five | Cell named | Both pages lead |")
    print("| --- | --- | --- | --- | --- | --- |")
    for name, t in totals.items():
        print(f"| {name} | {t['n']} | {t['first']} | {t['five']} | {t['cell']} | {t['both']} |")
    for name, q, first, five in frozen():
        total = totals.setdefault(name, {"n": 0, "first": 0, "five": 0})
        total["n"], total["first"], total["five"] = total["n"] + 1, total["first"] + first, total["five"] + five
        if not first:
            misses.setdefault(name, []).append(q)
    for name, t in totals.items():
        if name.startswith("frozen"):
            print(f"| {name} | {t['n']} | {t['first']} | {t['five']} | - | - |")
    if "-v" in sys.argv:
        for name, rows in misses.items():
            print(f"\n{name}: {len(rows)} not first")
            for q in rows[:int(sys.argv[sys.argv.index('-v') + 1]) if sys.argv[-1] != "-v" else 12]:
                print("  ", q)
        print("\nrows and columns the grid lookup left unnamed, by cell requests:")
        for key, count in sorted(unnamed.items(), key=lambda item: -item[1])[:40]:
            print("  ", count, key)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
