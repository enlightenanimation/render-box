"""The engine's own MCP endpoint, generated from the verb table: one row is one tool.

A tool's name, description and input schema are its row's ``name``, ``description`` (with the ``{FACT}`` names
filled in, as the manifest has them) and ``input``, and its annotations its row's ``grant`` and ``destructive``
(``readOnlyHint`` for a ``read`` row, ``destructiveHint`` for a destructive one). A tool call sends one flat object of arguments, which
``verbs.split_args`` splits the way the row's route takes them, and runs the row's ``call``: the same code, the same
answer and the same refusal as the route. The MCP transport checks a skill receipt before compute and removes it before dispatch.

Public API:

- ``add_mcp(router, path, table, tenant_of, host, refusal_parts, instructions, facts)``: JSON-RPC 2.0 over one
  ``router.add_post(path)`` route (MCP's Streamable HTTP, answered as plain JSON, no session id), and a 405 on
  ``router.add_get(path)``, since the engine opens no event stream. Every request needs the tenant key, ``initialize``
  included: without one the answer is the route refusal (401 ``RENDER_KEY_REQUIRED``), not a JSON-RPC message.

Methods: ``initialize`` (the protocol version the client asks for when it is one of ``PROTOCOL_VERSIONS``, else the
newest; ``tools`` as the one capability; ``instructions``), ``ping``, ``tools/list`` (every row, in the table's
order) and ``tools/call``. A notification (no ``id``) is accepted with 202 and no body. A tool's answer is its JSON
as one text item; a refusal is the route refusal's body (``refusal_parts``) as that text with ``isError: true``,
``retry_after_s``, ``running`` and ``capacity`` included. An unknown method is -32601, an unknown tool -32602, a body
that is not JSON -32700 and a message that is not one JSON-RPC request -32600 (both with HTTP 400).
"""
from __future__ import annotations

import hashlib
import hmac
import json
import secrets
import time
from typing import Any, Callable, Mapping, Sequence

try:
    from .guides import GUIDES
except ImportError:
    from .open_docs import GUIDES
from .protocol import CONTRACT, SESSION_FAMILIES, RenderRefusal
from .token_budget import (
    MODES as COMPACT_MODES,
    TokenMetrics,
    compact_docs_answer,
    compact_dumps,
    compact_job_status,
    compact_ops_listing,
    compact_tool_list,
)
from .verbs import Verb, manifest, split_args

#: The MCP revisions this endpoint answers; each is served the same way, newest first.
PROTOCOL_VERSIONS = ("2025-06-18", "2025-03-26", "2024-11-05")
# Stable MCP server identifier and HTTP authentication realm.
SERVER_NAME = "superdirector-render"
_COMPACTABLE_ARGS_VERBS = frozenset({"docs_list", "ops_list", "call_get", "call_wait", "call_list", "session_get"})
_TRUTHY_FLAGS = frozenset({"1", "true", "yes"})


def _dumps(doc: Any) -> str:
    return compact_dumps(doc)


