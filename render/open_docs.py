"""Lean offline docs and skill-receipt provider for the open-source Render Box engine.

Serves the kept basic usage docs, the 4 basic usage skills, and worked examples directly from the checkout (or a compact
built-in ``skills/render-box/SKILL.md`` fallback when installed as a standalone wheel) with zero network calls and
no account. Issues ``skill_ops`` so MCP ``call_start`` / ``session_*`` / ``world_call`` receipts work 100% offline.
For all 178 deep, creative, and detailed craft skills plus the full 2,600+ cell style, benchmark, and method Knowledge
Index, ``RENDER_KNOWLEDGE_MCP_URL`` defaults to ``https://superdirector.app/mcp/knowledge`` (free with a SuperDirector account; sign-in opens in your AI app) and may be
overridden with any http(s) URL or set to empty/``off`` to disable.
"""
from __future__ import annotations

import hashlib
import os
import re
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from . import ops
from .protocol import RenderRefusal
from .token_budget import compact_docs_answer
from .verbs import Verb, arguments

KNOWLEDGE_MCP_ENV = "RENDER_KNOWLEDGE_MCP_URL"
DEFAULT_KNOWLEDGE_MCP_URL = "https://superdirector.app/mcp/knowledge"
KNOWLEDGE_MCP_URL = DEFAULT_KNOWLEDGE_MCP_URL
_DISABLED_VALUES = frozenset({"off", "none", "false", "0", "disabled"})
#: What leaves the machine when an agent uses the Knowledge MCP, and how to stop it. Render Box itself never calls it:
#: ``docs_list`` and ``render setup`` / ``render serve`` only name the address for the agent to connect.
KNOWLEDGE_MCP_PRIVACY = (
    "Render Box makes no call to the Knowledge MCP itself; it only names the address for your agent. Your agent "
    "signs in there with your free SuperDirector account and its verified email. After that, each search sends "
    "its search words and the guide paths it reads to that server. Render Box never sends your files, renders, "
    "worlds, keys or job inputs there. Kept with your account: the connection (your app's name, the access you "
    "approved, when you connected and disconnected, and its sign-in tokens, only as one-way hashes); how many "
    "requests it made, for the limits, for up to a day; and, on a free account, a hashed mark for each guide "
    "opened, for two days. That you approved a connection is also counted in our analytics under your account. "
    "Your search words are not kept with your account. The latest searches and guide reads of everybody together "
    "stay in the server's memory to improve search, with no account name, and with the links, emails and keys it "
    "recognizes removed; a restart clears them. The server also counts requests per IP address for its limits, "
    "and counts connections and calls in its analytics under a hash of the IP address that changes every day, "
    "with the kind of app, without the search words or paths. This is about the Knowledge MCP address; the full "
    "Superdirector connection (`/mcp`) keeps more with your account, as Superdirector's privacy policy says. "
    f"Set {KNOWLEDGE_MCP_ENV}=off to keep every search on this machine."
)
KINDS = ("doc", "skill", "example", "node")
MEDIA_TYPES = {
    ".md": "text/markdown", ".json": "application/json", ".html": "text/html", ".css": "text/css",
    ".js": "text/javascript", ".mjs": "text/javascript", ".svg": "image/svg+xml", ".csv": "text/csv",
    ".vtt": "text/vtt", ".py": "text/x-python", ".txt": "text/plain",
}
_FRONTMATTER = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.DOTALL)
_OP_TOKEN = re.compile(r"\b[a-z][a-z0-9_]*\.[a-z][a-z0-9_.]*\b")
_WORD = re.compile(r"[a-z0-9_.-]+")


def knowledge_mcp_url(env: Mapping[str, str] | None = None) -> str | None:
    """Resolve ``RENDER_KNOWLEDGE_MCP_URL``: defaults to ``DEFAULT_KNOWLEDGE_MCP_URL`` when unset, returns ``None``
    when empty or set to ``off``/``none``/``false``/``0``/``disabled``, and validates ``http://`` or ``https://``."""
    source = os.environ if env is None else env
    if KNOWLEDGE_MCP_ENV not in source:
        return DEFAULT_KNOWLEDGE_MCP_URL
    raw = source[KNOWLEDGE_MCP_ENV].strip()
    if not raw or raw.casefold() in _DISABLED_VALUES:
        return None
    if not raw.startswith(("http://", "https://")):
        raise ValueError(f"{KNOWLEDGE_MCP_ENV} must be an http:// or https:// URL, empty, or 'off'")
    return raw


