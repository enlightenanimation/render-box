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
  world_import(tenant, body)``, ``await world_diff(tenant, world_id, query)``, ``await world_perf_check(tenant, world_id, query)``, ``await world_branch(tenant, world_id,
  body)``, ``await world_tag(tenant, world_id, body)``, ``await world_promote(tenant, world_id, body)``, ``await
  world_merge(tenant, world_id, body)``, ``await world_wait(tenant, world_id, body)``, ``await
  world_group_open(tenant, world_id, body)``, ``await world_group_get(tenant, world_id, group, query)``, ``await
  world_group_members(tenant, world_id, group, body)``, ``await world_group_close(tenant, world_id, group, body)``,
  ``health()``. Each raises ``RenderRefusal`` (a ``CapacityRefusal`` or ``BusyRefusal`` with its retry time).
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
| ``world_create`` | ``POST /render/worlds`` | ``{scope?, actor?, idempotency_key?, files: [{path, url, sha256, bytes}, {path, content_base64} or {path, content}]}`` or ``{scope?, fork: {world, version}}`` -> the new world's version 0; with ``start: {name, goal, style, checks}`` the engine writes a route's start (``Guides.started``) and ``files`` holds only the caller's own; ``content`` is text, written as UTF-8. |
| ``world_history`` | ``GET /render/worlds/{id}?scope=`` | ``{world, head, versions: [...]}``, each with ``actor`` and ``by``. |
| ``world_files`` | ``GET /render/worlds/{id}/files?scope=&version=&prefix=`` | ``{world, version, files: [{path, sha256, bytes}]}`` (``version`` a number or ``head``, the default). |
| ``world_files`` | ``GET /render/worlds/{id}/files?scope=&version=&path=`` | ``{world, version, path, sha256, bytes, url}``, a read link for an hour. |
| ``world_change`` | ``POST /render/worlds/{id}/files`` | ``{scope?, if_version?, actor?, write?, move?: [{from, to}], delete?: [path]}`` -> the next version's record. |
| ``world_call`` | ``POST /render/worlds/{id}/calls`` | ``{scope?, if_version?, ...render.session_call.v1}`` -> ``render.result.v2``: the call runs on the world's writer in turn (``dispatcher`` module docstring, Turns). |
| ``world_events`` | ``GET /render/worlds/{id}/events?scope=&since=&wait_s=`` | ``{world, head, since, events, more, present, waited}``: the versions after ``since`` and who is on the world; waits only beside an open session. |
| ``world_version`` | ``GET /render/worlds/{id}/versions/{n or head}?scope=`` | The whole version, each file with a read link for an hour: the download. |
| ``world_delete`` | ``POST /render/worlds/{id}/delete`` | ``{scope?, if_version?, actor?}`` -> ``render.world_deleted.v1`` ``{world, deleted, head, versions, at, actor, already}``. |
| ``world_export`` | ``POST /render/worlds/{id}/export`` | ``{scope?, versions?: all, head or {from, to}}`` -> ``{world, bundle, content, versions, files, bytes, url, expires_at}``. |
| ``world_diff`` | ``GET /render/worlds/{id}/diff?scope=&version=&to_world=&to_version=&prefix=&hunks=`` | ``render.world_diff.v1`` ``{a, b, added, removed, changed, unchanged, cut}``, from the two records alone (``world.Worlds.diff``). |
| ``world_perf_check`` | ``GET /render/worlds/{id}/perf?scope=&version=&timeline=`` | ``render.perf_check.v1`` ``{score, pass, lanes, failures, more}``, the cheap checks of one timeline (``perf.check``). |
| ``world_branch`` | ``POST /render/worlds/{id}/branches`` | ``{scope?, version?, name, group?, actor?}`` -> the branch's version 0, carrying ``branch: {name, trunk, group?}``. |
| ``world_tag`` | ``POST /render/worlds/{id}/tags`` | ``{scope?, version, name, checks?, actor?}`` -> ``render.world_tag.v1``; a tag never moves. |
| ``world_promote`` | ``POST /render/worlds/{id}/promote`` | ``{scope?, branch, if_head, actor?}`` -> the base's next version, ``by: {promote}``. |
| ``world_merge`` | ``POST /render/worlds/{id}/merge`` | ``{scope?, theirs: {world, version?}, if_head?, into?, actor?}`` -> ``render.world_merge.v1``: ``already``, ``merged`` or ``conflicted`` (a merge branch with ``conflicts/``). |
| ``world_wait`` | ``POST /render/worlds/{id}/wait`` | ``{scope?, until, wait_s?}`` -> ``render.world_wait.v1`` ``{met, waited_s, head?, tag?, branches?}``: one held request, no session (``world.Worlds.wait``). |
| ``world_group_open`` | ``POST /render/worlds/{id}/groups`` | ``{scope?, name, version?, parent?, target?, budget?, admission?, members?, actor?}`` -> ``render.group.v1`` with ``status``; one branch per member. |
| ``world_group_get`` | ``GET /render/worlds/{id}/groups/{group}?scope=`` | ``render.group.v1`` with each member's state computed now. |
| ``world_group_members`` | ``POST /render/worlds/{id}/groups/{group}/members`` | ``{scope?, add?, remove?, if_rev?, actor?}`` -> the next revision. |
| ``world_group_close`` | ``POST /render/worlds/{id}/groups/{group}/close`` | ``{scope?, winner?, actor?}`` -> the closed revision with ``results`` and ``winner``. |
| ``world_import`` | ``POST /render/worlds/import`` | ``{scope?, actor?, bundle: {url, bytes}}`` -> the new world's head, with ``imported: {bundle, source_world, versions, already}``. |
| ``verb_list`` | ``GET /render/verbs`` | The manifest: ``{contract, verbs: [{name, method, path, query, input, output, description, grant, world}], facts}``, the same for every key (``VERBS.json``). |
"""
from __future__ import annotations

import asyncio
import functools
import math
import hashlib
import re
import time
from collections import OrderedDict
from typing import Any, Callable, Mapping, Sequence

from dataclasses import replace as dc_replace

from .dispatcher import WAIT_MAX_S, BusyRefusal, CapacityRefusal, Dispatcher
try:
    from .guides import VERBS as GUIDE_VERBS
except ImportError:
    from .open_docs import VERBS as GUIDE_VERBS
from .library.catalogue import LibraryRefusal
from .library.resolve import resolve_inputs
from .library.routes import VERBS as LIBRARY_VERBS
from .library.routes import LibraryFace
from .library.store import Library
from .mcp import add_mcp, target_op
from . import ops, weightsets
from .ops import ENGINE_NEEDS_GPU, gpu_bound
from .tiers.base import NotReadYet
from .weightsets import NotMirrored, WeightStore
from .protocol import (CALL_SCHEMA, CONTRACT, LIBRARY_REF_MAX, MAX_ITEMS, PRIORITIES, RESULT_SCHEMA,
                       SESSION_CALL_SCHEMA, SESSION_OPEN_SCHEMA, SESSION_SCHEMA, TAG_RE, WORLD_MAX_FILES, Input,
                       RenderCall, RenderRefusal, RenderResult, SessionRecord, Tenant, WorldLoad, key_sha256,
                       engine_facts, request_sha256, sent_world, validate_call, validate_session_call,
                       validate_session_open)
from .verbs import Verb, add_verb_routes, arguments, build_verbs, manifest, manifest_text
from . import measure_verbs, worldqueue
from .world import KIND as WORLD_VERSION_SCHEMA
from .world import READ_FILE_MAX_BYTES
from .world import (GROUP_ADD_MAX, GROUP_LEVELS_MAX, GROUP_MEMBERS_MAX, RECIPE, StoreError, Worlds, recipe_steps,
                    route_places, same_params, unreadable, version_number)
from .protocol import character_self_public_key, output_blob, upload_scope

#: Public landing page for Superdirector Cloud Render Box, surfaced on local hosts for unavailable GPU/hosted ops.
HOSTED_RENDER_URL = "https://superdirector.app/render"
#: A library input's link outlives the call's wall by this margin.
LIBRARY_LINK_MARGIN_S = 600
#: How long a group's ``admission`` read from the world store (``Worlds.admission``) answers a session open before it is
#: read again, and the most worlds the cache keeps.
ADMISSION_CACHE_S = 30.0
ADMISSION_CACHE_MAX = 512
#: The most world versions whose route (or its absence) is kept in memory (``Engine._routed``).
ROUTES_KEPT = 256
#: How long a staging link signed again for a world's copy lasts, and an export's read link.
WORLD_LINK_S = 3600
#: A workspace's own scope, as the Runtime names it (``_render_engine.render_scope``): all ``erase_scope`` takes.
ERASE_SCOPE_RE = re.compile(r"ws-[0-9a-f]{24}")
#: The worlds one ``erase_scope`` deletes at most; the rest wait for the next call.
ERASE_WORLDS_MAX = 200
ERASE_ACTOR = "account-deletion"
#: The HTTP status of each way a library ref is refused at acceptance.
LIBRARY_REF_STATUS = {"LIBRARY_ADDRESS_INVALID": 400, "LIBRARY_NOT_FOUND": 404, "LIBRARY_REF_CHANGED": 409,
                      "LIBRARY_TAKEN_DOWN": 410}


def _weight_store(worlds: Any) -> Any:
    """The weights store over the world store's own keyed store, or None when there is neither a store nor a set."""
    sets = weightsets.load()
    store = getattr(worlds, "store", None)
    return WeightStore(store, sets) if sets and store is not None else None


