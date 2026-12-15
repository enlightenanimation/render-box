"""Build the Render Box knowledge graph from one source into ``docs/graph/``.

    python3 docs/index/build_index.py            # the one command: this graph, then the index that states its counts
    python3 docs/index/build_graph.py --records R --private --out DIR   # a private graph, on its own

The source is the engine tree itself plus the following records.

- operations, skills and the open image's tools come from the same readers ``build_index.py`` uses;
- methods come from the published method pages (``docs/methods-*.md`` sections, and ``docs/methods/*.md`` pages when
  that folder exists), read into the one method record: trigger, decision, inputs, method, expected artifact, check,
  failure clue and provenance;
- styles come from ``docs/styles/<slug>.md``, one file a style (``style_record`` says what a file must hold), and
  the cells of the project grid from ``docs/index/grid.json`` (the project types and what people call them) and
  ``docs/index/grid-routes.jsonl`` (one line a cell): a ``cell`` edge from a project skill to a style, carrying
  the cell's fit and, unless the fit is ``no``, its route and gap. A cell whose skill or style is not in the tree yet is left out;
- ``docs/index/graph-records.jsonl`` holds every other node (repositories, papers, models, projects, tools, formats,
  verifiers, licences, and methods written from them) with its typed edges.
- optional ``docs/index/operation-readings.json`` adds cited readings to operation nodes and their pages.

Output: ``docs/graph/graph.json`` (``render.graph.v1``: version, counts, nodes, edges) and ``docs/graph/nodes/<type>/
<name>.md``, a page per node naming its fields and its links both ways. The same source gives the same bytes. An edge to
an unknown node, an unknown edge type, or a ``better_than``, ``alternative_to`` or ``contradicts`` edge without its
evidence stops the build. ``--records`` adds further record files and ``--out`` writes elsewhere, which is how the
private research graph (posts and accounts on top of the public one) is built by the same code.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import importlib.util
import json
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any, Iterable

HERE = Path(__file__).resolve().parent
SCHEMA = "render.graph.v1"
RECORDS = HERE / "graph-records.jsonl"
#: The public node ids the source decisions (the 69,999-item ledger) name, and why any of them is not a node.
SOURCES = HERE / "graph-sources.json"
#: Evidence that names only the files read, never the place in them that makes the claim: "read in o/n at sha: a, b".
#: It stands for ``part_of`` that same repository, and for an edge between two methods or verifiers that are both part
#: of it (read together, and no file names a graph concept by its title); any other edge quotes the file that names
#: its target ("... : path names 'term'").
READ_ONLY = re.compile(r"^read in ([\w.-]+/[\w.-]+) at [0-9a-f]{7,40}: (?!.* names ')")
#: What ``graph_locators.py verify`` read at each method's and verifier's locator: the file, its hash and its score.
LOCATORS = HERE / "graph-locators.json"
#: A reader's verdict on each ``alternative_to`` edge: whether the two do the same job, and which.
ALTERNATIVES = HERE / "graph-alternatives.json"
GITHUB_FILE = re.compile(r"^https://github\.com/[^/]+/[^/]+/blob/[0-9a-f]{40}/.+")
#: A locator written as a repository name ("repo:owner/name", "owner/name path/file.md") rather than its address.
NAMED_REPOSITORY = re.compile(r"^(?:repo:)?[\w.-]+/[\w.-]+(?:\s|$)")
GITHUB_ROOT = re.compile(r"^https://github\.com/[^/]+/[^/]+/tree/[0-9a-f]{40}$")
GRAPH_DIR = "docs/graph"
NODE_TYPES = ("method", "op", "skill", "tool", "format", "model", "verifier", "licence", "repo", "paper", "project",
              "style", "system", "benchmark", "example", "exporter", "pipeline", "post", "account")
PUBLIC_TYPES = frozenset(NODE_TYPES) - {"post", "account"}
EDGE_TYPES = ("cites", "implements", "uses", "requires", "verifies", "part_of", "alternative_to", "better_than",
              "duplicate_of", "supersedes", "contradicts", "cell", "serves")
NEEDS_EVIDENCE = frozenset({"better_than", "alternative_to", "contradicts"})
METHOD_FIELDS = ("trigger", "decision", "inputs", "method", "expected_artifact", "check", "failure_clue", "provenance")
NODE_FIELDS = ("name", "summary", "locator", "locator_note", "licence", "pin", "weights_gb", "status", "state", "aliases",
               "formerly", "source")
#: Why a node read only from saved posts has no locator: the public graph never names a saved post.
POST_ONLY = "no primary locator meeting the rule for this node type has been verified"
#: The fields whose words say what a node is and does: where an edge's evidence is looked for.
#: Where a node declares what it depends on: a method in its inputs and its procedure, a verifier in what it checks.
#: ``requires`` (to anything but a licence) holds only where these name the target; a thing named anywhere else, or
#: only in a file the node was read from, is at most ``uses``. Other types declare nothing in text: their
#: ``requires`` edges carry written evidence from a manifest.
DECLARES = {"method": ("inputs", "method"), "verifier": ("summary",)}
TEXT_FIELDS = ("summary", "trigger", "decision", "inputs", "method", "expected_artifact", "check", "failure_clue",
               "provenance")
#: Where each type's locator points. A node without one stops the build, except these, which stand for no source.
LOCATOR_RULE = {"op": "its row in ops.py", "skill": "its SKILL.md", "tool": "its pinned source in the open image, or "
                "its home page or repository", "method": "the published page section, or the repository files it was "
                "read from at their commit", "verifier": "the repository files or page that define it",
                "format": "its specification", "model": "its weights page", "licence": "its SPDX page",
                "repo": "its GitHub page (pinned in pin)", "paper": "its arXiv or publisher page",
                "project": "its home page", "style": "its page in docs/styles; a sub-look's line in "
                "docs/index/grid-sublooks.jsonl", "system": "its page in docs/systems",
                "benchmark": "its repository or paper, or its page in docs/benchmarks",
                "example": "its README under a skill's examples folder", "exporter": "its module in exporters",
                "pipeline": "its page in docs/pipelines, written from its line in docs/index/pipelines.jsonl"}
#: Types whose locator is their identity: two nodes of one of these with one locator are one thing.
IDENTIFIED_BY_LOCATOR = ("repo", "paper", "model", "project")
NO_LOCATOR = {"licence:unknown": "stands for a licence nobody could find, so it has no page",
              "licence:proprietary": "stands for closed terms that differ by vendor; each node's own locator has them"}
TYPE_LABEL = {"method": "Method", "op": "Render Box operation", "skill": "Render Box skill", "tool": "Tool or engine",
              "format": "Format", "model": "Model", "verifier": "Verifier", "licence": "Licence",
              "repo": "Source repository", "paper": "Paper", "project": "Project", "style": "Style", "system": "Physical system", "benchmark": "Benchmark",
              "example": "Example package", "exporter": "Exporter", "pipeline": "Production pipeline", "post": "Post",
              "account": "Account"}
#: A sentence of a method's test or verification that says what a failure looks like.
FAILURE = re.compile(r"(?i)\b(catch|fail|wrong|mismatch|drift|control|incorrect|missing|stale|differ|lost|break|"
                     r"flip|leak|clip|shift|error|instead|incompatible|reject|refuse)")
ID = re.compile(r"^([a-z]+):([a-z0-9_][a-z0-9_./:+-]{0,160})$")


def load_build_index():
    spec = importlib.util.spec_from_file_location("build_index", HERE / "build_index.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules.setdefault("build_index", module)
    spec.loader.exec_module(module)
    return module


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:80] or "x"


def clean(text: str | None) -> str | None:
    if text is None:
        return None
    text = re.sub(r"\s+", " ", str(text)).strip()
    return text or None


# -- methods from the published pages ---------------------------------------------------------------------------------

def _blocks(text: str, level: str) -> dict[str, str]:
    """The text under each heading of ``level`` (``###`` or ``##``), keyed by its lower-case title."""
    parts = re.split(rf"^{level} (.+)$", text, flags=re.M)
    return {parts[i].strip().lower(): parts[i + 1].strip() for i in range(1, len(parts) - 1, 2)}


def _links_tail(text: str) -> tuple[str, str]:
    """Split the trailing source-link paragraph off a section's last block."""
    paras = [p.strip() for p in text.split("\n\n") if p.strip()]
    tail = [p for p in paras if p.startswith("[") and "](http" in p]
    body = [p for p in paras if p not in tail]
    return "\n\n".join(body), " ".join(tail)


def method_record(title: str, lead: str, blocks: dict[str, str], cues: str | None, where: str) -> dict[str, Any]:
    verify, provenance = _links_tail(blocks.get("verify", ""))
    if not provenance:
        for key in ("test", "choose"):
            rest, provenance = _links_tail(blocks.get(key, ""))
            if provenance:
                blocks = {**blocks, key: rest}
                break
    choose = clean(blocks.get("choose"))
    sentences = re.split(r"(?<=[.!?])\s+", f"{blocks.get('test', '')} {verify}")
    clue = " ".join(x.strip() for x in sentences if FAILURE.search(x)) or None
    lead = lead or re.split(r"(?<=[.!?])\s", choose or "", maxsplit=1)[0]
    check = " ".join(filter(None, (blocks.get("test"), blocks.get("distinguishing check"))))
    return {
        "id": f"method:{slug(title)}", "type": "method", "name": title, "summary": clean(lead),
        "trigger": clean(lead), "decision": choose, "inputs": clean(cues), "method": choose,
        "expected_artifact": clean(verify), "check": clean(check), "failure_clue": clean(clue),
        "provenance": clean(provenance), "source": where,
    }


def published_methods(docs: Path) -> list[dict[str, Any]]:
    rows = []
    for page in sorted(docs.glob("methods-*.md")):
        text = page.read_text(encoding="utf-8")
        for section in re.split(r"^## ", text, flags=re.M)[1:]:
            title, _, body = section.partition("\n")
            lead = body.split("\n### ", 1)[0].strip()
            row = method_record(title.strip(), lead, _blocks("\n" + body, "###"), None, f"docs/{page.name}")
            row["locator"] = f"docs/{page.name}#" + re.sub(r"[^\w\- ]", "", title.strip().lower()).replace(" ", "-")
            rows.append(row)
    folder = docs / "methods"
    for page in sorted(folder.glob("*.md")) if folder.is_dir() else ():
        text = page.read_text(encoding="utf-8")
        cues = None
        if text.startswith("---\n"):
            head, _, text = text[4:].partition("\n---\n")
            cues = " | ".join(line.split(":", 1)[1].strip() for line in head.splitlines() if ":" in line)
        title = next((line[2:].strip() for line in text.splitlines() if line.startswith("# ")), page.stem)
        lead = text.split("\n## ", 1)[0].split("\n", 2)[-1].strip()
        row = method_record(title, lead, _blocks(text, "##"), cues, f"docs/methods/{page.name}")
        row["id"], row["locator"] = f"method:{page.stem}", f"docs/methods/{page.name}"
        rows.append(row)
    return rows


# -- styles and the project grid --------------------------------------------------------------------------------------

STYLES_DIR = "docs/styles"
#: The second grid (robotics and physical simulation): task types by physical systems. ``grid2.json`` names
#: its rows and columns once; a system's sheet is ``docs/systems/<column-slug>.md``, a benchmark's page
#: ``docs/benchmarks/<slug>.md``, and every benchmark read has a line in ``grid2-benchmarks.jsonl``.
SYSTEMS_DIR, BENCHMARKS_DIR = "docs/systems", "docs/benchmarks"
GRID2 = HERE / "grid2.json"
GRID2_ROUTES = HERE / "grid2-routes.jsonl"
GRID2_BENCHMARKS = HERE / "grid2-benchmarks.jsonl"
#: Worked example packages of the benchmark skill and the exporters that write a benchmark's own files from one.
GRID2_EXAMPLES = HERE / "grid2-examples.jsonl"
SYSTEM_HEADINGS = ("Sub-kinds", "Representation", "Engines", "Parameters", "Verify", "First test", "Sources")
BENCHMARK_HEADINGS = ("What it measures", "Environment", "Build it in Render Box", "Checks", "Sources")
GRID = HERE / "grid.json"
GRID_ROUTES = HERE / "grid-routes.jsonl"
#: The named variants of each style: one line a sub-look, a child node of its style (``style:<style>/<sub-look>``).
GRID_SUBLOOKS = HERE / "grid-sublooks.jsonl"
PIPELINES = HERE / "pipelines.jsonl"
PIPELINE_POINTERS = HERE / "pipeline-pointers.json"
#: A worked look brief for a cell (goal, look, checks, ladder): the start an agent fills in, carried on the cell.
GRID_BRIEFS = HERE / "grid-briefs.jsonl"
#: Toolkits the grid's research found, none adopted: records in the form of ``graph-records.jsonl`` plus ``serves``.
GRID_TOOLKITS = HERE / "grid-toolkits.jsonl"
#: When each model, method, paper and toolkit was first published, read from its primary source by
#: ``first_published.py``; an unknown stays unknown with its reason.
PUBLISHED = HERE / "graph-published.json"
DATED_TYPES = ("model", "method", "paper", "repo", "tool")
#: Skills, guides and examples published elsewhere that the grid's research mapped to its rows and columns: reading
#: for the entries they serve, status ``reference``, never part of the engine.
GRID_REFERENCES = HERE / "grid-references.jsonl"
#: Operations that animate a still or repair a face, each with the line its guidance carries on the hosted service:
#: not for making a talking character when a frontier generator is available, and the chain skill to use instead.
HOSTED_INSTEAD = HERE / "hosted-instead.jsonl"
STYLE_HEADINGS = ("What makes it read", "Define the look first", "Build it", "Checks", "Sources")
CELL_FITS = ("core", "works", "rare", "no")
CELL_FIELDS = ("fit", "route", "gap", "closes_with", "note", "hosted")


def sheet_record(rel: str, text: str, kind: str = "style", headings: tuple[str, ...] = STYLE_HEADINGS) -> dict[str, Any]:
    """A style's, system's or benchmark's node from its file: front matter ``name`` (the file's stem), ``title``,
    ``description`` and ``aliases`` (comma-separated), then the headings its kind requires. A file without them, in a
    sub-folder, or named with anything but lower-case letters, digits and hyphens stops the build."""
    bi = load_build_index()
    head, stem = bi.front_matter(text), rel.rsplit("/", 1)[-1][:-3]
    missing = [k for k in ("name", "title", "description", "aliases") if not head.get(k)
               and not (k == "aliases" and kind == "benchmark")]  # a benchmark's name may be all it is called
    missing += [f"## {h}" for h in headings if not re.search(rf"^## {re.escape(h)}$", text, re.M)]
    if (missing or head["name"] != stem or not re.fullmatch(r"[a-z0-9-]+", stem) or rel.count("/") != 2
            or not re.search(rf"^# {re.escape(head['title'])}$", text, re.M)):
        raise ValueError(f"{rel}: a {kind} file needs name (its file name), title (its # heading), description, "
                         f"aliases and the headings {', '.join(headings)}; missing: {', '.join(missing) or 'a match'}")
    return {"id": f"{kind}:{stem}", "type": kind, "name": head["title"], "summary": clean(head["description"]),
            "aliases": [a.strip() for a in (head.get("aliases") or "").split(",") if a.strip()], "locator": rel,
            **{key: [v.strip() for v in (head.get(key) or "").split(",") if v.strip()] for key in ("systems", "tasks")}}


style_record = sheet_record


def example_records() -> list[dict[str, Any]]:
    """The example packages and exporters of ``grid2-examples.jsonl``, each with a ``serves`` edge to the benchmark
    it stands for and the skill that teaches it, kept where that entry exists."""
    rows = []
    lines = GRID2_EXAMPLES.read_text(encoding="utf-8").splitlines() if GRID2_EXAMPLES.is_file() else ()
    for n, line in enumerate(lines, 1):
        row = json.loads(line)
        if row.get("type") not in ("example", "exporter") or not all(row.get(k) for k in ("id", "name", "summary", "locator")):
            raise ValueError(f"{GRID2_EXAMPLES.name}:{n}: needs type example or exporter, id, name, summary and locator")
        rows.append({**{k: row[k] for k in ("id", "type", "name", "summary", "locator")}, "edges": [
            {"type": "serves", "to": target, "evidence": f"docs/index/{GRID2_EXAMPLES.name}:{n}", "optional": True}
            for target in row.get("serves", ())]})
    return rows


def grid2_cells() -> tuple[dict[str, dict], dict[str, list[dict]], dict[str, list[str]]]:
    """The second grid as ``grid_cells`` gives the first: its task types by their skill's name, each one's cell edges
    to a system, and each system's extra phrases. A cell not yet written is simply absent."""
    if not GRID2.is_file():
        return {}, {}, {}
    grid = json.loads(GRID2.read_text(encoding="utf-8"))
    rows, columns = ({entry["slug"]: entry for entry in grid[side]} for side in ("rows", "columns"))
    cells: dict[str, list[dict]] = {}
    lines = GRID2_ROUTES.read_text(encoding="utf-8").splitlines() if GRID2_ROUTES.is_file() else ()
    for n, line in enumerate(lines, 1):
        cell = json.loads(line)
        if cell.get("project") not in rows or cell.get("column") not in columns or cell.get("fit") not in CELL_FITS:
            raise ValueError(f"{GRID2_ROUTES.name}:{n}: not a cell of grid2.json with its fit")
        cells.setdefault(rows[cell["project"]]["skill"], []).append({
            "type": "cell", "to": f"system:{cell['column']}", "evidence": f"docs/index/{GRID2_ROUTES.name}:{n}",
            "optional": True, "cell": {f: cell[f] for f in (*CELL_FIELDS, "verify") if cell.get(f)}})
    return ({row["skill"]: row for row in rows.values()}, cells,
            {slug: column["aliases"] for slug, column in columns.items()})


def pipeline_records() -> list[dict[str, Any]]:
    """One ``pipeline`` node a production kind of ``pipelines.jsonl``: its stages in order in the summary, found by the
    words a producer uses, locating its page in ``docs/pipelines``. It ``uses`` each stage's skill, and ``serves`` every
    project type and style that ``pipeline-pointers.json`` points at it."""
    if not PIPELINES.is_file():
        return []
    point = json.loads(PIPELINE_POINTERS.read_text(encoding="utf-8")) if PIPELINE_POINTERS.is_file() else {}
    rows = []
    for n, line in enumerate(PIPELINES.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        p = json.loads(line)
        where = f"docs/index/{PIPELINES.name}:{n}"
        steps = "; ".join(f"{i}. {s['name']} ({s['skill']})" for i, s in enumerate(p["stages"], 1))
        edges = [{"type": "uses", "to": f"skill:{skill}", "evidence": f"{where} stage skill", "optional": True}
                 for skill in dict.fromkeys([p["lead_skill"], *(s["skill"] for s in p["stages"])])]
        for side, prefix in (("projects", "skill:render-box-"), ("styles", "style:")):
            edges += [{"type": "serves", "to": f"{prefix}{k}", "evidence": f"docs/index/{PIPELINE_POINTERS.name}: "
                       f"{side} {k}", "optional": True}
                      for k, v in sorted((point.get(side) or {}).items()) if v.get("pipeline") == p["kind"]]
        rows.append({"id": f"pipeline:{p['kind']}", "type": "pipeline", "name": f"{p['name']} pipeline",
                     "summary": f"{p['summary']} Production pipeline, stage by stage: {steps}.",
                     "aliases": [*p["aliases"], f"{p['name']} production pipeline", f"{p['name']} studio workflow"],
                     "locator": f"docs/pipelines/{p['kind']}.md", "source": where, "edges": edges})
    return rows


def toolkit_records() -> list[dict[str, Any]]:
    """Toolkits found for the grid and not yet adopted (status ``not yet adopted``: no operation runs it) and
    outside references (status ``reference``), each a record with a ``serves`` edge to every project skill and style
    it would help, kept where that entry exists."""
    rows = []
    for path, status in ((GRID_TOOLKITS, "not yet adopted"), (GRID_REFERENCES, "reference")):
        lines = path.read_text(encoding="utf-8").splitlines() if path.is_file() else ()
        for n, line in enumerate(lines, 1):
            row = json.loads(line)
            where = f"docs/index/{path.name}:{n}"
            if row.get("name") and row.get("status") != status:
                raise ValueError(f"{where}: an entry this file describes has status {status!r}")
            row["edges"] = [{"type": "serves", "to": target, "evidence": where, "optional": True}
                            for target in row.pop("serves", ())]
            rows.append({**row, "source": f"{path.name}:{n}"})
    return rows


def sublook_records(style: str) -> list[dict[str, Any]]:
    """The sub-looks of one style as nodes: found by their own names and aliases, each ``part_of`` its style."""
    rows = []
    lines = GRID_SUBLOOKS.read_text(encoding="utf-8").splitlines() if GRID_SUBLOOKS.is_file() else ()
    for n, line in enumerate(lines, 1):
        look = json.loads(line)
        if look["style"] != style:
            continue
        if not re.fullmatch(r"[a-z0-9-]+", look["slug"]) or not all(look.get(k) for k in ("name", "sets_it_apart", "route")):
            raise ValueError(f"{GRID_SUBLOOKS.name}:{n}: a sub-look needs slug, name, sets_it_apart and route")
        where = f"docs/index/{GRID_SUBLOOKS.name}:{n}"
        summary = (f"{look['sets_it_apart'].rstrip('.')}. Route: {look['route']}."
                   + (f" Not available yet: {look['gap']}." if look.get("gap") else "")
                   + (f" Reference: {look['reference']}" if look.get("reference") else ""))
        rows.append({"id": f"style:{style}/{look['slug']}", "type": "style", "name": look["name"], "summary": summary,
                     "cues": list(look.get("aliases") or []), "locator": where,
                     "edges": [{"type": "part_of", "to": f"style:{style}", "evidence": where}]})
    return rows


def grid_cells() -> tuple[dict[str, dict], dict[str, list[dict]], dict[str, list[str]]]:
    """The grid's project types by their skill's name, each one's cell edges (to a style; optional, so a cell
    waits for its style's file), and the phrases ``grid.json`` adds to each style's own aliases. Every line of the routes file names a row and a column of ``grid.json``, once."""
    if not GRID.is_file():
        return {}, {}, {}
    grid = json.loads(GRID.read_text(encoding="utf-8"))
    briefs = {}
    for line in GRID_BRIEFS.read_text(encoding="utf-8").splitlines() if GRID_BRIEFS.is_file() else ():
        brief = json.loads(line)
        briefs[(brief.pop("project"), brief.pop("style"))] = brief
    rows, columns = {r["slug"]: r for r in grid["rows"]}, {c["slug"] for c in grid["columns"]}
    cells: dict[str, list[dict]] = {}
    seen = set()
    for n, line in enumerate(GRID_ROUTES.read_text(encoding="utf-8").splitlines(), 1):
        cell = json.loads(line)
        key = (cell.get("project"), cell.get("style"))
        if (key[0] not in rows or key[1] not in columns or key in seen or cell.get("fit") not in CELL_FITS
                or (cell["fit"] != "no" and not (cell.get("route") and cell.get("gap"))) or cell.keys() - {"project", "style", "system", "benchmark", *CELL_FIELDS}):
            raise ValueError(f"{GRID_ROUTES.name}:{n}: not one cell of grid.json with its fit, and a route and gap unless "
                             f"the fit is no")
        seen.add(key)
        cells.setdefault(rows[key[0]]["skill"], []).append({
            "type": "cell", "to": f"style:{key[1]}", "evidence": f"docs/index/{GRID_ROUTES.name}:{n}",
            "optional": True, "cell": {**{f: cell[f] for f in CELL_FIELDS if cell.get(f)},
                                       **({"look_brief": briefs[key]} if key in briefs else {})}})
    if len(seen) != len(rows) * len(columns):
        raise ValueError(f"{GRID_ROUTES.name}: {len(seen)} cells for {len(rows)} rows by {len(columns)} columns")
    return {r["skill"]: r for r in rows.values()}, cells, {c["slug"]: c.get("aliases") or [] for c in grid["columns"]}


# -- the engine's own nodes -------------------------------------------------------------------------------------------

def _line(text: str, pattern: str) -> int:
    """The first line of ``text`` that names ``pattern`` (as ``build_index.named`` reads it), counted from 1."""
    bi = load_build_index()
    return next((n for n, line in enumerate(text.splitlines(), 1) if bi.named(line, pattern)), 1)


def _names_ops(text: str, ops: list[str]) -> list[tuple[str, int]]:
    bi = load_build_index()
    found = bi.ops_named(text, ops)
    lines = text.splitlines()
    return [(op, next((n for n, line in enumerate(lines, 1) if bi.ops_named(line, [op])), 1)) for op in found]


def _names_tools(text: str, tools: list[str]) -> list[tuple[str, str, int]]:
    """The open image's tools ``text`` names: (tool, the name it used, line)."""
    bi = load_build_index()
    out = []
    for tool in bi.tools_named(text, tools):
        pattern = next(p for p in bi.TOOL_NAMES.get(tool, (tool,)) if bi.named(text, p))
        out.append((tool, pattern.strip("`"), _line(text, pattern)))
    return out


# Search vocabulary for user intents. Keep names descriptive so an alias never
# implies the host has installed a model or that a skill has already been read.
OP_ALIASES = {
    "web.capture": ["screen recording", "record a website", "网页录屏"],
    "web.capture.gpu": ["GPU WebGL capture", "record heavy WebGL", "显卡网页录屏"],
    "web.snapshot": ["webpage screenshot", "browser still", "网页截图"],
    "web.pdf": ["print website", "page to PDF", "网页打印文档"],
    "glsl.render": ["fragment shader", "shader animation", "片元着色器"],
    "lottie.render": ["Bodymovin animation", "Lottie export", "矢量动画渲染"],
    "manim.render": ["animate equations", "math explainer", "数学动画"],
    "mermaid.render": ["Mermaid flowchart", "sequence diagram", "流程图渲染"],
    "graphviz.render": ["DOT diagram", "dependency graph", "关系图绘制"],
    "d2.render": ["D2 diagram", "architecture diagram", "D2 架构图"],
    "tokens.build": ["design tokens to code", "Style Dictionary", "设计令牌导出"],
    "typst.compile": ["typeset document", "Typst PDF", "文档排版"],
    "sandbox.run": ["run a script", "custom code", "沙箱脚本", "vtk", "isosurface", "netcdf", "dicom volume", "体数据等值面"],
    "blender.preview": ["viewport preview", "playblast", "视口预览"],
    "blender.render": ["Cycles render", "render a blend file", "三维场景渲染", "FLIP liquid simulation", "FLIP 流体模拟"],
    "ffmpeg.run": ["FFmpeg command", "filter graph", "音视频命令"],
    "media.transcode": ["video conversion", "change codec", "视频转码"],
    "video.frames": ["extract frames", "frame sampling", "提取视频帧", "视频抽帧"],
    "audio.process": ["edit audio", "audio processing", "音频处理"],
    "media.probe": ["inspect streams", "media metadata", "媒体流信息"],
    "media.verify": ["verify delivery", "check media format", "交付规格检查"],
    "media.join": ["join media", "combine audio and video", "音画合成"],
    "audio.transcribe": ["speech to text", "automatic transcription", "语音转文字"],
    "media.evidence": ["black frame detection", "video evidence", "黑帧检测"],
    "media.concat": ["concatenate clips", "stitch footage", "拼接视频"],
    "image.convert": ["image conversion", "change image format", "图片格式转换"],
    "svg.trace": ["vectorize bitmap", "raster to vector", "位图矢量化"],
    "svg.render": ["rasterize vector", "SVG to PNG", "矢量图栅格化"],
    "image.sheet": ["contact sheet", "thumbnail grid", "缩略图集"],
    "image.edit": ["edit pixels", "photo adjustments", "图像编辑"],
    "image.pixel_clean": ["clean pixel art", "pixel grid cleanup", "像素画清理"],
    "image.cutout": ["alpha cutout", "apply a mask", "透明抠图"],
    "image.remove_background": ["background removal", "remove background", "去除背景", "去背景"],
    "image.detect": ["object detection", "find objects", "目标检测"],
    "image.segment": ["object mask", "still segmentation", "图像分割"],
    "video.segment": ["track a mask", "video rotoscoping", "视频分割", "跟踪遮罩"],
    "video.face_replace": ["face swap", "faceswap", "swap faces", "face swapping", "face replacement", "facial compositing", "donor face", "换脸", "人脸替换"],
    "audio.voice_convert": ["voice clone", "voice cloning", "clone a voice", "voice conversion", "speech to speech", "timbre transfer", "声音克隆", "语音克隆", "音色转换"],
    "audio.clean": ["denoise speech", "remove hiss", "语音降噪"],
    "audio.measure": ["audio metering", "measure loudness", "响度测量"],
    "video.face_match": ["face matching", "identity alignment", "human identity alignment", "facial identity consistency", "character likeness", "same person across shots", "identity drift", "check the actor's face still matches", "人脸一致性", "身份对齐"],
    "face.readback": ["facial landmarks", "face motion check", "人脸关键点"],
    "face.head_fit": ["face mesh", "head pose", "头部姿态拟合"],
    "blender.check": ["inspect blend file", "Blender validation", "场景文件检查"],
    "cad.build": ["parametric CAD", "solid modeling", "参数化建模"],
    "model.preview": ["turntable preview", "inspect 3D asset", "模型转台预览"],
    "mesh.collision": ["collision mesh", "collision geometry", "碰撞网格"],
    "measure.mesh_match": ["shape comparison", "mesh similarity", "网格形状比较", "模型几何形状吻合检查"],
    "human.build": ["digital human", "parametric character", "数字人建模"],
    "previs.render": ["previsualization", "blocking render", "动态预演"],
    "matte.render": ["matte painting", "painted backdrop", "数字绘景"],
    "music.beats": ["beat grid", "bpm", "tempo", "downbeats", "cut on the beat", "节拍检测"],
    "music.sections": ["song structure", "verse chorus", "song form", "歌曲结构"],
    "video.planar_track": ["screen replacement track", "planar tracker", "平面跟踪"],
    "video.corner_pin": ["corner pin", "screen insert", "边角定位"],
    "sprite.pack": ["sprite atlas", "texture packer", "spritesheet json", "精灵图集"],
    "color.film_lut": ["film stock lut", "film emulation", "kodak vision3", "portra", "print film", "negative to print", "胶片模拟LUT"],
    "audio.restore": ["speech restoration", "bandwidth extension", "phone audio to studio", "upsample voice", "语音修复"],
    "image.qrcode": ["qr code", "qrcode", "scannable link", "card code", "label code", "二维码"],
    "image.dither": ["bayer dither", "halftone", "1-bit", "floyd steinberg", "limited palette", "抖动处理"],
    "image.palette_lut": ["palette lut", "lock to a palette", "调色板查找表"],
    "video.transition": ["crossfade", "wipe", "dissolve", "xfade", "slide transition", "转场"],
    "board.from_previs": ["storyboard panels", "previs boards", "分镜生成"],
    "motion.retarget": ["transfer animation", "retarget skeleton", "动作重定向"],
    "motion.match": ["match motion", "motion library search", "动作匹配"],
    "video.pose_track": ["skeleton tracking", "body landmarks", "骨骼跟踪"],
    "video.camera_solve": ["camera tracking", "matchmove", "相机解算"],
    "real2sim.reconstruct": ["scene reconstruction", "real to simulation", "场景重建"],
    "measure.xray": ["xray comparison", "inspect occlusion", "透视比对"],
    "real2sim.fit_pose": ["pose fitting", "align object pose", "姿态拟合"],
    "real2sim.mjcf": ["articulated scene from scan", "joint axis estimation", "scan to mjcf", "铰接场景重建"],
    "policy.export": ["export policy to onnx", "policy deployment check", "sim to real export", "策略导出"],
    "real2sim.fit_light": ["light fitting", "estimate illumination", "光照拟合"],
    "puppet.render": ["puppet animation", "2D puppetry", "木偶动画"],
    "audio.speaker_match": ["speaker similarity", "voice identity", "speaker verification", "声纹匹配"],
    "audio.line_check": ["dialogue accuracy", "check spoken words", "台词校对"],
    "audio.dialogue_time": ["dialogue timing", "time a line", "对白时长"],
    "audio.voice_consistency": ["speaker continuity", "voice consistency", "voice drift", "声线一致性"],
    "audio.adr": ["dialogue replacement", "automatic dialogue replacement", "对白替换"],
    "story.compile": ["branching story", "Ink script", "分支剧情"],
    "interactive.play": ["exercise an interactive scene", "interactive playback", "交互场景回放"],
    "material.synth": ["procedural material", "PBR texture", "程序化材质"],
    "video.depth": ["depth estimation", "depth map", "深度估计"],
    "image.inpaint": ["fill missing pixels", "object removal", "图像修复"],
    "image.depth_layers": ["depth layers", "parallax layers", "2.5D split", "分层视差"],
    "image.watermark": ["invisible watermark", "provenance mark", "隐形水印"],
    "image.watermark_read": ["read a watermark", "watermark detection", "水印读取"],
    "image.geometry": ["monocular geometry", "image to geometry", "单目几何"],
    "image.lift_to_splat": ["single image splat", "photo to splats", "单图高斯重建"],
    "video.mocap": ["motion capture", "video to BVH", "body mocap", "动作捕捉"],
    "splat.train": ["train Gaussian splats", "multi view splats", "高斯泼溅训练"],
    "audio.speak": ["text to speech", "speech synthesis", "synthetic narration", "TTS", "语音合成"],
    "audio.direct": ["direct a voice", "prosody direction", "语音表演指导"],
    "video.lip_sync": ["lip sync", "lipsync", "mouth alignment", "口型同步"],
    "video.portrait_animate": ["facial reenactment", "portrait animation", "transfer expressions", "talking portrait", "肖像驱动", "表情迁移"],
    "video.grade_match": ["match colors", "color transfer", "色彩匹配"],
    "video.relight": ["change lighting", "video relighting", "视频重打光"],
    "video.interpolate": ["frame interpolation", "slow motion", "视频插帧"],
    "video.upscale": ["video upscaling", "increase video resolution", "视频超分辨率"],
    "face.from_audio": ["audio driven face", "speech to facial curves", "音频驱动表情"],
    "measure.replay": ["replay comparison", "verify replay", "回放对比"],
    "measure.motion": ["motion quality", "motion verification", "运动质量评估"],
    "measure.cuts": ["shot boundaries", "edit timing", "镜头切点检测"],
    "measure.layout": ["check alignment", "layout verification", "布局对齐检查"],
    "measure.trace": ["compare traces", "trace verification", "运行轨迹对比"],
    "measure.visual": ["perceptual similarity", "visual difference", "视觉相似度"],
    "measure.text_match": ["text image similarity", "match a prompt", "图文相似度"],
    "measure.audio_match": ["audio similarity", "match reference sound", "音频相似度"],
    "physics.batch": ["parallel simulation", "physics replicas", "批量物理模拟"],
    "physics.run": ["simulate dynamics", "physics simulation", "动力学仿真"],
    "physics.control": ["controller rollout", "simulate a controller", "控制器仿真"],
    "physics.measure": ["physics checks", "simulation stability", "物理验证"],
    "hair.batch": ["hair simulation", "strand dynamics", "毛发模拟"],
    "crowd.run": ["crowd simulation", "pedestrian movement", "人群模拟"],
    "cloth.sim": ["cloth simulation", "rope simulation", "布料模拟", "绳索模拟"],
    "particles.cpu": ["fluid simulation", "granular simulation", "sand", "液体模拟", "颗粒模拟"],
    "waves.solve": ["wave simulation", "double slit", "interference", "波动模拟", "双缝干涉"],
    "tactile.patch": ["tactile sensor", "touch sensor", "触觉传感器"],
    "points.grid": ["heightfield", "occupancy grid", "terrain from point cloud", "高度场", "占据栅格"],
    "assembly.mjcf": ["CAD assembly to MJCF", "closed loop linkage", "four-bar", "装配体转物理模型", "闭链机构"],
    "terrain.track": ["terramechanics", "tracked vehicle", "deformable terrain", "Bekker", "履带地面力学"],
    "fit.actuator": ["actuator delay", "actuator gain fit", "motor latency", "执行器延迟辨识"],
    "ik.coupled": ["coupled joints IK", "tendon finger IK", "closed chain IK", "耦合关节逆解"],
    "physics.fit": ["fit physical parameters", "system identification", "物理参数拟合"],
    "physics.optimize": ["design optimisation", "parameter sweep", "sensitivity analysis", "参数优化"],
    "measure.convergence": ["order of accuracy", "convergence study", "收敛阶"],
    "measure.trajectory": ["compare paths", "trajectory error", "运动轨迹比较"],
    "sound.cues": ["cue sheet", "time sound cues", "音效提示表"],
    "score.from_cuts": ["score to picture", "music hit points", "spotting session", "配乐对齐剪辑"],
    "music.midi": ["MIDI composition", "MIDI sequencing", "note editing", "compose a melody", "arrange chords", "piano roll", "作曲", "编曲"],
    "music.render": ["mini music production", "music production", "orchestral arrangement", "orchestra", "orchestration", "orchestra composition", "orchestral composition", "electronic music composition", "electronic music", "synthesizer", "synthesiser", "synth", "virtual instrument", "render stems", "管弦乐", "管弦乐编曲", "电子音乐", "音乐制作", "合成器"],
    "sound.patch": ["modular synthesis", "Pure Data synthesis", "synth patch", "build a synthesizer", "模块化合成"],
    "sound.resample": ["sampling", "sample chopping", "sampler", "sample slicing", "sample bank", "time stretching", "pitch shifting", "resampling", "采样", "切片采样"],
    "sound.measure": ["measure tempo", "beat analysis", "check pitch", "声音节奏测量"],
    "chem.run": ["molecular modeling", "chemistry simulation", "分子建模"],
    "chem.measure": ["check molecular geometry", "molecule validation", "分子几何检查"],
    "chem.batch": ["batched molecular dynamics", "GPU chemistry", "MACE simulations", "OpenMM replicas", "批量分子动力学"],
    "particles.batch": ["fluid simulation", "particle dynamics", "流体模拟"],
    "sound.design": ["sound design", "synthesize effects", "音效设计"],
    "foley.events": ["contact sounds", "footstep synchronization", "动作拟音"],
    "mix.build": ["mix stems", "audio mixing", "mixdown", "混音"],
    "sound.spatial": ["spatial audio", "binaural mix", "ambisonics", "空间音频"],
    "audio.align": ["歌词时间对齐"],
    "audio.fx": ["音频效果处理"],
    "audio.loudness": ["响度标准化"],
    "audio.master_match": ["reference mastering", "match a reference track", "参考母带处理"],
    "audio.separate": ["音轨分离"],
    "audio.isolate_voice": ["voice isolation", "speech from music", "人声提取"],
    "audio.watermark": ["audio watermark", "speech watermark", "AI voice mark", "音频水印"],
    "audio.voice_clone": ["克隆说话人声音"],
    "cad.drawing": ["零件三视图"],
    "cloth.drape": ["布料垂坠模拟"],
    "color.ocio_lut": ["色彩管理查找表"],
    "image.tonemap": ["tone mapping", "display transform", "色调映射"],
    "dataset.labels": ["标注图片数据集"],
    "env.rollout": ["策略环境回放"],
    "export.ros2": ["导出机器人描述包"],
    "face.shapes_from_template": ["脸部形态键迁移"],
    "face.visemes": ["口型序列"],
    "image.boil": ["线条抖动"],
    "image.datamosh": ["数据损坏转场"],
    "image.film_look": ["胶片质感"],
    "image.hatch": ["钢笔排线"],
    "image.paint": ["笔触重绘"],
    "image.mypaint": ["MyPaint brushes", "natural media strokes", "MyPaint 笔刷绘制"],
    "image.palette_lock": ["像素调色板锁定"],
    "image.perspective": ["画面透视推算"],
    "image.match": ["feature matching", "图像特征匹配"],
    "image.print_export": ["印刷级导出"],
    "image.print_sheet": ["print sheet with crop marks", "card imposition", "拼版裁切线印刷版"],
    "image.die_cut": ["sticker die cut", "white sticker border", "sticker file size limit", "贴纸模切白边"],
    "comic.balloons": ["speech balloon placement", "balloon tails", "comic reading order", "漫画对白气泡与阅读顺序"],
    "image.watercolour": ["水彩渲染"],
    "image.cel_ink": ["赛璐璐描线上色"],
    "interactive.bots": ["游戏机器人试玩脚本"],
    "measure.chart_truth": ["图表比例核对"],
    "measure.grade": ["调色示波器"],
    "measure.mechanism": ["机构间隙检查"],
    "measure.playtest": ["游戏难度报告"],
    "measure.printability": ["三维打印可行性"],
    "measure.slides": ["幻灯片密度"],
    "measure.tokens": ["设计令牌核对"],
    "motion.spring": ["弹簧跟随动画"],
    "policy.train": ["训练机器人策略"],
    "puppet.from_layers": ["分层图转木偶"],
    "rig.auto": ["自动骨骼绑定"],
    "robot.check": ["机器人模型检查"],
    "robot.convert": ["机器人格式转换"],
    "robot.fetch": ["获取机器人模型"],
    "sensor.simulate": ["传感器噪声模拟"],
    "slides.write": ["生成演示文稿"],
    "slides.marp": ["Markdown slides", "Marp deck", "Markdown deck 幻灯片"],
    "terminal.record": ["terminal recording", "CLI demo GIF", "终端录屏"],
    "sprite.flipbook": ["逐帧拼图表"],
    "video.alpha": ["透明通道视频"],
    "video.face_restore": ["视频人脸修复"],
    "video.face_swap": ["视频换脸"],
    "video.gif": ["动图导出"],
    "video.grade": ["视频调色"],
    "video.hand_check": ["手部检查"],
    "video.hand_repair": ["视频手部修复"],
    "video.inpaint": ["视频去除物体"],
    "video.lip_sync.sharp": ["高清口型同步"],
    "video.matte_refine": ["发丝软抠像"],
    "video.people_track": ["多人姿态跟踪"],
    "video.portrait_speak": ["照片开口说话"],
    "video.reframe": ["竖屏重构图"],
    "video.remove_background": ["整段视频抠背景"],
    "video.stabilize": ["视频防抖"],
    "blender.lineart_svg": ["三维线稿导出矢量图"],
    "crowd.flow": ["人群疏散流动模拟"],
    "data.read": ["读取科学数据文件"],
    "dataset.read": ["读取机器人数据集"],
    "dataset.render": ["数据集逐帧渲染画面"],
    "demo.generate": ["生成机器人示范轨迹"],
    "export.fmu": ["导出功能模型单元"],
    "fem.solve": ["有限元结构求解"],
    "filter.state": ["状态估计卡尔曼滤波"],
    "flow.lbm": ["格子玻尔兹曼流体模拟"],
    "fmu.run": ["运行功能模型单元仿真"],
    "font.bitmap": ["像素位图字体制作"],
    "fracture.crack": ["近场动力学裂纹扩展"],
    "heat.grid": ["网格热传导求解"],
    "image.anime_fx": ["动漫特效叠加"],
    "image.ink_flow": ["水墨晕染效果"],
    "image.shadow_threshold": ["阴影阈值分层"],
    "image.streamlines": ["流线笔触绘制"],
    "image.torn_edge": ["撕纸毛边效果"],
    "kit.isometric": ["等距视角素材套件"],
    "labels.points": ["关键点与三维框标注"],
    "line.flow": ["管网流量计算"],
    "liquid.surface": ["液体表面网格生成"],
    "log.read": ["读取机器人日志包"],
    "log.write": ["写入机器人日志包"],
    "measure.clearance": ["最小间距安全区检测"],
    "measure.dynamics": ["关节力矩与接触力测量"],
    "measure.grain": ["胶片颗粒测量"],
    "measure.odometry": ["里程计漂移评估"],
    "mesh.collision_set": ["多部件碰撞体生成"],
    "mesh.explode": ["装配爆炸视图"],
    "mesh.flex": ["柔性网格弯曲模拟"],
    "mesh.fracture": ["网格破碎切块"],
    "mesh.from_depth": ["深度图重建封闭网格"],
    "mesh.volume": ["网格体积与质心计算"],
    "mjcf.conveyor": ["传送带场景组件"],
    "model.bake": ["模型贴图烘焙"],
    "model.sprite_sheet": ["三维模型转精灵图集"],
    "motion.step": ["动画一拍二抽帧"],
    "nav.map": ["占据栅格建图与定位"],
    "nodes.build": ["节点树代码构建"],
    "notebook.grade": ["笔记本作业评分"],
    "orbit.run": ["卫星轨道传播"],
    "orbit.tle": ["两行轨道根数读取"],
    "orbit.transfer": ["兰伯特轨道转移求解"],
    "physics.assemble": ["物理场景装配"],
    "physics.compose": ["物理场景组合布置"],
    "physics.keys": ["物理结果关键帧绑定"],
    "plan.motion": ["机器人运动规划步态"],
    "policy.chunks": ["图像动作块策略训练"],
    "procgen.blocks": ["程序化方块地图"],
    "procgen.room": ["程序化房间布局"],
    "procgen.terrain": ["程序化地形生成"],
    "puppet.export": ["骨骼动画导出龙骨格式"],
    "report.build": ["生成分析报告文档"],
    "rig.build": ["按数据搭建骨架"],
    "rig.spring": ["弹簧骨骼跟随烘焙"],
    "rl.train": ["强化学习策略训练"],
    "splat.animate": ["高斯泼溅动画"],
    "splat.camera_path": ["高斯泼溅相机路径"],
    "splat.proxy": ["高斯泼溅代理网格"],
    "sprite.slices": ["九宫格切片"],
    "sprite.tilemap": ["瓦片地图拼接"],
    "svg.morph": ["矢量形状变形过渡"],
    "mesh.skin_transfer": ["skin weight transfer", "transfer weights to clothes", "garment skinning", "robust weight transfer", "蒙皮权重传递"],
    "svg.strokes": ["矢量笔画描边动画"],
    "image.png_shrink": ["optimize png", "无损压缩PNG"],
    "image.camera_pose": ["solve pnp", "camera pose from points", "相机位姿解算"],
    "blender.rigid_drop": ["rigid body drop", "pieces fall and settle", "刚体掉落模拟"],
    "svg.simplify": ["flatten svg", "outline strokes", "矢量简化"],
    "thermal.register": ["热成像视频配准"],
    "track.ground": ["地面轨迹追踪"],
    "vehicle.run": ["车辆动力学行驶模拟"],
    "video.point_track": ["视频特征点跟踪"],
    "video.flow_raft": ["SEA-RAFT optical flow", "learned optical flow", "光流估计"],
    "video.steady_style": ["风格化视频防闪烁"],
    "video.tag_poses": ["视频姿态标签标注"],
    "audio.stretch": ["time stretch", "pitch shift", "音频变速变调"],
    "font.msdf": ["MSDF font atlas", "multi-channel signed distance field font", "多通道距离场字体图集"],
    "image.calibrate": ["single-image camera calibration", "单张照片相机标定"],
    "media.credentials": ["Content Credentials", "C2PA signing", "内容凭证签名"],
}


# These terms refer to skill attachments, including offline helpers. They must
# not produce a fictitious hosted operation or an availability claim.
SKILL_ALIASES = {
    "render-box-worlds": ["world state", "project handoff", "creative tree", "versioned sources",
                          "resume a project", "remote source storage", "world.render.json", "世界状态", "创作树", "远程源文件", "项目存档"],
    "render-studio-shot-cards": ["shot cards", "shot card", "camera card", "镜头卡", "分镜卡"],
    "render-studio-look-dev": ["visual style", "look development", "art direction", "style preset", "视觉风格", "美术指导"],
    "render-studio-lighting": ["lighting style", "lighting direction", "布光风格", "灯光风格"],
    "render-studio-voice": ["voice direction", "vocal style", "配音风格", "配音指导"],
    "render-studio-mix": ["mix character", "mix style", "混音风格", "声音风格"],
    "render-box-planning": ["creative goals", "creative direction", "创作目标", "创意方向", "media workflow planning", "choose a render tool", "plan a production",
                            "map reference inputs", "制作流程规划", "选择渲染工具", "素材角色分配"],
    "render-box": ["model selection", "combined model weights", "warm runtime budget", "model eligibility"],
    "render-box-identity": ["Chatterbox Nano", "OpenVoice V2 conversion", "LivePortrait expression transfer",
                            "consented voice transfer", "facial landmark alignment", "human identity alignment", "cast continuity",
                            "人声克隆", "人脸对齐", "角色一致性"],
    "render-box-sound-synthesis": ["Anticipatory Music Transformer", "MIDI infill", "music21 key detection",
                                   "mir_eval note comparison", "note onset precision", "score review", "SFZ mapping",
                                   "sampler velocity layers", "Surge XT patch", "electronic arrangement",
                                   "orchestral voicing", "旋律续写", "调性分析", "音符比对", "乐谱校验", "交响乐编曲"],
}


# Some declared filenames use a conventional suffix distinct from their format ID.
# Only unambiguous reviewed suffixes belong here. A generic .xml is not a declaration of MJCF.
OUTPUT_FORMAT_IDS = {"mid": "midi"}


def declared_format_edges(name: str, outputs: tuple[str, ...]) -> list[dict]:
    """Retain the evidence for the actual filename. merge() drops unknown optional format nodes."""
    result = []
    for output in outputs:
        tail = output.rsplit("/", 1)[-1]
        ext = tail.rsplit(".", 1)[-1].lower() if "." in tail else ""
        if re.fullmatch(r"[a-z0-9]{2,5}", ext):
            target = OUTPUT_FORMAT_IDS.get(ext, ext)
            result.append({"type": "uses", "to": f"format:{target}",
                           "evidence": f"ops.py row {name}: writes {output}", "optional": True})
    return result


def verified_source_edges(nodes: dict[str, dict], edges: list[dict], record: dict) -> list[dict]:
    """A definition read in an indexed repository at exactly its pin supports a provenance link only."""
    linked = {(e["from"], e["to"]) for e in edges}
    result = []
    for key, seen in sorted((record.get("nodes") or {}).items()):
        node = nodes.get(key) or {}
        if node.get("type") not in ("method", "verifier"):
            continue
        locator = node.get("locator") or ""
        match = re.fullmatch(r"https://github\.com/([\w.-]+/[\w.-]+)/blob/([0-9a-f]{40})/(.+)", locator)
        if not match or seen.get("locator") != locator or seen.get("read") is not True:
            continue
        repo, pin, path = match.groups()
        target = "repo:" + repo.lower()
        source = nodes.get(target) or {}
        if (key, target) in linked or (target, key) in linked:
            continue
        if (source.get("type") != "repo" or source.get("pin") != pin or seen.get("pinned") != pin
                or (source.get("locator") or "").lower() != "https://github.com/" + repo.lower()
                or not re.fullmatch("[0-9a-f]{64}", seen.get("sha256") or "")):
            continue
        reader = seen.get("reader") or {}
        if not (seen.get("score", 0) >= record.get("floor", 1.0)
                or (reader.get("locator") == locator and reader.get("verdict") == "defines")):
            continue
        result.append({"from": key, "type": "part_of", "to": target,
                       "evidence": f"graph-locators.json: definition read in {repo} at {pin}, {path}"})
    return result


def engine_nodes(engine: Path) -> list[dict[str, Any]]:
    """The engine's operations, skills and open-image tools, each with its locator in the tree, and the edges their
    own text and rows state: the operations and tools a skill names (``uses``, evidence: the SKILL.md line), the tools
    an operation's guidance names and the formats its declared outputs are written in (``uses``, evidence: the row)."""
    bi = load_build_index()
    base, source = bi.find_base(HERE)
    tree = bi.Tree(base, source, bi.tracked_files(base))
    writes = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        ops_module = bi.load_engine_module(tree, "ops")
        CHOICE_ROWS.clear()
        CHOICE_ROWS.update(ops_module.CHOICE_ROWS)
        ops, tools, rows = bi.public_ops(tree), bi.manifest_tools(tree), ops_module.OPS
    finally:
        sys.dont_write_bytecode = writes
    op_names, tool_names = [op["name"] for op in ops], [tool["name"] for tool in tools]
    tool_id = {tool["name"]: f"tool:{slug(tool['name'])}" for tool in tools}
    nodes = []
    projects, cells, columns = grid_cells()
    for rel in tree.walk(STYLES_DIR):
        if not rel.endswith(".md") or rel.rsplit("/", 1)[-1] in ("README.md", "index.md"):
            continue
        text = tree.read(rel)
        row = style_record(rel, text)
        row["cues"] = [*row.pop("aliases"), *columns.get(row["id"][len("style:"):], [])]
        nodes.append({**row, "edges": [
            {"type": "uses", "to": f"op:{op}", "evidence": f"{rel}:{line} names {op}"}
            for op, line in _names_ops(text, op_names)]})
        nodes.extend(sublook_records(row["id"][len("style:"):]))
    projects2, cells2, columns2 = grid2_cells()
    projects, cells = {**projects2, **projects}, {**cells2, **cells}
    for rel in tree.walk(SYSTEMS_DIR):
        if not rel.endswith(".md") or rel.rsplit("/", 1)[-1] in ("README.md", "index.md"):
            continue
        row = sheet_record(rel, tree.read(rel), "system", SYSTEM_HEADINGS)
        row["cues"] = [*row.pop("aliases"), *columns2.get(row["id"][len("system:"):], [])]
        nodes.append({**{k: v for k, v in row.items() if k not in ("systems", "tasks")}, "edges": [
            {"type": "uses", "to": f"op:{op}", "evidence": f"{rel}:{line} names {op}"}
            for op, line in _names_ops(tree.read(rel), op_names)]})
    for rel in tree.walk(BENCHMARKS_DIR):
        if not rel.endswith(".md") or rel.rsplit("/", 1)[-1] in ("README.md", "index.md"):
            continue
        row = sheet_record(rel, tree.read(rel), "benchmark", BENCHMARK_HEADINGS)
        links = [f"system:{slug}" for slug in row.pop("systems")] + [f"skill:render-box-{slug}" for slug in row.pop("tasks")]
        cues, page = row.pop("aliases"), row.pop("locator")
        nodes.append({**row, "cues": cues, "locator_note": page, "edges": [
            {"type": "serves", "to": target, "evidence": f"{rel} front matter", "optional": True} for target in links]})
    for op in ops:
        spec = rows[op["name"]]
        edges = [{"type": "uses", "to": tool_id[tool], "evidence": f"ops.py row {op['name']}: its guidance names {said}"}
                 for tool, said, _ in _names_tools(spec.guidance, tool_names)]
        edges.extend(declared_format_edges(op["name"], spec.declared_outputs))
        nodes.append({"id": f"op:{op['name']}", "type": "op", "name": op["name"],
                      "summary": clean(op.get("summary") or op.get("description")), "status": "offered" if op["carried"] else "waiting for a proven image", "state": op["state"],
                      "machines": list(spec.machines), "version": spec.version,
                      "guidance": clean(bi.worker_guidance(spec) + ops_module.choice_line(op["name"])),
                      "locator": f"ops.py (OPS[{op['name']!r}])",
                      "aliases": [op.get("family") or "", *OP_ALIASES.get(op["name"], ())], "edges": edges})
    for tool in tools:
        nodes.append({"id": tool_id[tool["name"]], "type": "tool", "name": tool["name"],
                      "summary": clean(tool.get("summary") or tool.get("purpose") or tool.get("description")),
                      "licence": tool.get("licence"), "status": "in the open image", "locator": tool.get("source"),
                      "pin": clean(str(tool.get("version") or "")) or None})
    for skill_md in sorted(tree.file("skills").glob("*/SKILL.md")):
        text = skill_md.read_text(encoding="utf-8")
        head = bi.front_matter(text)
        name = skill_md.parent.name
        where = f"skills/{name}/SKILL.md"
        # The index also counts companion lessons. Prefer a citation in the main skill,
        # then the first chapter that teaches the operation or names the tool.
        citations = {}
        for chapter in dict.fromkeys([where, *tree.walk(f"skills/{name}")]):
            if not chapter.endswith(".md") or chapter.endswith("/SOURCES.md"):
                continue
            lesson = text if chapter == where else tree.read(chapter)
            for op, line in _names_ops(lesson, op_names):
                citations.setdefault(f"op:{op}", f"{chapter}:{line} names {op}")
            for tool, said, line in _names_tools(lesson, tool_names):
                citations.setdefault(tool_id[tool], f"{chapter}:{line} names {said}")
        edges = [{"type": "uses", "to": key, "evidence": evidence} for key, evidence in citations.items()]
        edges += cells.get(name, [])
        aliases = [*SKILL_ALIASES.get(name, ()), *((name in projects and [projects[name]["name"]]) or ())]
        cues = projects[name]["aliases"] if name in projects else []
        nodes.append({"id": f"skill:{name}", "type": "skill", "name": name,
                      **({"aliases": aliases} if aliases else {}), "cues": cues,
                      "summary": clean(head.get("description")), "locator": where, "edges": edges})
    return nodes


# -- assembly ---------------------------------------------------------------------------------------------------------

def read_records(paths: Iterable[Path]) -> list[dict[str, Any]]:
    rows = []
    for path in paths:
        if path.is_file():
            for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if line.strip():
                    row = json.loads(line)
                    row.setdefault("source", f"{path.name}:{n}")
                    rows.append(row)
    return rows


def norm(text: str) -> str:
    """Lower-case words joined by single spaces: how names, aliases and text are compared."""
    return " ".join(re.findall(r"[a-z0-9]+", str(text).lower()))


def terms(node: dict) -> list[str]:
    """What text calls ``node``: its name, the last part of its id, a repository's or model's short name, an arXiv
    number, and its aliases, normalised, shortest dropped."""
    tail = node["id"].split(":", 1)[1]
    out = [node.get("name") or "", tail, tail.rsplit("/", 1)[-1], *(node.get("aliases") or ())]
    if node["id"].startswith("paper:arxiv:"):
        out.append(node["id"][len("paper:arxiv:"):])
    return sorted({t for t in map(norm, out) if len(t) >= 3}, key=lambda t: (-len(t), t))


def names_in(node: dict, other: dict, fields: tuple[str, ...] = (*TEXT_FIELDS, "locator")) -> str | None:
    """Where ``node``'s own text (``fields``) names ``other``: ``"<field> names '<term>'"``, or None."""
    for field in fields:
        text = f" {norm(node.get(field) or '')} "
        for term in terms(other):
            if f" {term} " in text:
                return f"{node['id']} {field} names '{term}'"
    return None


def licence_ids(value: str | None) -> list[str]:
    """The licence nodes a licence field names: each SPDX id of the expression, without ``-only``/``-or-later``. A
    ``LicenseRef-`` id is one project's own terms, read in its field, and is no node."""
    out = []
    for token in re.split(r"\s+(?:AND|OR|WITH)\s+|[()]", value or ""):
        token = re.sub(r"-(?:only|or-later)$|\+$", "", token.strip()).lower()
        if token and not token.startswith("licenseref-"):
            out.append(f"licence:{token}")
    return out


def merge(rows: Iterable[dict[str, Any]], public: bool) -> tuple[dict[str, dict], list[dict]]:
    """Nodes and edges from every row. A node's fields come from the first row that fills them. Every edge carries
    its evidence: as written in its row, else where the text of either end names the other, else it stops the build;
    a licence edge comes only from the licence field (the private graph's edges from a post may cite only the post), an engine row's optional edge (a format it writes) only when
    that format is a node, and an operation named in any node's text links that node to it."""
    nodes: dict[str, dict] = {}
    edges: dict[tuple, dict] = {}
    problems: list[str] = []
    for row in rows:
        node_id, kind = row["id"], row.get("type") or row["id"].split(":", 1)[0]
        m = ID.match(node_id)
        if not m or m.group(1) != kind or kind not in NODE_TYPES:
            raise ValueError(f"bad node id {node_id!r} for type {kind!r} ({row.get('source')})")
        if public and kind not in PUBLIC_TYPES:
            continue
        node = nodes.setdefault(node_id, {"id": node_id, "type": kind})
        for field in (*NODE_FIELDS, *(METHOD_FIELDS if kind == "method" else ("guidance", "machines", "version") if kind == "op" else ())):
            value = row.get(field)
            if field in ("aliases", "formerly"):
                merged = sorted({a for a in [*node.get(field, []), *(value or [])] if clean(a)})
                if merged:
                    node[field] = merged
            elif node.get(field) in (None, "") and value not in (None, "", []):
                node[field] = clean(value) if isinstance(value, str) else value
        # Provider documentation supports identity only. A model locator still requires a weights page.
        if "provider_doc" in row:
            url = row["provider_doc"]
            if (kind != "model" or not isinstance(url, str) or len(url) > 1024 or
                    not re.fullmatch(r"https://(?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,}(?:/[-A-Za-z0-9./_~+]*)?", url)
                    or node.setdefault("provider_doc", url) != url):
                raise ValueError(f"invalid or conflicting provider documentation for {node_id}")
        for edge in row.get("edges") or ():
            if edge["to"].startswith("licence:"):
                raise ValueError(f"edge {node_id} {edge['type']} {edge['to']}: a licence comes from the licence "
                                 f"field, never an edge ({row.get('source')})")
            key = (node_id, edge["type"], edge["to"])
            if key not in edges or (edge.get("evidence") and not edges[key].get("evidence")):
                edges[key] = {"from": node_id, "type": edge["type"], "to": edge["to"],
                              "evidence": clean(edge.get("evidence")), "optional": edge.get("optional", False),
                              **({"cell": edge["cell"]} if edge["type"] == "cell" else {})}
    for node in nodes.values():
        node.setdefault("name", node["id"].split(":", 1)[1])
        for target in licence_ids(node.get("licence")):
            if target in nodes:
                edges[(node["id"], "requires", target)] = {"from": node["id"], "type": "requires", "to": target,
                                                          "evidence": f"licence field: {node['licence']}"}
            elif node["type"] != "licence":
                problems.append(f"{node['id']}: licence {node['licence']!r} names {target}, which is no node")
    ops = sorted(n[3:] for n in nodes if n.startswith("op:"))
    if ops:
        op_text = re.compile(r"(?<![\w.])(" + "|".join(map(re.escape, sorted(ops, key=len, reverse=True))) +
                             r")(?![\w]|\.\w)")
        pairs = {(k[0], k[2]) for k in edges}
        for node in nodes.values():
            if node["type"] in ("op", "skill"):
                continue  # their own rows name their operations
            for field in TEXT_FIELDS:
                for op in op_text.findall(node.get(field) or ""):
                    key = (node["id"], "uses", f"op:{op}")
                    if (node["id"], f"op:{op}") not in pairs and key not in edges:
                        edges[key] = {"from": node["id"], "type": "uses", "to": f"op:{op}",
                                      "evidence": f"{node['id']} {field} names {op}"}
    part_of: dict[str, set[str]] = {}
    for (source, kind, target) in edges:
        if kind == "part_of":
            part_of.setdefault(source, set()).add(target)
    kept = []
    for key in sorted(edges):
        edge = edges[key]
        if edge["type"] not in EDGE_TYPES:
            raise ValueError(f"unknown edge type {edge['type']!r} on {edge['from']}")
        if edge["to"] not in nodes:
            if edge.pop("optional", False) or (public and edge["to"].split(":", 1)[0] not in PUBLIC_TYPES):
                continue
            raise ValueError(f"edge {edge['from']} {edge['type']} {edge['to']}: no such node")
        edge.pop("optional", None)
        if edge["type"] == "requires" and public and not edge["to"].startswith("licence:"):
            source = nodes[edge["from"]]
            if source["type"] in DECLARES:
                edge["evidence"] = names_in(source, nodes[edge["to"]], DECLARES[source["type"]])
                if not edge["evidence"]:
                    problems.append(f"{edge['from']} requires {edge['to']}, which its "
                                    f"{' or '.join(DECLARES[source['type']])} never names: a dependency is declared "
                                    f"there, else the edge is uses")
                    continue
            elif not edge["evidence"]:
                problems.append(f"{edge['from']} requires {edge['to']} with no written evidence from a manifest")
                continue
        if not edge["evidence"]:
            if edge["type"] in NEEDS_EVIDENCE:
                raise ValueError(f"edge {edge['from']} {edge['type']} {edge['to']} needs its evidence")
            edge["evidence"] = names_in(nodes[edge["from"]], nodes[edge["to"]]) or \
                names_in(nodes[edge["to"]], nodes[edge["from"]])
        read = READ_ONLY.match(edge["evidence"] or "")
        repo = f"repo:{read.group(1)}".lower() if read else None
        if read and public and not (edge["type"] == "part_of" and edge["to"] == repo) and not (
                edge["to"].split(":", 1)[0] in ("method", "verifier") and repo in part_of.get(edge["from"], ()) and
                repo in part_of.get(edge["to"], ())):
            problems.append(f"edge {edge['from']} {edge['type']} {edge['to']}: its evidence says which files were "
                            f"read, not where they name {edge['to']}")
        if not edge["evidence"] and public:  # the private graph's posts are their edges' own source
            problems.append(f"edge {edge['from']} {edge['type']} {edge['to']} has no evidence")
        kept.append(edge)
    if problems:
        raise ValueError(f"{len(problems)} problems: " + "; ".join(problems[:20]))
    for line in HOSTED_INSTEAD.read_text(encoding="utf-8").splitlines() if HOSTED_INSTEAD.is_file() else ():
        row = json.loads(line)
        if not (HERE.parent.parent / row["instead"]).is_file():
            raise ValueError(f"{HOSTED_INSTEAD.name}: {row['instead']} is missing")
        node = nodes.get(f"op:{row['op']}")
        if node is None:  # a tree without that operation (a test's small tree) carries no hosted line for it
            continue
        node["hosted"], node["hosted_instead"] = row["hosted"], row["instead"]
    return nodes, kept


# -- the rules a finished graph keeps ---------------------------------------------------------------------------------

def locator_of(node: dict) -> str | None:
    """The node's locator as written, else the one its id gives: a repository's GitHub page, an arXiv paper's page."""
    if node.get("locator"):
        return node["locator"]
    tail = node["id"].split(":", 1)[1]
    if node["type"] == "repo":
        return f"https://github.com/{tail}"
    if node["id"].startswith("paper:arxiv:"):
        return f"https://arxiv.org/abs/{tail[len('arxiv:'):]}"
    return None


def alias_ranks(nodes: dict[str, dict], edges: list[dict]) -> dict[str, list[str]]:
    """Every alias more than one node carries, with its nodes ranked: the node whose own name it is first, then the
    nodes linked to that one, then by how many links each has, then by id. An alias that is one node's own name and
    another's alias, with no link between the two, has no rank: it stops the build."""
    linked = {(e["from"], e["to"]) for e in edges} | {(e["to"], e["from"]) for e in edges}
    degree: dict[str, int] = {}
    for e in edges:
        degree[e["from"]] = degree.get(e["from"], 0) + 1
        degree[e["to"]] = degree.get(e["to"], 0) + 1
    holders: dict[str, set[str]] = {}
    owners: dict[str, set[str]] = {}
    for node in nodes.values():
        owners.setdefault(norm(node["name"]), set()).add(node["id"])
        for alias in node.get("aliases") or ():
            if norm(alias):
                holders.setdefault(norm(alias), set()).add(node["id"])
    ranks, problems = {}, []
    for alias, ids in sorted(holders.items()):
        own = owners.get(alias, set())
        # A style or sub-look is named by a common phrase other entries also carry: it ranks first, nothing stops.
        common = bool(own) and all(nodes[o]["type"] == "style" for o in own)
        loose = sorted(i for i in ids - own if own and not common and not any((i, o) in linked for o in own))
        if loose:
            problems.append(f"alias {alias!r} of {loose} is the name of {sorted(own)}, with no link between them")
        everyone = ids | own
        if len(everyone) > 1:
            ranks[alias] = sorted(everyone, key=lambda i: (i not in own, not any((i, o) in linked for o in own),
                                                         -degree.get(i, 0), i))
    if problems:
        raise ValueError(f"{len(problems)} ambiguous aliases: " + "; ".join(problems[:20]))
    return ranks


def audit(nodes: dict[str, dict], edges: list[dict], sources: dict | None) -> list[str]:
    """What a finished graph may not have: a skill or operation with no link, a node with no summary, a node with
    no locator (``NO_LOCATOR`` says which have none and why, and ``graph-sources.json``'s ``post_only`` the nodes
    read only from saved posts), two nodes of one type with one name or one locator
    (merge them, keeping the old id in ``formerly``), an old id used again, and an included source decision whose
    public node is missing without a stated reason (``graph-sources.json``)."""
    problems = []
    touched = {e["from"] for e in edges} | {e["to"] for e in edges}
    problems += [f"{i} has no link" for i in sorted(nodes) if nodes[i]["type"] in ("skill", "op") and i not in touched]
    problems += [f"{i} has no summary" for i in sorted(nodes) if not nodes[i].get("summary")]
    post_only = set((sources or {}).get("post_only") or ())
    problems += [f"{i} has no locator" for i in sorted(nodes)
                 if not locator_of(nodes[i]) and i not in NO_LOCATOR and i not in post_only]
    seen: dict[tuple, str] = {}
    for i in sorted(nodes):
        node = nodes[i]
        keys = [("name", node["type"], norm(node["name"]))]
        if locator_of(node) and node["type"] in IDENTIFIED_BY_LOCATOR:
            keys.append(("locator", node["type"], norm(re.sub(r"^https?://(www\.)?", "", locator_of(node).lower()))))
        for key in keys:
            if key in seen and not (key[0] == "name" and locator_of(node) and locator_of(nodes[seen[key]]) and
                                    locator_of(node) != locator_of(nodes[seen[key]])):
                problems.append(f"{seen[key]} and {i} are one {node['type']} (same {key[0]}): merge them")
            seen.setdefault(key, i)
    formerly = {old: i for i in nodes for old in nodes[i].get("formerly") or ()}
    problems += [f"{old} is {formerly[old]}'s old id, used again" for old in sorted(formerly) if old in nodes]
    if sources is not None:
        for ref in sources["named"]:
            if ref not in nodes and ref not in formerly and ref not in sources["elsewhere"]:
                problems.append(f"source decisions name {ref}: no node, no old id, no stated reason")
    return problems


def operation_readings(path: Path, engine_rows: list[dict]) -> dict[str, tuple[str, list[dict]]]:
    """Optional public reading notes, keyed by operation name. Only declared operation pages get a section.

    Titles and URLs are searchable. They supply no aliases, edges, skills or new paths. Links are never fetched.
    Keep each row to a public HTTPS reference, its relevance and limitation. Reviewed is an optional review date.
    """
    if not path.is_file():
        return {}

    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"{path.name}: repeated key")
            result[key] = value
        return result

    def literal(text: str) -> str:
        return re.sub(r"([\\*`\[\]])", r"\\\1", html.escape(text, quote=False))

    data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)
    ops = {op["name"]: op["id"] for op in engine_rows if op["type"] == "op"}
    if not isinstance(data, dict) or data.keys() - ops.keys():
        raise ValueError(f"{path.name}: expected an object keyed by exact operation names")
    limits = {"name": 180, "url": 1024, "relevance": 800, "limitation": 800}
    # A plain link only. No user information, query strings, raw HTML or Markdown delimiters.
    link = re.compile(r"https://(?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,}"
                      r"(?:/[-A-Za-z0-9./_~+@:]*)?(?:#[-A-Za-z0-9./_~+:]+)?")
    sections = {}
    for name, rows in data.items():
        if not isinstance(rows, list) or not 1 <= len(rows) <= 12:
            raise ValueError(f"{path.name}: expected 1 to 12 readings for {name}")
        lines = ["", "## Primary sources and limits", "",
                 "These references explain methods and tools. Check the installed version and test your own output.", ""]
        seen = set()
        for number, row in enumerate(rows, 1):
            where = f"{path.name}: {name} reading {number}"
            if not isinstance(row, dict) or row.keys() - {"reviewed"} != limits.keys():
                raise ValueError(f"{where}: expected {', '.join(limits)} and optional reviewed")
            for field, limit in limits.items():
                value = row[field]
                if not isinstance(value, str) or not value.strip() or not value.isprintable() or len(value) > limit:
                    raise ValueError(f"{where}: invalid {field}")
            url = row["url"]
            if not link.fullmatch(url) or url in seen:
                raise ValueError(f"{where}: expected a unique public HTTPS link")
            seen.add(url)
            stamp = ""
            if "reviewed" in row:
                reviewed = row["reviewed"]
                try:
                    if date.fromisoformat(reviewed).isoformat() != reviewed:
                        raise ValueError
                except (TypeError, ValueError):
                    raise ValueError(f"{where}: reviewed must be a YYYY-MM-DD date") from None
                stamp = f" · Reviewed {reviewed}"
            lines += [f"- [{literal(row['name'])}]({url}){stamp} · {literal(row['relevance'])}",
                      f"  **Limit** · {literal(row['limitation'])}"]
        sections[ops[name]] = ("\n".join(lines) + "\n", rows)
    return sections


