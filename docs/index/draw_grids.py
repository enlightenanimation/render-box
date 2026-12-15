#!/usr/bin/env python3
"""Draws the two grid pictures of the README as text SVG, from the grid files in docs/index, and writes the v0.2
section of the release notes, whose every count comes from those files and the index.

    python3 docs/index/draw_grids.py            # writes the grid pictures, their phone versions and the section
    python3 docs/index/draw_grids.py --check    # exit 1 when a committed picture or the section is stale

The script lives beside the index, not among the pictures: docs/media holds only pictures (the static bundle refuses
anything else there).

A cell is shaded by how well Render Box serves that pair (the ``fit`` of its route record): a main route, a route
that works, an unusual one, or none. Standard library only; the same input always gives the same bytes.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from xml.sax.saxutils import escape

INDEX = Path(__file__).resolve().parent
DOCS = INDEX.parent
MEDIA = DOCS / "media"
ROOT = DOCS.parent
NOTES = DOCS / "release-notes.md"
V02_BEGIN = "<!-- v0.2: docs/index/draw_grids.py writes this section from the grid files and the index; never edit it by hand -->"
V02_END = "<!-- /v0.2 -->"
FITS = (("core", "Main route"), ("works", "Works"), ("rare", "Unusual"), ("no", "No route"))
CELL, PAD, CHAR = 18, 16, 6.1
#: One look per theme: GitHub shows the light file in its light theme and the dark one in its dark theme
#: (``#gh-light-mode-only`` / ``#gh-dark-mode-only``), so neither depends on the reader's system setting.
STYLES = {
    "": (".s{fill:#ffffff}.p{fill:#191919}.q{fill:#666666}.g{stroke:#e6e6e6;fill:none}"
         ".core{fill:#257de0}.works{fill:#257de0;fill-opacity:.5}.rare{fill:#257de0;fill-opacity:.18}"
         ".no{fill:none;stroke:#d0d0d0}"),
    "-dark": (".s{fill:#0d1117}.p{fill:#e6edf3}.q{fill:#9198a1}.g{stroke:#30363d;fill:none}"
              ".core{fill:#4a9bf5}.works{fill:#4a9bf5;fill-opacity:.55}.rare{fill:#4a9bf5;fill-opacity:.22}"
              ".no{fill:none;stroke:#3d444d}"),
}
GRIDS = (
    ("grid-projects.svg", "grid.json", "grid-routes.jsonl", "style",
     "Coverage check: {r} project types in {c} styles", "project type", "style"),
    ("grid-robotics.svg", "grid2.json", "grid2-routes.jsonl", "column",
     "Coverage check: {r} task types on {c} physical systems", "task type", "physical system"),
)


def draw(grid: dict, routes: list[dict], key: str, title: str, row_word: str, column_word: str, style: str) -> str:
    rows, columns = grid["rows"], grid["columns"]
    fit = {(r["project"], r[key]): r["fit"] for r in routes}
    left = PAD + int(max(len(r["name"]) for r in rows) * CHAR) + 8
    # A column label leans 60 degrees: it reaches 0.87 of its length upwards and half of it to the right.
    top = 66 + int(max(len(c["name"]) for c in columns) * CHAR * 0.87)
    reach = max(left + j * CELL + CELL / 2 + len(c["name"]) * CHAR * 0.5 for j, c in enumerate(columns))
    width, height = int(max(left + len(columns) * CELL, reach)) + PAD, top + len(rows) * CELL + 44
    counts = {name: sum(1 for v in fit.values() if v == name) for name, _ in FITS}
    title = title.format(r=len(rows), c=len(columns))
    desc = (f"A grid of {len(rows)} {row_word}s by {len(columns)} {column_word}s. "
            + "; ".join(f"{label.lower()}: {counts[name]} cells" for name, label in FITS) + ". "
            + f"Rows: {', '.join(r['name'] for r in rows)}. Columns: {', '.join(c['name'] for c in columns)}.")
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
           'role="img" aria-labelledby="t d" font-family="-apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, '
           'Arial, sans-serif">',
           f'<title id="t">{escape(title)}</title>', f'<desc id="d">{escape(desc)}</desc>',
           f"<style>{style}</style>", f'<rect class="s" width="{width}" height="{height}"/>',
           f'<text class="p" x="{PAD}" y="26" font-size="16" font-weight="600">{escape(title)}</text>']
    x = PAD
    for name, label in FITS:
        out.append(f'<rect class="{name}" x="{x}" y="38" width="12" height="12" rx="2"/>')
        out.append(f'<text class="q" x="{x + 17}" y="48" font-size="11">{label}</text>')
        x += 17 + int(len(label) * CHAR) + 16
    for j, column in enumerate(columns):
        cx = left + j * CELL + CELL / 2
        out.append(f'<text class="p" font-size="11" transform="translate({cx + 3:g} {top - 6}) rotate(-60)">'
                   f'{escape(column["name"])}</text>')
    for i, row in enumerate(rows):
        y = top + i * CELL
        out.append(f'<text class="p" x="{left - 8}" y="{y + 13}" font-size="11" text-anchor="end">'
                   f'{escape(row["name"])}</text>')
        for j, column in enumerate(columns):
            name = fit.get((row["slug"], column["slug"]), "no")
            out.append(f'<rect class="{name}" x="{left + j * CELL + 1}" y="{y + 1}" width="{CELL - 2}" '
                       f'height="{CELL - 2}" rx="2"/>')
    served = sum(counts[name] for name, _ in FITS[:3])
    out.append(f'<text class="q" x="{PAD}" y="{height - 16}" font-size="11">{served:,} of {len(rows) * len(columns):,} '
               f'pairs have a written route; darker = more common. Each {row_word} is a skill the agent reads.</text>')
    return "\n".join(out) + "\n</svg>\n"


def draw_bars(grid: dict, routes: list[dict], key: str, title: str, column_word: str, style: str) -> str:
    """The same grid for a phone, 390 px wide: one bar per row, its main, working and unusual routes out of every
    column, so each name is read at full size."""
    fit = {(r["project"], r[key]): r["fit"] for r in routes}
    rows, columns = grid["rows"], grid["columns"]
    width, row_h, top, bar_x, bar_w = 390, 36, 84, 12, 316 - 12 - 48
    height = top + len(rows) * row_h + 34
    title = title.format(r=len(rows), c=len(columns))
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
           'role="img" aria-labelledby="t" font-family="-apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, '
           'Arial, sans-serif">', f'<title id="t">{escape(title)}</title>', f"<style>{style}</style>",
           f'<rect class="s" width="{width}" height="{height}"/>',
           *(f'<text class="p" x="12" y="{22 + 18 * k}" font-size="14" font-weight="600">{escape(part)}</text>'
             for k, part in enumerate(title.replace(": ", ":\n", 1).split("\n")))]
    x = 12
    for name, label in FITS:
        out.append(f'<rect class="{name}" x="{x}" y="54" width="12" height="12" rx="2"/>')
        out.append(f'<text class="q" x="{x + 17}" y="64" font-size="12">{label}</text>')
        x += 17 + int(len(label) * 6.4) + 10
    for i, row in enumerate(rows):
        y = top + i * row_h
        cells = [fit.get((row["slug"], c["slug"]), "no") for c in columns]
        out.append(f'<text class="p" x="12" y="{y + 12}" font-size="13">{escape(row["name"])}</text>')
        x = bar_x
        for kind, _ in FITS[:3]:
            w = bar_w * cells.count(kind) / len(columns)
            if w:
                out.append(f'<rect class="{kind}" x="{x:.1f}" y="{y + 18}" width="{w:.1f}" height="10"/>')
            x += w
        out.append(f'<rect class="g" x="{bar_x}" y="{y + 18}" width="{bar_w}" height="10"/>')
        served = len(columns) - cells.count("no")
        out.append(f'<text class="q" x="{width - 12}" y="{y + 27}" font-size="12" text-anchor="end">{served}/{len(columns)}</text>')
    out.append(f'<text class="q" x="12" y="{height - 12}" font-size="12">Each bar: the {column_word}s with a written route; '
               'darker = more common.</text>')
    return "\n".join(out) + "\n</svg>\n"


def served(grid: dict, routes: list[dict], key: str) -> dict[str, int]:
    fit = {(r["project"], r[key]): r["fit"] for r in routes}
    cells = [fit.get((row["slug"], column["slug"]), "no") for row in grid["rows"] for column in grid["columns"]]
    return {name: cells.count(name) for name, _ in FITS}


def release_section(grids: list[tuple[dict, dict[str, int]]]) -> str:
    """The v0.2 section of the release notes: every number in it is counted here, none is typed."""
    (g1, c1), (g2, c2) = grids
    index = json.loads((INDEX / "index.json").read_text())
    ops = index["ops"]
    carried = sum(1 for op in ops if op["carried"])
    bench = ROOT / "skills" / "render-box-benchmark-environments" / "examples"
    packages = sum(1 for p in bench.iterdir() if p.is_dir()) if bench.is_dir() else 0

    def routed(counts: dict[str, int]) -> int:
        return sum(counts[name] for name, _ in FITS[:3])

    r1, k1, r2, k2 = len(g1["rows"]), len(g1["columns"]), len(g2["rows"]), len(g2["columns"])
    lines = [V02_BEGIN, "## v0.2, December 2026", "",
             "The second release. An agent can search what Render Box knows by keywords at any step, read a card for "
             "each tool, and follow a written procedure inside a versioned world.", "",
             "- **A keyword index.** Skills, guides and worked examples are searched by keywords, like a search index "
             "made for a language model. Pages and queries are in English in this release.",
             "- **A card for every tool.** What it does, its keywords, know-how, pros and cons, and how it compares with "
             "the alternatives; items drawn from public pages name their source.",
             f"- **Procedures in a versioned world.** A page for each of {k1} styles, and procedures for kinds of film, "
             "simulation methods and creative methods, give the steps in order inside a world: create, branch, change, "
             "compare, and merge branches by instruction (efforts, terrain pieces, animation segments). A written guide "
             f"covers each of {r1} project types.",
             f"- **Robotics and physical simulation.** {r2} task types across {k2} physical systems. A task can be "
             f"packaged as a benchmark environment with a hidden verifier, and {packages} worked packages show the form.",
             f"- **Coverage check.** {routed(c1):,} of the {r1 * k1:,} project-and-style pairs and {routed(c2)} of the "
             f"{r2 * k2} task-and-system pairs have a written route; the README draws them.",
             f"- **Operations.** {len(ops)} operations are listed and {carried} of them run on a proven image today; "
             f"{len(index['skills'])} skills teach them. The table above names each one.",
             V02_END]
    return "\n".join(lines)


def with_section(text: str, section: str) -> str:
    if text.count(V02_BEGIN) != 1 or text.count(V02_END) != 1 or text.index(V02_BEGIN) > text.index(V02_END):
        raise SystemExit(f"draw_grids: {NOTES.name} needs its v0.2 markers once each, in order")
    return text[:text.index(V02_BEGIN)] + section + text[text.index(V02_END) + len(V02_END):]


def main() -> int:
    stale, grids = [], []
    check = "--check" in sys.argv
    for out, grid_file, routes, key, title, row_word, column_word in GRIDS:
        grid = json.loads((INDEX / grid_file).read_text())
        records = [json.loads(line) for line in (INDEX / routes).read_text().splitlines() if line.strip()]
        grids.append((grid, served(grid, records, key)))
        pictures = [(out.replace(".svg", f"{tail}{theme}.svg"), maker(style))
                    for theme, style in STYLES.items()
                    for tail, maker in (("", lambda st: draw(grid, records, key, title, row_word, column_word, st)),
                                        ("-phone", lambda st: draw_bars(grid, records, key, title, column_word, st)))]
        for name, text in pictures:
            if check:
                if not (MEDIA / name).is_file() or (MEDIA / name).read_text() != text:
                    stale.append(f"docs/media/{name}")
            else:
                (MEDIA / name).write_text(text)
    notes = NOTES.read_text()
    written = with_section(notes, release_section(grids))
    if check and written != notes:
        stale.append("docs/release-notes.md (its v0.2 section)")
    elif not check:
        NOTES.write_text(written)
    for out in stale:
        print(f"{out} is stale: run python3 docs/index/draw_grids.py")
    return 1 if stale else 0


if __name__ == "__main__":
    sys.exit(main())