def _truthy_flag(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    return isinstance(value, str) and value.strip().casefold() in _TRUTHY_FLAGS


def _compact_options(params: Mapping[str, Any], row_name: str, args: Mapping[str, Any]) -> tuple[bool, str, int | None, dict[str, Any]]:
    cleaned = dict(args)
    arg_compact = cleaned.pop("compact", None) if row_name in _COMPACTABLE_ARGS_VERBS else None
    raw_mode = params.get("mode")
    raw_budget = params.get("budget")
    enabled = _truthy_flag(params.get("compact")) or _truthy_flag(arg_compact) or raw_mode in ("compact", "minimal") or raw_budget is not None
    if raw_mode is None:
        mode = "compact"
    elif isinstance(raw_mode, str) and raw_mode in COMPACT_MODES:
        mode = raw_mode
    else:
        raise RenderRefusal("BAD_REQUEST", f"mode must be one of {', '.join(COMPACT_MODES)}")
    budget_tokens: int | None = None
    if raw_budget is not None:
        try:
            budget_tokens = int(raw_budget)
        except (TypeError, ValueError):
            raise RenderRefusal("BAD_REQUEST", "budget must be a positive integer") from None
        if budget_tokens <= 0 or isinstance(raw_budget, bool):
            raise RenderRefusal("BAD_REQUEST", "budget must be a positive integer")
    return enabled, mode, budget_tokens, cleaned


def _apply_compact(row_name: str, answer: Any, mode: str, budget_tokens: int | None) -> Any:
    if not isinstance(answer, Mapping):
        return answer
    if row_name in ("docs_list", "docs_get"):
        return compact_docs_answer(answer, budget_tokens=budget_tokens, mode=mode)
    if row_name == "ops_list":
        if mode == "full":
            return answer
        return compact_ops_listing(answer, include_guidance=(mode == "compact"))
    if row_name in ("call_get", "call_wait", "call_list", "session_get"):
        if mode == "full":
            return answer
        return compact_job_status(answer, include_logs=False, include_metrics=(mode == "compact"))
    return answer


# A receipt proves retrieval through this endpoint, never authorization or payment.
# Polls, cancellation and closing a session must still work if the receipt expires.
NEEDS_SKILL = frozenset({"call_start", "session_open", "session_call", "world_call", "world_render_diff"})
SKILL_TTL = 3600


def tool_schema(name: str, schema: Mapping[str, Any]) -> Mapping[str, Any]:
    if name not in NEEDS_SKILL:
        return schema
    receipt = {"type": "string", "maxLength": 512, "description":
               "Read a relevant SKILL.md with docs_get first. Copy its skill_receipt here. Valid for one hour."}
    style = {"style_receipt": {"type": "string", "maxLength": 512, "description":
             "For project renders also read the style's file (docs/styles/, named by docs_list) or a relevant "
             "render-studio style skill with docs_get. Use render-box-planning if none applies. Copy its "
             "style_receipt here."}} if name == "call_start" else {}
    return {**schema, "properties": {**schema["properties"], "skill_receipt": receipt, **style},
            "required": [*schema.get("required", ()), "skill_receipt"]}


# Legacy compute rows use the public operation's skill. Availability is still
# checked by the engine. Unknown suffixes never inherit another row's receipt.
_SKILL_ALIASES = {"blender.render.gpu": "blender.render", "media.transcode.gpu": "media.transcode",
                  "ffmpeg.nvenc": "ffmpeg.run"}


def target_op(name: str, args: Mapping[str, Any]) -> str:
    if name == "world_render_diff":
        return "measure.visual"
    if name == "session_open":
        family = args.get("op_family")
        if not isinstance(family, str):
            return ""
        op = SESSION_FAMILIES.get(family, {}).get("ops", {}).get(str(args.get("compute")), family)
    else:
        op = args.get("op")
    return _SKILL_ALIASES.get(op, op) if isinstance(op, str) else ""


# Direction, staging and craft lessons. General process pages cannot stand
# in for a creative reference. Planning covers unspecified styles.
_STYLE_SKILLS = frozenset({
    "skills/render-box-planning/SKILL.md",
    "skills/render-studio-look-dev/SKILL.md",
    "skills/render-studio-lighting/SKILL.md",
    "skills/render-studio-voice/SKILL.md",
    "skills/render-studio-mix/SKILL.md",
    "skills/render-studio-animation/SKILL.md",
    "skills/render-studio-storyboard/SKILL.md",
    "skills/render-studio-grade-deliver/SKILL.md",
    "skills/render-studio-edit/SKILL.md",
    "skills/render-studio-previs/SKILL.md",
    "skills/render-studio-assets-matte/SKILL.md",
    "skills/render-studio-shot-cards/SKILL.md",
    "skills/render-studio-brief/SKILL.md",
})


def _style(path: str) -> bool:
    """A style's own file (an entry of the graph), or one of the craft lessons above."""
    return path in GUIDES.styles or (path in _STYLE_SKILLS and any(s["path"] == path for s in GUIDES.index["skills"]))


class SkillReceipts:
    """Stateless, key-bound receipts. Restarting the endpoint invalidates old reads."""

    def __init__(self) -> None:
        self.key = secrets.token_bytes(32)

    def issue(self, caller: str, page: Mapping[str, Any], expires: int | None = None) -> str:
        until = int(time.time()) + SKILL_TTL if expires is None else expires
        fields = [caller, page["path"], page["sha256"], page.get("skill_ops"), until]
        signature = hmac.digest(self.key, _dumps(fields).encode(), "sha256").hex()
        return f"{until}:{page['path']}:{signature}"

    def style(self, caller: str, token: Any) -> bool:
        parts = token.split(":") if isinstance(token, str) and token.isascii() and len(token) <= 512 else []
        if len(parts) != 3 or not parts[0].isdigit() or len(parts[0]) > 12:
            return False
        expires, path = int(parts[0]), parts[1]
        return (expires > time.time() and _style(path)
                and hmac.compare_digest(token, self.issue(caller, GUIDES.get(path), expires)))

    def require(self, caller: str, op: str, token: Any) -> None:
        parts = token.split(":") if isinstance(token, str) and len(token) <= 512 and token.isascii() else []
        if len(parts) == 3 and parts[0].isdigit() and len(parts[0]) <= 12:
            expires, path = int(parts[0]), parts[1]
            if expires > time.time() and op in GUIDES.skill_ops(path):
                if hmac.compare_digest(token, self.issue(caller, GUIDES.get(path), expires)):
                    return
        names = next((row["skills"] for row in GUIDES.index["ops"] if row["name"] == op), [])
        paths = [f"skills/{s}/SKILL.md" for s in names]
        raise RenderRefusal("SKILL_REQUIRED", "Search docs_list with q set to the operation. Read a listed "
                            "SKILL.md with docs_get and pass its skill_receipt. No work started.",
                            details={"op": op, "skills": paths, "work_started": False})


def add_mcp(router: Any, path: str, table: Sequence[Verb], tenant_of: Callable[[Any], Any], host: Any,
            refusal_parts: Callable[[RenderRefusal], tuple[int, Any, Mapping[str, str]]], instructions: str,
            facts: Mapping[str, Any], *, metrics: TokenMetrics | None = None) -> None:
    """Mount the endpoint at ``path``. A request is read only through its ``headers`` (by ``tenant_of``) and
    ``read()``; ``host`` is passed to every ``call`` as given, as the routes pass it."""
    from aiohttp import web  # noqa: PLC0415 - the protocol's other importers never load aiohttp

    receipts = SkillReceipts()
    rows = {row.name: row for row in table}
    tools = [{"name": entry["name"], "description": entry["description"], "inputSchema": tool_schema(entry["name"], entry["input"]),
              "annotations": {"readOnlyHint": entry["grant"] == "read", "destructiveHint": entry["destructive"]}}
             for entry in manifest(table, facts)["verbs"]]

    def refused(refusal: RenderRefusal) -> Any:
        status, doc, headers = refusal_parts(refusal)
        return web.json_response(doc, status=status, headers=dict(headers) or None, dumps=_dumps)

    def reply(ident: Any, result: Any = None, error: tuple[int, str] | None = None, status: int = 200) -> Any:
        doc = {"jsonrpc": "2.0", "id": ident}
        if error is None:
            doc["result"] = result
        else:
            doc["error"] = {"code": error[0], "message": error[1]}
        return web.json_response(doc, status=status, dumps=_dumps)

    async def tool_call(tenant: Any, caller: str, params: Mapping[str, Any]) -> dict[str, Any] | None:
        row = rows.get(params.get("name"))
        if row is None:
            return None
        try:
            args = params.get("arguments", {})
            if not isinstance(args, Mapping):
                raise RenderRefusal("BAD_REQUEST", "Tool arguments must be an object")
            compact_enabled, compact_mode, budget_tokens, args = _compact_options(params, row.name, args)
            if row.name in NEEDS_SKILL:
                method = args.pop("skill_receipt", None)
                receipts.require(caller, target_op(row.name, args), method)
            if row.name == "call_start":
                style = args.pop("style_receipt", None)
                pin = args.get("world")
                # Compare the authenticated paths, not the tokens. Reading
                # one lesson twice does not provide an independent method.
                separate = receipts.style(caller, style) and style.split(":")[1] != method.split(":")[1]
                # Only a numbered snapshot can render a project. Legacy worlds
                # still work without a style read. In lean OSS mode (no docs/styles/),
                # STYLE_REQUIRED is relaxed so projects run 100% offline.
                if (GUIDES.styles and isinstance(pin, dict) and isinstance(pin.get("id"), str)
                        and type(pin.get("version")) is int and not separate):
                    listing = await host.world_files(tenant, pin["id"], scope=args.get("scope"), version=pin["version"])
                    if "render" in listing:
                        raise RenderRefusal("STYLE_REQUIRED", "Read the style's file (docs_list names it) or a separate "
                                            "render-studio style skill with docs_get and send style_receipt. Use "
                                            "render-box-planning when none fits.",
                                            details={"work_started": False})
            path_args, query_args, body = split_args(row, args)
            answer = await row.call(host, tenant, path_args, query_args, body)
            if row.name == "docs_get" and answer.get("skill_ops"):
                answer = {**answer, "skill_receipt": receipts.issue(caller, answer)}
            if row.name == "docs_get" and _style(answer["path"]):
                answer = {**answer, "style_receipt": receipts.issue(caller, answer)}
            final_answer = (
                _apply_compact(row.name, answer, compact_mode, budget_tokens) if compact_enabled else answer
            )
            if metrics is not None:
                metrics.record(answer, final_answer, surface=f"mcp:{row.name}")
        except RenderRefusal as refusal:
            return {"content": [{"type": "text", "text": _dumps(refusal_parts(refusal)[1])}], "isError": True}
        return {"content": [{"type": "text", "text": _dumps(final_answer)}], "isError": False}

    async def post(request: Any) -> Any:
        try:
            tenant = tenant_of(request)
        except RenderRefusal as refusal:
            return refused(refusal)
        try:
            message = json.loads(await request.read())
        except ValueError:
            return reply(None, error=(-32700, "the body is not JSON"), status=400)
        if not isinstance(message, dict) or message.get("jsonrpc") != "2.0" or not isinstance(message.get("method"), str):
            return reply(None, error=(-32600, "the body is not one JSON-RPC 2.0 request"), status=400)
        if "id" not in message:
            return web.Response(status=202)
        ident, method = message["id"], message["method"]
        params = message.get("params") or {}
        if not isinstance(params, dict):
            return reply(ident, error=(-32602, "params is an object"))
        if method == "initialize":
            asked = params.get("protocolVersion")
            return reply(ident, {"protocolVersion": asked if asked in PROTOCOL_VERSIONS else PROTOCOL_VERSIONS[0],
                                 "capabilities": {"tools": {"listChanged": False}},
                                 "serverInfo": {"name": SERVER_NAME, "version": str(CONTRACT)},
                                 "instructions": instructions})
        if method == "ping":
            return reply(ident, {})
        if method == "tools/list":
            raw_mode = params.get("mode")
            if raw_mode is not None and (not isinstance(raw_mode, str) or raw_mode not in COMPACT_MODES):
                return reply(ident, error=(-32602, f"mode must be one of {', '.join(COMPACT_MODES)}"))
            want_compact = _truthy_flag(params.get("compact")) or raw_mode in ("compact", "minimal")
            listed_tools = compact_tool_list(tools, mode=raw_mode or "compact") if want_compact else tools
            if metrics is not None:
                metrics.record({"tools": tools}, {"tools": listed_tools}, surface="mcp:tools/list")
            return reply(ident, {"tools": listed_tools})
        if method == "tools/call":
            identity = _dumps([tenant.name, request.headers.get("Authorization", "")])
            result = await tool_call(tenant, hashlib.sha256(identity.encode()).hexdigest(), params)
            if result is None:
                return reply(ident, error=(-32602, f"there is no tool {params.get('name')}"))
            return reply(ident, result)
        return reply(ident, error=(-32601, f"there is no method {method}"))

    async def get(request: Any) -> Any:
        try:
            tenant_of(request)
        except RenderRefusal as refusal:
            return refused(refusal)
        return web.json_response({"error": {"code": "BAD_REQUEST", "message": "this endpoint opens no event stream; "
                                            "send each JSON-RPC request as a POST"}}, status=405,
                                 headers={"Allow": "POST"}, dumps=_dumps)

    router.add_post(path, post)
    router.add_get(path, get)