class Engine:
    def __init__(self, dispatcher: Dispatcher, staging: Any, tenants: Mapping[str, Tenant], *,
                 images: Mapping[str, str], kept: Mapping[str, Sequence[str]] | None = None, mode: str = "live",
                 library: Library | None = None, worlds: Worlds | None = None, host: Mapping[str, Any] | None = None,
                 unavailable: Mapping[str, str] | None = None, build: str | None = None,
                 boots: Mapping[str, str] | None = None, weights: Any = None) -> None:
        self.dispatcher, self.staging, self.mode, self.worlds = dispatcher, staging, mode, worlds
        #: The build of the code this engine runs (a hosted gateway's ``GW_CODE_SHA``), and the machine image each
        #: machine kind boots here (``{cpu, l4, g4}``, Google's): both are in every row's ``runs_on``.
        self.build, self.boots = (build or None), {str(k): str(v) for k, v in (boots or {}).items() if v}
        #: Each world's group admission as last read, ``(tenant, scope, world) -> (read at, answer)``
        #: (``admission``); a monotonic clock, since it only ages entries.
        self._admissions: dict[tuple[str, Any, str], tuple[float, Any]] = {}
        #: The recipes that name a route, by ``(tenant, scope, world, version)``, None for a version with no route. A
        #: version never changes, so a poll reads the store once (``_routed``).
        self._routes: OrderedDict[tuple[str, str, str, int], dict[str, Any] | None] = OrderedDict()
        # ``unavailable`` is kept as given: a hosted gateway's is read lazily from its image (``gce.ImageGate``)
        #: The weights store (``weightsets``): the sets no image carries, mirrored under a prefix of the world store.
        #: None on an engine with no world store, or when no manifest names an operation.
        self.weights = weights if weights is not None else _weight_store(worlds)
        if getattr(dispatcher, "weights", None) is None:
            dispatcher.weights = self.weights
        self.host, self.unavailable = (dict(host) if host is not None else None), (unavailable if unavailable is not None else {})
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
        is_local = isinstance(self.host, Mapping) and self.host.get("adapter") == "local"
        for spec in self.offered.values():
            if tenant is not None and not tenant.allows(spec.name):
                continue
            why = self._why_not(spec.name, spec)
            keys = getattr(self.dispatcher.tiers.get(spec.tier), "rate_keys", None)
            machines = tuple(getattr(spec, "machines", ()) or ())
            gpu_or_hosted = (
                spec.name in ops.ML_SET_OPS
                or spec.name in ops.GPU_SET_OPS
                or (any(m in ops.GPU_MACHINES for m in machines) and "cpu" not in machines)
            )
            upsell = is_local and why is not None and gpu_or_hosted and not getattr(spec, "withheld", None)
            unavailable_msg = (
                f"{why} See which ops Superdirector Cloud Render Box runs now: {HOSTED_RENDER_URL}"
                if upsell else why
            )
            rows.append({**spec.public(), **(keys(spec.name) if keys is not None else {}), "slot_count": spec.slot_count,
                         "runs_on": self.runs_on(spec), **self._weights_row(spec.name),
                         "available": spec.tier in self.dispatcher.tiers and why is None,
                         **({"unavailable": unavailable_msg} if why is not None else {}),
                         **({"hosted_url": HOSTED_RENDER_URL} if upsell else {})})
            if spec.name == "video.character_reference" and not character_self_public_key():
                rows[-1]["params"]["recording"]["required"] = True
            if spec.name == "audio.voice_convert":
                row = rows[-1]
                # A CPU OpenVoice worker says nothing about the optional GPU method. Do not
                # quote paid source footage on the strength of its method schema alone.
                facts = row.get("weights") or {}
                gpu = {self.boots[m] for m in ops.GPU_MACHINES if m in machines and m in self.boots}
                ready = (row["available"] and gpu and gpu <= getattr(self.unavailable, "character_vc_images", set())
                         and facts.get("mirrored") is True
                         and {"chatterbox-vc", "resemble-enhance"} <= {s["name"] for s in facts.get("sets", [])})
                if not ready:
                    row["params"]["method"]["choices"] = ["openvoice"]
        return rows

    def runs_on(self, spec: Any) -> dict[str, Any]:
        """What a call of ``spec`` runs on now: the engine's contract and build (the code that builds and settles the
        call), the row's image and the id this deploy holds for it, and the machine images the row's machine kinds
        boot here. The Runtime's output cache files an earlier result again only while this is unchanged (canvas
        ``render.output_key``): a new worker image or a new build of the op's code makes a new result (11 Dec 2026, an
        audio.direct repeat on a new gateway was answered with the old gateway's take)."""
        kinds = tuple(getattr(spec, "machines", None) or ("cpu",))
        return {"contract": CONTRACT, "build": self.build, "image": spec.image, "image_id": self.images.get(spec.image),
                "boots": sorted({self.boots[kind] for kind in kinds if kind in self.boots})}

    def _weights_row(self, op: str) -> dict[str, Any]:
        """A listed row's ``weights`` when the op needs a set no image carries: the sets, whether they are mirrored
        here, and the bytes a first call on a fresh machine also pulls (what a quote says of it). Else nothing."""
        facts = self.weights.facts(op) if self.weights is not None else None
        return {"weights": facts} if facts is not None else {}

    def _mirrored(self, op: Any) -> None:
        """A call of an op whose weight set is not in the store is refused here, before any machine starts."""
        if self.weights is None:
            return
        try:
            self.weights.require(op)
        except NotMirrored as error:
            raise RenderRefusal("OP_NOT_ALLOWED", str(error), 503, details={"weights": error.name}) from None

    def _why_not(self, op: str, spec: Any) -> str | None:
        """Why this engine runs no call of ``op``: the row is withheld everywhere, or this engine cannot run it."""
        return getattr(spec, "withheld", None) or self.unavailable.get(op)

    def _runnable(self, op: Any) -> None:
        """An op this engine does not offer is refused here, before any machine starts, and for good (400): asking again
        gets the same answer until the next deploy. Only a reason nobody could read yet (``NotReadYet``) is a 503."""
        why = self._why_not(op, ops.OPS.get(op)) if isinstance(op, str) else None
        if why is not None:
            raise RenderRefusal("OP_NOT_ALLOWED", f"{op}: {why}", 503 if isinstance(why, NotReadYet) else 400)

    def _gpu_offered(self, call: RenderCall) -> None:
        """A call bound to a GPU machine (``ops.gpu_bound``: an EEVEE render) is refused here, before any machine
        starts, on an engine that makes no GPU machine: ``boots`` names none of the row's GPU kinds."""
        spec = self.offered.get(call.op)
        if not gpu_bound(spec, call.params):
            return
        if not any(kind in self.boots for kind in spec.machines if kind != "cpu"):
            if call.op == "audio.voice_convert":
                raise RenderRefusal(ENGINE_NEEDS_GPU, "ChatterboxVC requires a hosted GPU worker.", 400)
            raise RenderRefusal(ENGINE_NEEDS_GPU, f"{call.op}: engine {call.params.get('engine')} renders on a GPU "
                                "machine only, and this engine offers none: send engine CYCLES, which renders "
                                "on CPU, or choose an engine whose listing shows a GPU machine", 400)

    def submit(self, tenant: Tenant, body: Any, *, loaded: Any = None) -> RenderResult:
        self._runnable(body.get("op") if isinstance(body, dict) else None)
        world, files = loaded or self._world(tenant, body, self.dispatcher.accepted, session=False)
        call = validate_call(body, self.offered, tenant, staging_host=self.staging.host,
                             images=self.held_images, world=world, world_inputs=files, issued=self.issued)
        if isinstance(call, RenderRefusal):
            raise call
        if call.op == "video.character_reference" and "recording" not in call.params and not character_self_public_key():
            raise RenderRefusal("OP_NOT_ALLOWED", "Tracked self verification is unavailable on this gateway.", 503)
        self._gpu_offered(call)
        if weightsets.uses_mirrored_weights(call.op, call.params):
            self._mirrored(call.op)
        self._own_links(tenant, call.inputs, call.scope)
        rsha = request_sha256(call.request_json())   # an unnamed wall hashes as the ceiling (protocol)
        named = any(i.ref is not None for i in call.inputs)
        if named:
            known = self.dispatcher.known(tenant.name, call.scope, call.idempotency_key, rsha)
            if known is not None:
                return self.dispatcher.record(known)
        call, rows = self._resolve(call, named)
        return self.dispatcher.record(self.dispatcher.submit(tenant, call, rsha=rsha, library=rows))

    async def job_inputs(self, tenant: Tenant, body: Any) -> Any:
        """The body with each input ``{name, job, path}`` replaced by that output of the caller's own finished job, as
        ``{name, url, sha256, bytes}`` with the job's fresh read link: a judge reads two renders with no download and
        nothing kept in a world. The job is one of this key's in the body's scope (else not found, as ``_own``) that
        succeeded; ``path`` is one of its own outputs (an item's outputs are named by that item's call id)."""
        raw = body.get("inputs") if isinstance(body, dict) else None
        if not isinstance(raw, list) or not any(isinstance(i, dict) and "job" in i for i in raw):
            return body
        views: dict[str, RenderResult] = {}
        inputs: list[Any] = []
        for item in raw:
            if not (isinstance(item, dict) and "job" in item):
                inputs.append(item)
                continue
            if set(item) != {"name", "job", "path"} or not all(isinstance(v, str) for v in item.values()):
                raise RenderRefusal("BAD_REQUEST", f"an input from a finished job is {{name, job, path}}: {str(item)[:200]}")
            job = item["job"]
            if job not in views:
                views[job] = await self.view(tenant, job, scope=body.get("scope"))
            if views[job].state != "succeeded":
                raise RenderRefusal("BAD_REQUEST", f"{item['name']}: job {job} is {views[job].state}; an input comes "
                                    "from a job that succeeded")
            out = next((o for o in views[job].outputs if o.get("path") == item["path"]), None)
            if out is None:
                has = ", ".join(sorted(str(o.get("path")) for o in views[job].outputs)[:8]) or "none"
                raise RenderRefusal("BAD_REQUEST", f"{item['name']}: job {job} has no output {item['path'][:200]}; "
                                    f"it has {has}")
            if out.get("expired") or not out.get("url"):
                raise RenderRefusal("BAD_REQUEST", f"{item['name']}: job {job}'s output {item['path'][:200]} is no "
                                    "longer held (a day after the job finished): run the job again")
            inputs.append({"name": item["name"], "url": out["url"], "sha256": out["sha256"], "bytes": out["bytes"]})
        return {**body, "inputs": inputs}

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
        return await self._routed(tenant, scope, await self.dispatcher.view(call_id))

    async def wait(self, tenant: Tenant, call_id: str, seconds: float = WAIT_MAX_S, *, scope: Any) -> RenderResult:
        self._own(tenant, call_id, scope)
        return await self._routed(tenant, scope, await self.dispatcher.wait(call_id, seconds))

    async def _routed(self, tenant: Tenant, scope: Any, result: RenderResult) -> RenderResult:
        """The result with its ``route`` when the call rendered a project whose recipe names one: every route step the
        call may be, each with its stored check. A world that is gone or unreadable leaves the result as it was."""
        if result.world is None or result.session_id is not None or self.worlds is None:
            return result
        world, version = result.world["id"], result.world["version"]
        key, store = (tenant.name, upload_scope(scope), world, version), self.worlds
        if key not in self._routes:
            def read() -> dict[str, Any] | None:
                recipe = store.recipe(tenant.name, scope, store.record(tenant.name, scope, world, version)["files"])
                return recipe if recipe is not None and "route" in recipe else None
            try:
                self._routes[key] = await asyncio.get_running_loop().run_in_executor(None, read)
            except (RenderRefusal, StoreError):
                return result
            while len(self._routes) > ROUTES_KEPT:
                self._routes.popitem(last=False)
        recipe = self._routes.get(key)
        if recipe is None:
            return result
        places = {n for step, at in zip(recipe_steps(recipe), route_places(recipe))
                  if any(r.call_id == result.call_id for r in self.dispatcher.world_renders(
                      tenant.name, scope, world, version, match=self._ran(step))) for n in at}
        if not places:
            return result
        route = recipe["route"]
        return dc_replace(result, route={
            **{k: route[k] for k in ("id", "plan") if k in route},
            "steps": [{"n": n, "of": len(route["steps"]),
                       **{k: v for k, v in route["steps"][n - 1].items() if k == "check"}} for n in sorted(places)]})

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

    def open_session(self, tenant: Tenant, body: Any, *, loaded: Any = None,
                     admission: Mapping[str, Any] | None = None) -> SessionRecord:
        """A session; ``admission`` is its world's group admission (``admission``), read off the loop by the route."""
        world, files = loaded or self._world(tenant, body, self.dispatcher.accepted_session, session=True)
        request = validate_session_open(body, self.offered, tenant, images=self.held_images, world=world,
                                        world_inputs=files, issued=self.issued)
        if isinstance(request, RenderRefusal):
            raise request
        self._runnable(request.op)   # a session of an op this engine's image lacks is refused as its call would be
        self._own_links(tenant, request.inputs, request.scope)
        return self.dispatcher.session(self.dispatcher.open_session(tenant, request, admission=admission))

    async def admission(self, tenant: Tenant, body: Any) -> Mapping[str, Any] | None:
        """The group admission of the world a session body opens on (``Worlds.admission``: ``{group, world, state,
        per_minute, max_in_flight, priority, budget}``, None for a world in no group), read off the loop and kept
        ``ADMISSION_CACHE_S`` per world, so a swarm's opens read the store once a world every 30 s. None for a body
        that names no world or an engine that keeps none."""
        raw = body.get("world") if isinstance(body, dict) else None
        if self.worlds is None or not isinstance(raw, dict) or not isinstance(raw.get("id"), str):
            return None
        scope = body.get("scope")
        key = (tenant.name, scope if isinstance(scope, str) else None, raw["id"])
        now = time.monotonic()
        cached = self._admissions.get(key)
        if cached is not None and now - cached[0] < ADMISSION_CACHE_S:
            self._admissions[key] = self._admissions.pop(key)
            return cached[1]
        answer = await asyncio.get_running_loop().run_in_executor(
            None, lambda: self.worlds.admission(tenant.name, key[1], key[2]))
        if len(self._admissions) >= ADMISSION_CACHE_MAX:
            self._admissions = {k: v for k, v in self._admissions.items() if now - v[0] < ADMISSION_CACHE_S}
            while len(self._admissions) >= ADMISSION_CACHE_MAX:
                self._admissions.pop(next(iter(self._admissions)))
        self._admissions[key] = (now, answer)
        return answer

    def session(self, tenant: Tenant, session_id: str, *, scope: Any) -> SessionRecord:
        return self._own_session(tenant, session_id, scope)

    def sessions(self, tenant: Tenant, tag: str | None = None, *, scope: Any) -> list[SessionRecord]:
        return self.dispatcher.sessions(tenant.name, upload_scope(scope), tag)

    def session_call(self, tenant: Tenant, session_id: str, body: Any, *, scope: Any) -> RenderResult:
        self._runnable(body.get("op") if isinstance(body, dict) else None)   # a work session names any op of its image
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

    #: How long one call for a chain's last step waits on the earlier steps before it answers ``STEP_RUNNING``.
    CHAIN_WAIT_S = 170.0

    async def load(self, tenant: Tenant, body: Any, *, session: bool) -> Any:
        """``_world`` off the loop, for the routes: the store read (one listing and one read) never holds every other
        caller. The answer goes to ``submit`` or ``open_session`` as ``loaded``. An op this engine does not offer is
        refused first: a saved chain would else run its earlier steps before ``submit`` refused the call itself."""
        self._runnable(body.get("op") if isinstance(body, dict) else None)
        accepted = self.dispatcher.accepted_session if session else self.dispatcher.accepted
        if not isinstance(body, dict) or "world" not in body:
            return None
        found: dict[str, Any] = {}
        loaded = await asyncio.get_running_loop().run_in_executor(
            None, lambda: self._world(tenant, body, accepted, session=session, found=found))
        if found.get("step", {}).get("inputs"):
            body["inputs"] = await self._step_inputs(tenant, body, **found)
        return loaded

    @staticmethod
    def _ran(step: Mapping[str, Any]) -> Callable[[Any], bool]:
        """Whether a call is this recipe step: its op (or the op it stands for) and every saved param."""
        return lambda call: ((call.op == step["op"] or target_op("call_start", {"op": call.op}) == step["op"])
                             and all(k in call.params and same_params(call.params[k], v) and same_params(v, call.params[k])
                                     for k, v in step["params"].items()))

    async def _step_inputs(self, tenant: Tenant, body: Mapping[str, Any], *, world: str, version: int,
                           steps: Sequence[Mapping[str, Any]], step: Mapping[str, Any]) -> list[dict[str, Any]]:
        """A chain step's extra inputs: each a named output of an earlier step's newest finished render of this same
        version, by its staging link. The caller sends none. An earlier step with no finished render is run here
        first, in order, so one call for the last step renders the whole version. The engine keeps nothing for it:
        each step is a call of its own under a key made from the caller's, so the same call sent again finds the
        steps already running or done. A chain still rendering after ``CHAIN_WAIT_S`` answers ``STEP_RUNNING``."""
        scope, by_id, views, inputs = body.get("scope"), {s["id"]: s for s in steps}, {}, []

        def rendered(step_id: str) -> list[RenderResult]:
            return [r for r in self.dispatcher.world_renders(tenant.name, scope, world, version, match=self._ran(by_id[step_id]))
                    if r.state == "succeeded"]

        # Every step still to run is one this engine offers, or none of them starts.
        todo, seen = [wire["step"] for wire in step["inputs"]], set()
        while todo:
            step_id = todo.pop()
            if step_id not in seen and not rendered(step_id):
                self._runnable(by_id[step_id]["op"])
                todo.extend(wire["step"] for wire in by_id[step_id].get("inputs") or ())
            seen.add(step_id)
        until = time.monotonic() + self.CHAIN_WAIT_S
        for wire in step["inputs"]:
            if wire["step"] not in views:
                done = rendered(wire["step"])
                call_id = done[0].call_id if done else await self._run_step(
                    tenant, body, world, version, by_id[wire["step"]], max(until - time.monotonic(), 0.0))
                views[wire["step"]] = await self.dispatcher.view(call_id)
            out = next((o for o in views[wire["step"]].outputs if o.get("path") == wire["path"]), None)
            if not (out or {}).get("url"):
                raise RenderRefusal("STEP_NEEDED", f"Step {wire['step']} wrote no readable {wire['path'][:255]}. "
                                    "Render it again, or fix the path in world.render.json.", 409,
                                    details={"step": wire["step"], "work_started": False})
            inputs.append({"name": wire["name"], "url": out["url"], "sha256": out["sha256"], "bytes": out["bytes"]})
        return inputs

    async def _run_step(self, tenant: Tenant, body: Mapping[str, Any], world: str, version: int,
                        step: Mapping[str, Any], seconds: float) -> str:
        """Run one earlier step of the chain for this version and wait for it: the id of its finished call."""
        seed = f"{body.get('idempotency_key')}\n{world}\n{version}\n{step['id']}"
        spec = self.offered.get(step["op"])
        if spec is None:
            raise RenderRefusal("BAD_REQUEST", f"Step {step['id']} names {step['op']}, which this engine does not offer")
        call = {"schema": CALL_SCHEMA, "op": step["op"], "op_version": spec.version, "inputs": [],
                "idempotency_key": "chain-" + hashlib.sha256(seed.encode()).hexdigest()[:40],
                "params": step["params"], "world": {"id": world, "version": version},
                **{k: body[k] for k in ("scope", "priority", "tag") if k in body}}
        started = self.submit(tenant, call, loaded=await self.load(tenant, call, session=False))
        result = started
        while not result.terminal and seconds > 0:
            result = await self.dispatcher.wait(started.call_id, min(seconds, WAIT_MAX_S))
            seconds -= WAIT_MAX_S
        details = {"step": step["id"], "call_id": started.call_id}
        if not result.terminal:
            raise RenderRefusal("STEP_RUNNING", f"Step {step['id']} is still rendering (call {started.call_id}). Send "
                                "the same call again to go on.", 409, details=details)
        if result.state != "succeeded":
            raise RenderRefusal("STEP_FAILED", f"Step {step['id']} {result.state} (call {started.call_id}). Read it "
                                "with call_get, fix the source or the recipe in a new version, or try again under a new idempotency_key.", 409,
                                details=details)
        return started.call_id

    def _world(self, tenant: Tenant, body: Any, accepted: Any, *, session: bool,
               found: dict[str, Any] | None = None) -> tuple[WorldLoad | None, tuple[Input, ...]]:
        """The world version a call or session body loads, and its files as inputs in path order; None and none for a
        body that names no world. A resend under an accepted key (``accepted``, the dispatcher's lookup) naming the
        same world takes the version and files that request froze; any other body reads the version now, the head
        when it names none."""
        if not isinstance(body, dict) or "world" not in body:
            return None, ()
        store = self._world_store()
        sent = sent_world(body["world"], session=session)
        prior = accepted(tenant.name, body.get("scope"), body.get("idempotency_key"))
        # A chain step's resend is read again: its extra inputs are wired from the earlier steps' renders each time.
        if (prior is not None and prior.world is not None and prior.world.sent == sent
                and all(i.name in prior.world.paths for i in prior.inputs)):
            return prior.world, tuple(prior.inputs)
        record = store.record(tenant.name, body.get("scope"), sent["id"], sent["version"])
        store.use(tenant.name, body.get("scope"), record)
        sources = record["files"]
        recipe = store.recipe(tenant.name, body.get("scope"), sources, complete=True)
        if recipe is not None:
            if session or sent["version"] is None or body.get("inputs") or body.get("items") or body.get("members"):
                raise RenderRefusal("BAD_REQUEST", "Render a numbered project with call_start and no extra inputs, "
                                    "members, session or batch. Branch to compare alternatives.")
            op = body.get("op")
            if "steps" in recipe:
                # One saved chain renders the version: a call is exactly one of its steps, pulled in order.
                step = next((s for s in recipe["steps"]
                             if isinstance(op, str) and (op == s["op"] or target_op("call_start", body) == s["op"])
                             and same_params(body.get("params", {}), s["params"])), None)
                if step is None:
                    raise RenderRefusal("BAD_REQUEST", "Use the op and params of one step saved in world.render.json. "
                                        "Edit the recipe to change this take.")
                if found is not None:
                    found.update(world=sent["id"], version=record["version"], steps=recipe["steps"], step=step)
            elif not isinstance(op, str) or (op != recipe["op"] and target_op("call_start", body) != recipe["op"]):
                raise RenderRefusal("BAD_REQUEST", "Use the operation saved in world.render.json")
            elif not same_params(body.get("params", {}), recipe["params"]):
                raise RenderRefusal("BAD_REQUEST", "Use the saved params. Edit the recipe to change this take.")
            sources = [f for f in sources if f["path"] != RECIPE]
        files = tuple(Input(f["path"], "", f["sha256"], f["bytes"]) for f in sources)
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
        if isinstance(body, dict) and "start" in body:
            if "fork" in body:
                raise RenderRefusal("BAD_REQUEST", "a world begins from a start or a fork, not both")
            try:
                from .guides import GUIDES  # noqa: PLC0415 - an install without the documents holds no start
            except ImportError:
                raise RenderRefusal("DOCS_NOT_FOUND", "this engine holds no starts: send the files", 404) from None
            body = {**{key: value for key, value in body.items() if key != "start"},
                    "files": GUIDES.started(body["start"], body.get("files"))}
        keys = set(body) - {"scope", "actor"} if isinstance(body, dict) else None
        if keys in ({"files"}, {"files", "idempotency_key"}, {"files", "name"}, {"files", "idempotency_key", "name"}):
            if "idempotency_key" in body and body["idempotency_key"] is None:
                raise RenderRefusal("BAD_REQUEST", "idempotency_key must be a string")
            return await store.create(tenant.name, body.get("scope"), body["files"], self.images,
                                      actor=body.get("actor"), idempotency_key=body.get("idempotency_key"),
                                      name=body.get("name"))
        fork = body.get("fork") if keys == {"fork"} else None
        if not isinstance(fork, dict) or set(fork) != {"world", "version"} or not version_number(fork["version"]):
            raise RenderRefusal("BAD_REQUEST", "the body is {scope?, actor?, name?, idempotency_key?, files: [{path, url, sha256, bytes}, "
                                "{path, content_base64} or {path, content}]} or {scope?, actor?, fork: {world, version}}")
        return await store.fork(tenant.name, body.get("scope"), fork["world"], fork["version"], self.images,
                                actor=body.get("actor"))

    async def world_change(self, tenant: Tenant, world_id: str, body: Any) -> dict[str, Any]:
        """The world's next version from file operations: ``{scope?, if_version?, actor?, write?, move?, delete?}``."""
        store = self._world_store()
        if not isinstance(body, dict) or not set(body) <= {"scope", "if_version", "actor", "write", "move", "delete",
                                                           "lock", "unlock"}:
            raise RenderRefusal("BAD_REQUEST", "the body is {scope?, if_version?, actor?, write?: [{path, url, sha256, "
                                "bytes}, {path, content_base64} or {path, content}], move?: [{from, to}], "
                                "delete?: [path], lock?: [path], unlock?: [path]}")
        head = await store.change(tenant.name, body.get("scope"), world_id,
                                  write=body.get("write"), move=body.get("move"), delete=body.get("delete"),
                                  if_version=body.get("if_version"), lock=body.get("lock"), unlock=body.get("unlock"),
                                  images=self.images, actor=body.get("actor"))
        self.dispatcher.note_world_head(tenant.name, body.get("scope"), world_id, head.get("files") or ())
        return head

    async def world_diff(self, tenant: Tenant, world_id: str, query: Mapping[str, str]) -> dict[str, Any]:
        """Two versions compared from their records (``world.Worlds.diff``): ``?version=`` (a) of this world against
        ``?to_world=&to_version=`` (b; the same world and its head when absent), ``prefix``, and ``hunks`` (``true``
        or ``1`` for line hunks of text files, ``false`` or ``0`` without; the verb layer sends a boolean as ``1``)."""
        if not set(query) <= {"scope", "version", "to_world", "to_version", "prefix", "hunks"}:
            raise RenderRefusal("BAD_REQUEST", "compare by ?scope=&version=&to_world=&to_version=&prefix=&hunks=")
        hunks = {"1": True, "true": True, "0": False, "false": False}.get(query.get("hunks", "0"))
        if hunks is None:
            raise RenderRefusal("BAD_REQUEST", "hunks is true or false (or 1 or 0)")
        return await self._world_store().diff(tenant.name, query.get("scope"), world_id, _version_arg(query.get("version")),
                                              query.get("to_world"), _version_arg(query.get("to_version")),
                                              prefix=query.get("prefix", ""), text=hunks)

    async def world_perf_check(self, tenant: Tenant, world_id: str, query: Mapping[str, str]) -> dict[str, Any]:
        """The cheap checks of one performance timeline (``world.Worlds.perf_check``): ``?timeline=&version=``."""
        if not set(query) <= {"scope", "version", "timeline"}:
            raise RenderRefusal("BAD_REQUEST", "check by ?scope=&version=&timeline=")
        return await self._world_store().perf_check(tenant.name, query.get("scope"), world_id,
                                                    _version_arg(query.get("version")), query.get("timeline"))

    async def world_wait(self, tenant: Tenant, world_id: str, body: Any) -> dict[str, Any]:
        """Holds the request until the world's head, a tag or a set of branches reaches a state (``world.Worlds.wait``),
        up to ``wait_s`` (at most ``WAIT_MAX_S``); no session or machine is held."""
        body = self._body_of(body, {"scope", "until", "wait_s"}, "{scope?, until, wait_s?}")
        wait_s = seconds_query(body.get("wait_s"))
        return await self._world_store().wait(tenant.name, body.get("scope"), world_id, body.get("until"), wait_s)

    async def world_group_open(self, tenant: Tenant, world_id: str, body: Any, *,
                               max_in_flight_cap: int | None = None) -> dict[str, Any]:
        """A group of members, each on its own branch of this world (``world.Worlds.group_open``)."""
        body = self._body_of(body, {"scope", "name", "version", "parent", "target", "budget", "admission", "members",
                                    "actor", "max_in_flight_cap"},
                             "{scope?, name, version?, parent?, target?, budget?, admission?, members?, actor?, max_in_flight_cap?}")
        caps = [c for c in (tenant.max_group_in_flight, max_in_flight_cap, body.get("max_in_flight_cap")) if c is not None]
        if any(not isinstance(c, int) or isinstance(c, bool) or c < 1 for c in caps):
            raise RenderRefusal("BAD_REQUEST", "max_in_flight_cap is a whole number from 1", 422)
        cap = min(caps) if caps else None
        return await self._world_store().group_open(
            tenant.name, body.get("scope"), world_id, body.get("name"), version=_version_arg(body.get("version")),
            parent=body.get("parent"), target=body.get("target"), budget=body.get("budget"),
            admission=body.get("admission"), members=body.get("members"), images=self.images, actor=body.get("actor"),
            max_in_flight_cap=cap)

    async def world_group_get(self, tenant: Tenant, world_id: str, group: str, query: Mapping[str, str]) -> dict[str, Any]:
        """The group with each member's state (``world.Worlds.group_get``)."""
        if not set(query) <= {"scope"}:
            raise RenderRefusal("BAD_REQUEST", "read a group by ?scope=")
        return await self._world_store().group_get(tenant.name, query.get("scope"), world_id, group)

    async def world_group_members(self, tenant: Tenant, world_id: str, group: str, body: Any) -> dict[str, Any]:
        """Members added (each a new branch) or removed (``world.Worlds.group_members``)."""
        body = self._body_of(body, {"scope", "add", "remove", "if_rev", "actor"},
                             "{scope?, add?, remove?, if_rev?, actor?}")
        return await self._world_store().group_members(tenant.name, body.get("scope"), world_id, group,
                                                       add=body.get("add"), remove=body.get("remove"),
                                                       if_rev=body.get("if_rev"), images=self.images,
                                                       actor=body.get("actor"))

    async def world_group_close(self, tenant: Tenant, world_id: str, group: str, body: Any) -> dict[str, Any]:
        """The group closed with each member's result head and the winner (``world.Worlds.group_close``)."""
        body = self._body_of(body, {"scope", "winner", "actor"}, "{scope?, winner?, actor?}")
        return await self._world_store().group_close(tenant.name, body.get("scope"), world_id, group,
                                                     winner=body.get("winner"), actor=body.get("actor"))

    async def world_render_diff(self, tenant: Tenant, world_id: str, body: Any) -> RenderResult:
        """One ``measure.visual`` call between two versions' renders (``measure_verbs.render_diff_request``): the
        reference is ``version`` of this world, the candidate ``to_world`` and ``to_version`` (this world's head when
        absent). Both versions are read now, off the loop; a resend under the key names the same sides, so it answers
        the same call."""
        store = self._world_store()
        side_a, side_b = measure_verbs.diff_sides(world_id, body)
        scope = body.get("scope")

        def read() -> Any:
            reference = store.record(tenant.name, scope, side_a["id"], side_a["version"])
            candidate = store.record(tenant.name, scope, side_b["id"], side_b["version"])
            if (store.recipe(tenant.name, scope, reference["files"]) is not None
                    and store.recipe(tenant.name, scope, candidate["files"]) is not None):
                return reference, candidate
            return measure_verbs.render_diff_request(world_id, body, reference, candidate)
        read_ = await asyncio.get_running_loop().run_in_executor(None, read)
        if len(read_) == 2:
            return await self._project_diff(tenant, body, *read_)
        call, world, files = read_
        return self.submit(tenant, call, loaded=(world, files))

    async def world_renders(self, tenant: Tenant, world_id: str, query: Mapping[str, Any]) -> dict[str, Any]:
        """``{world, version, renders: [{call_id, op, version, state, created_at, finished_at, outputs, error}]}``:
        the calls that rendered this world, newest first, one version's when ``version`` names it. The engine keeps a
        call's record about a day; ``call_get`` gives the links of one."""
        scope, version = query.get("scope"), _version_arg(query.get("version"))
        store = self._world_store()
        record = await asyncio.get_running_loop().run_in_executor(
            None, lambda: store.record(tenant.name, scope, world_id, version))
        asked = None if query.get("version") is None else record["version"]
        rows = self.dispatcher.world_renders(tenant.name, scope, world_id, asked)
        return {"world": world_id, "version": asked, "renders": [
            {"call_id": r.call_id, "op": r.op, "version": r.world["version"] if r.world else None, "state": r.state,
             "created_at": r.created_at, "finished_at": r.finished_at, "error": r.error,
             "outputs": [{k: o[k] for k in ("path", "sha256", "bytes", "media_type") if k in o} for o in r.outputs]}
            for r in rows]}

    async def _project_diff(self, tenant: Tenant, body: Mapping[str, Any], reference: Mapping[str, Any],
                            candidate: Mapping[str, Any]) -> RenderResult:
        """A render diff between two source-only versions: neither holds a frame, so each side's frames are the
        named outputs of that version's newest finished render, read by their staging links."""
        scope = body.get("scope")
        frames = measure_verbs.diff_paths(body, "frames", required=True)
        to_frames = measure_verbs.diff_paths(body, "to_frames", required=False) or frames
        noise, ids = (measure_verbs.diff_paths(body, k, required=False) for k in ("noise", "ids"))
        if body.get("edited") and not ids:
            raise RenderRefusal("BAD_REQUEST", "edited names objects of an ID pass: give ids")

        async def outputs(record: Mapping[str, Any], paths: Sequence[str]) -> list[Mapping[str, Any]]:
            done = await asyncio.get_running_loop().run_in_executor(
                None, lambda: self._kept_renders(tenant.name, scope, record))
            if not done:
                raise RenderRefusal("RENDER_MISSING", f"Version {record['version']} of world {record['world']} has no "
                                    "finished render here. Render it with call_start first.", 404)
            held = {o.get("path"): o for o in (await self.dispatcher.view(done[0].call_id)).outputs}
            for path in paths:
                if not (held.get(path) or {}).get("url"):
                    raise RenderRefusal("RENDER_MISSING", f"Call {done[0].call_id} (version {record['version']}) holds "
                                        f"no readable output {path[:255]}", 404)
            return [held[p] for p in paths]
        ref = await outputs(reference, [*frames, *noise, *ids])
        cand = await outputs(candidate, to_frames)
        inputs = [{"name": prefix + o["path"], "url": o["url"], "sha256": o["sha256"], "bytes": o["bytes"]}
                  for prefix, rows in ((measure_verbs.REFERENCE, ref), (measure_verbs.CANDIDATE, cand)) for o in rows]
        params = {k: body[k] for k in measure_verbs.DIFF_PARAMS if k in body}
        params.update(reference=[measure_verbs.REFERENCE + p for p in frames],
                      candidate=[measure_verbs.CANDIDATE + p for p in to_frames])
        if noise:
            params["noise"] = [measure_verbs.REFERENCE + p for p in noise]
        if ids:
            params["ids"] = [measure_verbs.REFERENCE + p for p in ids]
        op = measure_verbs.VISUAL_OP
        return self.submit(tenant, {"schema": CALL_SCHEMA, "op": op, "op_version": self.offered[op].version,
                                    "idempotency_key": body.get("idempotency_key"), "inputs": inputs, "params": params,
                                    **{k: body[k] for k in ("scope", "priority", "tag") if k in body}})

    def _kept_renders(self, tenant: str, scope: Any, record: Mapping[str, Any]) -> list[Any]:
        """The finished renders of a version, newest first. A promoted or merged version that holds exactly the files
        of the version it came from (``by``'s promote or merge, its second parent, or its first) keeps that version's
        renders: the same files are the same state, so a landed head is judged and tagged without a second render.
        Blocking (a few store reads); run it off the loop."""
        def done(rec: Mapping[str, Any]) -> list[Any]:
            return [r for r in self.dispatcher.world_renders(tenant, scope, rec["world"], rec["version"])
                    if r.state == "succeeded"]

        def held(rec: Mapping[str, Any]) -> set[tuple[str, str]]:
            return {(f["path"], f["sha256"]) for f in rec.get("files") or ()}
        found, same, todo, seen = done(record), held(record), [record], set()
        while not found and todo and len(seen) < 8:
            rec = todo.pop(0)
            refs = [*((rec.get("by") or {}).get(k) for k in ("promote", "merge")), rec.get("merged"), rec.get("parent")]
            for ref in refs:
                if not isinstance(ref, Mapping) or (key := (ref.get("world"), ref.get("version"))) in seen:
                    continue
                seen.add(key)
                try:
                    prev = self._world_store().record(tenant, scope, key[0], key[1])
                except RenderRefusal:
                    continue
                if held(prev) == same:
                    found = done(prev)
                    if found:
                        break
                    todo.append(prev)
        return found

    async def _render_reports(self, tenant: Tenant, scope: Any, record: Mapping[str, Any],
                              paths: Sequence[str]) -> dict[str, bytes]:
        """A source-only version holds no report, so each path is read from the newest finished render of that version
        that wrote it (a chain's judging step, or the render itself). A version with no finished render is
        ``RENDER_MISSING``; a path no render wrote is left out, and ranks as unmeasured."""
        done = await asyncio.get_running_loop().run_in_executor(
            None, lambda: self._kept_renders(tenant.name, scope, record))
        if not done:
            raise RenderRefusal("RENDER_MISSING", f"Version {record['version']} of world {record['world']} has no "
                                "finished render here. Render it with call_start first.", 404)
        read: dict[str, bytes] = {}
        for path in paths:
            for row in done:
                if any(o.get("path") == path for o in row.outputs):
                    raw = await self.dispatcher.read_output(row.call_id, path, READ_FILE_MAX_BYTES)
                    if raw is not None:
                        read[path] = raw
                    break
        return read

    async def world_compare(self, tenant: Tenant, world_id: str, body: Any) -> dict[str, Any]:
        """``render.compare.v1``: candidate versions ranked by their ``measure.*`` reports against a declared rubric
        (``measure_verbs.compare``), read from storage with no machine. The rubric is ``verifiers`` inline or ``env``,
        a ``render.env.v1`` file of this world; each candidate names its version (of this world, or ``world``) and the
        path of each verifier's ``metrics.json``: a file of that version, or, for a source-only project version
        (which may hold no report), an output of its newest finished render (``_render_reports``). A project version
        with no finished render (its render failed) ranks unmeasured below the rest; when none has one, the answer is
        ``RENDER_MISSING``."""
        store = self._world_store()
        verifiers, env, candidates = measure_verbs.compare_request(body)
        scope = body.get("scope")
        if env is not None:
            path = env["path"]
            raw = (await store.read_files(tenant.name, scope, world_id, _version_arg(env.get("version")), [path]))[path]
            doc = measure_verbs.json_of(raw, path)
            verifiers = doc.get("verifiers") if isinstance(doc, dict) and doc.get("schema") == "render.env.v1" else None
            if problems := measure_verbs.rubric_problems(verifiers):
                raise RenderRefusal("BAD_REQUEST", f"{path} is not a render.env.v1 rubric: {problems[0]}")
        rows, missing = [], []
        for cand in candidates:
            where, version = cand.get("world", world_id), _version_arg(cand.get("version"))
            paths = sorted(set(cand["reports"].values()))
            record = await asyncio.get_running_loop().run_in_executor(
                None, lambda: store.record(tenant.name, scope, where, version))
            project = await asyncio.get_running_loop().run_in_executor(
                None, lambda: store.recipe(tenant.name, scope, record["files"]) is not None)
            if project:
                try:
                    read = await self._render_reports(tenant, scope, record, paths)
                except RenderRefusal as refusal:   # a take whose render failed ranks unmeasured, below the rest
                    if refusal.code != "RENDER_MISSING":
                        raise
                    missing.append(refusal)
                    read = {}
            else:
                read = await store.read_files(tenant.name, scope, where, version, paths)
            reports = {vid: measure_verbs.json_of(read[p], p, quiet=True) if p in read else None
                       for vid, p in cand["reports"].items()}
            rows.append({**cand, "world": where, "reports": reports})
        if len(missing) == len(rows):
            raise missing[0]   # nothing rendered at all: say so rather than rank nothing
        return {**measure_verbs.compare(verifiers, rows), "world": world_id}

    # -- the merge queue of a target world (``worldqueue``) ------------------------------------------------------

    def _receipted_s(self, tenant: str, scope: str, kind: str, ident: str) -> float | None:
        """The machine seconds the engine's own record of a call (``meters.running_s``, else ``wall_s``) or a session
        (``meters.held_s``) holds, None when it holds no record of it for this tenant and scope (forgotten after
        ``RETAIN_S``, another key's, or never made)."""
        try:
            if kind == "session":
                if self.dispatcher.session_owner(ident) != (tenant, upload_scope(scope)):
                    return None
                meters = self.dispatcher.session(ident).meters
                value = meters.get("held_s")
            else:
                if self.dispatcher.owner(ident) != (tenant, upload_scope(scope)):
                    return None
                meters = self.dispatcher.record(ident).meters
                value = meters.get("running_s") if meters.get("running_s") is not None else meters.get("wall_s")
        except (RenderRefusal, KeyError, AttributeError):
            return None
        return float(value) if isinstance(value, (int, float)) and not isinstance(value, bool) else None

    def _queue(self) -> worldqueue.Queue:
        return worldqueue.Queue(self._world_store(), images=self.images, spend_of=self._receipted_s)

    async def world_queue(self, tenant: Tenant, world_id: str, verb: str, body: Any) -> dict[str, Any]:
        """One queue verb (``submit``, ``get``, ``run``, ``revert``, ``config``) on the target world; a landed or
        reverted head is noted for the dispatcher, as a promote's is."""
        body = {} if body is None else body
        if not isinstance(body, dict):
            raise RenderRefusal("BAD_REQUEST", "the body is a JSON object")
        answer = await getattr(self._queue(), verb)(tenant.name, body.get("scope"), world_id, body)
        head = answer.get("head")   # a landed train's or a revert's new version
        if isinstance(head, dict) and head.get("files") is not None:
            self.dispatcher.note_world_head(tenant.name, body.get("scope"), world_id, head.get("files") or ())
        return answer

    @staticmethod
    def _body_of(body: Any, keys: set[str], shape: str) -> dict[str, Any]:
        if not isinstance(body, dict) or not set(body) <= keys:
            raise RenderRefusal("BAD_REQUEST", f"the body is {shape}")
        return body

    async def world_branch(self, tenant: Tenant, world_id: str, body: Any) -> dict[str, Any]:
        """A named branch of the world (``world.Worlds.branch``)."""
        body = self._body_of(body, {"scope", "version", "name", "group", "actor"},
                             "{scope?, version?, name, group?, actor?}")
        return await self._world_store().branch(tenant.name, body.get("scope"), world_id,
                                                _version_arg(body.get("version")), body.get("name"),
                                                group=body.get("group"), images=self.images, actor=body.get("actor"))

    async def world_tag(self, tenant: Tenant, world_id: str, body: Any) -> dict[str, Any]:
        """An immutable name for one version (``world.Worlds.tag``)."""
        body = self._body_of(body, {"scope", "version", "name", "checks", "actor"},
                             "{scope?, version, name, checks?, actor?}")
        store, scope, version, checks = self._world_store(), body.get("scope"), body.get("version"), body.get("checks")

        def recipe() -> tuple[dict[str, Any] | None, list[Any]]:
            if not version_number(version):
                return None, []   # the store refuses it below
            record = store.record(tenant.name, scope, world_id, version)
            plan = store.recipe(tenant.name, scope, record["files"])
            return plan, (self._kept_renders(tenant.name, scope, record) if plan is not None else [])
        plan, rendered = await asyncio.get_running_loop().run_in_executor(None, recipe)
        if plan is not None:
            # A project's tag names a judged take: every check of its recipe answered, from media that exists.
            rows = checks if isinstance(checks, list) else []
            judged = [c for c in rows if isinstance(c, dict) and c.get("status") in ("pass", "fail")]
            if len(rows) < len(plan["checks"]) or not judged:
                raise RenderRefusal("JUDGE_REQUIRED", f"Judge this version before tagging it: send one checks entry "
                                    f"for each of the recipe's {len(plan['checks'])} checks, with status pass, fail "
                                    "or not_measured, at least one of them judged.", 409)
            if not rendered:
                raise RenderRefusal("JUDGE_REQUIRED", f"Version {version} has no finished render here. Render it with "
                                    "call_start, inspect the media, then tag it.", 409)
        return await store.tag(tenant.name, scope, world_id, version, body.get("name"), checks=checks,
                               actor=body.get("actor"))

    async def world_pin_bump(self, tenant: Tenant, world_id: str, body: Any) -> dict[str, Any]:
        """Each consumer's pin on this asset world moved to one of its tags, a branch a consumer
        (``world.Worlds.pin_bump``)."""
        body = self._body_of(body, {"scope", "tag", "consumers", "actor"}, "{scope?, tag, consumers: [{world, pin}], "
                             "actor?}")
        return await self._world_store().pin_bump(tenant.name, body.get("scope"), world_id, body.get("tag"),
                                                  body.get("consumers"), images=self.images, actor=body.get("actor"))

    async def world_promote(self, tenant: Tenant, world_id: str, body: Any) -> dict[str, Any]:
        """A branch's head as the world's next version (``world.Worlds.promote``)."""
        body = self._body_of(body, {"scope", "branch", "if_head", "actor"}, "{scope?, branch, if_head, actor?}")
        head = await self._world_store().promote(tenant.name, body.get("scope"), world_id, body.get("branch"),
                                                 body.get("if_head"), images=self.images, actor=body.get("actor"))
        self.dispatcher.note_world_head(tenant.name, body.get("scope"), world_id, head.get("files") or ())
        return head

    async def world_merge(self, tenant: Tenant, world_id: str, body: Any) -> dict[str, Any]:
        """Another version merged into the world's head at file level (``world.Worlds.merge``)."""
        body = self._body_of(body, {"scope", "theirs", "if_head", "into", "actor"},
                             "{scope?, theirs: {world, version?}, if_head?, into?, actor?}")
        answer = await self._world_store().merge(tenant.name, body.get("scope"), world_id, body.get("theirs"),
                                                 if_head=body.get("if_head"), into=body.get("into"),
                                                 images=self.images, actor=body.get("actor"))
        if answer["version"] is not None:
            self.dispatcher.note_world_head(tenant.name, body.get("scope"), world_id, answer["version"]["files"])
        return answer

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

    async def world_named(self, tenant: Tenant, name: Any, scope: Any) -> dict[str, Any]:
        """The world a create named, by that name (``world.Worlds.named``)."""
        return await self._world_store().named(tenant.name, scope, name)

    async def pack_check(self, tenant: Tenant, world_id: str, body: Any) -> dict[str, Any]:
        """A planned shot against an identity pack (``world.Worlds.pack_check``): ``{scope?, version?, pack,
        inputs}``."""
        if not isinstance(body, dict) or not {"pack", "inputs"} <= set(body) \
                or not set(body) <= {"scope", "version", "pack", "inputs", "voiced"}:
            raise RenderRefusal("BAD_REQUEST", "the body is {scope?, version?, pack, inputs: [{slot, sha256}], voiced?}")
        return await self._world_store().pack_check(tenant.name, body.get("scope"), world_id,
                                                    _version_arg(body.get("version")), body["pack"], body["inputs"],
                                                    body.get("voiced", False))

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

    async def erase_scope(self, tenant: Tenant, body: Any) -> dict[str, Any]:
        """Delete every world of one workspace's scope: a deleted account's saved versions. Behind the gateway's admin
        token (``POST /admin/worlds/erase``), so it is no verb and no app is ever offered it. ``body`` is ``{scope}`` and
        nothing else, and the scope is a workspace's own (``ERASE_SCOPE_RE``), so no call can name the default scope, a
        prefix or two scopes. Each world goes by ``world_delete``, which refuses one still held. Answers ``{scope,
        deleted, held, left}``: ``held`` are in use or being imported and ``left`` wait for the next call; the scope is
        empty only when all three are 0. The bytes go with the store's own sweep, an hour later."""
        if not isinstance(body, dict) or set(body) != {"scope"} or not isinstance(body["scope"], str) \
                or not ERASE_SCOPE_RE.fullmatch(body["scope"]):
            raise RenderRefusal("BAD_REQUEST", "the body is {scope}, one workspace's scope")
        scope = body["scope"]
        worlds, held = await self._world_store().live(tenant.name, scope)
        deleted = 0
        for world_id in worlds[:ERASE_WORLDS_MAX]:
            try:
                await self.world_delete(tenant, world_id, {"scope": scope, "actor": ERASE_ACTOR})
                deleted += 1
            except RenderRefusal as refusal:
                if refusal.code == "WORLD_HELD":
                    held += 1
                elif refusal.code != "WORLD_NOT_FOUND":
                    raise
        return {"scope": scope, "deleted": deleted, "held": held, "left": max(0, len(worlds) - ERASE_WORLDS_MAX)}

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
        self._runnable(body.get("op"))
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

    def drain(self, seconds: Any) -> dict[str, Any]:
        """Admit no new call or session for ``seconds`` (0 lifts it; ``Dispatcher.drain``), before a gateway deploy."""
        return {"draining_s": self.dispatcher.drain(seconds)}

    def engine(self) -> dict[str, Any]:
        """Which engine this is, as ``/health`` and ``ops_list`` carry it: ``protocol.engine_facts`` of the committed
        manifest and every offered row (``{version, contract, verbs_sha256, ops_sha256}``)."""
        return engine_facts(verbs_text(), self.ops())

    def health(self) -> dict[str, Any]:
        self.library.refresh_if_due()
        return {"contract": CONTRACT, "engine": self.engine(), "mode": self.mode if self.images else "off", "images": dict(self.images),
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
         "COMPARE_MAX": measure_verbs.COMPARE_MAX, "WAIT_MAX_S": WAIT_MAX_S, "GROUP_ADD_MAX": GROUP_ADD_MAX, "GROUP_MEMBERS_MAX": GROUP_MEMBERS_MAX,
         "GROUP_LEVELS_MAX": GROUP_LEVELS_MAX}

