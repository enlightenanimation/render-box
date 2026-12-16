"""Write the ask-the-index rule into the Loop of every skill and style page and into the loop contract, with ready
questions, and write ``fact-questions.json`` (each grid entry's and each cell's ready questions) for the cell cards.

The rule: "Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words
before you guess." A page's ready questions are kept only when the fact store answers each with a fact of that
page's own entry first, so every one shown works on this tree.

    python3 docs/index/loop_ask.py            # write the pages and fact-questions.json
    python3 docs/index/loop_ask.py --check    # exit 1 when a page or the file is stale
"""
from __future__ import annotations

import argparse
import hashlib
import importlib
import importlib.machinery
import importlib.util
import json
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
RENDER = HERE.parents[1]
OUT = HERE / "fact-questions.json"
LOOP = RENDER / "docs" / "loop.md"
RULE = ("Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words "
        "before you guess")
LABEL = "**Ask when unsure.**"
#: The questions tried for each side, best first; at most ``READY`` that work are kept.
TRY = {
    "projects": ("what goes wrong with {e}", "what number passes for {e}", "what should I do first on {e}",
                 "how do I check {e} is right", "mistakes to avoid on {e}"),
    "styles": ("what makes {e} look right", "what goes wrong with {e}", "how do I check {e} is right",
               "why does it not read as {e}", "what number passes for {e}"),
    "systems": ("what goes wrong with {e}", "how do I check {e} is right", "what should I do first on {e}",
                "what number passes for {e}"),
    "ops": ("what is {e} good for and not for", "limits of {e}"),
}
READY = 3
_CONTRACT = (f"   At any step: {RULE}. `docs_list {{q}}` with the question answers with "
             "`facts`, the fact itself with its source and page, beside the pages [`render_docs {q}`].")


def _store():
    name = "loop_ask_engine_" + hashlib.sha256(str(RENDER).encode()).hexdigest()[:8]
    if name not in sys.modules:
        spec = importlib.machinery.ModuleSpec(name, None, is_package=True)
        spec.submodule_search_locations = [str(RENDER)]
        sys.modules[name] = importlib.util.module_from_spec(spec)
    facts = importlib.import_module(name + ".knowledge_facts")
    facts.load.cache_clear()
    return facts.load(str(RENDER))


def _working(store: Any, entry: str, name: str, side: str) -> list[str]:
    kept = []
    for form in TRY[side]:
        question = form.format(e=name)
        found = store.find(question, (entry,), limit=1)
        if found and store.facts[store.by_id[found[0]["id"]]].get("entry") == entry:
            kept.append(question)
        if len(kept) == READY:
            break
    return kept


def questions(store: Any) -> dict[str, Any]:
    """Each grid entry's ready questions, by fact entry id, and each page's."""
    grid = json.loads((HERE / "grid.json").read_text(encoding="utf-8"))
    grid2 = json.loads((HERE / "grid2.json").read_text(encoding="utf-8"))
    entries: dict[str, dict[str, Any]] = {}
    for row in [*grid["rows"], *grid2["rows"]]:
        entries[f"project:{row['slug']}"] = {"name": row["name"].lower(), "side": "projects",
                                             "page": f"skills/{row['skill']}/SKILL.md"}
    for col in grid["columns"]:
        entries[f"style:{col['slug']}"] = {"name": col["name"].lower(), "side": "styles",
                                           "page": f"docs/styles/{col['slug']}.md"}
    for col in grid2["columns"]:
        entries[f"column:{col['slug']}"] = {"name": col["name"].lower(), "side": "systems", "page": ""}
    out = {}
    for entry, info in sorted(entries.items()):
        ready = _working(store, entry, info["name"], info["side"])
        if ready:
            out[entry] = {"page": info["page"], "ready": ready}
    return out


def _skill_ops(skill: str) -> list[str]:
    index = json.loads((HERE / "index.json").read_text(encoding="utf-8"))
    return sorted(op["name"] for op in index.get("ops", ()) if skill in op.get("skills", ()))


def _line(ready: list[str]) -> str:
    asked = "; ".join(f'`docs_list {{q: "{q}"}}`' for q in ready)
    return f"{LABEL} {RULE}: the answer's `facts` hold the fact, its source and its page." + (
        f" Ready: {asked}." if asked else "")


def _with_line(text: str, line: str) -> str:
    """The page with the rule in its Loop section, joined to the end of the Lookups line (else of the section's last
    line), so it adds no line to a page with a line budget."""
    start = text.find("\n## Loop\n")
    if start < 0:
        return text
    end = text.find("\n## ", start + 1)
    end = len(text) if end < 0 else end
    section = [x.split(" " + LABEL, 1)[0] for x in text[start:end].split("\n") if not x.startswith(LABEL)]
    at = next((i for i, x in enumerate(section) if x.startswith("**Lookups.**")), None)
    if at is None:
        at = len(section) - 1
        while at > 0 and not section[at].strip():
            at -= 1
    section[at] = section[at] + " " + line
    return text[:start] + "\n".join(section) + text[end:]


def _with_contract(text: str) -> str:
    lines = [x for x in text.split("\n") if not x.startswith("   At any step: Unsure")]
    at = next(i for i, x in enumerate(lines) if x.startswith("3. **Write source only.**"))
    lines.insert(at, _CONTRACT)
    return "\n".join(lines)


def pages(store: Any, ready: dict[str, Any]) -> dict[Path, str]:
    """Every page that carries a Loop, with the rule line written in; and the loop contract."""
    by_page = {info["page"]: info["ready"] for info in ready.values() if info["page"]}
    out: dict[Path, str] = {}
    for path in sorted([*RENDER.glob("skills/*/SKILL.md"), *RENDER.glob("docs/styles/*.md")]):
        text = path.read_text(encoding="utf-8")
        if "\n## Loop\n" not in text:
            continue
        rel = path.relative_to(RENDER).as_posix()
        asked = by_page.get(rel)
        if asked is None:
            asked = [q for op in _skill_ops(path.parent.name)[:4] for q in _working(
                store, f"op:{op}", op, "ops")][:2] if rel.startswith("skills/") else []
        out[path] = _with_line(text, _line(asked))
    out[LOOP] = _with_contract(LOOP.read_text(encoding="utf-8"))
    return out


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    store = _store()
    ready = questions(store)
    data = json.dumps({"about": "Ready questions for each grid entry, each answered first by a fact of that entry "
                       "(loop_ask.py). A cell card shows its project's and its style's.", "entries": ready},
                      ensure_ascii=False, indent=1, sort_keys=True) + "\n"
    written = {OUT: data, **pages(store, ready)}
    stale = [p for p, text in written.items() if not p.is_file() or p.read_text(encoding="utf-8") != text]
    if args.check:
        for p in stale:
            print(f"stale: {p.relative_to(RENDER)}", file=sys.stderr)
        return 1 if stale else 0
    for p in stale:
        p.write_text(written[p], encoding="utf-8")
    print(f"{len(stale)} files written; {len(ready)} grid entries with ready questions")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