def _fallback_skill_text(url: str | None) -> str:
    tail = (
        f"For the full style and method Knowledge Index,\n"
        f"connect the Knowledge MCP at {url} (override or disable with {KNOWLEDGE_MCP_ENV}).\n"
        f"Privacy: {KNOWLEDGE_MCP_PRIVACY}\n"
        if url
        else f"Remote Knowledge MCP is disabled ({KNOWLEDGE_MCP_ENV}=off); running 100% offline.\n"
    )
    return (
        "---\n"
        "name: render-box\n"
        'description: "Render video, images, 3D, documents, and diagrams offline with Render Box."\n'
        "---\n\n"
        "# Render Box (Offline Core Skill)\n\n"
        "Use `ops_list` to inspect available operations and parameters, `world_create` / `world_change` for versioned\n"
        "project files, and `call_start` / `call_wait` to execute jobs. "
        + tail
    )


_FALLBACK_SKILL = _fallback_skill_text(DEFAULT_KNOWLEDGE_MCP_URL)


def _frontmatter(text: str) -> tuple[str, str]:
    m = _FRONTMATTER.match(text)
    if not m:
        return "", ""
    name = desc = ""
    for line in m.group(1).splitlines():
        if line.startswith("name:"):
            name = line.split(":", 1)[1].strip().strip("\"'")
        elif line.startswith("description:"):
            desc = line.split(":", 1)[1].strip().strip("\"'")
    return name, desc


def _title(text: str, fallback: str) -> str:
    for line in text.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return fallback


