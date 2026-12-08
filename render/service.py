"""Superdirector Render Box: the ``Engine`` object and the ``/render/*`` routes that wrap it.

A tenant key is the only credential: ``Authorization: Bearer <key>`` on every ``/render/*`` route, looked up by its
sha256 in ``RENDER_TENANTS``. Nothing else is read from a request: no query parameter decides admission, and no route
takes a capability. HTTP routes and in-process callers share the same ``Engine`` methods.

A tenant key may use multiple scopes. A call or session belongs to the tenant and the scope it
was started in (``upload_scope``: the body's ``scope``, absent ``default``; a session call's, its session's). Every read
or act on one by id or tag (get, wait, cancel, tag cancel, list, session get, call and close) names that scope (the
query's ``scope``) and finds only that tenant's calls and sessions in it: one of another scope is ``CALL_NOT_FOUND`` or
``SESSION_NOT_FOUND`` with the same text as another tenant's or an unknown id. The scope is read before the id, so
an invalid one is the same ``BAD_REQUEST`` for a real id and an unknown one. Idempotency keys are kept per tenant and
scope (``Dispatcher._call_key``), so a key reused in another scope tells nothing of the first.

Inputs. A call, session, session call or world call names a link into the engine's own storage (its staging, its
worlds, any container of its account, signed or not) only when it is the caller's own upload or output in the caller's
scope (``staging.foreign``, the rule of ``protocol.own_staging``); any other such link is refused when the call or
session is started, before any worker runs, as ``INPUT_UNREADABLE`` with the text of an absent or foreign file
(``world.unreadable``), so no answer tells another workspace's file exists. Library files are named by ``ref``.

Public API:

- ``Engine(dispatcher, staging, tenants, *, images, kept=None, mode="live", library=None, worlds=None, host=None,
  unavailable=None)``: ``staging``
  is the hosted ``staging.Staging`` or a local engine's ``local.LocalStaging``; ``tenants`` is ``parse_tenants``'s
  ``{sha256(key): Tenant}``; ``images`` the current ``{image name: id}``; ``kept`` the earlier ids a caller may still
  pin (``{image name: [ids]}``); ``library`` the render library (``library.store.Library``; none is an empty one),
  read through ``engine.library`` (``library.routes.LibraryFace``); ``worlds`` the world store (``world.Worlds``; with
  none, a world route is ``RENDER_NOT_CONFIGURED``); ``host`` the machines' facts, ``{adapter, vcpu, gib, arch,
  machines, shm_mib, isolation, note}``, which ``health()`` and the ops listing carry as ``host``; ``unavailable``
  ``{op: reason}`` for the rows this host cannot run (a local engine's browser rows under a small ``/dev/shm``), listed
  ``available: false`` with ``unavailable: reason`` and refused ``OP_NOT_ALLOWED`` with that reason. Methods: ``tenant(key)``, ``tenant_named(name)``, ``ops()``, ``submit(tenant, body)``,
  ``await view(tenant, call_id, *, scope)``, ``await wait(tenant, call_id, seconds, *, scope)``, ``await
  cancel(tenant, call_id, *, scope)``, ``await cancel_tag(tenant, tag, *, scope)``, ``list(tenant, tag, open_only, *,
  scope)``, ``await uploads(tenant, files, scope=None)``,
  ``can_start(tenant, priority, op)``, ``prepare_worker(tenant, op, tag, image_id)``, ``open_session(tenant, body)``,
  ``session(tenant, session_id, *, scope)``, ``session_call(tenant, session_id, body, *, scope)``, ``await
  close_session(tenant, session_id, *, scope)``, ``sessions(tenant, tag, *, scope)``,
  ``await world_create(tenant, body)``, ``await world_change(tenant, world_id, body)``, ``await world_files(tenant,
  world_id, *, scope, version, prefix)``, ``await world_file(tenant, world_id, *, scope, version, path)``,
  ``await world_version(tenant, world_id, version, scope)``, ``await world_history(tenant, world_id, scope)``,
  ``world_call(tenant, world_id, body)``, ``await world_events(tenant, world_id, *, scope, since, wait_s)``,
  ``await world_delete(tenant, world_id, body)``, ``await world_export(tenant, world_id, body)``, ``await
  world_import(tenant, body)``, ``health()``. Each raises ``RenderRefusal`` (a ``CapacityRefusal`` or ``BusyRefusal`` with its retry time).
- ``VERBS``: the engine's own verbs, one row each (``verbs.Verb``); ``table()`` joins them with the render
  library's five (``library/routes.py``: search, collections, ls, get, resolve; any tenant key, unmetered).
  ``FACTS``: the constants a row's description quotes.
- ``add_routes(router, engine)``: one HTTP route per row of ``table()`` (``verbs.add_verb_routes``), the table
  below, and the engine's MCP endpoint ``/render/mcp`` (``mcp.add_mcp``: one tool per row, ``INSTRUCTIONS`` its
  instructions); no route or tool is written by hand. ``refusal_response`` is the aiohttp answer of ``refusal_parts(refusal) ->
  (status, body, headers)``, a refusal's one rendering; ``seconds_query`` reads a wait's ``seconds``.

A call's input may name a library file, ``{name, ref}`` or ``{name, ref, sha256}``. ``submit`` looks the key up first,
so a known key reattaches without resolving again (the request hash covers the refs and pins as sent); a new call's
refs resolve against the current catalogue version, each a link lasting the call's wall plus 10 minutes, and the
record keeps one ``library`` row per library input (also a link input whose sha256 the catalogue holds, ``via:
hash``). Each attempt signs those inputs again by the frozen hashes (``Dispatcher``).

A call or a session open may load a world: ``world: {id, version?}`` (a session's also ``scene?``), read in the
body's ``scope``. The version's files join the inputs under their paths, so params name them like any input, and a
session's live scene leads them (``protocol.scene_first``). ``version`` absent is the head when the body is accepted;
the record names the version read. The request hash covers ``world`` as sent and never its files, and a resend of an
accepted key that names the same world takes the files that request froze, so it reattaches without reading the
store even after the head moved. The dispatcher signs the world's files by their hashes each time it stages them.
A session opened on the head (no ``version``) is the world's one writing session, a second refused ``WORLD_HELD``;
after each of its execs the engine saves the scene into the world itself (``dispatcher`` module docstring, Worlds in
sessions). The file operation routes are unchanged by it: a change always lands, and a writer it overtook detaches.

A world write (``world_create``, ``world_change``) or an import names a file or a bundle by a link the world store
copies itself. The store decides which links it copies for the caller (``world.WorldStore.source``, the rule a call's
copies follow too): a link into the engine's own storage only when it is this tenant's own staging in the request's
scope (an upload slot's ``url``, an output, an export), which it signs again for that copy, so a file put to an upload
slot can go straight into a world; any other link only as a public https name.

``world_delete`` is refused ``WORLD_HELD`` while ``Dispatcher.world_users`` finds an open session on the world or an
unsettled call that loaded it, naming them; otherwise it writes the world's tombstone (``world.Worlds.delete``) and
the sweep removes the rest later. ``world_export`` lays the bundle out in staging
(``out/<tenant>/<scope>/export/<bundle id>.rwb``, ``protocol.output_blob``, gone within a day like every staging file)
from store links (``staging.compose``), and answers a read link; ``world_import`` reads one by link
(``world.Worlds.import_bundle``), so only within the export's own scope on this engine.

Routes, each generated from the row its verb names (every answer is JSON; a refusal is ``{error: {code, message},
retry_after_s?}``; a route with no body below reads none, whatever is sent):

| Verb | Route | What it does |
| --- | --- | --- |
| ``ops_list`` | ``GET /render/ops`` | The public fields of each offered row (``ops.OFFERED_OPS``: every op on the one class). |
| ``upload_slots`` | ``POST /render/uploads`` | ``{scope?, files: [{name, sha256, bytes}]}`` -> ``{uploads: [...]}``: signed PUTs into staging, kept under the scope (a call or session names an upload only from its own ``scope``). |
| ``call_start`` | ``POST /render/calls`` | ``render.call.v2`` -> ``render.result.v2``. |
| ``call_list`` | ``GET /render/calls?tag=T[&open=1][&scope=]`` | ``{calls: [...]}``, the tenant's calls in the scope with that tag. |
| ``call_get`` | ``GET /render/calls/{id}?scope=`` | The record, links fresh. |
| ``call_wait`` | ``POST /render/calls/{id}/wait?seconds=&scope=`` | Holds up to 180 s, answers the record. |
| ``call_cancel`` | ``POST /render/calls/{id}/cancel?scope=`` | Cancels an open call; deletes a settled call's held worker. |
| ``tag_cancel`` | ``POST /render/cancel?scope=`` | ``{tag}`` -> ``{calls_cancelled, workers_deleted, batch_jobs, sessions_closed}``, in the scope. |
| ``session_open`` | ``POST /render/sessions`` | ``render.session_open.v1`` -> ``render.session.v1``. |
| ``session_list`` | ``GET /render/sessions?tag=T&scope=`` | ``{sessions: [...]}`` opened in the scope. |
| ``session_get`` | ``GET /render/sessions/{id}?scope=`` | The session record. |
| ``session_call`` | ``POST /render/sessions/{id}/calls?scope=&wait_s=`` | ``render.session_call.v1`` -> ``render.result.v2``. |
| ``session_close`` | ``POST /render/sessions/{id}/close?scope=`` | Ends the session; answers its record. |
| ``world_create`` | ``POST /render/worlds`` | ``{scope?, actor?, files: [{path, url, sha256, bytes}, {path, content_base64} or {path, content}]}`` or ``{scope?, fork: {world, version}}`` -> the new world's version 0; ``content`` is text, written as UTF-8. |
| ``world_history`` | ``GET /render/worlds/{id}?scope=`` | ``{world, head, versions: [...]}``, each with ``actor`` and ``by``. |
| ``world_files`` | ``GET /render/worlds/{id}/files?scope=&version=&prefix=`` | ``{world, version, files: [{path, sha256, bytes}]}`` (``version`` a number or ``head``, the default). |
| ``world_files`` | ``GET /render/worlds/{id}/files?scope=&version=&path=`` | ``{world, version, path, sha256, bytes, url}``, a read link for an hour. |
| ``world_change`` | ``POST /render/worlds/{id}/files`` | ``{scope?, if_version?, actor?, write?, move?: [{from, to}], delete?: [path]}`` -> the next version's record. |
| ``world_call`` | ``POST /render/worlds/{id}/calls`` | ``{scope?, if_version?, ...render.session_call.v1}`` -> ``render.result.v2``: the call runs on the world's writer in turn (``dispatcher`` module docstring, Turns). |
| ``world_events`` | ``GET /render/worlds/{id}/events?scope=&since=&wait_s=`` | ``{world, head, since, events, more, present, waited}``: the versions after ``since`` and who is on the world; waits only beside an open session. |
| ``world_version`` | ``GET /render/worlds/{id}/versions/{n or head}?scope=`` | The whole version, each file with a read link for an hour: the download. |
| ``world_delete`` | ``POST /render/worlds/{id}/delete`` | ``{scope?, if_version?, actor?}`` -> ``render.world_deleted.v1`` ``{world, deleted, head, versions, at, actor, already}``. |
| ``world_export`` | ``POST /render/worlds/{id}/export`` | ``{scope?, versions?: all, head or {from, to}}`` -> ``{world, bundle, content, versions, files, bytes, url, expires_at}``. |
| ``world_import`` | ``POST /render/worlds/import`` | ``{scope?, actor?, bundle: {url, bytes}}`` -> the new world's head, with ``imported: {bundle, source_world, versions, already}``. |
| ``verb_list`` | ``GET /render/verbs`` | The manifest: ``{contract, verbs: [{name, method, path, query, input, output, description, grant, world}], facts}``, the same for every key (``VERBS.json``). |
"""
from __future__ import annotations

