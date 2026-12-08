"""Build the Render Box knowledge graph from one source into ``docs/graph/``.

    python3 docs/index/build_index.py            # the one command: this graph, then the index that states its counts
    python3 docs/index/build_graph.py --records R --private --out DIR   # a private graph, on its own

The source is the engine tree itself plus one record file:

- operations, skills and the open image's tools come from the same readers ``build_index.py`` uses;
- methods come from the published method pages (``docs/methods-*.md`` sections, and ``docs/methods/*.md`` pages when
  that folder exists), read into the one method record: trigger, decision, inputs, method, expected artifact, check,
  failure clue and provenance;
- ``docs/index/graph-records.jsonl`` holds every other node (repositories, papers, models, projects, tools, formats,
  verifiers, licences, and methods written from them) with its typed edges.

Output: ``docs/graph/graph.json`` (``render.graph.v1``: version, counts, nodes, edges) and ``docs/graph/nodes/<type>/
<name>.md``, a page per node naming its fields and its links both ways. The same source gives the same bytes. An edge to
an unknown node, an unknown edge type, or a ``better_than``, ``alternative_to`` or ``contradicts`` edge without its
evidence stops the build. ``--records`` adds further record files and ``--out`` writes elsewhere, which is how the
private research graph (posts and accounts on top of the public one) is built by the same code.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path
from typing import Any, Iterable

HERE = Path(__file__).resolve().parent
SCHEMA = "render.graph.v1"
RECORDS = HERE / "graph-records.jsonl"
GRAPH_DIR = "docs/graph"
NODE_TYPES = ("method", "op", "skill", "tool", "format", "model", "verifier", "licence", "repo", "paper", "project",
              "post", "account")
PUBLIC_TYPES = frozenset(NODE_TYPES) - {"post", "account"}
EDGE_TYPES = ("cites", "implements", "uses", "requires", "verifies", "part_of", "alternative_to", "better_than",
              "duplicate_of", "supersedes", "contradicts")
NEEDS_EVIDENCE = frozenset({"better_than", "alternative_to", "contradicts"})
METHOD_FIELDS = ("trigger", "decision", "inputs", "method", "expected_artifact", "check", "failure_clue", "provenance")
NODE_FIELDS = ("name", "summary", "locator", "licence", "pin", "weights_gb", "status", "state", "aliases", "source")
TYPE_LABEL = {"method": "Method", "op": "Render Box operation", "skill": "Render Box skill", "tool": "Tool or engine",
              "format": "Format", "model": "Model", "verifier": "Verifier", "licence": "Licence",
              "repo": "Source repository", "paper": "Paper", "project": "Project", "post": "Post",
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
            rows.append(method_record(title.strip(), lead, _blocks("\n" + body, "###"), None, f"docs/{page.name}"))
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
        row["id"] = f"method:{page.stem}"
        rows.append(row)
    return rows


# -- the engine's own nodes -------------------------------------------------------------------------------------------

def engine_nodes(engine: Path) -> list[dict[str, Any]]:
    bi = load_build_index()
    base, source = bi.find_base(HERE)
    tree = bi.Tree(base, source, bi.tracked_files(base))
    writes = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        ops, tools = bi.public_ops(tree), bi.manifest_tools(tree)
    finally:
        sys.dont_write_bytecode = writes
    nodes = []
    for op in ops:
        nodes.append({"id": f"op:{op['name']}", "type": "op", "name": op["name"],
                      "summary": clean(op.get("summary") or op.get("description")), "status": "offered", "state": op["state"],
                      "aliases": [op.get("family") or ""]})
    for tool in tools:
        nodes.append({"id": f"tool:{slug(tool['name'])}", "type": "tool", "name": tool["name"],
                      "summary": clean(tool.get("summary") or tool.get("purpose") or tool.get("description")),
                      "licence": tool.get("licence"), "status": "in the open image",
                      "pin": clean(str(tool.get("version") or "")) or None})
    for skill_md in sorted(tree.file("skills").glob("*/SKILL.md")):
        head = bi.front_matter(skill_md.read_text(encoding="utf-8"))
        name = skill_md.parent.name
        nodes.append({"id": f"skill:{name}", "type": "skill", "name": name,
                      "summary": clean(head.get("description")), "locator": f"skills/{name}/SKILL.md"})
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


def merge(rows: Iterable[dict[str, Any]], public: bool) -> tuple[dict[str, dict], list[dict]]:
    nodes: dict[str, dict] = {}
    edges: dict[tuple, dict] = {}
    for row in rows:
        node_id, kind = row["id"], row.get("type") or row["id"].split(":", 1)[0]
        m = ID.match(node_id)
        if not m or m.group(1) != kind or kind not in NODE_TYPES:
            raise ValueError(f"bad node id {node_id!r} for type {kind!r} ({row.get('source')})")
        if public and kind not in PUBLIC_TYPES:
            continue
        node = nodes.setdefault(node_id, {"id": node_id, "type": kind})
        for field in (*NODE_FIELDS, *(METHOD_FIELDS if kind == "method" else ())):
            value = row.get(field)
            if field == "aliases":
                node["aliases"] = sorted({a for a in [*node.get("aliases", []), *(value or [])] if clean(a)})
            elif node.get(field) in (None, "") and value not in (None, "", []):
                node[field] = clean(value) if isinstance(value, str) else value
        for edge in row.get("edges") or ():
            key = (node_id, edge["type"], edge["to"])
            if key not in edges or (edge.get("evidence") and not edges[key].get("evidence")):
                edges[key] = {"from": node_id, "type": edge["type"], "to": edge["to"],
                              "evidence": clean(edge.get("evidence"))}
    for node in nodes.values():
        node.setdefault("name", node["id"].split(":", 1)[1])
    kept = []
    for key in sorted(edges):
        edge = edges[key]
        if edge["type"] not in EDGE_TYPES:
            raise ValueError(f"unknown edge type {edge['type']!r} on {edge['from']}")
        if edge["to"] not in nodes:
            if public and edge["to"].split(":", 1)[0] not in PUBLIC_TYPES:
                continue
            raise ValueError(f"edge {edge['from']} {edge['type']} {edge['to']}: no such node")
        if edge["type"] in NEEDS_EVIDENCE and not edge["evidence"]:
            raise ValueError(f"edge {edge['from']} {edge['type']} {edge['to']} needs its evidence")
        kept.append(edge)
    return nodes, kept


def page_path(node_id: str) -> str:
    kind, name = node_id.split(":", 1)
    stem = re.sub(r"[^a-z0-9_.-]+", "--", name).strip("-.")[:120] or "x"
    return f"{GRAPH_DIR}/nodes/{kind}/{stem}.md"


def render_page(node: dict, by_id: dict[str, dict], out_edges: list[dict], in_edges: list[dict]) -> str:
    here = node["page"].rsplit("/", 1)[0]

    def link(other: str) -> str:
        target = by_id[other]
        rel = Path(target["page"]).relative_to(here) if target["page"].startswith(here + "/") else \
            Path("..") / Path(target["page"]).relative_to(GRAPH_DIR + "/nodes")
        return f"[{target['name']}]({rel.as_posix()}) (`{other}`)"

    lines = [f"# {node['name']}", "", f"{TYPE_LABEL[node['type']]} · `{node['id']}`", ""]
    if node.get("summary"):
        lines += [node["summary"], ""]
    facts = [(label, node.get(field)) for label, field in (("Source", "locator"), ("Pinned at", "pin"),
                                                           ("Licence", "licence"), ("Weights (GB)", "weights_gb"),
                                                           ("Status", "status"), ("State", "state"))]
    lines += [f"- {label}: {value}" for label, value in facts if value not in (None, "")]
    if node.get("aliases"):
        lines.append("- Also called: " + ", ".join(node["aliases"]))
    if node["type"] == "method":
        for label, field in (("When to use", "trigger"), ("Decide", "decision"), ("Inputs", "inputs"),
                             ("Method", "method"), ("Expected artifact", "expected_artifact"), ("Check", "check"),
                             ("Failure clue", "failure_clue"), ("Provenance", "provenance")):
            repeats = {"method": "decision", "trigger": "summary", "failure_clue": "expected_artifact"}.get(field)
            if node.get(field) and not (repeats and node.get(field) == node.get(repeats)):
                lines += ["", f"## {label}", "", node[field]]
    if out_edges:
        lines += ["", "## Links", ""]
        lines += [f"- {e['type'].replace('_', ' ')} {link(e['to'])}" + (f": {e['evidence']}" if e["evidence"] else "")
                  for e in out_edges]
    if in_edges:
        lines += ["", "## Linked from", ""]
        lines += [f"- {link(e['from'])} {e['type'].replace('_', ' ')} this" for e in in_edges]
    return "\n".join(lines).replace("\n\n\n", "\n\n") + "\n"


def build(engine: Path, extra: Iterable[Path] = (), public: bool = True) -> dict[str, str]:
    """Every output file (path relative to the engine folder) and its text."""
    rows = [*engine_nodes(engine), *published_methods(engine / "docs"), *read_records([RECORDS, *extra])]
    nodes, edges = merge(rows, public)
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
    body = {"nodes": [nodes[i] for i in order], "edges": edges}
    version = hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]
    counts = {"nodes": len(order), "edges": len(edges),
              "by_type": {t: sum(1 for i in order if nodes[i]["type"] == t) for t in NODE_TYPES
                          if any(nodes[i]["type"] == t for i in order)},
              "by_edge": {t: sum(1 for e in edges if e["type"] == t) for t in EDGE_TYPES
                          if any(e["type"] == t for e in edges)}}
    graph = {"schema": SCHEMA, "version": version, "public": public, "generator": "docs/index/build_graph.py",
             "node_types": list(NODE_TYPES), "edge_types": list(EDGE_TYPES), "counts": counts, **body}
    files = {f"{GRAPH_DIR}/graph.json": json.dumps(graph, indent=1, sort_keys=True, ensure_ascii=False) + "\n"}
    for node_id in order:
        files[pages[node_id]] = render_page(nodes[node_id], nodes, out_by.get(node_id, []), in_by.get(node_id, []))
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