class OpenDocs:
    """Offline guide reader over the lean OSS tree (basic usage docs, 4 basic usage skills, examples)."""

    def __init__(self, pkg_dir: Path) -> None:
        self.pkg_dir = pkg_dir
        self._built = False
        self._top: Path | None = None
        self._files: dict[str, Path] = {}
        self._inline: dict[str, str] = {}
        self._skill_ops: dict[str, list[str]] = {}
        self._children: dict[str, list[str]] = {}
        self._rows: list[dict[str, Any]] = []
        self._index: dict[str, Any] = {}

    @property
    def styles(self) -> frozenset[str]:
        return frozenset()

    @property
    def index(self) -> dict[str, Any]:
        self._ensure()
        return self._index

    def _locate_top(self) -> Path | None:
        for cand in (self.pkg_dir, self.pkg_dir.parent):
            if (cand / "skills").is_dir():
                return cand
        return None

    def _ensure(self) -> None:
        if self._built:
            return
        self._built = True
        self._top = self._locate_top()
        all_ops = sorted(ops.OPS)
        op_set = set(all_ops)
        skills_meta: list[dict[str, Any]] = []
        docs_meta: list[dict[str, Any]] = []
        examples_meta: list[dict[str, Any]] = []
        op_to_skills: dict[str, list[str]] = {op: [] for op in all_ops}

        if self._top is not None:
            if (self._top / "README.md").is_file():
                self._files["README.md"] = self._top / "README.md"
            docs_dir = self._top / "docs"
            if docs_dir.is_dir():
                for md in sorted(docs_dir.glob("*.md")):
                    rel = f"docs/{md.name}"
                    text = md.read_text(encoding="utf-8", errors="replace")
                    self._files[rel] = md
                    title = _title(text, md.stem)
                    row = {"kind": "doc", "path": rel, "title": title, "description": title}
                    self._rows.append(row)
                    docs_meta.append({"path": rel, "title": title})
            skills_dir = self._top / "skills"
            if skills_dir.is_dir():
                for skill_md in sorted(skills_dir.glob("*/SKILL.md")):
                    folder = skill_md.parent
                    rel = f"skills/{folder.name}/SKILL.md"
                    text = skill_md.read_text(encoding="utf-8", errors="replace")
                    name, desc = _frontmatter(text)
                    name = name or folder.name
                    siblings: list[str] = []
                    mentioned: set[str] = set()
                    for child in sorted(folder.rglob("*")):
                        if child.is_file() and not child.name.startswith("."):
                            crel = f"skills/{folder.name}/{child.relative_to(folder).as_posix()}"
                            self._files[crel] = child
                            siblings.append(crel)
                            if child.suffix == ".md":
                                body = text if child == skill_md else child.read_text(encoding="utf-8", errors="replace")
                                mentioned.update(tok for tok in _OP_TOKEN.findall(body) if tok in op_set)
                    covered = all_ops if name == "render-box" else sorted(mentioned)
                    self._skill_ops[rel] = covered
                    self._children[rel] = siblings
                    for op in mentioned:
                        op_to_skills[op].append(name)
                    row = {"kind": "skill", "path": rel, "title": name, "description": desc or _title(text, name)}
                    self._rows.append(row)
                    skills_meta.append({"name": name, "path": rel, "ops": covered, "files": siblings})
            ex_dir = self._top / "examples"
            if ex_dir.is_dir():
                if (ex_dir / "README.md").is_file():
                    self._files["examples/README.md"] = ex_dir / "README.md"
                for readme in sorted(ex_dir.glob("*/README.md")):
                    folder = readme.parent
                    if folder.name == "common":
                        continue
                    rel = f"examples/{folder.name}/README.md"
                    text = readme.read_text(encoding="utf-8", errors="replace")
                    siblings = []
                    for child in sorted(folder.rglob("*")):
                        if child.is_file() and not child.name.startswith("."):
                            crel = f"examples/{folder.name}/{child.relative_to(folder).as_posix()}"
                            self._files[crel] = child
                            siblings.append(crel)
                    self._children[rel] = siblings
                    title = _title(text, folder.name)
                    row = {"kind": "example", "path": rel, "title": title, "description": title}
                    self._rows.append(row)
                    examples_meta.append({"name": folder.name, "path": rel, "files": siblings})
        else:
            rel = "skills/render-box/SKILL.md"
            self._inline[rel] = _FALLBACK_SKILL
            self._skill_ops[rel] = all_ops
            self._children[rel] = [rel]
            self._rows.append({
                "kind": "skill", "path": rel, "title": "render-box",
                "description": "Render video, images, 3D, documents, and diagrams offline with Render Box.",
            })
            skills_meta.append({"name": "render-box", "path": rel, "ops": all_ops, "files": [rel]})

        ops_meta = []
        for op in all_ops:
            names = list(dict.fromkeys(op_to_skills[op] + (["render-box"] if any(s["name"] == "render-box" for s in skills_meta) else [])))
            ops_meta.append({"name": op, "skills": names, "carried": True})
        self._index = {"docs": docs_meta, "skills": skills_meta, "examples": examples_meta, "ops": ops_meta}

    def skill_ops(self, path: str) -> list[str]:
        self._ensure()
        return list(self._skill_ops.get(path, ()))

    def _map_text(self, knowledge_url: str | None) -> str:
        lines = [
            "# Render Box (Lean Open-Source Engine)",
            "",
        ]
        if knowledge_url:
            lines.extend([
                f"Full style, benchmark & method Knowledge Index (override via {KNOWLEDGE_MCP_ENV}): {knowledge_url}",
                "",
                f"Privacy: {KNOWLEDGE_MCP_PRIVACY}",
                "",
            ])
        lines.append("## Core Skills")
        for row in self._rows:
            if row["kind"] == "skill":
                lines.append(f"- `{row['path']}` — {row['description']}")
        lines.append("\n## Core Docs")
        for row in self._rows:
            if row["kind"] == "doc":
                lines.append(f"- `{row['path']}` — {row['title']}")
        return "\n".join(lines) + "\n"

    def get(self, path: str | None = None) -> dict[str, Any]:
        self._ensure()
        kmcp = knowledge_mcp_url()
        if not path:
            text = self._map_text(kmcp)
            raw = text.encode("utf-8")
            return {
                "schema": "render.docs_get.v1", "path": "docs/open-map.md", "media_type": "text/markdown",
                "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(), "text": text, "files": [],
            }
        if path in self._inline:
            text = _fallback_skill_text(kmcp) if path == "skills/render-box/SKILL.md" else self._inline[path]
            raw = text.encode("utf-8")
        elif path in self._files:
            raw = self._files[path].read_bytes()
            text = raw.decode("utf-8", errors="replace")
        else:
            raise RenderRefusal("DOCS_NOT_FOUND", f"no guide {path}", 404)
        out: dict[str, Any] = {
            "schema": "render.docs_get.v1",
            "path": path,
            "media_type": MEDIA_TYPES.get(Path(path).suffix.lower(), "text/plain"),
            "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "text": text,
            "files": list(self._children.get(path, ())),
        }
        if path in self._skill_ops:
            out["skill_ops"] = list(self._skill_ops[path])
        return out

    def listing(self, kind: str | None = None, q: str | None = None) -> dict[str, Any]:
        self._ensure()
        if kind and kind not in KINDS:
            raise RenderRefusal("BAD_REQUEST", f"kind must be one of {', '.join(KINDS)}", 400)
        start_here = [
            {"path": p, "why": why}
            for p, why in (
                ("docs/agents.md", "Connect an agent and run a first call."),
                ("skills/render-box/SKILL.md", "Core engine call flow and offline skill receipt."),
                ("docs/first-render.md", "First render walkthrough."),
            )
            if p in self._files or p in self._inline
        ]
        guides = [row for row in self._rows if not kind or row["kind"] == kind]
        answer: dict[str, Any] = {
            "schema": "render.docs_list.v1",
            "start_here": start_here,
            "index": ["README.md"] if "README.md" in self._files else [],
            "guides": guides,
            "knowledge_mcp": knowledge_mcp_url(),
            "knowledge_mcp_env": KNOWLEDGE_MCP_ENV,
        }
        if answer["knowledge_mcp"]:
            answer["knowledge_mcp_privacy"] = KNOWLEDGE_MCP_PRIVACY
        if q and q.strip():
            query = q.strip().casefold()
            tokens = [t for t in _WORD.findall(query) if len(t) >= 2]
            op_match = next((row for row in self._index["ops"] if row["name"].casefold() == query), None)
            scored: list[tuple[int, dict[str, Any]]] = []
            for row in guides:
                hay = f"{row['path']} {row['title']} {row['description']}".casefold()
                score = 0
                if query in hay:
                    score += 10
                if row["path"] in self._skill_ops and op_match and op_match["name"] in self._skill_ops[row["path"]]:
                    score += 20 if row["title"] != "render-box" else 12
                score += sum(2 for tok in tokens if tok in hay)
                if score > 0:
                    scored.append((score, row))
            scored.sort(key=lambda item: (-item[0], item[1]["path"]))
            matches = [row for _, row in scored[:8]]
            skill_paths: list[str] = []
            if op_match:
                skill_paths = [f"skills/{name}/SKILL.md" for name in op_match["skills"]]
            for row in matches:
                if row["kind"] == "skill" and row["path"] not in skill_paths:
                    skill_paths.append(row["path"])
            answer["matches"] = matches
            answer["skills"] = skill_paths[:5]
        return answer

    def answer(self, kind: str | None = None, q: str | None = None, budget: Any = None, near: str | None = None, *,
               world_stage: str | None = None, intent: str | None = None, compact: bool = False) -> dict[str, Any]:
        listed = self.listing(kind, q)
        if budget not in (None, ""):
            if isinstance(budget, bool):
                raise RenderRefusal("BAD_REQUEST", "budget is a number of tokens, 80 to 4000")
            try:
                limit = max(80, min(int(budget), 4000))
            except (TypeError, ValueError):
                raise RenderRefusal("BAD_REQUEST", "budget is a number of tokens, 80 to 4000") from None
            return compact_docs_answer(listed, budget_tokens=limit, mode="compact")
        if compact:
            return compact_docs_answer(listed, mode="compact")
        return listed