import asyncio
import math
from typing import Any, Mapping, Sequence

from dataclasses import replace as dc_replace

from .dispatcher import WAIT_MAX_S, BusyRefusal, CapacityRefusal, Dispatcher
from .guides import VERBS as GUIDE_VERBS
from .library.catalogue import LibraryRefusal
from .library.resolve import resolve_inputs
from .library.routes import VERBS as LIBRARY_VERBS
from .library.routes import LibraryFace
from .library.store import Library
from .mcp import add_mcp
from .protocol import (CALL_SCHEMA, CONTRACT, LIBRARY_REF_MAX, MAX_ITEMS, PRIORITIES, RESULT_SCHEMA,
                       SESSION_CALL_SCHEMA, SESSION_OPEN_SCHEMA, SESSION_SCHEMA, TAG_RE, WORLD_MAX_FILES, Input,
                       RenderCall, RenderRefusal, RenderResult, SessionRecord, Tenant, WorldLoad, key_sha256,
                       request_sha256, sent_world, validate_call, validate_session_call, validate_session_open)
from .verbs import Verb, add_verb_routes, arguments, build_verbs, manifest
from .world import KIND as WORLD_VERSION_SCHEMA
from .world import StoreError, Worlds, unreadable, version_number
from .protocol import output_blob, upload_scope

#: A library input's link outlives the call's wall by this margin.
LIBRARY_LINK_MARGIN_S = 600
#: How long a staging link signed again for a world's copy lasts, and an export's read link.
WORLD_LINK_S = 3600
#: The HTTP status of each way a library ref is refused at acceptance.
LIBRARY_REF_STATUS = {"LIBRARY_ADDRESS_INVALID": 400, "LIBRARY_NOT_FOUND": 404, "LIBRARY_REF_CHANGED": 409,
                      "LIBRARY_TAKEN_DOWN": 410}


