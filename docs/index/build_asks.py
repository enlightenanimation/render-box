"""Write, once at build time, the requests each operation, skill, style and system page answers, in English and
Chinese, and the Chinese names of every project type, style and system of the two grids, into ``page-asks.json``
beside this file. Search reads that file with no model; this script alone calls one.

The writer sees only the page's own text (header, description, links, names and the head of its file), never a
search question or an eval question. Pages already present keep their requests unless ``--redo`` names them.

    OPENAI_API_KEY=... PYTHONPATH=. python3 execution/video/render/docs/index/build_asks.py [--model M] [--redo all]
"""
from __future__ import annotations

import argparse
import concurrent.futures
import datetime
import hashlib
import importlib
import json
import os
import sys
import types
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
RENDER = HERE.parents[1]
OUT = HERE / "page-asks.json"
TYPES = ("op", "skill", "style", "system")
PROMPT = """You index a documentation page for a search box used by people and AI agents.
Write the requests someone would type when THIS page is the answer they need.
Return JSON {"en": [...], "zh": [...]}: 8 English requests and 8 Simplified Chinese requests, each 3 to 14 words.
Most requests describe the need or the result in plain words, without the page's own name or identifier; one or
two may name it. Use the words a newcomer would use, synonyms, and concrete tasks this page serves. Write the
Chinese natively, as a Chinese speaker would ask (keep product names such as Blender or FFmpeg as they are).
Do not invent abilities the page does not state.

PAGE
"""
NAMES = """Give the Simplified Chinese names a Chinese creator would say for this grid entry of a video and graphics
tool (a project type, a visual style, or a physical system to simulate). Return JSON {"zh": [...]}: 8 names, each 2
to 10 characters, the common ways it is said, including synonyms and short forms; no English, no explanation.

ENTRY
"""


def guides():
    engine = types.ModuleType("_render_asks_engine")
    engine.__path__ = [str(RENDER)]
    sys.modules.setdefault(engine.__name__, engine)
    return (importlib.import_module("_render_asks_engine.guides").GUIDES,
            importlib.import_module("_render_asks_engine.knowledge_index"))


def page_input(path: str, text: str) -> str:
    body = text
    file = RENDER / path
    if path.endswith(".md") and not path.startswith("docs/graph/") and file.is_file():
        head = file.read_text(encoding="utf-8", errors="replace")
        body += "\n\nFILE HEAD\n" + head[:1500]
    return body[:3200]


def grid_entries() -> dict[str, str]:
    """Each project type, style and system of the two grids, by graph id, with the words that describe it."""
    out = {}
    for name in ("grid.json", "grid2.json"):
        grid = json.loads((HERE / name).read_text(encoding="utf-8"))
        column = "style" if name == "grid.json" else grid.get("column_type", "system")
        for row in grid["rows"]:
            out[f"skill:{row['skill']}"] = f"project type: {row['name']}. {row.get('summary', '')} Also said: " \
                + "; ".join(row["aliases"][:20])
        for col in grid["columns"]:
            out[f"{column}:{col['slug']}"] = f"{column}: {col['name']}. {col.get('summary', '')} Also said: " \
                + "; ".join(col["aliases"][:20])
    return out


def write(model: str, key: str, page: str, prompt: str = PROMPT, langs: tuple[str, ...] = ("en", "zh")) -> dict:
    request = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=json.dumps({"model": model, "response_format": {"type": "json_object"},
                         "messages": [{"role": "user", "content": prompt + page}]}).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                got = json.loads(json.loads(response.read())["choices"][0]["message"]["content"])
            return {lang: [" ".join(str(q).split()) for q in got.get(lang, ()) if str(q).strip()][:10]
                    for lang in langs}
        except Exception:  # retried; the last failure is raised
            if attempt == 3:
                raise
    return {}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--model", default="gpt-5.4-mini")
    parser.add_argument("--redo", default="", help="'all' or comma-separated paths to write again")
    parser.add_argument("--threads", type=int, default=12)
    args = parser.parse_args()
    key = os.environ["OPENAI_API_KEY"]
    g, ki = guides()
    texts = ki.page_texts(g)
    rows = g.search.rows
    paths = sorted(p for p, r in rows.items() if (r.get("type") or r["kind"]) in TYPES and p in texts)
    old = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"pages": {}}
    redo = set(paths) if args.redo == "all" else set(filter(None, args.redo.split(",")))
    todo = [p for p in paths if p not in old["pages"] or p in redo]
    pages = {p: v for p, v in old["pages"].items() if p in rows}
    entries = grid_entries()
    names = {i: v for i, v in old.get("names_zh", {}).items() if i in entries}
    fresh = [i for i in entries if i not in names or args.redo == "all"]
    with concurrent.futures.ThreadPoolExecutor(args.threads) as pool:
        futures = {pool.submit(write, args.model, key, page_input(p, texts[p])): p for p in todo}
        named = {pool.submit(write, args.model, key, entries[i], NAMES, ("zh",)): i for i in fresh}
        for done in concurrent.futures.as_completed(futures):
            pages[futures[done]] = done.result()
        for done in concurrent.futures.as_completed(named):
            names[named[done]] = done.result()["zh"][:10]
    OUT.write_text(json.dumps({
        "about": "Requests each page answers, written once from the page's own text; read by knowledge_index.Asks.",
        "model": args.model, "made": datetime.date.today().isoformat(),
        "prompt_sha256": hashlib.sha256((PROMPT + NAMES).encode()).hexdigest(),
        "pages": dict(sorted(pages.items())), "names_zh": dict(sorted(names.items()))}, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    print(f"{len(todo)} pages and {len(fresh)} grid names written; {len(pages)} pages, {len(names)} names in {OUT.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