def page_path(node_id: str) -> str:
    kind, name = node_id.split(":", 1)
    stem = re.sub(r"[^a-z0-9_.-]+", "--", name).strip("-.")[:120] or "x"
    return f"{GRAPH_DIR}/nodes/{kind}/{stem}.md"


#: The op table's boundary rows (``ops.CHOICE_ROWS``), read with the table in ``build``; an op page's Choice section.
CHOICE_ROWS: dict[str, dict] = {}


def choice_lines(row: dict) -> list[str]:
    """An op's boundary in full (``docs/index/choices.jsonl``): what it is for, what not, the neighbour, its costs,
    limits and evidence; a field without evidence is listed as empty, never filled in."""
    costs = row.get("costs") or {}
    run = (f"{costs['run_s']} s per {costs['unit']}" if costs.get("run_s") is not None else "unknown") + \
          (" (measured)" if costs.get("measured") else " (estimate)")
    lines = [f"- Best for: {row['best_for']}", f"- Not for: {row.get('not_for') or 'empty'}",
             f"- Instead: {('`' + row['instead'] + '`') if row.get('instead') else 'empty'}",
             f"- Costs: {costs.get('compute', '?')} on {', '.join(costs.get('machines') or ()) or '?'}, start "
             f"{costs.get('start_s')} s, {run}" + (f", {costs['vram_gib']} GiB VRAM" if costs.get("vram_gib") else ""),
             "- Limits: " + "; ".join(row.get("limits") or ("empty",))]
    if row.get("model"):
        lines.append(f"- Model: {row['model']}")
    lines += [f"- Evidence ({e['field']}, {e['kind']}): {e['ref']}" for e in row.get("evidence", ())]
    if row.get("empty"):
        lines.append("- Empty for want of evidence: " + ", ".join(row["empty"]))
    return lines