_STR, _INT, _NUM, _BOOL, _OBJ = ({"type": "string"}, {"type": "integer"}, {"type": "number"}, {"type": "boolean"},
                                 {"type": "object"})
_SCOPE = {"type": "string", "description": "The partition of this key's storage; absent is the default one."}
_VERSION = {"type": ["integer", "string"], "description": "A version number, or head."}
_LINKED = {"type": "object", "properties": {"name": _STR, "url": _STR, "sha256": _STR, "bytes": _INT},
           "description": "{name, url, sha256, bytes}, or {name, ref} or {name, ref, sha256} for a library file, or, in "
                          "call_start, {name, job, path} for an output of your own finished job."}
_INPUTS = {"type": "array", "items": _LINKED}
_WORLD_FILES = {"type": "array",
                "description": "Each {path, url, sha256, bytes}, {path, content_base64}, or {path, content}: text, "
                               "written as UTF-8, for a script or a note.",
                "items": {"type": "object", "properties": {"path": _STR, "url": _STR, "sha256": _STR, "bytes": _INT,
                                                           "content_base64": _STR, "content": _STR},
                          "required": ["path"]}}
_WORLD_START = {"type": "object", "description": "A route's start by its name, in place of its files.",
                "properties": {"name": {**_STR, "description": "start.name of render_routes, with its @hash."},
                               "goal": {**_STR, "description": "What the person asked for, in one line."},
                               "style": {**_STR, "description": "How it must look, in one line."},
                               "checks": {"type": "array", "items": _STR, "description": "What must hold for it to be right."}},
                "required": ["name", "goal", "style", "checks"]}
