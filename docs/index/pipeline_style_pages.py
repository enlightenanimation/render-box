"""Write the "Production" section of every style page from ``pipeline-style-variants.jsonl``.

Each line of ``pipeline-style-variants.jsonl`` is one style: for every stage of the pipeline the style follows
(``pipeline``, a production kind of ``pipelines.jsonl``), either ``status: "base"`` (the stage runs as the base
pipeline) or ``status: "changed"`` with what the style makes there (``made``), the operations (``ops``), the values
(``settings``), the checks (``check``), the common failures (``fails``) and where each line comes from (``from``: an
item of the style's lesson in ``grid-lessons-styles.jsonl`` with its source, or a section of the style page).

``python pipeline_style_pages.py`` rewrites the section on every page that has a line; ``--check`` exits 1 when a page
differs from what the data gives. The section sits before ``## Loop`` (or ``## Checks`` on a page without one).
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RENDER = HERE.parents[1]
VARIANTS = HERE / "pipeline-style-variants.jsonl"
STYLES = RENDER / "docs" / "styles"
HEADING = "## Production"
def load(path: Path = VARIANTS) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _short(text: str, limit: int = 170) -> str:
    text = " ".join(text.replace("|", "/").split())
    if len(text) <= limit:
        return text
    cut = text[:limit]
    end = cut.rfind(". ")
    cut = cut[: end + 1] if end > 60 else cut[: cut.rfind(" ")] + " ..."
    if cut.count("`") % 2:
        cut = cut[: cut.rfind("`")].rstrip() + " ..."
    return cut


def section(row: dict) -> str:
    changed = [s for s in row["stages"] if s["status"] == "changed"]
    base = [s["stage"] for s in row["stages"] if s["status"] == "base"]
    lines = [HEADING, "",
             f"This style follows the `{row['pipeline']}` production pipeline "
             f"(lead skill `{row['lead_skill']}`). The stages below change in this style; the rest run as "
             "that pipeline says" + (f": {', '.join(f'`{b}`' for b in base)}." if base else "."),
             "Each line's source is in `docs/index/pipeline-style-variants.jsonl`.", "",
             "| Stage | What this style makes there | Operations | Check |", "|---|---|---|---|"]
    for s in changed:
        ops = ", ".join(f"`{o}`" for o in s["ops"][:4]) or "as the base stage"
        check = f"`{s['gate']['op']}`: " + _short(s["gate"]["passes"], 110)
        lines.append(f"| `{s['stage']}` | {_short((s['made'] or s['fails'] or [s['gate']['passes']])[0])} | {ops} | "
                     f"{check} |")
    if row["unplaced"]:
        lines += ["", "No stage of this pipeline takes: " + "; ".join(
            f"{_short((u['made'] or ['the ' + u['film_stage'] + ' work'])[0], 90)} "
            f"(`{u['film_stage']}` in the studio pipeline)" for u in row["unplaced"]) + "."]
    return "\n".join(lines) + "\n"


def place(page: str, text: str) -> str:
    page = re.sub(rf"^{HEADING}\n.*?(?=^## )", "", page, flags=re.S | re.M)
    for anchor in ("## Loop\n", "## Checks\n"):
        at = page.find("\n" + anchor)
        if at >= 0:
            return page[: at + 1] + text + "\n" + page[at + 1:]
    raise ValueError("no ## Loop or ## Checks heading to place the Production section before")


def main(argv: list[str]) -> int:
    check = "--check" in argv
    stale = []
    for row in load():
        path = STYLES / f"{row['style']}.md"
        old = path.read_text(encoding="utf-8")
        new = place(old, section(row))
        if new != old:
            stale.append(path.name)
            if not check:
                path.write_text(new, encoding="utf-8")
    print(("stale: " if check else "written: ") + (", ".join(stale) or "none"))
    return 1 if check and stale else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