class Engine:
    def __init__(self, dispatcher: Dispatcher, staging: Any, tenants: Mapping[str, Tenant], *,
                 images: Mapping[str, str], kept: Mapping[str, Sequence[str]] | None = None, mode: str = "live",
                 library: Library | None = None, worlds: Worlds | None = None, host: Mapping[str, Any] | None = None,
                 unavailable: Mapping[str, str] | None = None) -> None:
        self.dispatcher, self.staging, self.mode, self.worlds = dispatcher, staging, mode, worlds
        self.host, self.unavailable = (dict(host) if host is not None else None), dict(unavailable or {})
        #: A local engine's staging says which links it issued (``local.LocalStaging.issued``), so the input and slot
        #: checks take them; the hosted staging's links are https links on its own host and it has none.
        self.issued = getattr(staging, "issued", None)
        self.library = LibraryFace(library if library is not None else Library.empty())
        self.tenants = dict(tenants)
        self.by_name = {t.name: t for t in self.tenants.values()}
        self.images = dict(images)
        self.held_images = {name: [image_id, *[i for i in (kept or {}).get(name) or () if i != image_id]]
                            for name, image_id in self.images.items()}
        for name, ids in (kept or {}).items():
            self.held_images.setdefault(name, list(ids))

    # -- who is calling ---------------------------------------------------------------------------------------

    def tenant(self, key: str | None) -> Tenant:
        tenant = self.tenants.get(key_sha256(key)) if isinstance(key, str) and key else None
        if tenant is None:
            raise RenderRefusal("RENDER_KEY_REQUIRED", "a render route takes Authorization: Bearer <tenant key>", 401)
        return tenant

    def tenant_named(self, name: str) -> Tenant:
        tenant = self.by_name.get(name)
        if tenant is None:
            raise RenderRefusal("RENDER_NOT_CONFIGURED", f"this engine holds no key for tenant {name}", 503)
        return tenant

    def _own(self, tenant: Tenant, call_id: str, scope: Any) -> None:
        """A call of another tenant, or of this tenant in another scope (the caller's ``scope``, absent the default:
        ``upload_scope``), is not found, with the same text as an unknown id, so nothing about it leaks."""
        want = (tenant.name, upload_scope(scope))   # the scope first: an invalid one answers alike for every id
        if self.dispatcher.owner(call_id) != want:
            raise RenderRefusal("CALL_NOT_FOUND", f"no render call {call_id}", 404)

    def _own_session(self, tenant: Tenant, session_id: str, scope: Any) -> SessionRecord:
        """The session's record, when it is this tenant's in the caller's scope; else not found, as ``_own``."""
        want = (tenant.name, upload_scope(scope))   # the scope first, as ``_own``
        record = self.dispatcher.session(session_id)
        if self.dispatcher.session_owner(session_id) != want:
            raise RenderRefusal("SESSION_NOT_FOUND", f"no render session {session_id}", 404)
        return record

    def _own_links(self, tenant: Tenant, inputs: Sequence[Input], scope: Any) -> None:
        """Each input a caller names that links into the engine's own storage is its own upload or output in ``scope``
        (``staging.foreign``); any other is refused here, before anything runs, as an absent file is
        (``world.unreadable``). A library ref and a world's file carry no link yet, and the engine signs them itself."""
        for i in inputs:
            if self.staging.foreign(i.url, tenant.name, scope):
                raise unreadable(i.name)

    # -- calls ------------------------------------------------------------------------------------------------

    @property
    def offered(self) -> dict[str, Any]:
        """The rows a caller may name: the dispatcher routes every row it holds (an internal join row among them),
        but a call, a session or the listing sees only an offered one, so a kept Batch GPU row is never callable."""
        return {name: spec for name, spec in self.dispatcher.ops.items() if getattr(spec, "offered", True)}

    def ops(self, tenant: Tenant | None = None) -> list[dict[str, Any]]:
        rows = []
        for spec in self.offered.values():
            if tenant is not None and not tenant.allows(spec.name):
                continue
            why = self.unavailable.get(spec.name)
            keys = getattr(self.dispatcher.tiers.get(spec.tier), "rate_keys", None)
            rows.append({**spec.public(), **(keys(spec.name) if keys is not None else {}), "slot_count": spec.slot_count,
                         "available": spec.tier in self.dispatcher.tiers and why is None,
                         **({"unavailable": why} if why is not None else {})})
        return rows

    def _runnable(self, op: Any) -> None:
        why = self.unavailable.get(op) if isinstance(op, str) else None
        if why is not None:
            raise RenderRefusal("OP_NOT_ALLOWED", f"{op}: {why}", 503)

    def submit(self, tenant: Tenant, body: Any, *, loaded: Any = None) -> RenderResult:
        self._runnable(body.get("op") if isinstance(body, dict) else None)
        world, files = loaded or self._world(tenant, body, self.dispatcher.accepted, session=False)
        call = validate_call(body, self.offered, tenant, staging_host=self.staging.host,
                             images=self.held_images, world=world, world_inputs=files, issued=self.issued)
        if isinstance(call, RenderRefusal):
            raise call
        self._own_links(tenant, call.inputs, call.scope)
        rsha = request_sha256(call.request_json())   # an unnamed wall hashes as the ceiling (protocol)
        named = any(i.ref is not None for i in call.inputs)
        if named:
            known = self.dispatcher.known(tenant.name, call.scope, call.idempotency_key, rsha)
            if known is not None:
                return self.dispatcher.record(known)
        call, rows = self._resolve(call, named)
        return self.dispatcher.record(self.dispatcher.submit(tenant, call, rsha=rsha, library=rows))

    def _resolve(self, call: RenderCall, named: bool) -> tuple[RenderCall, list[dict[str, Any]]]:
        """The call with its library refs replaced by links, and its library rows (a ref's, or a link's whose sha256
        the catalogue holds). Every refused ref is named in the one refusal."""
        index = self.library.current(needed=named)
        if index is None:
            return call, []
        res = resolve_inputs([i.to_json() for i in call.inputs], index, self.library.library.sign,
                             ttl_s=call.wall_s + LIBRARY_LINK_MARGIN_S)
        if res.refusals:
            first = res.refusals[0]["code"]
            raise LibraryRefusal(first, "; ".join(f"{r['ref']}: {r['code']}" for r in res.refusals)[:1000],
                                 LIBRARY_REF_STATUS.get(first, 400))
        if not named:
            return call, res.library
        inputs = tuple(Input(i["name"], i["url"], i["sha256"], i["bytes"]) for i in res.inputs)
        if len({i.name for i in inputs}) != len(inputs):
            raise RenderRefusal("BAD_REQUEST", "a library file's companion has the name of another input")
        return dc_replace(call, inputs=inputs), res.library

    async def view(self, tenant: Tenant, call_id: str, *, scope: Any) -> RenderResult:
        self._own(tenant, call_id, scope)
        return await self.dispatcher.view(call_id)

    async def wait(self, tenant: Tenant, call_id: str, seconds: float = WAIT_MAX_S, *, scope: Any) -> RenderResult:
        self._own(tenant, call_id, scope)
        return await self.dispatcher.wait(call_id, seconds)

    async def cancel(self, tenant: Tenant, call_id: str, *, scope: Any) -> RenderResult:
        self._own(tenant, call_id, scope)
        return await self.dispatcher.cancel(call_id)

    async def cancel_tag(self, tenant: Tenant, tag: Any, *, scope: Any) -> dict[str, Any]:
        if not isinstance(tag, str) or not TAG_RE.fullmatch(tag):
            raise RenderRefusal("BAD_REQUEST", "tag is 1-63 of [A-Za-z0-9_.-]")
        return await self.dispatcher.cancel_tag(tenant.name, upload_scope(scope), tag)

    def list(self, tenant: Tenant, tag: str | None, open_only: bool = False, *, scope: Any) -> list[RenderResult]:
        if tag is not None and not TAG_RE.fullmatch(tag):
            raise RenderRefusal("BAD_REQUEST", "tag is 1-63 of [A-Za-z0-9_.-]")
        return self.dispatcher.list(tenant.name, upload_scope(scope), tag, open_only)

    async def uploads(self, tenant: Tenant, files: Any, scope: Any = None) -> list[dict[str, Any]]:
        return await self.staging.upload_slots(tenant.name, files, scope=scope)

    def prepare_worker(self, tenant: Tenant, op: str, *, tag: str | None, image_id: str | None = None) -> str | None:
        """Start making the warm worker the tenant's next ``op`` call under ``tag`` will take (``Dispatcher.prepare_worker``)."""
        if not tenant.allows(op) or op not in self.offered:
            raise RenderRefusal("OP_NOT_ALLOWED", f"this key may not call {op}", 403)
        return self.dispatcher.prepare_worker(tenant, op, tag=tag, image_id=image_id)

    def can_start(self, tenant: Tenant, priority: str, op: str) -> None:
        if priority not in tenant.priorities:
            raise RenderRefusal("OP_NOT_ALLOWED", f"this key may use priority {', '.join(tenant.priorities)}", 403)
        if not tenant.allows(op) or op not in self.offered:
            raise RenderRefusal("OP_NOT_ALLOWED", f"this key may not call {op}", 403)
        self.dispatcher.can_start(tenant, priority, op)

    # -- sessions ---------------------------------------------------------------------------------------------

    def open_session(self, tenant: Tenant, body: Any, *, loaded: Any = None) -> SessionRecord:
        world, files = loaded or self._world(tenant, body, self.dispatcher.accepted_session, session=True)
        request = validate_session_open(body, self.offered, tenant, images=self.held_images, world=world,
                                        world_inputs=files, issued=self.issued)
        if isinstance(request, RenderRefusal):
            raise request
        self._own_links(tenant, request.inputs, request.scope)
        return self.dispatcher.session(self.dispatcher.open_session(tenant, request))

    def session(self, tenant: Tenant, session_id: str, *, scope: Any) -> SessionRecord:
        return self._own_session(tenant, session_id, scope)

    def sessions(self, tenant: Tenant, tag: str | None = None, *, scope: Any) -> list[SessionRecord]:
        return self.dispatcher.sessions(tenant.name, upload_scope(scope), tag)

    def session_call(self, tenant: Tenant, session_id: str, body: Any, *, scope: Any) -> RenderResult:
        record = self._own_session(tenant, session_id, scope)
        call = validate_session_call(body, self.offered, tenant, record, staging_host=self.staging.host,
                                     issued=self.issued, world_paths=self.dispatcher.session_world_paths(record))
        if isinstance(call, RenderRefusal):
            raise call
        self._own_links(tenant, call.inputs, scope)   # the session's scope, which ``_own_session`` matched
        return self.dispatcher.record(self.dispatcher.session_call(tenant, session_id, call))

    async def close_session(self, tenant: Tenant, session_id: str, *, scope: Any) -> SessionRecord:
        self._own_session(tenant, session_id, scope)
        return await self.dispatcher.close_session(session_id)

    # -- worlds -----------------------------------------------------------------------------------------------

    def _world_store(self) -> Worlds:
        if self.worlds is None:
            raise RenderRefusal("RENDER_NOT_CONFIGURED", "this engine keeps no worlds", 503)
        return self.worlds

    async def load(self, tenant: Tenant, body: Any, *, session: bool) -> Any:
        """``_world`` off the loop, for the routes: the store read (one listing and one read) never holds every other
        caller. The answer goes to ``submit`` or ``open_session`` as ``loaded``."""
        accepted = self.dispatcher.accepted_session if session else self.dispatcher.accepted
        if not isinstance(body, dict) or "world" not in body:
            return None
        return await asyncio.get_running_loop().run_in_executor(
            None, lambda: self._world(tenant, body, accepted, session=session))

    def _world(self, tenant: Tenant, body: Any, accepted: Any, *,
               session: bool) -> tuple[WorldLoad | None, tuple[Input, ...]]:
        """The world version a call or session body loads, and its files as inputs in path order; None and none for a
        body that names no world. A resend under an accepted key (``accepted``, the dispatcher's lookup) naming the
        same world takes the version and files that request froze; any other body reads the version now, the head
        when it names none."""
        if not isinstance(body, dict) or "world" not in body:
            return None, ()
        store = self._world_store()
        sent = sent_world(body["world"], session=session)
        prior = accepted(tenant.name, body.get("scope"), body.get("idempotency_key"))
        if prior is not None and prior.world is not None and prior.world.sent == sent:
            return prior.world, tuple(i for i in prior.inputs if i.name in prior.world.paths)
        record = store.record(tenant.name, body.get("scope"), sent["id"], sent["version"])
        files = tuple(Input(f["path"], "", f["sha256"], f["bytes"]) for f in record["files"])
        return WorldLoad(sent, record["version"], tuple(f.name for f in files)), files

    async def _signed(self, blobs: Mapping[str, int]) -> dict[str, tuple[str, str]]:
        """``staging.read_links`` for these blobs, ``STAGING_UNAVAILABLE`` when the staging area did not answer."""
        try:
            return await self.staging.read_links(blobs)
        except StoreError as error:
            raise RenderRefusal("STAGING_UNAVAILABLE", f"the staging area did not answer: {error}", 503) from None

    async def world_create(self, tenant: Tenant, body: Any) -> dict[str, Any]:
        """A new world from ``files``, or a fork of ``{world, version}``."""
        store = self._world_store()
        keys = set(body) - {"scope", "actor"} if isinstance(body, dict) else None
        if keys == {"files"}:
            return await store.create(tenant.name, body.get("scope"), body["files"], self.images,
                                      actor=body.get("actor"))
        fork = body.get("fork") if keys == {"fork"} else None
        if not isinstance(fork, dict) or set(fork) != {"world", "version"} or not version_number(fork["version"]):
            raise RenderRefusal("BAD_REQUEST", "the body is {scope?, actor?, files: [{path, url, sha256, bytes}, "
                                "{path, content_base64} or {path, content}]} or {scope?, actor?, fork: {world, version}}")
        return await store.fork(tenant.name, body.get("scope"), fork["world"], fork["version"], self.images,
                                actor=body.get("actor"))

    async def world_change(self, tenant: Tenant, world_id: str, body: Any) -> dict[str, Any]:
        """The world's next version from file operations: ``{scope?, if_version?, actor?, write?, move?, delete?}``."""
        store = self._world_store()
        if not isinstance(body, dict) or not set(body) <= {"scope", "if_version", "actor", "write", "move", "delete"}:
            raise RenderRefusal("BAD_REQUEST", "the body is {scope?, if_version?, actor?, write?: [{path, url, sha256, "
                                "bytes}, {path, content_base64} or {path, content}], move?: [{from, to}], "
                                "delete?: [path]}")
        head = await store.change(tenant.name, body.get("scope"), world_id,
                                  write=body.get("write"), move=body.get("move"), delete=body.get("delete"),
                                  if_version=body.get("if_version"),
                                  images=self.images, actor=body.get("actor"))
        self.dispatcher.note_world_head(tenant.name, body.get("scope"), world_id, head.get("files") or ())
        return head

    async def world_files(self, tenant: Tenant, world_id: str, *, scope: Any, version: Any,
                          prefix: Any = "") -> dict[str, Any]:
        """The version's files under ``prefix``, without links (``version``: a number, ``head`` or None)."""
        return await self._world_store().files(tenant.name, scope, world_id, _version_arg(version), prefix)

    async def world_file(self, tenant: Tenant, world_id: str, *, scope: Any, version: Any, path: Any) -> dict[str, Any]:
        """One file of the version with a read link lasting an hour."""
        return await self._world_store().file(tenant.name, scope, world_id, _version_arg(version), path)

    async def world_version(self, tenant: Tenant, world_id: str, version: Any, scope: Any) -> dict[str, Any]:
        """The whole version with links: the download of any version. ``version`` is a number or ``head``."""
        return await self._world_store().version(tenant.name, scope, world_id, _version_arg(version))

    async def world_history(self, tenant: Tenant, world_id: str, scope: Any) -> dict[str, Any]:
        return await self._world_store().history(tenant.name, scope, world_id)

    async def world_events(self, tenant: Tenant, world_id: str, *, scope: Any, since: Any,
                           wait_s: float) -> dict[str, Any]:
        """The change feed: the versions after ``since`` (a number, or ``head``/absent for the head now) and who is on
        the world (``present``). With nothing new it holds up to ``wait_s`` only while a session of this tenant and
        scope is open on the world in this process, and answers as soon as a version lands or the writer opens, ends or
        detaches; with none open it answers at once, ``waited: false``. The head is read once more when a wait ends."""
        store = self._world_store()
        event = store.watch(tenant.name, scope, world_id)   # before the first read, so no version lands unseen
        try:
            answer = await store.events(tenant.name, scope, world_id, _version_arg(since))
            waited = not answer["events"] and wait_s > 0 and self.dispatcher.world_open(tenant.name, scope, world_id)
            if waited:
                try:
                    await asyncio.wait_for(event.wait(), wait_s)
                except asyncio.TimeoutError:
                    pass
                answer = await store.events(tenant.name, scope, world_id, answer["since"])
        finally:
            store.unwatch(tenant.name, scope, world_id, event)
        return {**answer, "present": self.dispatcher.world_presence(tenant.name, scope, world_id), "waited": waited}

    async def world_delete(self, tenant: Tenant, world_id: str, body: Any) -> dict[str, Any]:
        """Delete the world (``world.Worlds.delete``) unless someone holds it here: ``WORLD_HELD`` (409) names the
        open sessions and unsettled calls on it."""
        store = self._world_store()
        if not isinstance(body, dict) or not set(body) <= {"scope", "if_version", "actor"}:
            raise RenderRefusal("BAD_REQUEST", "the body is {scope?, if_version?, actor?}")
        # marked first and checked at once (no await between), so a session or call opened after the check is refused
        mark = self.dispatcher.mark_deleting(tenant.name, body.get("scope"), world_id)
        try:
            users = self.dispatcher.world_users(tenant.name, body.get("scope"), world_id)
            if users["sessions"] or users["calls"]:
                raise RenderRefusal("WORLD_HELD", f"world {world_id} is held by {len(users['sessions'])} open "
                                    f"session(s) and {len(users['calls'])} unsettled call(s): close the sessions or "
                                    "let the calls settle, then delete it again", 409, details=users)
            return await store.delete(tenant.name, body.get("scope"), world_id, if_version=body.get("if_version"),
                                      actor=body.get("actor"))
        finally:
            self.dispatcher.unmark_deleting(mark)

    async def world_export(self, tenant: Tenant, world_id: str, body: Any) -> dict[str, Any]:
        """The world's bundle laid out in staging, and a read link to it for an hour: ``{world, bundle, content,
        versions, files, bytes, url, expires_at}``. The same versions make the same file, laid out once."""
        store = self._world_store()
        if not isinstance(body, dict) or not set(body) <= {"scope", "versions"}:
            raise RenderRefusal("BAD_REQUEST", "the body is {scope?, versions?: all, head or {from, to}}")
        plan = await store.export(tenant.name, body.get("scope"), world_id, body.get("versions", "all"))
        blob = output_blob(tenant.name, body.get("scope"), f"export/{plan['bundle']}.rwb")
        await self.staging.compose(blob, plan["parts"])
        url, expires_at = (await self._signed({blob: WORLD_LINK_S}))[blob]
        return {"world": world_id, "bundle": plan["bundle"], "content": plan["content"], "versions": plan["versions"],
                "files": plan["files"], "bytes": plan["total"], "url": url, "expires_at": expires_at}

    async def world_import(self, tenant: Tenant, body: Any) -> dict[str, Any]:
        """A new world from a bundle: ``{scope?, actor?, bundle: {url, bytes}}`` (``world.Worlds.import_bundle``)."""
        store = self._world_store()
        sent = body.get("bundle") if isinstance(body, dict) and set(body) - {"scope", "actor"} == {"bundle"} else None
        if not isinstance(sent, dict) or set(sent) != {"url", "bytes"}:
            raise RenderRefusal("BAD_REQUEST", "the body is {scope?, actor?, bundle: {url, bytes}}")
        return await store.import_bundle(tenant.name, body.get("scope"), sent["url"], sent["bytes"],
                                         actor=body.get("actor"))

    def world_call(self, tenant: Tenant, world_id: str, body: Any) -> RenderResult:
        """A session call sent to the world: ``{scope?, if_version?, ...render.session_call.v1}``. The two are taken
        off before the session-call validator, which checks the rest against the session it goes to."""
        if not isinstance(body, dict):
            raise RenderRefusal("BAD_REQUEST", "the body is {scope?, if_version?, ...a render.session_call.v1 body}")
        scope, if_version = body.get("scope"), body.get("if_version")
        if if_version is not None and not version_number(if_version):
            raise RenderRefusal("BAD_REQUEST", "if_version is a version number from 0")
        rest = {k: v for k, v in body.items() if k not in ("scope", "if_version")}
        record = self.dispatcher.world_session(tenant.name, scope, world_id, rest.get("idempotency_key"))
        call = validate_session_call(rest, self.offered, tenant, record, staging_host=self.staging.host,
                                     issued=self.issued, world_paths=self.dispatcher.session_world_paths(record))
        if isinstance(call, RenderRefusal):
            raise call
        self._own_links(tenant, call.inputs, scope)   # the world's scope, its writing session's
        return self.dispatcher.record(self.dispatcher.world_call(tenant, scope, world_id, call, if_version))

    # -- health -----------------------------------------------------------------------------------------------

    def health(self) -> dict[str, Any]:
        self.library.refresh_if_due()
        return {"contract": CONTRACT, "mode": self.mode if self.images else "off", "images": dict(self.images),
                "images_kept": {k: v[1:] for k, v in self.held_images.items() if len(v) > 1},
                "staging_host": self.staging.host, "tiers": sorted(self.dispatcher.tiers),
                "tenants": sorted(self.by_name), "library": self.library.library.health(),
                **({"host": dict(self.host)} if self.host is not None else {}), **self.dispatcher.load()}