def render_page(node: dict, by_id: dict[str, dict], out_edges: list[dict], in_edges: list[dict],
                shared: list[tuple[str, list[str]]] = ()) -> str:
    here = node["page"].rsplit("/", 1)[0]

    def link(other: str) -> str:
        target = by_id[other]
        rel = Path(target["page"]).relative_to(here) if target["page"].startswith(here + "/") else \
            Path("..") / Path(target["page"]).relative_to(GRAPH_DIR + "/nodes")
        return f"[{target['name']}]({rel.as_posix()}) (`{other}`)"

    lines = [f"# {node['name']}", "", f"{TYPE_LABEL[node['type']]} · `{node['id']}`", ""]
    if node.get("summary"):
        lines += [node["summary"], ""]
    facts = [(label, node.get(field)) for label, field in (("Source", "locator"), ("Source", "locator_note"), ("Pinned at", "pin"),
                                                           ("Licence", "licence"), ("Weights (GB)", "weights_gb"),
                                                           ("Status", "status"), ("State", "state"))]
    lines += [f"- {label}: {value}" for label, value in facts if value not in (None, "")]
    if node.get("published"):
        lines.append("- " + published_words(node["published"]))
    if node.get("provider_doc"):
        lines.append(f"- [Provider documentation]({node['provider_doc']}) · Check weights, terms and access separately.")
    if node["type"] == "op" and node.get("machines"):
        lines.append(f"- Operation version {node['version']}")
        lines.append("- Eligible workers in preference order · " + ", ".join(node["machines"]))
    if node.get("aliases"):
        lines.append("- Also called: " + ", ".join(node["aliases"]))
    if node.get("formerly"):
        lines.append("- Formerly: " + ", ".join(f"`{old}`" for old in node["formerly"]))
    for alias, ids in shared:
        others = [i for i in ids if i != node["id"]]
        lines.append(f"- '{alias}' also names, in rank order: " + ", ".join(f"`{i}`" for i in others))
    if node["type"] == "method":
        for label, field in (("When to use", "trigger"), ("Decide", "decision"), ("Inputs", "inputs"),
                             ("Method", "method"), ("Expected artifact", "expected_artifact"), ("Check", "check"),
                             ("Failure clue", "failure_clue"), ("Provenance", "provenance")):
            repeats = {"method": "decision", "trigger": "summary", "failure_clue": "expected_artifact"}.get(field)
            if node.get(field) and not (repeats and node.get(field) == node.get(repeats)):
                lines += ["", f"## {label}", "", node[field]]
    if node["type"] == "op" and node.get("guidance") and node["guidance"] != node.get("summary"):
        lines += ["", "## Guidance", "", node["guidance"]]
    if node["type"] == "op" and CHOICE_ROWS.get(node["name"]):
        lines += ["", "## Choice", "", *choice_lines(CHOICE_ROWS[node["name"]])]
    if node["type"] == "op" and node.get("hosted"):
        lines += ["", "## Hosted", "", f"{node['hosted']} Use instead: `{node['hosted_instead']}`."]
    def cell(e: dict) -> str:
        c = e["cell"]
        return (f"fit {c['fit']}." + (f" Route: {c['route']}. Gap: {c['gap']}." if c.get("route") else "") +
                (f" Closes with: {c['closes_with']}." if c.get("closes_with") else "") +
                (f" {c['note']}" if c.get("note") else ""))

    plain = [e for e in out_edges if e["type"] != "cell"]
    if plain:
        lines += ["", "## Links", ""]
        lines += [f"- {e['type'].replace('_', ' ')} {link(e['to'])}" + (f": {e['evidence']}" if e["evidence"] else "")
                  for e in plain]
    if len(plain) < len(out_edges):
        lines += ["", "## In each style", ""]
        lines += [f"- {link(e['to'])}: {cell(e)}" for e in out_edges if e["type"] == "cell"]
    plain = [e for e in in_edges if e["type"] != "cell"]
    if plain:
        lines += ["", "## Linked from", ""]
        lines += [f"- {link(e['from'])} {e['type'].replace('_', ' ')} this" for e in plain]
    if len(plain) < len(in_edges):
        lines += ["", "## In each project type", ""]
        lines += [f"- {link(e['from'])}: {cell(e)}" for e in in_edges if e["type"] == "cell"]
    return "\n".join(lines).replace("\n\n\n", "\n\n") + "\n"


