"""The engine's own MCP endpoint, generated from the verb table: one row is one tool.

A tool's name, description and input schema are its row's ``name``, ``description`` (with the ``{FACT}`` names
filled in, as the manifest has them) and ``input``, and its annotations its row's ``grant`` and ``destructive``
(``readOnlyHint`` for a ``read`` row, ``destructiveHint`` for a destructive one). A tool call sends one flat object of arguments, which
``verbs.split_args`` splits the way the row's route takes them, and runs the row's ``call``: the same code, the same
answer and the same refusal as the route. Nothing here holds a verb by name.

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

import json
from typing import Any, Callable, Mapping, Sequence

from .protocol import CONTRACT, RenderRefusal
from .verbs import Verb, manifest, split_args

#: The MCP revisions this endpoint answers; each is served the same way, newest first.
PROTOCOL_VERSIONS = ("2025-06-18", "2025-03-26", "2024-11-05")
# Stable MCP server identifier and HTTP authentication realm.
SERVER_NAME = "superdirector-render"


def _dumps(doc: Any) -> str:
    return json.dumps(doc, default=str)


def add_mcp(router: Any, path: str, table: Sequence[Verb], tenant_of: Callable[[Any], Any], host: Any,
            refusal_parts: Callable[[RenderRefusal], tuple[int, Any, Mapping[str, str]]], instructions: str,
            facts: Mapping[str, Any]) -> None:
    """Mount the endpoint at ``path``. A request is read only through its ``headers`` (by ``tenant_of``) and
    ``read()``; ``host`` is passed to every ``call`` as given, as the routes pass it."""
    from aiohttp import web  # noqa: PLC0415 - the protocol's other importers never load aiohttp

    rows = {row.name: row for row in table}
    tools = [{"name": entry["name"], "description": entry["description"], "inputSchema": entry["input"],
              "annotations": {"readOnlyHint": entry["grant"] == "read", "destructiveHint": entry["destructive"]}}
             for entry in manifest(table, facts)["verbs"]]

    def refused(refusal: RenderRefusal) -> Any:
        status, doc, headers = refusal_parts(refusal)
        return web.json_response(doc, status=status, headers=dict(headers) or None)

    def reply(ident: Any, result: Any = None, error: tuple[int, str] | None = None, status: int = 200) -> Any:
        doc = {"jsonrpc": "2.0", "id": ident}
        if error is None:
            doc["result"] = result
        else:
            doc["error"] = {"code": error[0], "message": error[1]}
        return web.json_response(doc, status=status, dumps=_dumps)

    async def tool_call(tenant: Any, params: Mapping[str, Any]) -> dict[str, Any] | None:
        row = rows.get(params.get("name"))
        if row is None:
            return None
        try:
            path_args, query_args, body = split_args(row, params.get("arguments") or {})
            answer = await row.call(host, tenant, path_args, query_args, body)
        except RenderRefusal as refusal:
            return {"content": [{"type": "text", "text": _dumps(refusal_parts(refusal)[1])}], "isError": True}
        return {"content": [{"type": "text", "text": _dumps(answer)}], "isError": False}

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
            return reply(ident, {"tools": tools})
        if method == "tools/call":
            result = await tool_call(tenant, params)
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
                                 headers={"Allow": "POST"})

    router.add_post(path, post)
    router.add_get(path, get)