def _version_arg(version: Any) -> int | None:
    """A version as a route or query names it: a number, or ``head`` (or absent) for the head."""
    if version is None or version == "head":
        return None
    if isinstance(version, str) and version.isdigit() and len(version) <= 8:
        return int(version)
    if version_number(version):
        return version
    raise RenderRefusal("BAD_REQUEST", "a version is a number or head")


# -- HTTP ----------------------------------------------------------------------------------------------------

def refusal_parts(refusal: RenderRefusal) -> tuple[int, dict[str, Any], dict[str, str]]:
    """A refusal's one rendering, ``(status, body, headers)``: ``{error: {code, message}}``, plus ``retry_after_s``
    and a ``Retry-After`` header when the refusal carries a retry time, plus ``running`` and ``capacity`` for a
    capacity refusal."""
    if isinstance(refusal, (CapacityRefusal, BusyRefusal)):
        return refusal.http, refusal.answer(), {"Retry-After": str(refusal.retry_after_s)}
    retry = getattr(refusal, "retry_after_s", None)   # a library refusal's (LIBRARY_LOADING, LIBRARY_RATE_LIMITED)
    if retry is not None:
        return refusal.http, {"error": refusal.doc(), "retry_after_s": retry}, {"Retry-After": str(int(retry))}
    return refusal.http, {"error": refusal.doc()}, {}