def published_method_tools(methods: list[dict], tools: list[dict]) -> None:
    """Link each published method to the open image's tools its text names (evidence: its page section)."""
    names = {t["name"]: t["id"] for t in tools if t.get("status") == "in the open image"}
    for row in methods:
        text = "\n".join(str(row.get(f) or "") for f in TEXT_FIELDS)
        row["edges"] = [{"type": "uses", "to": names[tool], "evidence": f"{row['locator']} names {said}"}
                        for tool, said, _ in _names_tools(text, sorted(names))]


def alternative_problems(edges: list[dict], record: dict) -> list[str]:
    """``alternative_to`` claims that one thing can be used instead of the other for the same job. Sharing a topic or a
    word is not that (one makes and the other checks; a step is not the whole procedure), and the extractor's note
    cannot tell them apart, so each edge stands only with a reader's ``same_job`` verdict in ``graph-alternatives.json``
    that names the job; an edge judged ``different_job`` or ``unclear`` is removed from the records."""
    seen = record.get("edges") or {}
    out = []
    for e in edges:
        if e["type"] != "alternative_to":
            continue
        key = f"{e['from']} alternative_to {e['to']}"
        verdict = seen.get(key) or {}
        if verdict.get("verdict") != "same_job" or not verdict.get("job"):
            out.append(f"{key}: no reader's same_job verdict naming the job in graph-alternatives.json "
                       f"(found {verdict.get('verdict') or 'none'})")
    return out


