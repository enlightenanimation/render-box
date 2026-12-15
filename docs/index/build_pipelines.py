"""Write one page per production pipeline into ``docs/pipelines/``, from ``pipelines.jsonl``.

    python3 docs/index/build_pipelines.py           # write the pages
    python3 docs/index/build_pipelines.py --check   # 1 when a page is stale

A pipeline is how a kind of studio makes a kind of work: its stages in order, each with its purpose, inputs, outputs,
the role that owns it, the Render Box skill that carries it out, the operations of the open route, the hosted option
(a generator capability, resolved live), the gate that ends it and the hand-off. ``pipeline-pointers.json`` says which
pipeline every project type and style follows. Where ``pipeline-sources.jsonl`` holds a row for the kind, its sourced
studio practice and its sources are printed under the stage table; a row's ``asks`` (customer phrasings), ``words``
(typical words and deliverables) and ``confirm`` (the question that tells it from another kind) are printed under its
name, and the docs search resolves a brief's kind from the same fields (``guides.Guides.brief_kinds``); where ``maker.jsonl`` holds the lead project's maker
decision, the page states it. The graph reads the same rows (``build_graph.py``: one ``pipeline`` node a kind).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PIPELINES = HERE / "pipelines.jsonl"
POINTERS = HERE / "pipeline-pointers.json"
SOURCES = HERE / "pipeline-sources.jsonl"
MAKER = HERE / "maker.jsonl"
OUT = HERE.parent / "pipelines"
FIELDS = ("kind", "name", "summary", "aliases", "lead_skill", "kind_skill", "stages")
STAGE_FIELDS = ("n", "id", "name", "purpose", "needs", "inputs", "outputs", "role", "skill", "ops", "hosted", "gate", "check",
                "world", "handoff")


def rows(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def pipelines() -> list[dict]:
    out = rows(PIPELINES)
    for n, p in enumerate(out, 1):
        missing = [f for f in FIELDS if not p.get(f)]
        missing += [f"{s.get('id')}.{f}" for s in p.get("stages", ()) for f in STAGE_FIELDS
                    if f not in s or (f not in ("ops", "hosted") and not s[f])]
        if missing:
            raise ValueError(f"{PIPELINES.name}:{n}: missing {missing}")
    return out


def pointers() -> dict:
    return json.loads(POINTERS.read_text(encoding="utf-8"))


def page_path(kind: str) -> str:
    return f"docs/pipelines/{kind}.md"


def cell(text) -> str:
    return " ".join(str(text or "").split()).replace("|", "/")


def sourced(entry) -> str:
    return entry.get("text", "") if isinstance(entry, dict) else str(entry)


def stage_page(p: dict, s: dict) -> str:
    """The page that holds this stage's method: the kind skill's own stage page when it has one, else the stage skill."""
    for rel in (f"skills/{p['kind_skill']}/stages/{s['id']}.md", f"skills/{p['kind_skill']}/{s['id']}.md"):
        if (HERE.parents[1] / rel).is_file():
            return rel
    return f"skills/{s['skill']}/SKILL.md"


def render(p: dict, point: dict, source: dict | None, maker: dict | None) -> str:
    projects = sorted(k for k, v in point["projects"].items() if v["pipeline"] == p["kind"])
    styles = sorted(k for k, v in point["styles"].items() if v["pipeline"] == p["kind"])
    out = [f"# {p['name']} pipeline", "", p["summary"], "",
           f"Ask for it by: {', '.join(p['aliases'])}. Lead skill: `skills/{p['lead_skill']}/SKILL.md`. Run the stages "
           "in order; a stage starts only when the gate before it passed, and a failed gate sends the work back to "
           "the stage that made it (`docs/loop.md`).", ""]
    if p.get("asks"):
        out += [f"Customers ask for it as: {'; '.join(p['asks'])}.", ""]
    if p.get("words"):
        out += [f"Words and deliverables that point to it: {', '.join(p['words'])}.", ""]
    if p.get("confirm"):
        out += [f"When a brief could also be another kind, ask: {p['confirm']}", ""]
    root = HERE.parents[1]
    kind_dir = root / "skills" / p["kind_skill"]
    if (kind_dir / "SKILL.md").is_file():
        out += [f"Kind skill, every stage in full: `skills/{p['kind_skill']}/SKILL.md`.", ""]
    if projects:
        out += ["Project types that follow it: " + ", ".join(
            f"`{k}` ({'whole' if point['projects'][k]['stages'] == ['whole'] else 'stages ' + ', '.join(point['projects'][k]['stages'])})"
            for k in projects) + ".", ""]
    if styles:
        out += ["Styles whose craft follows it: " + ", ".join(f"`{s}`" for s in styles) + ". A style's own changes "
                "to each stage are on its page under Production.", ""]
    if maker:
        out += [f"Hosted maker decision for `{maker['project']}`: {maker['decision']}. {maker.get('boundary', '')}", ""]
    out += ["## Stages", "", "| # | Stage | Purpose | Skill | Operations (open route) | Hosted option | Gate | Hand-off |",
            "|---|---|---|---|---|---|---|---|"]
    for i, s in enumerate(p["stages"], 1):
        ops = ", ".join(f"`{o}`" for o in s["ops"]) or "none: decided by people and written as files"
        out.append(f"| {i} | {cell(s['name'])} (`{s['id']}`) | {cell(s['purpose'])} | `{stage_page(p, s)}` | {ops} | "
                   f"{cell(s['hosted'] or 'code route')} | {cell(s['gate'])} | {cell(s['handoff'])} |")
    out += ["", "## Each round: what it needs, what it adds, and the world at its end", ""]
    for s in p["stages"]:
        out.append(f"{s['n']}. **{s['name']}.** Needs from the stage before: {s['needs']}. In: {s['inputs']}. "
                   f"Out: {s['outputs']}. Owner: {s['role']}. Check that ends it: {s['check']}. World at end: {s['world']}.")
    if source:
        out += ["", "## Studio practice, from published sources", ""]
        for s in source.get("stages", ()):
            bits = [f"{k}: {sourced(s[k])}" for k in ("purpose", "outputs", "gate", "handoff") if isinstance(s.get(k), dict)]
            out.append(f"- **{s.get('name', s.get('id'))}.** " + " ".join(b.rstrip('.') + "." for b in bits))
        out += ["", "Sources:", ""]
        for src in source.get("sources", ()):
            out.append(f"- {src.get('title')} ({src.get('by')}, {src.get('year')}): {src.get('url')}")
    return "\n".join(out).rstrip() + "\n"


KINDS_HEAD = "<!-- written by docs/index/build_pipelines.py from pipelines.jsonl; do not edit -->"


def kinds_page(skill: str, ps: list[dict]) -> str:
    """The stage skill's uses in every pipeline: kind, stage, what it makes there, its operations and its gate.
    Written beside SKILL.md as ``kinds.md``, so the skill keeps its line budget."""
    uses = [(p, s) for p in ps for s in p["stages"] if s["skill"] == skill]
    if not uses:
        return ""
    lines = [KINDS_HEAD, f"# {skill} in every production kind", "",
             f"`{skill}` serves these stages of the pipelines in `docs/pipelines/`. Where a kind differs from the 3D film "
             "its SKILL.md describes, follow the row: what that stage makes, with which operations, and the gate that "
             "ends it.", "", "| Pipeline | Stage | What it makes there | Operations | Gate |", "|---|---|---|---|---|"]
    groups: dict[tuple, list[str]] = {}
    for p, s in uses:  # identical stages in several pipelines share one row
        key = (s["name"], s["purpose"], s["outputs"], tuple(s["ops"]), s["gate"])
        groups.setdefault(key, []).append(f"`{page_path(p['kind'])}`")
    for (name, purpose, outputs, ops, gate), where in groups.items():
        listed = ", ".join(f"`{o}`" for o in ops) or "none"
        lines.append(f"| {', '.join(where)} | {cell(name)} | {cell(purpose)} Out: {cell(outputs)}. | {listed} | {cell(gate)} |")
    return "\n".join(lines) + "\n"


def skill_pages(ps: list[dict]) -> dict[str, str]:
    """``skills/<stage skill>/kinds.md`` for each ``render-studio`` stage skill a pipeline names."""
    root, out = HERE.parents[1], {}
    for skill in sorted({s["skill"] for p in ps for s in p["stages"] if s["skill"].startswith("render-studio-")}):
        if (root / f"skills/{skill}/SKILL.md").is_file():
            out[f"skills/{skill}/kinds.md"] = kinds_page(skill, ps)
    return out


def pages() -> dict[str, str]:
    point = pointers()
    sources = {r.get("kind"): r for r in rows(SOURCES) if r.get("row", "kind") == "kind"}
    makers = {r.get("skill"): r for r in rows(MAKER)}
    ps = pipelines()
    return {**{page_path(p["kind"]): render(p, point, sources.get(p["kind"]), makers.get(p["lead_skill"])) for p in ps},
            **skill_pages(ps)}


def main(argv: list[str]) -> int:
    files = pages()
    root = HERE.parents[1]
    if "--check" in argv:
        stale = [rel for rel, text in files.items()
                 if not (root / rel).is_file() or (root / rel).read_text(encoding="utf-8") != text]
        stale += [f"docs/pipelines/{p.name}" for p in OUT.glob("*.md") if f"docs/pipelines/{p.name}" not in files]
        for rel in stale:
            print(f"build_pipelines: {rel} is stale; run build_pipelines.py", file=sys.stderr)
        return 1 if stale else 0
    OUT.mkdir(exist_ok=True)
    for p in OUT.glob("*.md"):
        if f"docs/pipelines/{p.name}" not in files:
            p.unlink()
    for rel, text in files.items():
        (root / rel).write_text(text, encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
