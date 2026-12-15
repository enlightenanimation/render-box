"""Write ``facts.jsonl`` beside this file: every item of the index that states a fact, one searchable entry each.

An agent unsure of a creative choice, a setting or a tool asks the index in plain words and gets the fact itself.
Each entry is built by script from its one source of truth, never copied by hand:

* the grid lessons (``grid-lessons-projects.jsonl``, ``grid2-lessons-rows.jsonl``, ``grid-lessons-styles.jsonl``,
  ``grid2-lessons-columns.jsonl``): every step, pitfall and check, with the source it came from;
* each operation's card (``tool-lessons-*.jsonl``: steps, pitfalls, checks, good for, not for, limits) and each
  grid entry's boundaries (``grid-boundaries.jsonl``), when present;
* each operation's boundary line (``choices.jsonl``): what it is best for, what not, what to use instead, its limits;
* each style page's "What makes it read" lines;
* the graph's checks (verifiers), file formats and models, a model's first publication date where
  ``graph-published.json`` holds one;
* the toolkit decisions of the grid (``grid-toolkits.jsonl``);
* each stage of each studio pipeline (``pipelines.jsonl``): what it does, takes and hands on, and its gate;
* a tool card's documentation (``about``) and capability review (``review``), and its ``keywords``, which every fact
  of the card carries so the card's own search words find it;
* each step of every "Procedure in the world tree" section, and its merge and branch rules, with the step's search
  words; and each section of the page that explains the world tree.

An entry is found by words alone: no answer needs a grid cell, and the grid is never the way to a fact.

A source that is absent is skipped, so the build runs on any line of the tree. An entry::

    {"id": "fact:lesson:project.short-film:step:3", "kind": "step", "domain": "production",
     "text": "...", "applies": {"projects": [...], "styles": [...], "ops": [...]},
     "page": "skills/.../SKILL.md", "source": {"title": ..., "url": ..., "by": ..., "passage": ...},
     "published": "2025-11-25" | null, "asks": ["...", ...]}

``asks`` are the plain questions a maker would type when this fact is the answer, and the other words for it, made
here by rule from the fact's own words and the index's own synonym lists, never from a search or eval question.

    python3 docs/index/build_facts.py            # write facts.jsonl
    python3 docs/index/build_facts.py --check    # exit 1 when facts.jsonl is stale
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Iterable, Iterator

HERE = Path(__file__).resolve().parent
RENDER = HERE.parents[1]
OUT = HERE / "facts.jsonl"
LESSONS = ("grid-lessons-projects.jsonl", "grid2-lessons-rows.jsonl", "grid-lessons-styles.jsonl",
           "grid2-lessons-columns.jsonl")
ITEMS = (("steps", "step"), ("pitfalls", "pitfall"), ("checks", "check"), ("good_for", "good"), ("not_for", "bad"),
         ("limits", "limit"))
#: Further rows of the lesson form, read by name pattern so a missing file is no error: each operation's card
#: (``entry`` ``tool:<op>``) and each grid entry's boundaries (good for, not for, limits).
MORE_LESSONS = ("tool-lessons-*.jsonl", "grid-boundaries.jsonl")
_OPS = re.compile(r"`([a-z0-9_]+\.[a-z0-9_.]+)`|\b((?:blender|media|measure|video|audio|image|robot|model|face|web|"
                  r"glsl|lottie|cad|sim|mesh|text|world|grade|font|typst|svg|manim|hyperframes|ffmpeg)\.[a-z0-9_.]+)")


def _jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None


def _ops_in(text: str, known: set[str]) -> list[str]:
    found = [a or b for a, b in _OPS.findall(text)]
    return sorted({op.rstrip(".") for op in found if op.rstrip(".") in known})


def _clean(text: str) -> str:
    return re.sub(r"\s+", " ", str(text)).strip()


class Tree:
    """The parts of the index a fact needs: grid entries and their pages, operations, graph nodes."""

    def __init__(self, here: Path = HERE) -> None:
        self.here = here
        grid = _json(here / "grid.json") or {"rows": [], "columns": []}
        grid2 = _json(here / "grid2.json") or {"rows": [], "columns": []}
        self.graph = _json(here.parent / "graph" / "graph.json") or {"nodes": []}
        index = _json(here / "index.json") or {}
        self.ops = {op["name"] for op in index.get("ops", ())}
        self.entries: dict[str, dict[str, Any]] = {}
        for row in grid["rows"]:
            self.entries[f"project:{row['slug']}"] = {"name": row["name"], "page": f"skills/{row['skill']}/SKILL.md",
                                                      "side": "projects", "slug": row["slug"]}
        for col in grid["columns"]:
            self.entries[f"style:{col['slug']}"] = {"name": col["name"], "page": f"docs/styles/{col['slug']}.md",
                                                    "side": "styles", "slug": col["slug"]}
        for row in grid2["rows"]:
            self.entries.setdefault(f"project:{row['slug']}", {
                "name": row["name"], "page": f"skills/{row['skill']}/SKILL.md", "side": "projects",
                "slug": row["slug"]})
        system_pages = {node["id"].split(":", 1)[1]: node.get("locator") or node["page"]
                        for node in self.graph["nodes"] if node["type"] == "system"}
        for col in grid2["columns"]:
            self.entries[f"column:{col['slug']}"] = {
                "name": col["name"], "page": system_pages.get(col["slug"], f"docs/systems/{col['slug']}.md"),
                "side": "systems", "slug": col["slug"]}
        self.pages = {node["id"]: node["page"] for node in self.graph["nodes"]}
        published = _json(here / "graph-published.json") or {}
        self.published = {key: (value or {}).get("first_published")
                          for key, value in (published.get("dates") or {}).items()
                          if isinstance(value, dict)}

    def applies(self, entry: str, ops: Iterable[str] = ()) -> dict[str, list[str]]:
        info = self.entries.get(entry)
        out: dict[str, list[str]] = {"projects": [], "styles": [], "systems": [], "ops": sorted(set(ops))}
        if info:
            out[info["side"]].append(info["slug"])
        return {key: value for key, value in out.items() if value}


def _source(row: dict[str, Any], at: Any) -> dict[str, Any]:
    sources = row.get("sources") or []
    if isinstance(at, int) and 0 <= at < len(sources):
        src = sources[at]
        out = {"title": _clean(src.get("title", "")), "url": src.get("url", ""), "by": _clean(src.get("by", "")),
               "passage": _clean(src.get("proves", ""))}
        if src.get("year"):
            out["year"] = src["year"]
        return out
    return {"title": "Render Box", "url": "", "by": "Render Box", "passage": "our own check on this entry"}


#: A grid line that lists other entries by name ("Also works with 12 more styles, among them a, b and 9 more"): the
#: names go to ``listed``, which the search weighs lightly, so a question that only names one of them is not answered
#: by the list.
_LISTED = re.compile(r"^((?:Its home ground, a core fit with these|Not a fit with \d+|Rarely the right choice with \d+)"
                     r" [^:]{1,40}:|Also works with \d+ more [^,]{1,40}, among them)\s+(.+)$")
#: Grid lines that state no fact.
_EMPTY = frozenset({"none.", "not a practice the dig found."})


def _teacher_page(tree: Tree, op: str) -> str:
    """An operation with no graph page (one a tenant key names, outside the open catalogue) is stated on the first
    skill page that names it, so every fact points at a page that exists."""
    for path in sorted((tree.here.parents[1] / "skills").glob("*/SKILL.md")):
        if f"`{op}`" in path.read_text(encoding="utf-8"):
            return path.relative_to(tree.here.parents[1]).as_posix()
    return f"docs/graph/nodes/op/{op}.md"


def _node_page(tree: Tree, key: str, row: dict[str, Any]) -> str | None:
    """A library tool's own graph page: the repo node of a GitHub repository its card cites
    (``docs/graph/nodes/repo/<owner>--<name>.md``), else the tool node that names it as a word of its title."""
    root = tree.here.parents[1]
    for source in row.get("sources") or ():
        repo = re.match(r"https://github\.com/([^/]+)/([^/#?]+)", source.get("url") or "")
        page = repo and f"docs/graph/nodes/repo/{repo.group(1).lower()}--{repo.group(2).lower()}.md"
        if page and (root / page).is_file():
            return page
    named = sorted(p for p in (root / "docs/graph/nodes/tool").glob(f"*{key}*.md")
                   if f"-{key}-" in f"-{p.stem}-")
    return named[0].relative_to(root).as_posix() if named else None


def lesson_facts(tree: Tree) -> Iterator[dict[str, Any]]:
    names = [*LESSONS, *sorted(p.name for pattern in MORE_LESSONS for p in tree.here.glob(pattern))]
    for name in names:
        for row in _jsonl(tree.here / name):
            entry = row["entry"]
            side, _, key = entry.partition(":")
            if side == "tool":  # a card of an operation, or of a tool (a library one or more operations wrap)
                page = next((p for p in (f"docs/graph/nodes/op/{key}.md", f"docs/graph/nodes/tool/{key}.md",
                                       f"docs/graph/nodes/tool/{key.rsplit('.', 1)[0]}.md")
                             if (tree.here.parents[1] / p).is_file()), None) or _node_page(tree, key, row) \
                    or _teacher_page(tree, key)
                info = {"name": key, "page": page}
            else:
                info = tree.entries.get(entry, {"name": key, "page": ""})
            slug = entry.replace(":", ".", 1)
            group = "bound" if name == "grid-boundaries.jsonl" else "lesson"
            keywords = [_clean(k) for k in row.get("keywords") or () if _clean(k)]
            base = {"entry": f"op:{key}" if side == "tool" else entry, "entry_name": info["name"],
                    "page": info["page"], "published": None, **({"aliases": keywords} if keywords else {})}
            about = row.get("about") or {}
            # Documentation: ``{"does", "inputs", "outputs"}``, or a list of sourced items as the other fields.
            said = [{"text": _clean(about["does"]) + "".join(
                        f" {label} " + "; ".join(_clean(x) for x in about[field]) + "."
                        for label, field in (("Takes", "inputs"), ("Gives", "outputs")) if about.get(field)),
                     "from": about.get("from")}] if isinstance(about, dict) and about.get("does") else [
                    x if isinstance(x, dict) else {"text": x} for x in about] if isinstance(about, list) else []
            for i, item in enumerate(said, 1):
                text = _clean(item.get("text", ""))
                if text:
                    yield {**base, "id": f"fact:card:{slug}:about:{i}", "kind": "about", "domain": "tooling",
                           "text": text, "applies": tree.applies(entry, [key] if side == "tool" else []),
                           "source": _source(row, item.get("from"))}
            for i, item in enumerate(row.get("review") or (), 1):
                text = _clean(item["text"] if isinstance(item, dict) else item)
                if text:
                    at = item.get("from") if isinstance(item, dict) else None
                    yield {**base, "id": f"fact:card:{slug}:review:{i}", "kind": "review", "domain": "tooling",
                           "text": text, "applies": tree.applies(entry, _ops_in(text, tree.ops) + (
                               [key] if side == "tool" else [])), "source": _source(row, at)}
            for field, kind in ITEMS:
                for i, item in enumerate(row.get(field) or (), 1):
                    text = _clean(item["text"] if isinstance(item, dict) else item)
                    if not text or text.casefold() in _EMPTY:
                        continue
                    listed = _LISTED.match(text) if group == "bound" else None
                    at = item.get("from") if isinstance(item, dict) else None
                    domain = "check" if kind == "check" else "tooling" if side == "tool" or kind in (
                        "good", "bad", "limit") else "creative" if side == "style" else "production"
                    ops = _ops_in(text, tree.ops) + ([key] if side == "tool" else [])
                    yield {**base, "id": f"fact:{group}:{slug}:{kind}:{i}", "kind": kind, "domain": domain,
                           "text": text, "applies": tree.applies(entry, ops), "source": _source(row, at),
                           **({"listed": listed.group(2)} if listed else {})}


def choice_facts(tree: Tree) -> Iterator[dict[str, Any]]:
    for row in _jsonl(tree.here / "choices.jsonl"):
        op = row["op"]
        parts = [f"{op} is best for {row['best_for']}" if row.get("best_for") else op]
        if row.get("not_for"):
            parts.append(f"not for {row['not_for']}" + (f" (use {row['instead']} instead)" if row.get("instead")
                                                         else ""))
        text = "; ".join(parts) + "."
        if row.get("limits"):
            text += " Limits: " + "; ".join(_clean(x) for x in row["limits"]) + "."
        yield {"id": f"fact:choice:{op}", "kind": "choice", "domain": "tooling", "text": _clean(text),
               "entry": f"op:{op}", "entry_name": op, "applies": {"ops": sorted({op, *([row["instead"]]
                                                                                       if row.get("instead") else [])})},
               "page": (f"docs/graph/nodes/op/{op}.md" if (tree.here.parents[1] / f"docs/graph/nodes/op/{op}.md").is_file()
                        else _teacher_page(tree, op)),
               "source": {"title": f"{op} operation row", "url": "", "by": "Render Box",
                          "passage": _clean(row.get("best_for") or "")},
               "published": None}


_READ = re.compile(r"^## What makes it read\s*$(.*?)(?=^## )", re.M | re.S)
_ITEM = re.compile(r"^\s*(?:\d+\.|[-*])\s+(.*)$")


def read_facts(tree: Tree) -> Iterator[dict[str, Any]]:
    styles = tree.here.parent / "styles"
    for entry, info in sorted(tree.entries.items()):
        if info["side"] != "styles":
            continue
        path = styles / f"{info['slug']}.md"
        if not path.is_file():
            continue
        found = _READ.search(path.read_text(encoding="utf-8"))
        if not found:
            continue
        lines = [_ITEM.match(line) for line in found.group(1).splitlines()]
        for i, text in enumerate((_clean(m.group(1)) for m in lines if m), 1):
            yield {"id": f"fact:read:{info['slug']}:{i}", "kind": "read", "domain": "creative", "text": text,
                   "entry": entry, "entry_name": info["name"],
                   "applies": tree.applies(entry, _ops_in(text, tree.ops)), "page": info["page"],
                   "source": {"title": f"{info['name']}: what makes it read", "url": "", "by": "Render Box",
                              "passage": text[:240]},
                   "published": None}


NODE_KINDS = {"verifier": ("check", "check"), "format": ("format", "tooling"), "model": ("model", "model")}


def node_facts(tree: Tree) -> Iterator[dict[str, Any]]:
    for node in tree.graph["nodes"]:
        if node["type"] not in NODE_KINDS or not node.get("summary"):
            continue
        kind, domain = NODE_KINDS[node["type"]]
        published = tree.published.get(node["id"])
        text = f"{node['name']}: {_clean(node['summary'])}"
        if node.get("licence"):
            text += f" Licence {node['licence']}."
        if kind == "model" and published:
            text += f" First published {published}."
        yield {"id": f"fact:{kind}:{node['id'].split(':', 1)[1]}", "kind": kind, "domain": domain,
               "text": text, "entry": node["id"], "entry_name": node["name"], "applies": {},
               "page": node["page"],
               "source": {"title": node["name"], "url": node.get("locator", "") if str(node.get(
                   "locator", "")).startswith("http") else "", "by": "", "passage": _clean(node["summary"])},
               "aliases": list(node.get("aliases") or ()), "published": published}


def toolkit_facts(tree: Tree) -> Iterator[dict[str, Any]]:
    for row in _jsonl(tree.here / "grid-toolkits.jsonl"):
        if not row.get("name") or not row.get("summary"):
            continue  # a bare link to a graph node states no fact of its own
        serves = [s for s in row.get("serves", ()) if s.startswith(("skill:", "style:"))]
        applies: dict[str, list[str]] = {}
        for s in serves:
            side, name = s.split(":", 1)
            key = "styles" if side == "style" else "projects"
            applies.setdefault(key, []).append(name.removeprefix("render-box-"))
        text = f"{row['name']}: {_clean(row.get('summary', ''))} Status: {row.get('status', 'unknown')}."
        if row.get("licence"):
            text += f" Licence {row['licence']}."
        yield {"id": f"fact:toolkit:{row['id'].replace(':', '.', 1)}", "kind": "toolkit", "domain": "tooling",
               "text": _clean(text), "entry": row["id"], "entry_name": row["name"], "applies": applies,
               "page": tree.pages.get(row["id"], ""), "source": {"title": row["name"], "url": row.get("locator", ""), "by": "",
                                      "passage": _clean(row.get("summary", ""))},
               "aliases": list(row.get("aliases") or ()), "published": tree.published.get(row["id"])}


def pipeline_facts(tree: Tree) -> Iterator[dict[str, Any]]:
    """Each stage of each studio pipeline (``pipelines.jsonl``): what it does, what it takes and hands on, its gate."""
    for row in _jsonl(tree.here / "pipelines.jsonl"):
        lead = f"skills/{row['lead_skill']}/SKILL.md" if row.get("lead_skill") else ""
        for n, stage in enumerate(row.get("stages") or (), 1):
            text = f"{row['name']}, stage {n}, {stage['name']}: {_clean(stage.get('purpose', ''))}"
            if stage.get("inputs"):
                text += f" Takes {_clean(stage['inputs'])}."
            if stage.get("outputs"):
                text += f" Hands on {_clean(stage['outputs'])}" + (
                    f" ({_clean(stage['handoff'])})." if stage.get("handoff") else ".")
            if stage.get("gate"):
                text += f" Gate: {_clean(stage['gate'])}."
            own = f"skills/{stage['skill']}/SKILL.md" if stage.get("skill") else ""
            page = own if own and (tree.here.parents[1] / own).is_file() else lead
            yield {"id": f"fact:stage:{row['kind']}:{stage['id']}", "kind": "stage", "domain": "production",
                   "text": text, "entry": f"pipeline:{row['kind']}", "entry_name": row["name"],
                   "applies": {"ops": sorted(stage.get("ops") or ())} if stage.get("ops") else {},
                   "page": page, "aliases": list(row.get("aliases") or ())[:4],
                   "source": {"title": f"{row['name']} pipeline", "url": "", "by": "Render Box",
                              "passage": _clean(stage.get("purpose", ""))},
                   "published": None}


_PROCEDURE = "## Procedure in the world tree"
_STEP = re.compile(r"^\s*(\d+)\.\s+(.*\S)\s*$")
_SEARCH = re.compile(r"·\s*search:\s*(.*)$")
_WORLD_PAGE = "Working in a world tree"


def _plain_md(text: str) -> str:
    return _clean(re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text).replace("**", ""))


def _title(text: str, fallback: str) -> str:
    head = re.search(r"^# (.+)$", text, re.M)
    return _plain_md(head.group(1)) if head else fallback


def procedure_facts(tree: Tree) -> Iterator[dict[str, Any]]:
    """Each step of every "Procedure in the world tree" section (styles, pipelines, method skills), its merge and
    branch rules, and each section of the page that explains the world tree: found by their own words."""
    render = tree.here.parents[1]
    pages = sorted([*render.glob("docs/styles/*.md"), *render.glob("skills/*/SKILL.md"), *render.glob("docs/*.md")])
    for path in pages:
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(render).as_posix()
        name = path.parent.name if path.name == "SKILL.md" else path.stem
        entry = f"style:{name}" if rel.startswith("docs/styles/") else f"skill:{name}" if path.name == "SKILL.md" \
            else f"doc:{name}"
        title = _title(text, name)
        base = {"entry": entry, "entry_name": title, "page": rel, "published": None,
                "applies": tree.applies(entry, []) if entry in tree.entries else {}}
        own = {"title": title, "url": "", "by": "Render Box"}
        if title == _WORLD_PAGE:
            for i, part in enumerate(re.split(r"^## ", text, flags=re.M)[1:], 1):
                heading, _, body = part.partition("\n")
                lines = [_plain_md(x.lstrip("-*0123456789. ")) for x in body.split("\n") if x.strip()
                         and not x.startswith(("```", "|", "#"))]
                said = " ".join(lines)
                if said:
                    short = " ".join(re.split(r"(?<=[.!?])\s+", said)[:3])
                    yield {**base, "id": f"fact:world:{entry}:{i}", "kind": "world", "domain": "production",
                           "text": f"{_plain_md(heading)}: {short}", "aliases": [_plain_md(heading)],
                           "source": {**own, "passage": short}}
        at = text.find(_PROCEDURE)
        if at < 0:
            continue
        section = text[at + len(_PROCEDURE):]
        nxt = re.search(r"^## ", section, re.M)
        section = section[:nxt.start()] if nxt else section
        top, _, rest = section.partition("\n### ")
        for line in top.split("\n"):
            step = _STEP.match(line)
            if not step:
                continue
            said = step.group(2)
            words = re.findall(r'"([^"]+)"', _SEARCH.search(said).group(1)) if _SEARCH.search(said) else []
            plain = _plain_md(_SEARCH.sub("", said)).rstrip(" ·")
            yield {**base, "id": f"fact:procedure:{entry}:{step.group(1)}", "kind": "procedure",
                   "domain": "production", "text": f"{title}, step {step.group(1)}: {plain}",
                   **({"aliases": words} if words else {}), "source": {**own, "passage": plain}}
        for part in ("### " + rest).split("\n### ")[0:] if rest else ():
            heading, _, body = part.lstrip("# ").partition("\n")
            said = _plain_md(" ".join(x for x in body.split("\n") if x.strip()))
            kind = "merge" if heading.lower().startswith("assemble") else "branch" if heading.lower().startswith(
                "branch") else None
            if kind and said:
                yield {**base, "id": f"fact:procedure:{entry}:{kind}", "kind": kind, "domain": "production",
                       "text": f"{title}, {_plain_md(heading).lower()}: {said}", "source": {**own, "passage": said}}


def build(here: Path = HERE) -> list[dict[str, Any]]:
    tree = Tree(here)
    facts: list[dict[str, Any]] = []
    for make in (lesson_facts, choice_facts, read_facts, node_facts, toolkit_facts, pipeline_facts,
                 procedure_facts):
        facts.extend(make(tree))
    seen: set[str] = set()
    for fact in facts:
        if fact["id"] in seen:
            raise ValueError(f"two facts share the id {fact['id']}")
        seen.add(fact["id"])
    try:
        from asks_facts import asks_for  # the build-time questions, beside this file
    except ImportError:  # pragma: no cover - run from another folder
        sys.path.insert(0, str(here))
        from asks_facts import asks_for
    for fact in facts:
        fact["asks"] = asks_for(fact)
    return facts


def render(facts: list[dict[str, Any]]) -> str:
    return "".join(json.dumps(fact, ensure_ascii=False, sort_keys=True) + "\n" for fact in facts)


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="compare with the committed file instead of writing")
    args = ap.parse_args(argv)
    text = render(build())
    if args.check:
        current = OUT.read_text(encoding="utf-8") if OUT.is_file() else ""
        if current != text:
            print(f"{OUT.name} is stale: run build_facts.py", file=sys.stderr)
            return 1
        return 0
    OUT.write_text(text, encoding="utf-8")
    print(f"{OUT.name}: {text.count(chr(10))} facts")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