def locator_problems(nodes: dict[str, dict], record: dict) -> list[str]:
    """A method's or verifier's GitHub locator is the file that defines it, at a commit: a folder or a branch is not
    one, and the file must be in ``graph-locators.json`` as read at that same locator, holding at least the floor of
    the node's own words, or carry a reader's verdict that it defines the node in other words. A method no one file
    defines points at the repository at a commit (``tree/<sha>``) with a reader's ``whole_repository`` verdict. A
    locator written as a repository's name is not an address and fails. A locator that is no GitHub page (a post, a
    paper, a site) is not read and not held here."""
    floor, read = record.get("floor", 1.0), record.get("nodes") or {}
    out = []
    for i in sorted(nodes):
        loc = nodes[i].get("locator") or ""
        if nodes[i]["type"] in ("method", "verifier") and NAMED_REPOSITORY.match(loc):
            out.append(f"{i}: locator {loc} names a repository without its address: the file at a commit")
            continue
        if nodes[i]["type"] not in ("method", "verifier") or not loc.startswith("https://github.com/"):
            continue
        seen = read.get(i) or {}
        reader = seen.get("reader") or {}
        if reader.get("locator") == loc and reader.get("verdict") == "whole_repository" and GITHUB_ROOT.match(loc):
            continue
        if not GITHUB_FILE.match(loc):
            out.append(f"{i}: locator {loc} is a folder or a branch, not the file that defines it at a commit")
        elif seen.get("locator") != loc or not seen.get("read"):
            out.append(f"{i}: locator not read as it stands; run graph_locators.py verify --only {i}")
        elif seen["score"] < floor and not (reader.get("locator") == loc and reader.get("verdict") == "defines"):
            out.append(f"{i}: its locator holds {seen['score']} of its words, under {floor}: not the file that "
                       f"defines it")
    return out


