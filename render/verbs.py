"""The engine's verbs as one table of rows, and what is generated from it: the HTTP routes and the manifest.

A verb is one row, and one row is one route (later also one MCP tool and one CLI command). The rows live beside the
code they call (``service.VERBS``, ``library.routes.VERBS``); this module holds the row's shape and the generators and
imports ``protocol`` only, so it knows no engine, no dispatcher and no tenant store.

Public API:

- ``Verb(name, method, path, input, output, description, grant, state, query=(), call=None,
  destructive=False)``: ``name`` is the
  verb; ``method`` and ``path`` its route (``GET`` or ``POST``, placeholders as ``{world_id}``); ``input`` the JSON
  Schema of every argument, whichever way it travels; ``output`` the name of the answer's schema; ``description`` one
  paragraph a model reads, with ``{FACT}`` names the manifest fills in; ``grant`` what a key needs (``GRANTS``:
  ``read`` changes and starts nothing, ``write`` changes stored state, ``compute`` starts, holds or stops machine
  time); ``state`` (required, ``STATES``) what it does to state: ``world_write`` writes a world's records (a version,
  a branch, a tag, a group, a tombstone, a new world), ``world_read`` only reads one, ``files`` works on calls,
  sessions and uploads (file state, no world), ``none`` keeps no state of the caller's (the catalogues: ops, verbs,
  docs, library); ``world`` (a property, in the manifest beside ``state``) says its subject is one world; ``query`` names the arguments a POST carries in its query string;
  ``call`` is ``async (host, tenant, path_args, query_args, body) -> answer``, the one binding to the code;
  ``destructive`` says the verb removes what a caller kept (``world_delete``), so a client can mark it from the table.
- ``arguments(required=(), **properties) -> dict``: an ``input`` schema, for the rows to write theirs with.
- ``build_verbs(groups) -> tuple[Verb, ...]``: the groups joined in order; ``ValueError`` on a repeated name, a
  repeated ``(method, path)``, a method that is neither GET nor POST, an unknown grant or state, a world write
  that only reads or a world read that writes (by its grant), a path placeholder that is
  not a required ``input`` property, or a ``query`` name that is not an ``input`` property.
- ``add_verb_routes(router, table, tenant_of, host, refusal_parts)``: one route per row.
- ``split_args(row, flat) -> (path_args, query_args, body)``: one flat object of arguments, as an MCP tool or a CLI
  command sends them, split the way the row's route takes them.
- ``manifest(table, facts) -> dict``: ``{contract, verbs: [...], facts}``, a pure function of the rows and the
  constants. ``python -m execution.video.render.verbs`` prints it: the committed ``VERBS.json``.

How arguments travel:

- A path placeholder is the argument of the same name, always a string. Every other argument of a GET, and each name
  in ``query`` on a POST, is a query parameter. Path, query and body reach ``call`` as three separate values, never
  merged. ``query_args`` is the whole query as a plain dict of strings, unknown names included, so a handler that
  refuses an unknown name still sees it.
- A POST row reads a body only when its ``input`` has a property that is neither a path placeholder nor in ``query``.
  A row that reads none ignores whatever is sent. A row that reads one parses it as JSON: an empty or non-JSON body is
  ``BAD_REQUEST`` "the body is not JSON", and a body that is not an object goes to ``call`` unchanged.
- From a flat object, a path or query value becomes a string by one rule: ``true`` is ``"1"``, ``false`` and ``null``
  are left out, a number is its decimal text, a list is comma-joined.

The handler is the only validator: nothing here checks an argument against ``input``, which is what a client is told.
A refusal has one rendering, ``refusal_parts(refusal) -> (status, body, headers)``, passed in by the engine's face.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any, Awaitable, Callable, Iterable, Mapping, Sequence

from .protocol import CONTRACT, RenderRefusal
from .token_budget import compact_dumps

METHODS = ("GET", "POST")
GRANTS = ("read", "write", "compute")
#: What a verb does to state (``Verb.state``), the verbs' half of the one state model (``ops.STATES`` is the ops').
WORLD_WRITE, WORLD_READ, FILES, NONE = "world_write", "world_read", "files", "none"
STATES = (WORLD_WRITE, WORLD_READ, FILES, NONE)
#: What each verb state means, as the worlds skill's state section shows it (``docs/index/build_index.py``).
STATE_NOTES = {
    WORLD_WRITE: "Writes a world's records: a version, a new world, a branch, a tag, a group, a tombstone.",
    WORLD_READ: "Reads a world and changes nothing in it (a render diff runs machines on two of its versions).",
    FILES: "Works on calls, sessions and uploads: file state with no world, except what a session on a world commits.",
    NONE: "Keeps nothing of the caller's: the engine's own catalogues of ops, verbs, docs and library.",
}
_PLACEHOLDER = re.compile(r"\{(\w+)\}")
_FACT = re.compile(r"\{([A-Z][A-Z0-9_]*)\}")

Call = Callable[[Any, Any, dict, dict, Any], Awaitable[Any]]


@dataclass(frozen=True)
class Verb:
    name: str
    method: str
    path: str
    input: Mapping[str, Any]
    output: str
    description: str
    grant: str
    state: str
    query: tuple[str, ...] = ()
    call: Call | None = None
    destructive: bool = False

    @property
    def world(self) -> bool:
        """Its subject is one world: computed from ``state``, never declared beside it."""
        return self.state in (WORLD_WRITE, WORLD_READ)

    @property
    def path_names(self) -> tuple[str, ...]:
        """The path's placeholders, in order."""
        return tuple(_PLACEHOLDER.findall(self.path))

    @property
    def reads_body(self) -> bool:
        """A POST whose ``input`` has a property that travels neither in the path nor in the query."""
        elsewhere = {*self.path_names, *self.query}
        return self.method == "POST" and any(name not in elsewhere for name in self.input.get("properties") or {})