def refusal_response(refusal: RenderRefusal) -> Any:
    from aiohttp import web  # noqa: PLC0415 - the protocol's other importers never load aiohttp
    status, body, headers = refusal_parts(refusal)
    return web.json_response(body, status=status, headers=headers or None)


def seconds_query(value: Any) -> float:
    """A wait's ``seconds`` query: absent is the cap, a finite number from 0 is capped at ``WAIT_MAX_S``."""
    if value is None:
        return WAIT_MAX_S
    try:
        seconds = float(value)
    except (TypeError, ValueError):
        raise RenderRefusal("BAD_REQUEST", "seconds is a number from 0 to 180") from None
    if not math.isfinite(seconds) or seconds < 0:
        raise RenderRefusal("BAD_REQUEST", "seconds is a number from 0 to 180")
    return min(seconds, WAIT_MAX_S)


# -- the verbs: one row is one route (verbs.py) ---------------------------------------------------------------
#
# Each ``call`` is ``async (host, tenant, path, query, body)``: ``host`` is the engine as ``add_routes`` was given
# it, read at call time; ``path`` and ``query`` are dicts of strings; ``body`` is the parsed JSON of a row that
# reads one, else None.

#: The engine constants a verb's description quotes as ``{NAME}``; the manifest lists them under ``facts``.
FACTS = {"MAX_ITEMS": MAX_ITEMS, "WORLD_MAX_FILES": WORLD_MAX_FILES, "LIBRARY_REF_MAX": LIBRARY_REF_MAX,
         "WAIT_MAX_S": WAIT_MAX_S}