_PRIORITY = {"type": "string", "enum": list(PRIORITIES)}
_WORLD_NAME = {"type": "string", "description": "1-64 of [A-Za-z0-9_.:-], starting with a letter or digit; one world "
               "per name in a scope, its id derived from the name."}
_KEY = {"type": "string", "description": "8-128 of [A-Za-z0-9_.:-]; the same key and body answer the same record."}
_TAG = {"type": "string", "description": "1-63 of [A-Za-z0-9_.-]."}
_ACTOR = {"type": "string", "description": "1-63 of [A-Za-z0-9_.-]: a label for who among cooperating agents made "
          "this, kept on the version it makes; never an identity (the key is)."}


async def _ops_list(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    facts = {"host": dict(host.host)} if getattr(host, "host", None) is not None else {}
    return {"contract": CONTRACT, "engine": host.engine(), **facts, "ops": host.ops(tenant)}


async def _upload_slots(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    if not isinstance(body, dict) or "files" not in body or not set(body) <= {"files", "scope"}:
        raise RenderRefusal("BAD_REQUEST", "the body is {scope?, files: [{name, sha256, bytes}]}")
    return {"uploads": await host.uploads(tenant, body["files"], body.get("scope"))}


async def _call_start(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    body = await host.job_inputs(tenant, body)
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
    loaded = await host.load(tenant, body, session=True)
    return host.open_session(tenant, body, loaded=loaded, admission=await host.admission(tenant, body)).to_json()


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


async def _world_named(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    return await host.world_named(tenant, query.get("name"), query.get("scope"))


async def _pack_check(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    return await host.pack_check(tenant, path["world_id"], body)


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


async def _world_renders(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    return await host.world_renders(tenant, path["world_id"], query)


async def _world_diff(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    return await host.world_diff(tenant, path["world_id"], query)


async def _world_perf_check(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    return await host.world_perf_check(tenant, path["world_id"], query)


async def _world_wait(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    return await host.world_wait(tenant, path["world_id"], body)


async def _world_group_open(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    return await host.world_group_open(tenant, path["world_id"], body)


async def _world_group_get(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    return await host.world_group_get(tenant, path["world_id"], path["group"], query)


async def _world_group_members(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    return await host.world_group_members(tenant, path["world_id"], path["group"], body)


async def _world_group_close(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    return await host.world_group_close(tenant, path["world_id"], path["group"], body)


async def _world_render_diff(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    result = await host.world_render_diff(tenant, path["world_id"], body)
    return (await host.view(tenant, result.call_id, scope=body.get("scope"))).to_json()


async def _world_compare(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    return await host.world_compare(tenant, path["world_id"], body)


async def _world_branch(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    return await host.world_branch(tenant, path["world_id"], body)


async def _world_tag(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    return await host.world_tag(tenant, path["world_id"], body)


async def _world_pin_bump(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    return await host.world_pin_bump(tenant, path["world_id"], body)


async def _world_promote(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    return await host.world_promote(tenant, path["world_id"], body)


async def _world_merge(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    return await host.world_merge(tenant, path["world_id"], body)


async def _world_call(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    result = host.world_call(tenant, path["world_id"], body)
    return (await host.view(tenant, result.call_id, scope=body.get("scope"))).to_json()


def _queue_call(name: str) -> Any:
    verb = name.removeprefix("world_queue_")

    async def call(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
        if name == "world_queue_get":
            body = {"scope": query.get("scope")} if query.get("scope") else {}
        return await host.world_queue(tenant, path["world_id"], verb, body)
    return call


async def _verb_list(host: Any, tenant: Tenant, path: dict, query: dict, body: Any) -> Any:
    return manifest(table(), FACTS)


VERBS = (
    Verb("ops_list", "GET", "/render/ops", arguments(), "render.ops.v1",
         "Lists the ops this key may call: each op's name, version, params, limits and guidance, its output slot "
         "count, and whether a machine tier for it is available now. Read it before call_start, which names an op by "
         "the name and version listed here.",
         "read", "none", call=_ops_list),
    Verb("upload_slots", "POST", "/render/uploads",
         arguments(("files",), files={"type": "array", "items": {
             "type": "object", "properties": {"name": _STR, "sha256": _STR, "bytes": _INT},
             "required": ["name", "sha256", "bytes"]}}, scope=_SCOPE),
         "render.uploads.v1",
         "Asks for upload slots for files a call will read. For each {name, sha256, bytes} the answer gives the url "
         "to name as that input, and, unless present is true (the engine already holds those bytes), an upload_url "
         "to PUT the bytes to with the header x-ms-blob-type: BlockBlob before expires_at. Uploads are kept under "
         "scope: a call, session or world write names them only with the same scope.",
         "write", "files", call=_upload_slots),
    Verb("call_start", "POST", "/render/calls",
         arguments(("schema", "op", "op_version", "idempotency_key"), schema={"const": CALL_SCHEMA}, op=_STR,
                   op_version=_INT, idempotency_key=_KEY, inputs=_INPUTS, params=_OBJ, members=_OBJ,
                   outputs={"type": "array"},
                   limits={"type": "object", "properties": {"wall_s": _INT, "hold_s": _INT, "deadline_s": _INT}},
                   priority=_PRIORITY, image_id=_STR, tag=_TAG, items={"type": "array", "items": _OBJ}, scope=_SCOPE,
                   world={"type": "object", "properties": {"id": _STR, "version": _INT}, "required": ["id"]}),
         RESULT_SCHEMA,
         "Starts one op as a call and answers its record at once, queued or running; follow it with call_wait. op, "
         "op_version and params are as ops_list describes them. An input is named by link and hash, or by a library "
         "address of at most {LIBRARY_REF_MAX} characters as {name, ref}. world: {id, version?} loads that world "
         "version's files as inputs under their paths. For a project, pin a number and use world_files.render op and "
         "params with no other inputs. Other worlds default to head. items holds up to "
         "{MAX_ITEMS} variants of params, answered in one record. The same idempotency_key with the same body "
         "answers the same call; with another body it is refused IDEMPOTENCY_CONFLICT. A refusal that carries "
         "retry_after_s started nothing: send the same body again after that many seconds. A queued call's waiting "
         "says expected_wait_s; limits.deadline_s (1 to 3600) refuses it at once RENDER_DEADLINE_UNREACHABLE when "
         "that wait is longer, and fails it RENDER_DEADLINE_PASSED if it is still waiting then.",
         "compute", "files", call=_call_start),
    Verb("call_list", "GET", "/render/calls", arguments(("tag",), tag=_TAG, open=_BOOL, scope=_SCOPE),
         "render.call_list.v1",
         "Lists this key's calls in scope that carry tag, as {calls: [record]}. open: true lists only the calls that "
         "have not settled.",
         "read", "files", call=_call_list),
    Verb("call_get", "GET", "/render/calls/{call_id}", arguments(("call_id",), call_id=_STR, scope=_SCOPE),
         RESULT_SCHEMA,
         "One call's record now, with fresh links to its outputs. It does not wait; call_wait does. Name the scope "
         "the call was started in: in any other the call is not found.",
         "read", "files", call=_call_get),
    Verb("call_wait", "POST", "/render/calls/{call_id}/wait",
         arguments(("call_id",), call_id=_STR, seconds=_NUM, scope=_SCOPE), RESULT_SCHEMA,
         "Holds until the call settles or seconds pass, then answers its record. seconds is 0 to {WAIT_MAX_S}; absent "
         "means {WAIT_MAX_S}. An agent should name 45 and wait again while the state is queued or running. Name the "
         "scope the call was started in.",
         "read", "files", query=("seconds", "scope"), call=_call_wait),
    Verb("call_cancel", "POST", "/render/calls/{call_id}/cancel", arguments(("call_id",), call_id=_STR, scope=_SCOPE),
         RESULT_SCHEMA,
         "Cancels an open call and answers its record. For a settled call that kept its worker (limits.hold_s), "
         "deletes the worker now and leaves the state as it was. Safe to repeat. Name the scope the call was started "
         "in.",
         "compute", "files", query=("scope",), call=_call_cancel),
    Verb("tag_cancel", "POST", "/render/cancel", arguments(("tag",), tag=_TAG, scope=_SCOPE), "render.tag_cancel.v1",
         "Cancels every open call of this key in scope that carries tag, closes its sessions there and deletes their "
         "workers; answers {calls_cancelled, workers_deleted, batch_jobs, sessions_closed}. Safe to repeat.",
         "compute", "files", query=("scope",), call=_tag_cancel),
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
         "compute", "files", call=_session_open),
    Verb("session_list", "GET", "/render/sessions", arguments(tag=_TAG, scope=_SCOPE), "render.session_list.v1",
         "Lists this key's sessions opened in scope as {sessions: [record]}; with tag, only those that carry it.",
         "read", "files", call=_session_list),
    Verb("session_get", "GET", "/render/sessions/{session_id}",
         arguments(("session_id",), session_id=_STR, scope=_SCOPE), SESSION_SCHEMA,
         "One session's record: its state, the time it has held its machine, when it expires and whether it is busy. "
         "Name the scope the session was opened in: in any other it is not found.",
         "read", "files", call=_session_get),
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
         "compute", "files", query=("scope", "wait_s"), call=_session_call),
    Verb("session_close", "POST", "/render/sessions/{session_id}/close",
         arguments(("session_id",), session_id=_STR, scope=_SCOPE), SESSION_SCHEMA,
         "Ends the session now, deletes its worker and answers its record. Safe to repeat. Name the scope the session "
         "was opened in.",
         "compute", "files", query=("scope",), call=_session_close),
    Verb("world_create", "POST", "/render/worlds",
         arguments(scope=_SCOPE, actor=_ACTOR, files=_WORLD_FILES, start=_WORLD_START, idempotency_key=_KEY, name=_WORLD_NAME,
                   fork={"type": "object", "properties": {"world": _STR, "version": _INT},
                         "required": ["world", "version"]}),
         WORLD_VERSION_SCHEMA,
         "For creative work, read the worlds skill and start with world.render.json and declared sources only. "
         "Makes a new world and answers its version 0. A route's start is laid down by its name: send start, and in files "
         "only what you change or add. Otherwise send exactly one of files (at most {WORLD_MAX_FILES}, each by "
         "link and hash, or inline as content_base64 or as text in content) and fork ({world, version}), which copies no bytes and leaves "
         "its source alone. Only a creation from files accepts idempotency_key, or a name (not both), which "
         "world_named finds it by later. The same key or name, actor, paths, "
         "hashes and sizes return the original version 0 even with fresh links. A change conflicts and a deleted "
         "world stays deleted. A world is read and changed only in the scope it was made in.",
         "write", "world_write", call=_world_create),
    Verb("world_named", "GET", "/render/worlds", arguments(("name",), name=_WORLD_NAME, scope=_SCOPE),
         "render.world_history.v1",
         "The world a world_create named, found by that name: its head and versions as world_history answers them, "
         "with name. WORLD_NOT_FOUND when no world in this scope carries the name.",
         "read", "world_read", call=_world_named),
    Verb("world_pack_check", "POST", "/render/worlds/{world_id}/pack_check",
         arguments(("world_id", "pack", "inputs"), world_id=_STR, scope=_SCOPE, version=_VERSION, pack=_WORLD_NAME,
                   inputs={"type": "array", "items": {"type": "object", "properties": {"slot": _STR, "sha256": _STR},
                                                      "required": ["slot", "sha256"]}},
                   voiced={"type": "boolean", "description": "True when the person speaks in the shot."}),
         "render.pack_check.v1",
         "Read the render-box-identity skill first. Checks a planned shot of one person against the identity pack "
         "saved in the world at packs/<pack>/pack.json (render.identity_pack.v1: name, identity paragraph, "
         "references [{slot, path, sha256}], required slots, face_match {op, min_similarity}, sets, voice {path, sha256, "
         "tag raw or generated, source, consent}). inputs are the shot's reference files by slot and sha256; voiced "
         "is true when the person speaks. Answers {world, version, pack, filled, empty, identity, voice, "
         "references, sets, face_match}. Refuses PACK_VOICE_NOT_RECORDED for a voiced shot whose pack voice is "
         "absent or generated (a real recording is needed), PACK_SLOT_EMPTY when a required slot is empty, PACK_FILE_CHANGED "
         "when a pack file or an input is not the manifest's file, PACK_SLOT_UNKNOWN, PACK_NOT_FOUND and "
         "PACK_INVALID. Run it before every generation of that person and face_match's op after.",
         "read", "world_read", call=_pack_check),
    Verb("world_history", "GET", "/render/worlds/{world_id}", arguments(("world_id",), world_id=_STR, scope=_SCOPE),
         "render.world_history.v1",
         "The world's head and the list of its versions, as {world, head, versions}; each version says who made it "
         "(actor, the label its maker sent) and how (by: file, session and call, fork or create).",
         "read", "world_read", call=_world_history),
    Verb("world_version", "GET", "/render/worlds/{world_id}/versions/{version}",
         arguments(("world_id", "version"), world_id=_STR, version=_VERSION, scope=_SCOPE), WORLD_VERSION_SCHEMA,
         "One whole version of the world, each file with a read link that lasts an hour: the download of any "
         "version. version is a number or head.",
         "read", "world_read", call=_world_version),
    Verb("world_files", "GET", "/render/worlds/{world_id}/files",
         arguments(("world_id",), world_id=_STR, scope=_SCOPE, version=_VERSION, prefix=_STR, path=_STR),
         "render.world_files.v1",
         "A full project listing includes render, the saved recipe and creative checks. "
         "Lists a version's files as {world, version, files: [{path, sha256, bytes}]}, all of them or those under "
         "prefix; or, with path, reads one file as {world, version, path, sha256, bytes, url}, a read link that "
         "lasts an hour. Send prefix or path, never both. version is a number or head, the default.",
         "read", "world_read", call=_world_files),
    Verb("world_change", "POST", "/render/worlds/{world_id}/files",
         arguments(("world_id",), world_id=_STR, scope=_SCOPE, if_version=_INT, actor=_ACTOR, write=_WORLD_FILES,
                   move={"type": "array", "items": {"type": "object", "properties": {"from": _STR, "to": _STR},
                                                    "required": ["from", "to"]}},
                   delete={"type": "array", "items": _STR}, lock={"type": "array", "items": _STR},
                   unlock={"type": "array", "items": _STR}),
         WORLD_VERSION_SCHEMA,
         "Makes the world's next version from file operations and answers its record: write (files as in "
         "world_create), move ([{from, to}]) and delete ([path]). A version lists at most {WORLD_MAX_FILES} files. "
         "With if_version the change is refused WORLD_MOVED when a path it names changed after that version, and "
         "otherwise lands on the head, keeping the other changes; without it the change lands on whatever the head is. "
         "A path owners.json marks shared (and owners.json and world.types.json themselves) needs if_version "
         "(WORLD_IF_VERSION_REQUIRED). On a named branch a path owners.json gives another branch is PATH_NOT_OWNED: "
         "write the request to inbox/ instead. lock takes paths for 30 minutes in actor's name and unlock releases "
         "them; another actor's live lock is WORLD_PATH_LOCKED.",
         "write", "world_write", call=_world_change),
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
         "compute", "world_write", call=_world_call),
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
         "read", "world_read", call=_world_events),
    Verb("world_delete", "POST", "/render/worlds/{world_id}/delete",
         arguments(("world_id",), world_id=_STR, scope=_SCOPE, if_version=_INT, actor=_ACTOR),
         "render.world_deleted.v1",
         "Deletes the world: from now on every verb answers WORLD_NOT_FOUND for it. Files another world of this "
         "scope still lists (a fork, its source) stay; the rest are removed within a day. Refused WORLD_HELD while "
         "a session is open on the world or a call that loaded it is still running. With if_version, only while "
         "the head is that version. Safe to repeat: a deleted world answers its deletion again, already: true.",
         "write", "world_write", call=_world_delete, destructive=True),
    Verb("world_export", "POST", "/render/worlds/{world_id}/export",
         arguments(("world_id",), world_id=_STR, scope=_SCOPE,
                   versions={"type": ["string", "object"], "description": "all (the default), head, or {from, to}: "
                             "the versions the bundle carries."}),
         "render.world_bundle_link.v1",
         "Packs versions of the world into one bundle file, a plain tar that another engine imports with "
         "world_import, and answers {world, bundle, content, versions, files, bytes, url, expires_at}: url reads the "
         "file for an hour. bundle names the file's exact bytes; content names its versions, parents and files, and "
         "is the same on every engine the world moves to. The same versions export to the same file.",
         "read", "world_read", call=_world_export),
    Verb("world_import", "POST", "/render/worlds/import",
         arguments(("bundle",), scope=_SCOPE, actor=_ACTOR,
                   bundle={"type": "object", "properties": {"url": _STR, "bytes": _INT}, "required": ["url", "bytes"]}),
         WORLD_VERSION_SCHEMA,
         "Makes a new world from a bundle another engine exported (world_export) and answers its head version, with "
         "imported: {bundle, source_world, versions, already}. bundle is {url, bytes}: the export's url, or the url of "
         "an upload slot the file was put to. The new world has its own id and the same version numbers, each "
         "naming its origin, and every file is checked against its hash when a call loads it. The same bundle "
         "imported again in this scope answers the same world, already: true.",
         "write", "world_write", call=_world_import),
    Verb("world_renders", "GET", "/render/worlds/{world_id}/renders",
         arguments(("world_id",), world_id=_STR, scope=_SCOPE, version=_VERSION),
         "render.world_renders.v1",
         "The calls that rendered this world, newest first, as {world, version, renders: [{call_id, op, version, "
         "state, created_at, finished_at, outputs, error}]}; version narrows it to one version. Use it to find the "
         "media of a version and of its parent before judging them; call_get gives one call's links. The engine "
         "keeps a call's record about a day.",
         "read", "world_read", call=_world_renders),
    Verb("world_diff", "GET", "/render/worlds/{world_id}/diff",
         arguments(("world_id",), world_id=_STR, scope=_SCOPE, version=_VERSION, to_world=_STR, to_version=_VERSION,
                   prefix=_STR, hunks=_BOOL),
         "render.world_diff.v1",
         "Compares two versions from storage alone, in milliseconds: version of this world (a) against to_version "
         "of to_world (b; this world and its head when absent). Answers {a, b, added, removed, changed, unchanged, "
         "cut}: added and removed list {path, sha256, bytes}; changed lists {path, a, b, type, derived} and, with "
         "hunks: true, unified line hunks for each text file up to 256 KiB on both sides. A branch or fork "
         "compares with its source the same way. A file world.types.json types as curves, cue, panels, timeline, "
         "midi_region or json lists its changed units instead (channel and frame, note, panel or clip field).",
         "read", "world_read", call=_world_diff),
    Verb("world_perf_check", "GET", "/render/worlds/{world_id}/perf",
         arguments(("world_id", "timeline"), world_id=_STR, scope=_SCOPE, version=_VERSION, timeline=_STR),
         "render.perf_check.v1",
         "Checks one performance timeline (studio.timeline.v1: the shot's frame clock, with lanes of face, body, "
         "voice, cue and camera clips) in milliseconds, from storage, with no machine. Answers {score, pass, lanes, "
         "failures, more}: schema (files held, derived layers built from the current source), sync (a clip's sync "
         "target within tolerance.sync_frames), gaps_overlaps (exclusive lanes never overlap, camera lanes cover "
         "every frame), curves (ARKit-52 face channels within 0 to 1, body within limits, keys inside their clip) "
         "and line_length (a voice clip matches its WAV within tolerance.line_frames). Each failure names its lane, "
         "code and clip; a check that could not measure fails. Run it before world_promote and after a merge.",
         "read", "world_read", call=_world_perf_check),
    Verb("world_branch", "POST", "/render/worlds/{world_id}/branches",
         arguments(("world_id", "name"), world_id=_STR, scope=_SCOPE, version=_VERSION, name=_TAG, group=_TAG,
                   actor=_ACTOR),
         WORLD_VERSION_SCHEMA,
         "Makes a named branch of the world at version (head when absent): a new world whose version 0 lists that "
         "version's files and copies no bytes; every version of it carries branch: {name, trunk, group}. The name is "
         "the branch's owner name in owners.json and is taken once per world (WORLD_BRANCH_EXISTS names the branch "
         "it went to). Work on the branch with world_change by its own world id, then world_merge or world_promote.",
         "write", "world_write", call=_world_branch),
    Verb("world_tag", "POST", "/render/worlds/{world_id}/tags",
         arguments(("world_id", "version", "name"), world_id=_STR, scope=_SCOPE, version=_INT, name=_TAG,
                   checks={"type": "array", "items": {"type": "object", "properties": {
                       "id": _STR, "status": {"type": "string", "enum": ["pass", "fail", "not_measured"]},
                       "report_sha256": _STR}, "required": ["id", "status"]}},
                   actor=_ACTOR),
         "render.world_tag.v1",
         "Names one version of the world for good, with the checks that passed before it: a target children rebase "
         "onto. A tag never moves: the same name on another version is WORLD_TAG_EXISTS, and on the same version it "
         "answers the first tag, already: true. world_history lists the tags.",
         "write", "world_write", call=_world_tag),
    Verb("world_pin_bump", "POST", "/render/worlds/{world_id}/pin-bumps",
         arguments(("world_id", "tag", "consumers"), world_id=_STR, scope=_SCOPE, tag=_TAG,
                   consumers={"type": "array", "minItems": 1, "maxItems": 32, "items": {
                       "type": "object", "properties": {"world": _STR, "pin": _TAG}, "required": ["world", "pin"]}},
                   actor=_ACTOR),
         "render.world_pin_bump.v1",
         "Moves the pin each consumer world holds on this asset world to the asset's tag, one branch a consumer, so a "
         "shared asset goes out a world at a time and a world that regresses stays on its old pin. Each consumer's "
         "head must hold pins.json ({pins: [{name, world, version, tag?, interface?}]}) with that pin naming this "
         "world. For each it makes the branch pin-<pin>-<tag> with only that pin moved, and answers from (the pin as it "
         "stood), branch and interface_changed: whether the tag's interface hash (world.types.json's interface: true "
         "paths, recorded by world_tag) differs from the pin's, null when either has none. It never merges or "
         "promotes: check the branch, then world_promote it. A pin already at the tag, or a branch already made, "
         "answers already: true.",
         "write", "world_write", call=_world_pin_bump),
    Verb("world_promote", "POST", "/render/worlds/{world_id}/promote",
         arguments(("world_id", "branch", "if_head"), world_id=_STR, scope=_SCOPE, branch=_STR, if_head=_INT,
                   actor=_ACTOR),
         WORLD_VERSION_SCHEMA,
         "Lands a branch (its world id) as this world's next version, its files exactly the branch head's, by: "
         "{promote}. if_head is this world's head as you read it: if the head moved, WORLD_MOVED with head, and of "
         "two promotes on one head only one lands. A branch that does not hold that head is WORLD_MOVED with merge: "
         "true (world_merge this world into the branch first); one that still holds conflicts/ is MERGE_CONFLICTED.",
         "write", "world_write", call=_world_promote),
    Verb("world_merge", "POST", "/render/worlds/{world_id}/merge",
         arguments(("world_id", "theirs"), world_id=_STR, scope=_SCOPE,
                   theirs={"type": "object", "properties": {"world": _STR, "version": _INT}, "required": ["world"]},
                   if_head=_INT, into=_TAG, actor=_ACTOR),
         "render.world_merge.v1",
         "Merges theirs ({world, version?}, head when absent) into this world's head, file by file against their "
         "nearest common version: a change on one side is taken, text changed on both sides is merged by lines, and "
         ".blend files, bakes, images, video, audio and world.types.json's derived paths are never merged. Answers "
         "state already (nothing to do), merged (the next version, with two parents) or conflicted: a merge branch "
         "(into, or merge-<world>-<version>) holding everything that merged, conflict markers in text, and one "
         "conflicts/<n>.json per conflict {path, type, base, ours, theirs, keys, rule, suggestion, choices}. A derived "
         "path whose sources changed is left out, to be rebuilt. Settle each with the render-box-merge skill, delete "
         "the conflicts/ files, then world_promote the merge branch.",
         "write", "world_write", call=_world_merge),
    Verb("world_wait", "POST", "/render/worlds/{world_id}/wait",
         arguments(("world_id", "until"), world_id=_STR, scope=_SCOPE,
                   until={"type": "object", "description": "Exactly one of {head_above: version}, {tag: name} or "
                          "{branches: {worlds: [world id] or group: name, state: changed, settled or deleted, need: "
                          "all or any}}."},
                   wait_s={"type": "number", "description": "0 to 180 seconds to hold; absent is 180."}),
         "render.world_wait.v1",
         "Holds one request until the world's head passes a version, a tag appears, or a set of branches (named, or a "
         "group's live members) reaches a state: changed (past version 0), settled (verdict.json at the branch root) "
         "or deleted, for all of them or any. Answers {met, waited_s, head?, tag?, branches?: [{world, state, head}]} "
         "as soon as the condition holds, or met: false when wait_s runs out. It holds no session and no machine, "
         "so a coordinator waits on many branches with one request instead of polling each.",
         "read", "world_read", call=_world_wait),
    Verb("world_group_open", "POST", "/render/worlds/{world_id}/groups",
         arguments(("world_id", "name"), world_id=_STR, scope=_SCOPE, name=_TAG, version=_VERSION,
                   parent={"type": "object", "properties": {"world": _STR, "name": _TAG},
                           "description": "{world, name} of the open group this one nests under."},
                   target=_STR,
                   budget={"type": "object", "properties": {"machine_s": {"type": "number"},
                                                            "credits": {"type": "number"}}},
                   admission={"type": "object", "properties": {
                       "per_minute": _INT, "max_in_flight": _INT,
                       "priority": _PRIORITY}},
                   members={"type": "array", "items": {"type": "object", "properties": {
                       "name": _TAG, "brief": _STR, "env": _STR,
                       "budget": {"type": "object", "properties": {"machine_s": {"type": "number"},
                                                                   "credits": {"type": "number"}}}},
                       "required": ["name"]}},
                   actor=_ACTOR),
         "render.group.v1",
         "Opens a group of members on this world at version (head when absent): one record, groups/<name>, and one "
         "branch per member (<group>.<member>, forked with no bytes copied). A member is {name, brief, budget, env}. "
         "parent nests the group under an open group, at most {GROUP_LEVELS_MAX} levels; target is the world its "
         "results land in (this world when absent). budget and admission ({per_minute, max_in_flight, priority}: how "
         "fast the engine admits the members' sessions onto machines) are declared here and read by the engine. At "
         "most {GROUP_ADD_MAX} members a call, {GROUP_MEMBERS_MAX} in all. Follow the members with world_wait.",
         "write", "world_write", call=_world_group_open),
    Verb("world_group_get", "GET", "/render/worlds/{world_id}/groups/{group}",
         arguments(("world_id", "group"), world_id=_STR, group=_TAG, scope=_SCOPE),
         "render.group.v1",
         "The group's current revision with status: each member's state read from its branch now (open, changed, "
         "settled when its head holds verdict.json, removed or deleted), its head and verdict hash, and the count per "
         "state.",
         "read", "world_read", call=_world_group_get),
    Verb("world_group_members", "POST", "/render/worlds/{world_id}/groups/{group}/members",
         arguments(("world_id", "group"), world_id=_STR, group=_TAG, scope=_SCOPE,
                   add={"type": "array", "items": {"type": "object", "properties": {
                       "name": _TAG, "brief": _STR, "env": _STR, "budget": {"type": "object"}},
                       "required": ["name"]}},
                   remove={"type": "array", "items": _TAG}, if_rev=_INT, actor=_ACTOR),
         "render.group.v1",
         "Adds members (each a new branch from the group's base) or removes them (marked removed; the branch stays "
         "until world_delete). if_rev is the revision you read: GROUP_MOVED when another change landed first. A "
         "closed group is GROUP_CLOSED.",
         "write", "world_write", call=_world_group_members),
    Verb("world_group_close", "POST", "/render/worlds/{world_id}/groups/{group}/close",
         arguments(("world_id", "group"), world_id=_STR, group=_TAG, scope=_SCOPE, winner=_TAG, actor=_ACTOR),
         "render.group.v1",
         "Closes the group: results records each member's branch head as it stands and winner names one member. The "
         "versions it names are kept by the retention policy. Branches stay until world_delete; land the winner with "
         "world_promote.",
         "write", "world_write", call=_world_group_close),
    Verb("world_render_diff", "POST", "/render/worlds/{world_id}/render_diff",
         arguments(("world_id", "frames", "idempotency_key"), world_id=_STR, scope=_SCOPE, version=_VERSION,
                   to_world=_STR, to_version=_VERSION, frames={"type": "array", "items": _STR},
                   to_frames={"type": "array", "items": _STR}, noise={"type": "array", "items": _STR},
                   ids={"type": "array", "items": _STR}, edited={"type": "array", "items": _STR},
                   lanes={"type": "array", "items": _STR}, expect={"type": "string", "enum": ["same", "changed"]},
                   idempotency_key=_KEY, priority=_PRIORITY, tag=_TAG, width=_INT, height=_INT, fps=_NUM,
                   pixel_threshold=_INT, noise_margin=_NUM, max_changed=_NUM, min_changed=_NUM,
                   max_unexplained_px=_INT, min_ssim=_NUM, min_psnr=_NUM, max_l2=_NUM, max_delta_e=_NUM,
                   max_flip=_NUM),
         RESULT_SCHEMA,
         "Compares two versions' renders with one measure.visual call and answers its record; follow it with "
         "call_wait, and read out/metrics.json and out/heatmap.png. The reference is version of this world, the "
         "candidate to_world and to_version (this world's head when absent). frames lists the render files in frame "
         "order (one video or its pictures), the same paths in both unless to_frames names the candidate's. Render "
         "both versions the same way first: the same op, camera, seed and machine. noise lists a second render of the "
         "reference version (the noise floor) and ids its object-ID pass, with edited the colours of the objects the "
         "change names: a changed pixel anywhere else is unexplained. expect same is the null test; expect changed "
         "wants the change to show. The other keys are measure.visual's params.",
         "compute", "world_read", call=_world_render_diff),
    Verb("world_compare", "POST", "/render/worlds/{world_id}/compare",
         arguments(("world_id", "candidates"), world_id=_STR, scope=_SCOPE,
                   verifiers={"type": "array", "items": _OBJ},
                   env={"type": "object", "properties": {"version": _VERSION, "path": _STR}, "required": ["path"]},
                   candidates={"type": "array", "items": {
                       "type": "object", "properties": {"name": _STR, "world": _STR, "version": _VERSION,
                                                        "reports": _OBJ, "spend_s": _NUM},
                       "required": ["name", "reports"]}}),
         "render.compare.v1",
         "Ranks up to {COMPARE_MAX} candidate versions by their measure reports, from storage, with no machine. The "
         "rubric is verifiers ([{id, op, weight, blocker}], as render.env.v1 declares them) or env, the path of a "
         "render.env.v1 file of this world. Each candidate names its version (of this world, or world) and reports: "
         "{verifier id: the path of that measure's metrics.json in the version}. A candidate whose blocker verifier "
         "failed or has no valid report ranks below every one without; then the weighted total, then lower spend_s, "
         "then the earlier candidate. A report whose score its own checks deny counts as unmeasured. Answers each "
         "candidate's per-verifier scores, why one is unmeasured, its rank, and pairs: [better, worse] decided "
         "verifier by verifier.",
         "read", "world_read", call=_world_compare),
    Verb("world_queue_submit", "POST", "/render/worlds/{world_id}/queue",
         arguments(("world_id", "branch"), world_id=_STR, scope=_SCOPE, branch=_STR, version=_INT,
                   calls={"type": "array", "items": _STR}, sessions={"type": "array", "items": _STR},
                   spend={"type": "object", "properties": {"machine_s": _NUM, "credits": _NUM}},
                   resolutions={"type": "array", "items": {"type": "object", "properties": {
                       "path": _STR, "base": _STR, "ours": _STR, "theirs": _STR, "choice": _STR},
                       "required": ["path", "choice"]}},
                   actor=_ACTOR),
         "render.world_queue_entry.v1",
         "Queues a branch (its world id, at version or its head) to land in this world, the target, with the next "
         "train. Its spend is measured from the engine's records of the calls and sessions its versions name and "
         "those listed here; spend counts, marked reported, only where no record exists. A spend that takes the "
         "member's, the group's or the queue's budget over trips the breaker: QUEUE_SPEND_BREAKER. resolutions are how "
         "the branch settled conflicts ({path, base, ours, theirs: sha256, choice}); once it lands, the queue replays "
         "each on the same conflict as a suggestion. QUEUE_FROZEN while the queue is frozen. Answers the entry and its "
         "place in line; then world_queue_run.",
         "write", "world_write", call=_queue_call("world_queue_submit")),
    Verb("world_queue_get", "GET", "/render/worlds/{world_id}/queue",
         arguments(("world_id",), world_id=_STR, scope=_SCOPE),
         "render.world_queue.v1",
         "The queue of this world: its config (checks, batch size, frozen paths, budgets), every entry with its state "
         "(queued, testing, landed, refused, escalated with its owner, reverted) and reason, the trains and their "
         "tags, the open train's continuation (work) and the revert bisect's (revert_work), the breakers and the "
         "recorded resolutions.",
         "read", "world_read", call=_queue_call("world_queue_get")),
    Verb("world_queue_run", "POST", "/render/worlds/{world_id}/queue/run",
         arguments(("world_id",), world_id=_STR, scope=_SCOPE, max_steps=_INT, actor=_ACTOR),
         "render.world_queue_run.v1",
         "Moves the queue on by at most max_steps checks (default 4, at most 16) and answers more: true while work "
         "is left: call it again. A train takes up to 8 queued entries; each is refused alone for what tier 0 finds "
         "(conflicts/ files, paths another branch owns, derived files edited by hand, frozen paths), the rest merge "
         "in order and are checked against the target head: tier 0, tier 1 non-regression (the configured timelines "
         "and render.env.v1 rubric) and the rebuild check. A green train lands as the target's next version, tagged "
         "queue-<n> with its checks. A red one bisects; the culprit is refused, or escalated to its owner when it "
         "worsens a blocker lane, and never lands; the entries before it land. QUEUE_BUSY while another run holds "
         "the queue. It holds no machine and starts nothing.",
         "write", "world_write", call=_queue_call("world_queue_run")),
    Verb("world_queue_revert", "POST", "/render/worlds/{world_id}/queue/revert",
         arguments(("world_id",), world_id=_STR, scope=_SCOPE, entry=_STR,
                   bisect={"type": "object", "properties": {"good": _INT, "bad": _INT,
                                                            "check": {"type": "string",
                                                                      "enum": ["all", "tier1", "rebuild"]}},
                           "required": ["good", "bad"]},
                   reason=_STR, max_steps=_INT, actor=_ACTOR),
         "render.world_queue_revert.v1",
         "Takes back a landed entry as the target's next version: each path it changed returns to its bytes before "
         "it. A path changed since is QUEUE_REVERT_CONFLICT, escalated, and nothing is written. With bisect {good, bad, "
         "check} instead of entry, the landed trains between the two versions and then that train's entries are "
         "bisected by the check against version good, a few steps a call (more: true: call again with neither), and "
         "the culprit is reverted. A path reverted 3 times in an hour is frozen and escalated to its owner.",
         "write", "world_write", call=_queue_call("world_queue_revert")),
    Verb("world_queue_config", "POST", "/render/worlds/{world_id}/queue/config",
         arguments(("world_id",), world_id=_STR, scope=_SCOPE, if_rev=_INT,
                   checks={"type": "object", "properties": {"timelines": {"type": "array", "items": _STR},
                                                            "env": _OBJ}},
                   batch_max=_INT, freeze={"type": "array", "items": {"type": "object", "properties": {
                       "glob": _STR, "reason": _STR}, "required": ["glob"]}},
                   unfreeze={"type": "array", "items": _STR}, frozen=_BOOL,
                   budget={"type": "object", "properties": {"machine_s": _NUM, "credits": _NUM}},
                   budgets=_OBJ, actor=_ACTOR),
         "render.world_queue.v1",
         "Sets the queue's checks (timelines: studio.timeline.v1 paths; env: {path of a render.env.v1 rubric, reports: "
         "{verifier id: path of its metrics.json}}), batch_max (1 to 8), frozen globs (freeze, unfreeze) or the whole "
         "queue (frozen), and budgets: budget for the queue, budgets {group: budget or null} over a group's own. "
         "if_rev is the revision you read: QUEUE_MOVED when another write landed first.",
         "write", "world_write", call=_queue_call("world_queue_config")),
    Verb("verb_list", "GET", "/render/verbs", arguments(), "render.verbs.v1",
         "This list: every verb of the engine with its route, its arguments, the name of its answer and the grant a "
         "key needs, and the engine constants the descriptions quote. It is the same for every key and names no op; "
         "ops_list does that. input is what a client is told, and the engine's refusal is the rule.",
         "read", "none", call=_verb_list),
)


#: What the MCP endpoint tells a client on ``initialize``: how the tools fit together, never a verb's own text.
INSTRUCTIONS = (
    "Superdirector Render Box runs media operations on render workers. ops_list names the ops this key may call. upload_slots "
    "gives a signed upload link for each file the engine does not hold yet; call_start runs one op on linked inputs "
    "or on a world version, and call_wait follows it (wait again while it is queued or running). A world is a set "
    "of versioned files kept for this key. For creative iterations, read the worlds skill and docs/world-render.md. "
    "Define the look and acceptance checks. Search for style and tool guidance before each new step. Reuse a project "
    "or create one with world.render.json and sources only. Render a numbered branch with call_start and both "
    "style_receipt and skill_receipt. Inspect the actual media against its parent. Make only justified changes within "
    "budget and tag the winner. Keep results outside the project. The world verbs create one, change it, read its files and history, fork "
    "from any version, call an op on it, read its events, delete it, and export or import it as a bundle; "
    "world_branch, world_diff, world_merge, world_promote and world_tag let many agents work on branches and join "
    "them; world_perf_check checks a performance timeline in milliseconds; world_group_open puts many members on "
    "branches of one world, and world_wait holds one request until a head, a tag or those branches reach a state; "
    "world_queue_submit and world_queue_run land ready branches in checked trains, bisecting a red one. A "
    "session holds one warm machine for many quick calls on one scene. Its held time is metered until it is "
    "closed or reaches its idle or time limit, so close it when done. ops_list and /health report the machine "
    "size and the limits that apply. docs_list and docs_get are the engine's skills, documents and worked "
    "examples. Before compute, search docs_list with q set to the task or operation. Read one of the returned "
    "skills with docs_get and send its skill_receipt on call_start, session_open, session_call, world_call or "
    "world_render_diff (measure.visual). Refresh after one hour or a restart. The engine charges nothing itself; a "
    "service in front of it may, and says so itself. A refusal is "
    "{error: {code, message}}; retry_after_s, when present, says when to try again.")


def table() -> tuple[Verb, ...]:
    """Every verb of the engine: its own rows, then the render library's and the guides'."""
    return build_verbs((VERBS, LIBRARY_VERBS, GUIDE_VERBS))


@functools.lru_cache(maxsize=1)
def verbs_text() -> str:
    """The manifest's text, ``VERBS.json``'s bytes (``verbs.manifest_text`` of ``table()`` and ``FACTS``), made once."""
    return manifest_text(table(), FACTS)


def add_routes(router: Any, engine: Any) -> None:
    """One route per row of ``table()``. ``engine`` is passed to each row's ``call`` as given and read there, so one
    that is looked up per request (the gateway's, built after its routes exist) is never captured here."""
    def bearer(request: Any) -> Tenant:
        header = request.headers.get("Authorization") or ""
        return engine.tenant(header[7:] if header.startswith("Bearer ") else None)

    add_verb_routes(router, table(), bearer, engine, refusal_parts)
    add_mcp(router, "/render/mcp", table(), bearer, engine, refusal_parts, INSTRUCTIONS, FACTS)