def arguments(required: Sequence[str] = (), **properties: Mapping[str, Any]) -> dict[str, Any]:
    """An ``input``: a JSON Schema object of these properties, ``required`` naming the ones that must be sent."""
    return {"type": "object", "properties": properties, "required": list(required)}


def build_verbs(groups: Iterable[Sequence[Verb]]) -> tuple[Verb, ...]:
    """The groups' rows in order, each checked against the others and against its own ``input``."""
    table: list[Verb] = []
    names: set[str] = set()
    routes: set[tuple[str, str]] = set()
    for group in groups:
        for row in group:
            if row.name in names:
                raise ValueError(f"two verbs are named {row.name}")
            if row.method not in METHODS:
                raise ValueError(f"{row.name}: the method is GET or POST, not {row.method}")
            if (row.method, row.path) in routes:
                raise ValueError(f"{row.name}: {row.method} {row.path} is another verb's route")
            if row.grant not in GRANTS:
                raise ValueError(f"{row.name}: the grant is one of {', '.join(GRANTS)}, not {row.grant}")
            if row.state not in STATES:
                raise ValueError(f"{row.name}: the state is one of {', '.join(STATES)}, not {row.state}")
            if (row.state, row.grant) in ((WORLD_WRITE, "read"), (WORLD_READ, "write")):
                raise ValueError(f"{row.name}: a {row.state} verb's grant cannot be {row.grant}")
            properties, required = row.input.get("properties") or {}, row.input.get("required") or ()
            for name in row.path_names:
                if name not in properties or name not in required:
                    raise ValueError(f"{row.name}: the path names {name}, which is not a required input property")
            for name in row.query:
                if name not in properties:
                    raise ValueError(f"{row.name}: the query names {name}, which is not an input property")
            names.add(row.name)
            routes.add((row.method, row.path))
            table.append(row)
    return tuple(table)


async def _body(request: Any) -> Any:
    try:
        return json.loads(await request.read())
    except ValueError:
        raise RenderRefusal("BAD_REQUEST", "the body is not JSON") from None


