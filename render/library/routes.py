"""The render library's verbs (design-v5 sections 5 and 6), beside ``/render/*``: ``VERBS`` holds one row per route
(``verbs.Verb``), and ``service.table()`` joins them after the engine's own, so ``service.add_routes`` mounts them with
the same generator, key lookup and refusal rendering. Each row's ``call`` reads the engine's ``LibraryFace`` from
``host.library`` at request time (the gateway builds its engine after the routes exist).

| Route | Answer |
| --- | --- |
| ``GET /render/library/search?q=&...`` | ``{catalogue_version, total, results: [entry + preview_url], facets, next_cursor}`` |
| ``GET /render/library/collections?kind=`` | ``{catalogue_version, collections}`` |
| ``GET /render/library/ls?address=&limit=&cursor=`` | ``{dirs, entries, next_cursor}`` |
| ``GET /render/library/get?address=`` | ``{entry, url, preview_url, expires_at}`` |
| ``POST /render/library/resolve`` | ``{refs, ttl_s?}`` -> ``{resolved, refused}`` |

A request with no tenant key is the engine's key refusal; any tenant key may use the library, whatever its ops, and
nothing is metered. A ``POST /render/library/resolve`` whose body is empty or not JSON is ``BAD_REQUEST`` "the body is
not JSON", as on every route that reads a body; a JSON body of another shape is ``LIBRARY_QUERY_INVALID``.
Abuse limits are per-tenant token buckets in memory (per
replica, reset on restart): 4 searches a second with a burst of 12, and 50 signed links a second with a burst of
200; past them the answer is 429 ``LIBRARY_RATE_LIMITED`` with ``Retry-After``. A search or a folder listing is CPU
work, so the library performs it on a dedicated thread outside the event loop. Before the first load a request
waits up to 20 s, then gets 503 ``LIBRARY_LOADING`` (``Retry-After: 10``). A request finding the pointer older than
300 s re-checks it in the background; so does the engine's ``health()`` and a call naming a library file.

``LibraryFace.current(needed)`` is the synchronous read ``Engine.submit`` uses: the loaded index, or
``LIBRARY_LOADING`` when a call needs it before the first load.
"""
from __future__ import annotations

import asyncio
import math
import time
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Callable

from ..verbs import Verb, arguments
from .catalogue import LibraryRefusal
from .resolve import TTL_DEFAULT, resolve_refs
from .store import Library

LOAD_WAIT_S = 20
LOADING_RETRY_S = 10
PREVIEW_TTL_S = 900
SEARCH_RATE, SEARCH_BURST = 4.0, 12.0
LINK_RATE, LINK_BURST = 50.0, 200.0


class Bucket:
    def __init__(self, rate: float, burst: float, clock: Callable[[], float] = time.monotonic) -> None:
        self.rate, self.burst, self.clock = rate, burst, clock
        self.tokens: dict[str, tuple[float, float]] = {}

    def take(self, who: str, n: float = 1.0) -> None:
        now = self.clock()
        level, at = self.tokens.get(who, (self.burst, now))
        level = min(self.burst, level + (now - at) * self.rate)
        if level < n:
            self.tokens[who] = (level, now)
            wait = (n - level) / self.rate
            raise LibraryRefusal("LIBRARY_RATE_LIMITED", "too many library requests; slow down", 429,
                                 retry_after_s=max(1, math.ceil(wait)))
        self.tokens[who] = (level - n, now)


class LibraryFace:
    """What the routes call; the same methods serve an in-process caller."""

    def __init__(self, library: Library, *, clock: Callable[[], float] = time.monotonic) -> None:
        self.library = library
        self.searches = Bucket(SEARCH_RATE, SEARCH_BURST, clock)
        self.links = Bucket(LINK_RATE, LINK_BURST, clock)
        self._refresh: asyncio.Task | None = None
        # Searches and listings queue on one thread of their own: off the loop, and never more than one core.
        self._cpu = ThreadPoolExecutor(max_workers=1, thread_name_prefix="library-search")

    async def _off_loop(self, fn: Callable[..., Any], *args: Any) -> Any:
        return await asyncio.get_running_loop().run_in_executor(self._cpu, fn, *args)

    def refresh_if_due(self) -> None:
        """Starts a background load (off the loop) when the pointer was last read more than 300 s ago and none is
        running. Called from the loop; outside one it does nothing."""
        if not self.library.due() or (self._refresh is not None and not self._refresh.done()):
            return
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            return
        self._refresh = asyncio.ensure_future(loop.run_in_executor(None, self.library.load))
        # load() records its own failures; reading the future keeps anything it could not catch from vanishing.
        self._refresh.add_done_callback(self._loaded)

    def _loaded(self, future: Any) -> None:
        if not future.cancelled() and future.exception() is not None:
            error = future.exception()
            self.library.error, self.library.faulted = f"LIBRARY_LOAD_FAILED: {type(error).__name__}: {error}", True

    def current(self, *, needed: bool) -> Any:
        """The loaded index (None before the first load), or ``LIBRARY_LOADING`` when ``needed`` and none is loaded."""
        self.refresh_if_due()
        if self.library.index is None and needed:
            raise LibraryRefusal("LIBRARY_LOADING", "the library is loading", 503, retry_after_s=LOADING_RETRY_S)
        return self.library.index

    async def ready(self) -> Any:
        library = self.library
        self.refresh_if_due()
        if library.index is None:
            deadline = time.monotonic() + LOAD_WAIT_S
            while library.index is None and time.monotonic() < deadline:
                await asyncio.sleep(0.25)
            if library.index is None:
                raise LibraryRefusal("LIBRARY_LOADING", "the library is loading", 503, retry_after_s=LOADING_RETRY_S)
        return library.index

    def _preview(self, entry: dict[str, Any], tenant: str) -> dict[str, Any]:
        out = dict(entry)
        out["preview_url"] = self.library.sign(entry["preview"], PREVIEW_TTL_S)[0] if entry["preview"] else None
        if entry["preview_wave"]:
            out["preview_wave_url"] = self.library.sign(entry["preview_wave"], PREVIEW_TTL_S)[0]
        return out

    async def search(self, tenant: str, params: dict[str, Any]) -> dict[str, Any]:
        self.searches.take(tenant)
        index = await self.ready()
        answer = await self._off_loop(index.search, params)
        answer["results"] = [self._preview(e, tenant) for e in answer["results"]]
        return answer

    async def collections(self, tenant: str, kind: str | None) -> dict[str, Any]:
        self.searches.take(tenant)
        index = await self.ready()
        return {"catalogue_version": index.version, "collections": index.collections(kind)}

    async def ls(self, tenant: str, address: str, limit: Any, cursor: Any) -> dict[str, Any]:
        self.searches.take(tenant)
        index = await self.ready()
        return await self._off_loop(index.ls, address, limit, cursor)

    async def get(self, tenant: str, address: str) -> dict[str, Any]:
        self.links.take(tenant)
        index = await self.ready()
        entry = index.get(address)
        url, expiry = self.library.sign(f"files/{entry['sha256']}", TTL_DEFAULT)
        preview = self.library.sign(entry["preview"], TTL_DEFAULT)[0] if entry["preview"] else None
        return {"catalogue_version": index.version, "entry": entry, "url": url, "preview_url": preview,
                "expires_at": expiry}

    async def resolve(self, tenant: str, body: Any) -> dict[str, Any]:
        refs = body.get("refs") if isinstance(body, dict) else None
        self.links.take(tenant, float(len(refs)) if isinstance(refs, list) and refs else 1.0)
        return resolve_refs(body, await self.ready(), self.library.sign)


