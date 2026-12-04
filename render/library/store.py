"""The render library's storage: the ``render-library`` container, the loaded catalogue, publishing, takedown and
garbage collection (design-v5 sections 1 and 2.5).

Two halves:

- ``Blobs`` is what the library needs from a container: ``get``, ``put`` (with If-Match / create-only), ``head``,
  ``list``, ``delete``, ``copy_from_url`` (a copy from a link, create-only when asked), ``sign`` (a read link for one
  blob) and ``container_sas`` (create-only links for an ingest worker). This file holds the port and its two errors
  and imports no storage adapter; the containers that implement it over a cloud's blob service are in ``azure.py``.
  The tests use an in-memory fake.
- ``Library`` holds the loaded version: ``load()`` reads the pointer, checks every part against the manifest's
  sha256, and swaps in a new ``Index`` whole; a part that does not match keeps the version it had
  (``LIBRARY_VERSION_REJECTED`` in ``health()``). ``due()`` says when the pointer is older than 300 s.

Publishing (``publish``) writes the parts, then the manifest, create-only into a new version folder, then
``current.json`` by PUT with If-Match on its ETag; on a 412 it starts again from the new current version, a folder
someone else already holds makes it take the next number, and a set whose digest equals the current one writes
nothing.
``takedown`` appends to ``takedown.json`` the same way and deletes the file at once. ``gc_plan`` lists the version
folders past 90 days and the ``files/`` and ``previews/`` blobs no version of the last 30 days names.
"""
from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from typing import Any, Callable, Mapping, Protocol, Sequence

from .catalogue import (BLOB_KEEP_DAYS, POINTER, TAKEDOWN, VERSION_KEEP_DAYS, LibraryRefusal, Takedown,
                        build_version, canonical_json, check_manifest, entries_digest, parse_takedown, pointer_doc,
                        read_entries, sha256_hex, version_prefix)
from .index import Index

REFRESH_S = 300
#: After a load that failed on a storage or transport fault, the next request tries again after this pause, so a
#: passing fault heals within seconds instead of leaving every library call at LIBRARY_LOADING.
FAULT_RETRY_S = 15
PUBLISH_TRIES = 8


class BlobConflict(Exception):
    """A create-only write found the blob (409), or an If-Match write lost the race (412)."""

    def __init__(self, status: int, name: str) -> None:
        super().__init__(f"{status} {name}")
        self.status, self.name = status, name


class BlobError(Exception):
    def __init__(self, status: int, code: str, message: str) -> None:
        super().__init__(f"{status} {code}: {message}")
        self.status, self.code = status, code


class Blobs(Protocol):
    def get(self, name: str) -> tuple[bytes, str] | None: ...
    def put(self, name: str, data: bytes, *, content_type: str, if_match: str | None = None,
            create_only: bool = False, cache_control: str | None = None) -> str: ...
    def head(self, name: str) -> dict[str, Any] | None: ...
    def list(self, prefix: str) -> list[dict[str, Any]]: ...
    def delete(self, name: str) -> None: ...
    def copy_from_url(self, url: str, name: str, *, create_only: bool = False, content_type: str | None = None,
                      cache_control: str | None = None) -> bool: ...
    def sign(self, name: str, ttl_s: int, *, permissions: str = "r") -> tuple[str, float]: ...
    def container_sas(self, permissions: str, ttl_s: int) -> str: ...