def read_sources() -> dict | None:
    """The public node ids the source decisions name (``graph-sources.json``), or None without the file."""
    return json.loads(SOURCES.read_text(encoding="utf-8")) if SOURCES.is_file() else None


def published_words(published: dict[str, Any]) -> str:
    """The date an agent reads beside a choice: "First published 2025-11-25 (day; first version of the paper)"."""
    if not published.get("first_published"):
        return f"First published: unknown ({published.get('unknown', 'no reason recorded')})"
    return (f"First published {published['first_published']} ({published.get('precision', 'day')}; "
            f"{published.get('basis', 'source')}) · [source]({published['source']})")


def build(engine: Path, extra: Iterable[Path] = (), public: bool = True) -> dict[str, str]:
    """Every output file (path relative to the engine folder) and its text. A graph that breaks a rule of ``audit``
    or ``alias_ranks`` stops here, so the committed graph always keeps them."""
    engine_rows = engine_nodes(engine)
    readings = operation_readings(HERE / "operation-readings.json", engine_rows)
    methods = published_methods(engine / "docs")
    published_method_tools(methods, engine_rows)
    nodes, edges = merge([*engine_rows, *methods, *read_records([RECORDS, GRID2_BENCHMARKS, *extra]), *toolkit_records(), *example_records(), *pipeline_records()], public)
    sources = read_sources() if public and not extra else None
    for node in nodes.values():
        if locator_of(node):
            node["locator"] = locator_of(node)
        elif node["id"] in set((sources or {}).get("post_only") or ()):
            node["locator_note"] = POST_ONLY
    problems = audit(nodes, edges, sources)
    if public and not extra:
        definitions = json.loads(LOCATORS.read_text(encoding="utf-8"))
        problems += locator_problems(nodes, definitions)
        additions = verified_source_edges(nodes, edges, definitions)
        edges = sorted([*edges, *additions], key=lambda e: (e["from"], e["type"], e["to"]))
        problems += alternative_problems(edges, json.loads(ALTERNATIVES.read_text(encoding="utf-8")))
    if problems:
        raise ValueError(f"{len(problems)} problems: " + "; ".join(problems[:20]))
    # A grid cue (a phrase people say for a project type, style or sub-look) becomes an alias unless it is another
    # entry's own name: that entry keeps the word, and the grid lookup still reads every cue from grid.json.
    named: dict[str, set[str]] = {}
    for node in nodes.values():
        named.setdefault(norm(node["name"]), set()).add(node["id"])
    for row in engine_rows:
        if row.get("cues") and row["id"] in nodes:
            node = nodes[row["id"]]
            keep = [cue for cue in row["cues"] if norm(cue) and not named.get(norm(cue), set()) - {row["id"]}]
            if keep or node.get("aliases"):
                node["aliases"] = sorted({*node.get("aliases", ()), *keep})
    dates = json.loads(PUBLISHED.read_text(encoding="utf-8"))["dates"] if PUBLISHED.is_file() else {}
    for node in nodes.values():
        if node["type"] in DATED_TYPES:
            node["published"] = dates.get(node["id"]) or {"first_published": None,
                                                          "unknown": "not yet read by first_published.py"}
    ranks = alias_ranks(nodes, edges)
    order = sorted(nodes)
    pages: dict[str, str] = {}
    for node_id in order:
        path = page_path(node_id)
        while path in pages.values():
            path = path[:-3] + "-" + hashlib.sha256(node_id.encode()).hexdigest()[:6] + ".md"
        pages[node_id] = path
        nodes[node_id]["page"] = path
    out_by: dict[str, list] = {}
    in_by: dict[str, list] = {}
    for e in edges:
        out_by.setdefault(e["from"], []).append(e)
        in_by.setdefault(e["to"], []).append(e)
    # Attach after deriving links and aliases. Citing a method does not
    # assert that the installed worker implements it. Version the readings too.
    for key, (_, sources) in readings.items():
        nodes[key]["readings"] = sources
    body = {"nodes": [nodes[i] for i in order], "edges": edges, "aliases": ranks}
    version = hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]
    counts = {"nodes": len(order), "edges": len(edges), "shared_aliases": len(ranks),
              "isolated": sum(1 for i in order if i not in out_by and i not in in_by),
              "by_type": {t: sum(1 for i in order if nodes[i]["type"] == t) for t in NODE_TYPES
                          if any(nodes[i]["type"] == t for i in order)},
              "by_edge": {t: sum(1 for e in edges if e["type"] == t) for t in EDGE_TYPES
                          if any(e["type"] == t for e in edges)}}
    graph = {"schema": SCHEMA, "version": version, "public": public, "generator": "docs/index/build_graph.py",
             "node_types": list(NODE_TYPES), "edge_types": list(EDGE_TYPES), "locator_rule": LOCATOR_RULE,
             "no_locator": NO_LOCATOR, "counts": counts, **body}
    files = {f"{GRAPH_DIR}/graph.json": json.dumps(graph, indent=1, sort_keys=True, ensure_ascii=False) + "\n"}
    shared = {}
    for alias, ids in ranks.items():
        for i in ids:
            shared.setdefault(i, []).append((alias, ids))
    for node_id in order:
        files[pages[node_id]] = render_page(nodes[node_id], nodes, out_by.get(node_id, []), in_by.get(node_id, []),
                                            shared.get(node_id, []))
        if node_id in readings:
            files[pages[node_id]] += readings[node_id][0]
    return files


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="compare with the committed graph instead of writing")
    ap.add_argument("--records", type=Path, action="append", default=[], help="another record file to add")
    ap.add_argument("--private", action="store_true", help="keep post and account nodes (never for the engine tree)")
    ap.add_argument("--out", type=Path, help="folder that stands for the engine folder (default: the engine)")
    args = ap.parse_args(argv)
    engine = HERE.parents[1]
    if args.private and not args.out:
        ap.error("--private writes only with --out, outside the engine tree")
    files = build(engine, args.records, public=not args.private)
    root = args.out or engine
    graph_root = root / GRAPH_DIR
    on_disk = {p.relative_to(root).as_posix() for p in graph_root.rglob("*") if p.is_file()} \
        if graph_root.is_dir() else set()
    if args.check:
        stale = sorted(p for p, text in files.items()
                       if not (root / p).is_file() or (root / p).read_text(encoding="utf-8") != text)
        stale += sorted(on_disk - files.keys())
        for path in stale[:20]:
            print(f"build_graph: {path} is stale; run docs/index/build_index.py", file=sys.stderr)
        return 1 if stale else 0
    for path in sorted(on_disk - files.keys()):
        (root / path).unlink()
    for path, text in files.items():
        target = root / path
        if not target.is_file() or target.read_text(encoding="utf-8") != text:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