# -- the verbs: one row is one route (verbs.py) ---------------------------------------------------------------
#
# Each ``call`` reads the engine's ``LibraryFace`` from ``host.library`` at call time and names the caller by its
# tenant's name.

async def _search(host: Any, tenant: Any, path: dict, query: dict, body: Any) -> Any:
    return await host.library.search(tenant.name, query)


async def _collections(host: Any, tenant: Any, path: dict, query: dict, body: Any) -> Any:
    return await host.library.collections(tenant.name, query.get("kind"))


async def _ls(host: Any, tenant: Any, path: dict, query: dict, body: Any) -> Any:
    return await host.library.ls(tenant.name, query.get("address", "lib://"), query.get("limit"), query.get("cursor"))


async def _get(host: Any, tenant: Any, path: dict, query: dict, body: Any) -> Any:
    return await host.library.get(tenant.name, query.get("address", ""))


async def _resolve(host: Any, tenant: Any, path: dict, query: dict, body: Any) -> Any:
    return await host.library.resolve(tenant.name, body)


_STR, _INT, _NUM = {"type": "string"}, {"type": "integer"}, {"type": "number"}
_MANY = {"type": ["string", "array"], "items": _STR, "description": "One value, or several (comma-joined in a query)."}
_ADDRESS = {"type": "string", "description": "lib://<collection>/<path>; a folder address ends in /."}
_CURSOR = {"type": "string", "description": "next_cursor of the answer before, for the page after it."}

VERBS = (
    Verb("library_search", "GET", "/render/library/search",
         arguments(q=_STR, limit=_INT, cursor=_CURSOR, kind=_MANY, family=_MANY, verdict=_MANY, collection=_MANY,
                   format=_MANY, media_type=_MANY, min_duration_s=_NUM, max_duration_s=_NUM, max_bytes=_INT,
                   min_width=_INT, min_height=_INT, orientation=_MANY, exclude_flags=_MANY),
         "render.library_search.v1",
         "Searches the shared render library by the words in q and by filters; answers {catalogue_version, total, "
         "results, facets, next_cursor}, each result an entry with its address, its licence verdict and a preview "
         "link. Name a result in a call as an input {name, ref: address}. limit is 1 to 100, 20 when absent. Any key "
         "may search, and nothing is metered.",
         "read", "none", call=_search),
    Verb("library_collections", "GET", "/render/library/collections", arguments(kind=_STR),
         "render.library_collections.v1",
         "Lists the library's collections as {catalogue_version, collections}; with kind, only the collections that "
         "hold that kind of file.",
         "read", "none", call=_collections),
    Verb("library_ls", "GET", "/render/library/ls", arguments(address=_ADDRESS, limit=_INT, cursor=_CURSOR),
         "render.library_ls.v1",
         "Lists one folder of the library as {dirs, entries, next_cursor}. address is a folder address ending in /; "
         "absent, or lib://, lists the collections. limit is 1 to 100, 20 when absent.",
         "read", "none", call=_ls),
    Verb("library_get", "GET", "/render/library/get", arguments(("address",), address=_ADDRESS),
         "render.library_get.v1",
         "One library file by its address: {entry, url, preview_url, expires_at}, where url is a read link to the "
         "file's bytes. To use the file in a call, name its address as the input's ref instead of this link.",
         "read", "none", call=_get),
    Verb("library_resolve", "POST", "/render/library/resolve",
         arguments(("refs",), refs={"type": "array", "items": _STR}, ttl_s=_INT), "render.library_resolve.v1",
         "Turns up to 100 library addresses into read links: {resolved: [{ref, sha256, bytes, media_type, url, "
         "expires_at, spdx, verdict, attribution}], refused: [{ref, code}]}. ttl_s is how long each link lasts, 60 "
         "to 3600 seconds, 900 when absent.",
         "read", "none", call=_resolve),
)