_STR, _INT, _NUM, _BOOL, _OBJ = ({"type": "string"}, {"type": "integer"}, {"type": "number"}, {"type": "boolean"},
                                 {"type": "object"})
_SCOPE = {"type": "string", "description": "The partition of this key's storage; absent is the default one."}
_VERSION = {"type": ["integer", "string"], "description": "A version number, or head."}
_LINKED = {"type": "object", "properties": {"name": _STR, "url": _STR, "sha256": _STR, "bytes": _INT},
           "description": "{name, url, sha256, bytes}, or {name, ref} or {name, ref, sha256} for a library file."}
_INPUTS = {"type": "array", "items": _LINKED}
_WORLD_FILES = {"type": "array",
                "description": "Each {path, url, sha256, bytes}, {path, content_base64}, or {path, content}: text, "
                               "written as UTF-8, for a script or a note.",
                "items": {"type": "object", "properties": {"path": _STR, "url": _STR, "sha256": _STR, "bytes": _INT,
                                                           "content_base64": _STR, "content": _STR},
                          "required": ["path"]}}
_PRIORITY = {"type": "string", "enum": list(PRIORITIES)}
_KEY = {"type": "string", "description": "8-128 of [A-Za-z0-9_.:-]; the same key and body answer the same record."}
_TAG = {"type": "string", "description": "1-63 of [A-Za-z0-9_.-]."}
_ACTOR = {"type": "string", "description": "1-63 of [A-Za-z0-9_.-]: a label for who among cooperating agents made "
          "this, kept on the version it makes; never an identity (the key is)."}