def add_verb_routes(router: Any, table: Sequence[Verb], tenant_of: Callable[[Any], Any], host: Any,
                    refusal_parts: Callable[[RenderRefusal], tuple[int, Any, Mapping[str, str]]]) -> None:
    """One route per row, on ``router.add_get`` and ``router.add_post`` only. A request is read only through its
    ``headers`` (by ``tenant_of``, which answers the tenant or raises the key refusal), ``query``, ``match_info`` and
    ``read()``. ``host`` is passed to every ``call`` as given, so a host that is looked up per request stays one."""
    from aiohttp import web  # noqa: PLC0415 - the protocol's other importers never load aiohttp

    def handler_of(row: Verb) -> Any:
        call = row.call
        if call is None:
            raise ValueError(f"{row.name} has no call, so it cannot be a route")

        async def handler(request: Any) -> Any:
            try:
                tenant = tenant_of(request)
                path_args = {name: request.match_info[name] for name in row.path_names}
                body = await _body(request) if row.reads_body else None
                answer = await call(host, tenant, path_args, dict(request.query), body)
            except RenderRefusal as refusal:
                status, doc, headers = refusal_parts(refusal)
                return web.json_response(doc, status=status, headers=dict(headers) or None, dumps=compact_dumps)
            return web.json_response(answer, dumps=compact_dumps)
        return handler

    for row in table:
        (router.add_get if row.method == "GET" else router.add_post)(row.path, handler_of(row))


def _text(value: Any) -> str | None:
    """A path or query value as its string; None for one that is left out."""
    if value is None or value is False:
        return None
    if value is True:
        return "1"
    if isinstance(value, str):
        return value
    if isinstance(value, (list, tuple)):
        return ",".join(text for text in (_text(item) for item in value) if text is not None)
    if isinstance(value, (int, float)):
        return json.dumps(value)
    return json.dumps(value, separators=(",", ":"), sort_keys=True)


def split_args(row: Verb, flat: Any) -> tuple[dict[str, str], dict[str, str], Any]:
    """``flat`` split by the row: the path names, then the query names (every other name on a GET, the row's
    ``query`` on a POST), and the rest as the body, which is None for a row that reads none. A path name with no value
    is refused, since no route can be named without it; nothing else is checked."""
    if not isinstance(flat, Mapping):
        raise RenderRefusal("BAD_REQUEST", f"{row.name} takes its arguments as one JSON object")
    path_args: dict[str, str] = {}
    for name in row.path_names:
        text = _text(flat.get(name))
        if not text:
            raise RenderRefusal("BAD_REQUEST", f"{row.name} takes {name}")
        path_args[name] = text
    rest = {name: value for name, value in flat.items() if name not in path_args}
    in_query = set(rest) if row.method == "GET" else set(row.query)
    query_args = {name: text for name in rest if name in in_query and (text := _text(rest[name])) is not None}
    body = {name: value for name, value in rest.items() if name not in in_query} if row.reads_body else None
    return path_args, query_args, body


def _filled(description: str, facts: Mapping[str, Any]) -> str:
    def fact(match: Any) -> str:
        if match.group(1) not in facts:
            raise ValueError(f"a description names {{{match.group(1)}}}, which is not one of the facts")
        return str(facts[match.group(1)])
    return _FACT.sub(fact, description)


def manifest(table: Sequence[Verb], facts: Mapping[str, Any]) -> dict[str, Any]:
    """What a client is told: every row without its ``call``, its description with the ``{FACT}`` names filled in,
    and the facts themselves. It depends on nothing else, so it is the same for every key and every op table."""
    return {"contract": CONTRACT,
            "verbs": [{"name": row.name, "method": row.method, "path": row.path, "query": list(row.query),
                       "input": row.input, "output": row.output, "description": _filled(row.description, facts),
                       "grant": row.grant, "state": row.state, "world": row.world, "destructive": row.destructive}
                      for row in table],
            "facts": dict(facts)}


def manifest_text(table: Sequence[Verb], facts: Mapping[str, Any]) -> str:
    """The manifest as the committed file holds it: sorted keys, two spaces, one final newline."""
    return json.dumps(manifest(table, facts), sort_keys=True, indent=2) + "\n"


def main() -> None:
    import sys  # noqa: PLC0415

    from . import service  # noqa: PLC0415 - the rows live beside the engine's code, which imports this module

    sys.stdout.write(manifest_text(service.table(), service.FACTS))


if __name__ == "__main__":
    main()