def _stamp(unix: float) -> str:
    return datetime.fromtimestamp(int(unix), tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# -- the loaded catalogue -----------------------------------------------------------------------------------------

def read_json(blobs: Blobs, name: str) -> tuple[Any, str] | None:
    got = blobs.get(name)
    if got is None:
        return None
    return json.loads(got[0]), got[1]


def load_version(blobs: Blobs, version: int, manifest_sha256: str | None = None
                 ) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    """``(manifest, entries, collections)`` of one version, every part checked against the manifest's sha256 (and
    the manifest against the pointer's, when given)."""
    prefix = version_prefix(version)
    got = blobs.get(prefix + "manifest.json")
    if got is None:
        raise LibraryRefusal("LIBRARY_VERSION_REJECTED", f"version {version} has no manifest", 502)
    if manifest_sha256 and sha256_hex(got[0]) != manifest_sha256:
        raise LibraryRefusal("LIBRARY_VERSION_REJECTED", f"version {version}'s manifest differs from the pointer", 502)
    manifest = check_manifest(json.loads(got[0]))
    parts = {}
    for name, want in manifest["parts"].items():
        part = blobs.get(prefix + name)
        if part is None or sha256_hex(part[0]) != want:
            raise LibraryRefusal("LIBRARY_VERSION_REJECTED", f"version {version}: {name} is missing or differs", 502)
        parts[name] = part[0]
    entries = read_entries(parts["entries.jsonl.gz"])
    collections = json.loads(parts["collections.json"])["collections"]
    return manifest, entries, collections


class Library:
    """The engine's read-only view: the current version's ``Index`` and the signer. Loads are whole swaps."""

    def __init__(self, blobs: Blobs, *, clock: Callable[[], float] = time.time, refresh_s: float = REFRESH_S) -> None:
        self.blobs, self.clock, self.refresh_s = blobs, clock, refresh_s
        self.index: Index | None = None
        self.pointer_etag: str | None = None
        self.takedown_etag: str | None = None
        self.loaded_at: float | None = None
        self.checked_at: float | None = None
        self.error: str | None = None
        self.faulted = False

    @property
    def version(self) -> int:
        return self.index.version if self.index else 0

    def due(self) -> bool:
        wait = min(self.refresh_s, FAULT_RETRY_S) if self.faulted else self.refresh_s
        return self.checked_at is None or self.clock() - self.checked_at > wait

    def load(self) -> bool:
        """Re-reads the pointer and the takedown list; True when a new index was swapped in. With no pointer the library
        is empty (version 0). A rejected version keeps the old index and records the reason. Any other failure (storage
        unreachable, a refused key, a malformed part) also keeps the old index, is recorded in ``error`` (which
        ``health()`` shows) and makes the library due again after ``FAULT_RETRY_S``; it never escapes, since the load
        runs as a background future nobody reads."""
        self.checked_at = self.clock()
        try:
            swapped = self._load()
        except LibraryRefusal as refusal:
            self.error, self.faulted = f"{refusal.code}: {refusal.message}", False
            return False
        except Exception as error:  # noqa: BLE001 - recorded and retried; the next request loads again
            self.error, self.faulted = f"LIBRARY_LOAD_FAILED: {type(error).__name__}: {str(error)[:300]}", True
            return False
        self.faulted = False
        return swapped

    def _load(self) -> bool:
        pointer = read_json(self.blobs, POINTER)
        takedown = self.blobs.get(TAKEDOWN)
        takedown_etag = takedown[1] if takedown else None
        if pointer is None:
            if self.index is None or self.index.version != 0:
                self.index = Index(0, [], [])
                self.loaded_at = self.checked_at
                return True
            return False
        # A load runs off the loop, every 300 s while the library is used: signing once here renews the delegation key
        # there, so a route's links stay a local HMAC on the loop.
        self.sign(POINTER, 60)
        doc, etag = pointer
        if etag == self.pointer_etag and takedown_etag == self.takedown_etag and self.index is not None:
            if self.error and not self.error.startswith("LIBRARY_VERSION_REJECTED"):
                self.error = None   # the fault passed and nothing changed since the last good load
            return False
        _, entries, collections = load_version(self.blobs, int(doc["version"]), doc.get("manifest_sha256"))
        items = parse_takedown(json.loads(takedown[0])) if takedown else []
        index = Index(int(doc["version"]), entries, collections, Takedown(items))
        self.index, self.pointer_etag, self.takedown_etag = index, etag, takedown_etag
        self.loaded_at, self.error = self.checked_at, None
        return True

    def health(self) -> dict[str, Any]:
        return {"version": self.version, "entries": len(self.index.entries) if self.index else 0,
                "loaded_at": self.loaded_at, "error": self.error}

    def sign(self, name: str, ttl_s: int) -> tuple[str, float]:
        return self.blobs.sign(name, ttl_s)

    def sign_file(self, sha256: str, ttl_s: int, *, ref: str) -> str:
        """A fresh read link to ``files/<sha256>``, for an attempt of a call that named the file by address ``ref``
        (the frozen row's); ``LIBRARY_TAKEN_DOWN`` when the file was taken down since the call was accepted, by its
        hash or by its address (a takedown by address records the address and deletes the bytes at once)."""
        if self.index is not None and (sha256 in self.index.takedown.shas or ref in self.index.taken_down):
            raise LibraryRefusal("LIBRARY_TAKEN_DOWN", f"the library file {ref} was taken down", 410)
        return self.sign(f"files/{sha256}", ttl_s)[0]

    @classmethod
    def empty(cls) -> "Library":
        """A library over no container, loaded at once and never re-read: version 0 with no entries (an engine built
        without one)."""
        library = cls(_NoContainer(), refresh_s=float("inf"))
        library.load()
        return library


class _NoContainer:
    """No blob at any name, so a ``Library`` over it loads version 0; it signs nothing."""

    def get(self, name: str) -> None:
        return None

    def sign(self, name: str, ttl_s: int, *, permissions: str = "r") -> tuple[str, float]:
        raise LibraryRefusal("LIBRARY_NOT_FOUND", "this engine holds no render library", 404)


# -- publishing ---------------------------------------------------------------------------------------------------

def current(blobs: Blobs) -> tuple[dict[str, Any] | None, str | None, list[dict[str, Any]], list[dict[str, Any]]]:
    """``(pointer, etag, entries, collections)`` of the current version, or ``(None, None, [], [])``."""
    pointer = read_json(blobs, POINTER)
    if pointer is None:
        return None, None, [], []
    doc, etag = pointer
    _, entries, collections = load_version(blobs, int(doc["version"]), doc.get("manifest_sha256"))
    return doc, etag, entries, collections


def replace_collection(entries: Sequence[Mapping[str, Any]], collections: Sequence[Mapping[str, Any]],
                       collection_id: str, new_entries: Sequence[Mapping[str, Any]],
                       new_collection: Mapping[str, Any] | None) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """The current set with one collection's entries and record replaced (``new_collection`` None drops it)."""
    kept = [dict(e) for e in entries if e["collection"] != collection_id] + [dict(e) for e in new_entries]
    cols = [dict(c) for c in collections if c["id"] != collection_id]
    if new_collection is not None:
        cols.append(dict(new_collection))
    return kept, cols


def publish(blobs: Blobs, entries: Sequence[Mapping[str, Any]], collections: Sequence[Mapping[str, Any]], *,
            recipes: Mapping[str, str], now: Callable[[], float] = time.time,
            build: Callable[[list[dict[str, Any]], list[dict[str, Any]]],
                            tuple[list[dict[str, Any]], list[dict[str, Any]]]] | None = None) -> dict[str, Any]:
    """Publishes a whole new version. ``build(current_entries, current_collections)``, when given, makes the set from
    the current one on every try (a 412 means someone published first). ``added_version`` is carried over for an
    address that keeps its hash, and set to the new version otherwise. Returns ``{version, written}``."""
    skip, last_etag = 0, None
    for _ in range(PUBLISH_TRIES):
        pointer, etag, cur_entries, cur_cols = current(blobs)
        want_entries, want_cols = (build(cur_entries, cur_cols) if build else (list(entries), list(collections)))
        cur_version = int(pointer["version"]) if pointer else 0
        if pointer and entries_digest(want_entries, want_cols) == entries_digest(cur_entries, cur_cols):
            return {"version": cur_version, "written": False}
        if etag != last_etag:
            skip, last_etag = 0, etag
        version = cur_version + 1 + skip
        before = {e["address"]: e for e in cur_entries}
        stamped = []
        for e in want_entries:
            old = before.get(e["address"])
            stamped.append({**e, "added_version": old["added_version"] if old and old["sha256"] == e["sha256"] else version})
        old_cols = {c["id"]: c for c in cur_cols}
        cols = []
        for c in want_cols:
            old = old_cols.get(c["id"])
            same = old and {k: v for k, v in old.items() if k != "updated_version"} == {k: v for k, v in c.items() if k != "updated_version"}
            cols.append({**c, "updated_version": old["updated_version"] if same else version})
        stamp = _stamp(now())
        parts, manifest = build_version(stamped, cols, version=version, parent=cur_version, created_at=stamp,
                                        recipes=recipes)
        prefix = version_prefix(version)
        manifest_bytes = canonical_json(manifest)
        try:
            # Create-only: a version folder is written once. A folder already there belongs to a publisher that got
            # the number first (or one that stopped before its pointer write), so this one takes the next number.
            for name, data in parts.items():
                blobs.put(prefix + name, data, create_only=True,
                          content_type="application/gzip" if name.endswith(".gz") else "application/json")
            blobs.put(prefix + "manifest.json", manifest_bytes, content_type="application/json", create_only=True)
        except BlobConflict:
            skip += 1
            continue
        doc = canonical_json(pointer_doc(version, sha256_hex(manifest_bytes), stamp))
        try:
            if etag:
                blobs.put(POINTER, doc, content_type="application/json", if_match=etag, cache_control="no-cache")
            else:
                blobs.put(POINTER, doc, content_type="application/json", create_only=True, cache_control="no-cache")
        except BlobConflict:
            continue
        return {"version": version, "written": True, "entries": len(stamped), "collections": len(cols)}
    raise LibraryRefusal("LIBRARY_PUBLISH_CONTENDED", f"the pointer moved {PUBLISH_TRIES} times; publish again", 409)


def takedown(blobs: Blobs, *, reason: str, sha256: str | None = None, address: str | None = None,
             now: Callable[[], float] = time.time) -> dict[str, Any]:
    """Adds one item to ``takedown.json`` (If-Match on its ETag) and deletes the file and its previews at once.
    Resolution applies the list from the next load; the next version leaves the entry out."""
    if bool(sha256) == bool(address):
        raise LibraryRefusal("LIBRARY_QUERY_INVALID", "a takedown names a sha256 or an address")
    shas = {sha256} if sha256 else set()
    if address:
        _, _, entries, _ = current(blobs)
        shas |= {e["sha256"] for e in entries if e["address"] == address}
    for _ in range(PUBLISH_TRIES):
        got = read_json(blobs, TAKEDOWN)
        doc, etag = got if got else ({"items": []}, None)
        items = list(doc.get("items") or [])
        items.append({**({"sha256": sha256} if sha256 else {"address": address}), "reason": reason, "at": _stamp(now())})
        body = canonical_json({"items": items})
        try:
            if etag:
                blobs.put(TAKEDOWN, body, content_type="application/json", if_match=etag, cache_control="no-cache")
            else:
                blobs.put(TAKEDOWN, body, content_type="application/json", create_only=True, cache_control="no-cache")
            break
        except BlobConflict:
            continue
    else:
        raise LibraryRefusal("LIBRARY_PUBLISH_CONTENDED", "the takedown list moved; try again", 409)
    for sha in sorted(shas):
        for name in (f"files/{sha}", f"previews/{sha}.webp", f"previews/{sha}.wave.png"):
            blobs.delete(name)
    return {"items": len(items), "deleted": sorted(shas)}


def gc_plan(blobs: Blobs, *, now: float, current_version: int) -> dict[str, list[str]]:
    """What garbage collection deletes: version folders created more than 90 days ago (never the current one), and
    ``files/``/``previews/`` blobs that no version created in the last 30 days names and that are themselves older
    than 30 days (so a file ingested but not yet published is never collected)."""
    versions: dict[int, float] = {}
    for blob in blobs.list("catalogue/v"):
        name = blob["name"]
        if name.endswith("/manifest.json"):
            versions[int(name[len("catalogue/v"):].split("/")[0])] = blob["created"]
    old_versions = sorted(v for v, created in versions.items()
                          if v != current_version and now - created > VERSION_KEEP_DAYS * 86400)
    recent = [v for v, created in versions.items() if v == current_version or now - created <= BLOB_KEEP_DAYS * 86400]
    named: set[str] = set()
    for v in recent:
        _, entries, _ = load_version(blobs, v)
        for e in entries:
            named.add(f"files/{e['sha256']}")
            for name in (e["preview"], e["preview_wave"]):
                if name:
                    named.add(name)
    stale = []
    for prefix in ("files/", "previews/"):
        for blob in blobs.list(prefix):
            if blob["name"] not in named and now - blob["created"] > BLOB_KEEP_DAYS * 86400:
                stale.append(blob["name"])
    version_blobs = [b["name"] for v in old_versions for b in blobs.list(version_prefix(v))]
    return {"versions": [version_prefix(v) for v in old_versions], "version_blobs": version_blobs,
            "blobs": sorted(stale)}


def apply_gc(blobs: Blobs, plan: Mapping[str, Sequence[str]]) -> int:
    names = list(plan["version_blobs"]) + list(plan["blobs"])
    for name in names:
        blobs.delete(name)
    return len(names)