async def _ops_list(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    facts = {"host": dict(host.host)} if getattr(host, "host", None) is not None else {}
    return {"contract": CONTRACT, **facts, "ops": host.ops(tenant)}


async def _upload_slots(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    if not isinstance(body, dict) or "files" not in body or not set(body) <= {"files", "scope"}:
        raise RenderRefusal("BAD_REQUEST", "the body is {scope?, files: [{name, sha256, bytes}]}")
    return {"uploads": await host.uploads(tenant, body["files"], body.get("scope"))}


async def _call_start(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    result = host.submit(tenant, body, loaded=await host.load(tenant, body, session=False))
    return (await host.view(tenant, result.call_id, scope=body.get("scope"))).to_json()


async def _call_list(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    tag = query.get("tag")
    if tag is None:
        raise RenderRefusal("BAD_REQUEST", "list calls by ?tag=")
    return {"calls": [r.to_json() for r in host.list(tenant, tag, query.get("open") == "1", scope=query.get("scope"))]}


async def _call_get(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    return (await host.view(tenant, path["call_id"], scope=query.get("scope"))).to_json()


async def _call_wait(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    seconds = seconds_query(query.get("seconds"))
    return (await host.wait(tenant, path["call_id"], seconds, scope=query.get("scope"))).to_json()


async def _call_cancel(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    return (await host.cancel(tenant, path["call_id"], scope=query.get("scope"))).to_json()


async def _tag_cancel(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    if not isinstance(body, dict) or set(body) != {"tag"}:
        raise RenderRefusal("BAD_REQUEST", "the body is {tag}")
    return await host.cancel_tag(tenant, body["tag"], scope=query.get("scope"))


async def _session_open(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    return host.open_session(tenant, body, loaded=await host.load(tenant, body, session=True)).to_json()


async def _session_list(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    return {"sessions": [s.to_json() for s in host.sessions(tenant, query.get("tag"), scope=query.get("scope"))]}


async def _session_get(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    return host.session(tenant, path["session_id"], scope=query.get("scope")).to_json()


async def _session_call(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    # One request for a quick call: the record is answered once the call settles or ``wait_s`` passes (a client on a
    # slow link paid a fresh connection for each of start, read and wait: 21 Nov block H, 6.3 s a call over 0.6 s of
    # work). The query is read before the call starts, so a bad one starts nothing.
    wait_s = 0.0 if query.get("wait_s") is None else seconds_query(query["wait_s"])
    result = host.session_call(tenant, path["session_id"], body, scope=query.get("scope"))
    return (await host.wait(tenant, result.call_id, wait_s, scope=query.get("scope"))).to_json()


async def _session_close(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    return (await host.close_session(tenant, path["session_id"], scope=query.get("scope"))).to_json()


async def _world_create(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    return await host.world_create(tenant, body)


async def _world_history(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    return await host.world_history(tenant, path["world_id"], query.get("scope"))


async def _world_version(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    return await host.world_version(tenant, path["world_id"], path["version"], query.get("scope"))


async def _world_files(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    world_id = path["world_id"]
    if not set(query) <= {"scope", "version", "prefix", "path"} or {"prefix", "path"} <= set(query):
        raise RenderRefusal("BAD_REQUEST", "list files by ?scope=&version=&prefix=, or read one by ?path=")
    if "path" in query:
        return await host.world_file(tenant, world_id, scope=query.get("scope"), version=query.get("version"),
                                     path=query["path"])
    return await host.world_files(tenant, world_id, scope=query.get("scope"), version=query.get("version"),
                                  prefix=query.get("prefix", ""))


async def _world_change(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    return await host.world_change(tenant, path["world_id"], body)


async def _world_events(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    if not set(query) <= {"scope", "since", "wait_s"}:
        raise RenderRefusal("BAD_REQUEST", "read the feed by ?scope=&since=&wait_s=")
    wait_s = 0.0 if query.get("wait_s") is None else seconds_query(query["wait_s"])
    return await host.world_events(tenant, path["world_id"], scope=query.get("scope"), since=query.get("since"),
                                   wait_s=wait_s)


async def _world_delete(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    return await host.world_delete(tenant, path["world_id"], body)


async def _world_export(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    return await host.world_export(tenant, path["world_id"], body)


async def _world_import(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    return await host.world_import(tenant, body)


async def _world_call(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    result = host.world_call(tenant, path["world_id"], body)
    return (await host.view(tenant, result.call_id, scope=body.get("scope"))).to_json()


async def _verb_list(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    return manifest(table(), FACTS)


VERBS = (
    Verb("ops_list", "GET", "/render/ops", arguments(), "render.ops.v1",
         "Lists the ops this key may call: each op's name, version, params, limits and guidance, its output slot "
         "count, and whether a machine tier for it is available now. Read it before call_start, which names an op by "
         "the name and version listed here.",
         "read", call=_ops_list),
    Verb("upload_slots", "POST", "/render/uploads",
         arguments(("files",), files={"type": "array", "items": {
             "type": "object", "properties": {"name": _STR, "sha256": _STR, "bytes": _INT},
             "required": ["name", "sha256", "bytes"]}}, scope=_SCOPE),
         "render.uploads.v1",
         "Asks for upload slots for files a call will read. For each {name, sha256, bytes} the answer gives the url "
         "to name as that input, and, unless present is true (the engine already holds those bytes), an upload_url "
         "to PUT the bytes to with the header x-ms-blob-type: BlockBlob before expires_at. Uploads are kept under "
         "scope: a call, session or world write names them only with the same scope.",
         "write", call=_upload_slots),
    Verb("call_start", "POST", "/render/calls",
         arguments(("schema", "op", "op_version", "idempotency_key"), schema={"const": CALL_SCHEMA}, op=_STR,
                   op_version=_INT, idempotency_key=_KEY, inputs=_INPUTS, params=_OBJ, members=_OBJ,
                   outputs={"type": "array"}, limits={"type": "object", "properties": {"wall_s": _INT, "hold_s": _INT}},
                   priority=_PRIORITY, image_id=_STR, tag=_TAG, items={"type": "array", "items": _OBJ}, scope=_SCOPE,
                   world={"type": "object", "properties": {"id": _STR, "version": _INT}, "required": ["id"]}),
         RESULT_SCHEMA,
         "Starts one op as a call and answers its record at once, queued or running; follow it with call_wait. op, "
         "op_version and params are as ops_list describes them. An input is named by link and hash, or by a library "
         "address of at most {LIBRARY_REF_MAX} characters as {name, ref}. world: {id, version?} loads that world "
         "version's files as inputs under their paths, read in scope; no version means the head. items holds up to "
         "{MAX_ITEMS} variants of params, answered in one record. The same idempotency_key with the same body "
         "answers the same call; with another body it is refused IDEMPOTENCY_CONFLICT. A refusal that carries "
         "retry_after_s started nothing: send the same body again after that many seconds.",
         "compute", call=_call_start),
    Verb("call_list", "GET", "/render/calls", arguments(("tag",), tag=_TAG, open=_BOOL, scope=_SCOPE),
         "render.call_list.v1",
         "Lists this key's calls in scope that carry tag, as {calls: [record]}. open: true lists only the calls that "
         "have not settled.",
         "read", call=_call_list),
    Verb("call_get", "GET", "/render/calls/{call_id}", arguments(("call_id",), call_id=_STR, scope=_SCOPE),
         RESULT_SCHEMA,
         "One call's record now, with fresh links to its outputs. It does not wait; call_wait does. Name the scope "
         "the call was started in: in any other the call is not found.",
         "read", call=_call_get),
    Verb("call_wait", "POST", "/render/calls/{call_id}/wait",
         arguments(("call_id",), call_id=_STR, seconds=_NUM, scope=_SCOPE), RESULT_SCHEMA,
         "Holds until the call settles or seconds pass, then answers its record. seconds is 0 to {WAIT_MAX_S}; absent "
         "means {WAIT_MAX_S}. An agent should name 45 and wait again while the state is queued or running. Name the "
         "scope the call was started in.",
         "read", query=("seconds", "scope"), call=_call_wait),
    Verb("call_cancel", "POST", "/render/calls/{call_id}/cancel", arguments(("call_id",), call_id=_STR, scope=_SCOPE),
         RESULT_SCHEMA,
         "Cancels an open call and answers its record. For a settled call that kept its worker (limits.hold_s), "
         "deletes the worker now and leaves the state as it was. Safe to repeat. Name the scope the call was started "
         "in.",
         "compute", query=("scope",), call=_call_cancel),
    Verb("tag_cancel", "POST", "/render/cancel", arguments(("tag",), tag=_TAG, scope=_SCOPE), "render.tag_cancel.v1",
         "Cancels every open call of this key in scope that carries tag, closes its sessions there and deletes their "
         "workers; answers {calls_cancelled, workers_deleted, batch_jobs, sessions_closed}. Safe to repeat.",
         "compute", query=("scope",), call=_tag_cancel),
    Verb("session_open", "POST", "/render/sessions",
         arguments(("schema", "op_family", "compute", "idempotency_key"), schema={"const": SESSION_OPEN_SCHEMA},
                   op_family=_STR, compute=_STR, idempotency_key=_KEY, inputs=_INPUTS,
                   limits={"type": "object", "properties": {"idle_s": _INT, "max_s": _INT, "memory_gib": _INT}},
                   priority=_PRIORITY, image_id=_STR, tag=_TAG, scope=_SCOPE, actor=_ACTOR,
                   world={"type": "object", "properties": {"id": _STR, "version": _INT, "scene": _STR},
                          "required": ["id"]}),
         SESSION_SCHEMA,
         "Opens a session: one machine that keeps a scene or its models loaded, for many quick calls. Answers the "
         "session's record; read it with session_get until its state is ready, then send session_call. A session "
         "holds machine time until session_close or its idle limit, so close it. world: {id, version?, scene?} "
         "loads a world version; opened on the head (no version) it is that world's one writing session, which "
         "saves the scene into the world after each call, and a second one is refused WORLD_HELD. limits.memory_gib "
         "(4 to the host's budget) reserves that much of a shared machine; a blender session that sends none "
         "reserves 6 GiB, so up to four of one scope share a machine, and any other family takes a machine alone.",
         "compute", call=_session_open),
    Verb("session_list", "GET", "/render/sessions", arguments(tag=_TAG, scope=_SCOPE), "render.session_list.v1",
         "Lists this key's sessions opened in scope as {sessions: [record]}; with tag, only those that carry it.",
         "read", call=_session_list),
    Verb("session_get", "GET", "/render/sessions/{session_id}",
         arguments(("session_id",), session_id=_STR, scope=_SCOPE), SESSION_SCHEMA,
         "One session's record: its state, the time it has held its machine, when it expires and whether it is busy. "
         "Name the scope the session was opened in: in any other it is not found.",
         "read", call=_session_get),
    Verb("session_call", "POST", "/render/sessions/{session_id}/calls",
         arguments(("session_id", "schema", "op", "op_version", "idempotency_key"), session_id=_STR,
                   schema={"const": SESSION_CALL_SCHEMA}, op=_STR, op_version=_INT, idempotency_key=_KEY,
                   inputs=_INPUTS, params=_OBJ, outputs={"type": "array"},
                   limits={"type": "object", "properties": {"wall_s": _INT}}, items={"type": "array", "items": _OBJ},
                   actor=_ACTOR, scope=_SCOPE,
                   wait_s={"type": "number", "description": "0 to 180 seconds to hold while the call runs; absent is "
                                                            "0, which answers at once."}),
         RESULT_SCHEMA,
         "Starts one call in an open session and answers its record; ``wait_s`` holds the answer until the call settles "
         "or that many seconds pass, so one request answers a quick call; name 45 and follow a call still running with "
         "call_wait. op is the session's own op. A scene session's call reads the loaded scene, names no inputs, and its "
         "params are a patch to the scene; a model session's call names its own inputs. A session that is busy with "
         "another call refuses with retry_after_s. Name the scope the session was opened in.",
         "compute", query=("scope", "wait_s"), call=_session_call),
    Verb("session_close", "POST", "/render/sessions/{session_id}/close",
         arguments(("session_id",), session_id=_STR, scope=_SCOPE), SESSION_SCHEMA,
         "Ends the session now, deletes its worker and answers its record. Safe to repeat. Name the scope the session "
         "was opened in.",
         "compute", query=("scope",), call=_session_close),
    Verb("world_create", "POST", "/render/worlds",
         arguments(scope=_SCOPE, actor=_ACTOR, files=_WORLD_FILES,
                   fork={"type": "object", "properties": {"world": _STR, "version": _INT},
                         "required": ["world", "version"]}),
         WORLD_VERSION_SCHEMA,
         "Makes a new world and answers its version 0. Send exactly one of files (at most {WORLD_MAX_FILES}, each by "
         "link and hash, or inline as content_base64 or as text in content) and fork ({world, version}), which copies no bytes and leaves "
         "its source alone. A world is read and changed only in the scope it was made in.",
         "write", world=True, call=_world_create),
    Verb("world_history", "GET", "/render/worlds/{world_id}", arguments(("world_id",), world_id=_STR, scope=_SCOPE),
         "render.world_history.v1",
         "The world's head and the list of its versions, as {world, head, versions}; each version says who made it "
         "(actor, the label its maker sent) and how (by: file, session and call, fork or create).",
         "read", world=True, call=_world_history),
    Verb("world_version", "GET", "/render/worlds/{world_id}/versions/{version}",
         arguments(("world_id", "version"), world_id=_STR, version=_VERSION, scope=_SCOPE), WORLD_VERSION_SCHEMA,
         "One whole version of the world, each file with a read link that lasts an hour: the download of any "
         "version. version is a number or head.",
         "read", world=True, call=_world_version),
    Verb("world_files", "GET", "/render/worlds/{world_id}/files",
         arguments(("world_id",), world_id=_STR, scope=_SCOPE, version=_VERSION, prefix=_STR, path=_STR),
         "render.world_files.v1",
         "Lists a version's files as {world, version, files: [{path, sha256, bytes}]}, all of them or those under "
         "prefix; or, with path, reads one file as {world, version, path, sha256, bytes, url}, a read link that "
         "lasts an hour. Send prefix or path, never both. version is a number or head, the default.",
         "read", world=True, call=_world_files),
    Verb("world_change", "POST", "/render/worlds/{world_id}/files",
         arguments(("world_id",), world_id=_STR, scope=_SCOPE, if_version=_INT, actor=_ACTOR, write=_WORLD_FILES,
                   move={"type": "array", "items": {"type": "object", "properties": {"from": _STR, "to": _STR},
                                                    "required": ["from", "to"]}},
                   delete={"type": "array", "items": _STR}),
         WORLD_VERSION_SCHEMA,
         "Makes the world's next version from file operations and answers its record: write (files as in "
         "world_create), move ([{from, to}]) and delete ([path]). A version lists at most {WORLD_MAX_FILES} files. "
         "With if_version the change is refused WORLD_MOVED when a path it names changed after that version, and "
         "otherwise lands on the head, keeping the other changes; without it the change lands on whatever the head is.",
         "write", world=True, call=_world_change),
    Verb("world_call", "POST", "/render/worlds/{world_id}/calls",
         arguments(("world_id", "schema", "op", "op_version", "idempotency_key"), world_id=_STR, scope=_SCOPE,
                   if_version=_INT, schema={"const": SESSION_CALL_SCHEMA}, op=_STR, op_version=_INT,
                   idempotency_key=_KEY, params=_OBJ, outputs={"type": "array"},
                   limits={"type": "object", "properties": {"wall_s": _INT}}, items={"type": "array", "items": _OBJ},
                   actor=_ACTOR),
         RESULT_SCHEMA,
         "Sends a session call to the world's writing session, so several agents can take turns on one live scene "
         "by the world's id. Calls run one at a time in the order accepted; one sent while another runs waits its "
         "turn (at most 16 wait, then SESSION_BUSY), and each exec's save lands as its own version. Answers the "
         "call's record; follow it with call_wait. With no writing session open the answer is WORLD_NOT_OPEN: open "
         "one with session_open on the world, then send again. With if_version, the call runs nothing and ends "
         "WORLD_MOVED when the scene changed after that version.",
         "compute", world=True, call=_world_call),
    Verb("world_events", "GET", "/render/worlds/{world_id}/events",
         arguments(("world_id",), world_id=_STR, scope=_SCOPE, since=_VERSION,
                   wait_s={"type": "number", "description": "0 to 180 seconds to hold when nothing is new."}),
         "render.world_events.v1",
         "The world's change feed and who is on it: {world, head, since, events: [{version, at, actor, by, changed: "
         "[{path, op: write or delete, sha256?, bytes?}]}], more, present: {writer, readers}, waited}, the versions "
         "after since (a number, or head, the default), oldest first, at most 50 (more: true when cut; read again "
         "from the last). With nothing new it waits up to wait_s, answering as soon as a version lands or the writer "
         "opens, closes or detaches, but only while a session is open on the world; with none it answers at once with "
         "waited: false, so poll at your own pace. present.writer names its running call (busy) and the calls "
         "waiting their turn (line), each with its actor.",
         "read", world=True, call=_world_events),
    Verb("world_delete", "POST", "/render/worlds/{world_id}/delete",
         arguments(("world_id",), world_id=_STR, scope=_SCOPE, if_version=_INT, actor=_ACTOR),
         "render.world_deleted.v1",
         "Deletes the world: from now on every verb answers WORLD_NOT_FOUND for it. Files another world of this "
         "scope still lists (a fork, its source) stay; the rest are removed within a day. Refused WORLD_HELD while "
         "a session is open on the world or a call that loaded it is still running. With if_version, only while "
         "the head is that version. Safe to repeat: a deleted world answers its deletion again, already: true.",
         "write", world=True, call=_world_delete, destructive=True),
    Verb("world_export", "POST", "/render/worlds/{world_id}/export",
         arguments(("world_id",), world_id=_STR, scope=_SCOPE,
                   versions={"type": ["string", "object"], "description": "all (the default), head, or {from, to}: "
                             "the versions the bundle carries."}),
         "render.world_bundle_link.v1",
         "Packs versions of the world into one bundle file, a plain tar that another engine imports with "
         "world_import, and answers {world, bundle, content, versions, files, bytes, url, expires_at}: url reads the "
         "file for an hour. bundle names the file's exact bytes; content names its versions, parents and files, and "
         "is the same on every engine the world moves to. The same versions export to the same file.",
         "read", world=True, call=_world_export),
    Verb("world_import", "POST", "/render/worlds/import",
         arguments(("bundle",), scope=_SCOPE, actor=_ACTOR,
                   bundle={"type": "object", "properties": {"url": _STR, "bytes": _INT}, "required": ["url", "bytes"]}),
         WORLD_VERSION_SCHEMA,
         "Makes a new world from a bundle another engine exported (world_export) and answers its head version, with "
         "imported: {bundle, source_world, versions, already}. bundle is {url, bytes}: the export's url, or the url of "
         "an upload slot the file was put to. The new world has its own id and the same version numbers, each "
         "naming its origin, and every file is checked against its hash when a call loads it. The same bundle "
         "imported again in this scope answers the same world, already: true.",
         "write", world=True, call=_world_import),
    Verb("verb_list", "GET", "/render/verbs", arguments(), "render.verbs.v1",
         "This list: every verb of the engine with its route, its arguments, the name of its answer and the grant a "
         "key needs, and the engine constants the descriptions quote. It is the same for every key and names no op; "
         "ops_list does that. input is what a client is told, and the engine's refusal is the rule.",
         "read", call=_verb_list),
)


#: What the MCP endpoint tells a client on ``initialize``: how the tools fit together, never a verb's own text.
INSTRUCTIONS = (
    "Superdirector Render Box runs media operations on render workers. ops_list names the ops this key may call. upload_slots "
    "gives a signed upload link for each file the engine does not hold yet; call_start runs one op on linked inputs "
    "or on a world version, and call_wait follows it (wait again while it is queued or running). A world is a set "
    "of versioned files kept for this key. The world verbs create one, change it, read its files and history, fork "
    "from any version, call an op on it, read its events, delete it, and export or import it as a bundle. A "
    "session holds one warm machine for many quick calls on one scene. Its held time is metered until it is "
    "closed or reaches its idle or time limit, so close it when done. ops_list and /health report the machine "
    "size and the limits that apply. docs_list and docs_get are the engine's skills, documents and worked "
    "examples: read the skill for a tool before the first call that uses it. The engine charges nothing itself; a "
    "service in front of it may, and says so itself. A refusal is "
    "{error: {code, message}}; retry_after_s, when present, says when to try again.")


def table() -> tuple[Verb, ...]:
    """Every verb of the engine: its own rows, then the render library's and the guides'."""
    return build_verbs((VERBS, LIBRARY_VERBS, GUIDE_VERBS))


def add_routes(router: Any, engine: Any) -> None:
    """One route per row of ``table()``. ``engine`` is passed to each row's ``call`` as given and read there, so one
    that is looked up per request (the gateway's, built after its routes exist) is never captured here."""
    def bearer(request: Any) -> Tenant:
        header = request.headers.get("Authorization") or ""
        return engine.tenant(header[7:] if header.startswith("Bearer ") else None)

    add_verb_routes(router, table(), bearer, engine, refusal_parts)
    add_mcp(router, "/render/mcp", table(), bearer, engine, refusal_parts, INSTRUCTIONS, FACTS)