GUIDES = OpenDocs(Path(__file__).resolve().parent)


async def _list(host: Any, tenant: Any, path: dict, query: Mapping[str, str], body: Any) -> Any:
    compact_flag = str(query.get("compact", "")).strip().casefold() in ("1", "true", "yes")
    return GUIDES.answer(query.get("kind"), query.get("q"), query.get("budget"), query.get("near"),
                         world_stage=query.get("world_stage"), intent=query.get("intent"), compact=compact_flag)


async def _get(host: Any, tenant: Any, path: dict, query: Mapping[str, str], body: Any) -> Any:
    return GUIDES.get(query.get("path"))


VERBS = (
    Verb("docs_list", "GET", "/render/docs",
         arguments(kind={"type": "string", "enum": list(KINDS)},
                   q={"type": "string", "description": "A task, keyword, or operation name to match against the core engine guides."},
                   budget={"type": "integer", "minimum": 80, "maximum": 4000, "description": "Optional token budget hint."},
                   near={"type": "string", "description": "Optional path context."}),
         "render.docs_list.v1",
         "Lists the engine's core skills, documents, and worked examples offline. Search with q for matching guides and "
         "suggested skills. Read a listed SKILL.md with docs_get before MCP compute. For the full style and method "
         f"Knowledge Index, {KNOWLEDGE_MCP_ENV} defaults to {DEFAULT_KNOWLEDGE_MCP_URL} (free with a SuperDirector "
         "account, sign-in opens in your AI app; override or set off via environment variable).",
         "read", "none", call=_list),
    Verb("docs_get", "GET", "/render/docs/get",
         arguments(path={"type": "string", "description": "A path docs_list names; omit for a short map of core skills and docs."}),
         "render.docs_get.v1",
         "One file of the engine's core guides as {path, media_type, bytes, sha256, text, files}. Skills list "
         "skill_ops and MCP returns skill_receipt for offline compute.",
         "read", "none", call=_get),
)
