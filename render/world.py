"""The engine's worlds: sets of files a caller keeps in the engine, each version a snapshot of the whole file list.

A world is a set of files with its own id. A caller sees plain file operations on it, as on a folder: list, stat and
read (``files``, ``file``), and write, move and delete (``change``). Every change is the world's next version by
itself; there is no commit to make. A version is the whole file list at one moment, numbered from 0, and any version
can be read again whole, with links (``version``): that is the download. A fork is a new world whose version 0 lists
an old version's files and copies no byte. Machines hold nothing of a world: this is storage only. A caller loads a
version onto a machine by naming ``world`` on a call or a session: the engine reads the version here (``record``) and
its files become the inputs, each signed by its hash (``link``) when the inputs are staged.

The world logic here is storage-agnostic: it keeps its objects in a ``WorldStore``, the storage port, and
imports nothing of any cloud. Two stores implement the port: ``FolderStore`` here, a folder on one computer, and the
Azure container store in ``staging``, which imports this port and is never imported here.

Layout (object names inside the store):

- ``blobs/<tenant>/<scope>/<sha256>``: a file's bytes, held once per tenant and scope.
- ``worlds/<tenant>/<scope>/<world_id>/<version as 8 digits>.json``: one version record, ``render.world_version.v1``:
  ``{kind, world, version, parent, files: [{path, sha256, bytes}] by path, images, at, actor, by}``. ``parent`` is the
  previous version of the same world, for a fork's version 0 the version it was forked from, and null for a new
  world's version 0. ``images`` are the engine's images when the version was written, the tools that made it.
  ``actor`` is the label the caller sent (1-63 of ``[A-Za-z0-9_.-]``, never an identity: the tenant key is the only
  proof of who calls), else null; ``by`` says what made the version: ``{"file": true}`` a file operation, ``{"session":
  id, "call": id}`` a save the engine committed after that session call, ``{"fork": {world, version}}`` or
  ``{"create": true}`` a version 0. A record written before these fields reads both as null. An imported version
  also carries ``origin: {bundle, world, version}`` (``bundle.imported``).
- ``worlds/<tenant>/<scope>/<world_id>/deleted.json``: the world's tombstone, ``render.world_deleted.v1`` ``{kind,
  world, head, versions, at, actor}``, written create-only by ``delete`` and kept forever.
- ``worlds/<tenant>/<scope>/<world_id>/importing.json``: ``render.world_importing.v1`` ``{kind, world, bundle, files:
  [sha256], at}``, there while an import writes the world and dropped when it is whole.
- ``imports/<tenant>/<scope>/<bundle id>/<world_id>.json``: the world an import of that bundle made.

``scope`` is the caller's own partition inside a tenant (the Runtime sends its workspace's), the same rule as a call's
``scope``; a caller that names none gets ``default``. A world of another tenant or scope is not found.

Rules:

- A version is written create-only (``WorldStore.write_once``): two changes cannot both become one version. A change
  applies on the head it reads, and when another change took that version first it reads the new head and applies
  again (at most ``CHANGE_TRIES`` times), so two callers changing different paths both land, as in a shared folder.
  ``if_version: N`` guards the paths the change names (``named``) and nothing else: the change lands on the head
  unless one of those paths was touched between version N and the head (``touched``: its hash differs, or only one
  of the two versions holds it). A refusal is ``WORLD_MOVED`` either way, its document carrying ``head`` and
  ``paths``: a conflict lists the touched paths, and sending it again unchanged cannot succeed; a lost race (the
  tries ran out, or N is above the head) lists none, and sending it again can. There is no lock and no head pointer:
  the head is the highest version listed under the world's prefix.
- A change deletes, then moves, then writes, and names each path once across the three. A move keeps the file's hash
  and copies no byte. A deleted or moved path the base does not hold is ``WORLD_PATH_MISSING``.
- Bytes enter in one of two ways. A file named as ``{path, url, sha256, bytes}`` is copied by the store itself
  (``WorldStore.copy_in``) from a link the store reads (``WorldStore.reads``) and allows this tenant and scope
  (``WorldStore.source``: the engine's own storage only as the caller's own staging); a file already held at its hash
  with that size is not copied again, and a copy whose size or sha256 (``WorldStore.digest``) is not the declared one
  is dropped. A refused link, an absent or unreadable source and a copy of other bytes are one refusal with one text,
  ``INPUT_UNREADABLE`` (``unreadable``). A small file sent inline, as ``{path, content_base64}`` or as text in
  ``{path, content}`` (written as UTF-8), at most ``INLINE_MAX_BYTES`` (256 KiB) of bytes, is hashed here and written
  once at its hash.
- A version lists at most ``MAX_FILES`` (2048) files; each at most
  ``protocol.INPUT_MAX_BYTES``, each path a tree path (``protocol.valid_path``), no path twice.
- A listing that holds ``deleted.json`` or ``importing.json`` is not a world (``_listing``): every verb answers
  ``WORLD_NOT_FOUND`` for it, with no read beyond the listing every verb already makes. A change that read the head
  before a delete may still write its version after the tombstone; the world stays not found, and the sweep removes
  that record with the rest.
- Deleting (``delete``) writes the tombstone only. The sweep (``reclaim``) runs at least ``DELETE_GRACE_S`` (an hour)
  after it: it drops the world's version records and each file of it that no other world of the tenant and scope
  lists in any version (a fork, its source, an unrelated world holding the same bytes), counting from the records
  themselves, and keeps the tombstone. An import that never finished is swept by the same rule from its
  ``importing.json``. ``Worlds`` starts a sweep off the loop from its own next store call, at most every
  ``RECLAIM_EVERY_S`` (an hour): of the scopes a delete or an import touched in this process, and of every scope
  once every ``RECLAIM_FULL_S`` (a day, the first an hour after start, so a delete made before a restart is swept).
  One engine process sweeps a store, as one holds a world's writer. A change that found a file already held and
  skipped its copy checks it once more after its version is written when a sweep ran meanwhile, and copies it
  again if the sweep took it.
- A bundle (``bundle``) moves versions between engines: ``export`` lays the tar out and names each file's bytes by a
  store link, which the engine's staging copies server side (``compose``); ``import_bundle`` reads the manifest by
  two ranged copies (the first block, then the manifest), checks it whole, and copies each file out of the tar by its
  range (``WorldStore.copy_in`` with ``offset`` and ``length``), skipping one already held at that size. The new world
  has a new id and the same version numbers; ``importing.json`` hides it until every byte and record is there. A
  repeat of the same bundle in the same tenant and scope answers the world the first made (``already: true``).

Public API: ``WorldStore`` and ``StoreError``, the port; ``FolderStore(root)``; ``Worlds(store, *, clock=time.time,
pool=None)`` with ``create(tenant, scope, files, images, *, actor)``, ``fork(tenant, scope, world, version, images,
*, actor)``, ``change(tenant, scope, world, *, write, move, delete, if_version, images, actor, by)``, ``files(tenant, scope, world, version,
prefix)``, ``file(tenant, scope, world, version, path)``, ``version(tenant, scope, world, version)`` (None is the
head everywhere) and ``history(tenant, scope, world)``; ``create`` takes files of either shape, so a world can start
from typed text; and, blocking on the caller's thread, ``record(tenant, scope, world, version)`` and ``link(tenant,
scope, sha256, ttl_s)``, which load a version as inputs; ``next_files``, ``touched``, ``named``, ``version_number``, ``actor_of``; the change feed, ``events(tenant, scope, world, since)`` and its in-process
waiters (``watch``, ``unwatch``, ``wake``); ``MAX_FILES``, ``EVENTS_MAX``,
``INLINE_MAX_BYTES``, ``WORLD_ID_RE``; ``delete(tenant, scope, world, *, if_version, actor)``, ``reclaim(tenant, scope)``
and ``reclaim_due()``, the sweep; ``export(tenant, scope, world, versions)`` and ``import_bundle(tenant, scope, url,
total, *, actor)``; ``open_range`` and ``copy_bytes``, a ranged read for the stores; ``TOMBSTONE``, ``IMPORTING``, ``DELETE_GRACE_S``, ``RECLAIM_EVERY_S``,
``RECLAIM_FULL_S``.
"""
from __future__ import annotations

import asyncio
import base64
import binascii
import hashlib
import json
import os
import re
import secrets
import shutil
import time
import urllib.parse
import urllib.request
from concurrent.futures import Executor
from pathlib import Path
from typing import Any, Callable, Mapping, Protocol, Sequence

from . import bundle
from .protocol import (INPUT_MAX_BYTES, SHA256_RE, TAG_RE, WORLD_MAX_FILES, RenderRefusal, https_host, iso, unix_of,
                       valid_path)

KIND = "render.world_version.v1"
MAX_FILES = WORLD_MAX_FILES
INLINE_MAX_BYTES = 256 * 1024
CHANGE_TRIES = 5
#: The most versions one ``events`` answer lists; ``more`` says the rest wait for the next read.
EVENTS_MAX = 50
LINK_TTL_S = 3600
DEFAULT_SCOPE = "default"
WORLD_ID_RE = re.compile(r"w_[0-9a-f]{20}")
FOLDER_COPY_TIMEOUT_S = 900
COPY_CHUNK_BYTES = 1024 * 1024
TOMBSTONE = "deleted.json"
IMPORTING = "importing.json"
DELETED_KIND = "render.world_deleted.v1"
IMPORTING_KIND = "render.world_importing.v1"
DELETE_GRACE_S = 3600
RECLAIM_EVERY_S = 3600
RECLAIM_FULL_S = 24 * 3600
#: How long the store links an export names for each file's bytes last: the staging copies them while it lays the
#: bundle out, which for a large bundle takes a while.
EXPORT_LINK_TTL_S = 6 * 3600
_VERSION_NAME = re.compile(r"\d{8}\.json")


class StoreError(Exception):
    """A store could not answer. ``code`` is short: ``UNREADABLE`` when ``copy_in`` could not read its source link
    (``message`` then says why, in the source's own words), else the store's own name for the failure."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(f"{code}: {message}")
        self.code, self.message = code, message


class WorldStore(Protocol):
    """The storage port of the worlds: named objects, each written once. Every operation blocks; ``Worlds`` runs them
    off the loop."""

    def reads(self, url: str) -> bool:
        """Whether ``copy_in`` can read this link: what a request may name as a file's ``url``."""

    def source(self, url: str, tenant: str, scope: str) -> str | None:
        """The link ``copy_in`` reads for a ``url`` this tenant and scope name, or None when it may not be copied: a
        link into the engine's own storage is copied only when it is the caller's own staging (``protocol.own_staging``:
        its uploads and outputs in ``scope``), signed again for the copy; any other link only as a public https name.
        Every copy of a caller-named link asks this first (``Worlds._hold``, ``Worlds.import_bundle``)."""

    def held(self, name: str) -> int | None:
        """The size of the object, or None when there is none."""

    def copy_in(self, name: str, url: str, *, offset: int | None = None, length: int | None = None) -> None:
        """Bring the bytes at ``url`` into the store under ``name``: all of them, or with ``offset`` the ``length``
        (at least 1) bytes from there. With ``length`` and no ``offset`` the whole copy stops after ``length`` bytes:
        a store that reads the bytes itself reads no more (a store whose service copies them is bound by it)."""

    def drop(self, name: str) -> None:
        """Remove the object; an absent one is already removed."""

    def digest(self, name: str) -> str | None:
        """The sha256 of the object's bytes, read back (None when there is none): every file a world write or an
        import copies is checked against its declared sha256 before it is kept."""

    def write_once(self, name: str, body: bytes) -> bool:
        """Create the object, or answer False when the name exists already."""

    def read(self, name: str) -> bytes | None:
        """The object's bytes, or None when there is none."""

    def names(self, prefix: str) -> list[str]:
        """Every object name that starts with ``prefix``."""

    def link(self, name: str, ttl_s: int) -> str:
        """A link a worker can read the object at for ``ttl_s`` seconds."""


def open_range(opener: Callable[..., Any], url: str, offset: int | None, length: int | None) -> Any:
    """``opener``'s answer for ``url`` (``urllib.request.urlopen``'s form): the whole, or with ``offset`` a GET of the
    one range, which the source must answer 206."""
    if offset is None:
        return opener(url, timeout=FOLDER_COPY_TIMEOUT_S)
    request = urllib.request.Request(url, headers={"Range": f"bytes={offset}-{offset + length - 1}"})
    source = opener(request, timeout=FOLDER_COPY_TIMEOUT_S)
    if getattr(source, "status", None) != 206:
        source.close()
        raise ValueError("the source did not answer the range")
    return source


def copy_bytes(source: Any, out: Any, length: int | None) -> None:
    """``source`` into ``out``: all of it, or at most ``length`` bytes."""
    if length is None:
        shutil.copyfileobj(source, out)
        return
    while length > 0:
        chunk = source.read(min(COPY_CHUNK_BYTES, length))
        if not chunk:
            return
        out.write(chunk)
        length -= len(chunk)


class FolderStore:
    """The world store over a folder on this computer, for the tests: each object a file under ``root``. It reads
    ``file:///`` and https links, and a link is a ``file://`` URL, which does not expire."""

    def __init__(self, root: str | os.PathLike[str]) -> None:
        self.root = Path(root)

    def reads(self, url: str) -> bool:
        return https_host(url) is not None or (isinstance(url, str) and url.startswith("file:///"))

    def source(self, url: str, tenant: str, scope: str) -> str | None:
        """A folder holds no engine staging: what it reads, it copies."""
        return url if self.reads(url) else None

    def held(self, name: str) -> int | None:
        path = self.root / name
        return path.stat().st_size if path.is_file() else None

    def _open(self, url: str, offset: int | None = None, length: int | None = None) -> Any:
        """A readable stream of the bytes at ``url`` (from ``offset``); ``StoreError("UNREADABLE")`` when there is
        none."""
        try:
            if offset is not None and url.startswith("file:///"):
                source = open(urllib.request.url2pathname(urllib.parse.urlsplit(url).path), "rb")
                source.seek(offset)
                return source
            return open_range(urllib.request.urlopen, url, offset, length)
        except (OSError, ValueError) as error:
            raise StoreError("UNREADABLE", f"{type(error).__name__}: {str(error)[:200]}") from None

    def copy_in(self, name: str, url: str, *, offset: int | None = None, length: int | None = None) -> None:
        path = self.root / name
        source = self._open(url, offset, length)
        part = path.with_name(f"{path.name}.{secrets.token_hex(4)}.part")
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            # A whole copy is never unbounded: at most the caller's bound, and never past the per-file ceiling (+1, so
            # an oversized source is seen as one), however long the source keeps streaming.
            bound = length if length is not None else INPUT_MAX_BYTES + 1
            with source, open(part, "wb") as out:
                copy_bytes(source, out, min(bound, INPUT_MAX_BYTES + 1) if offset is None else length)
            os.replace(part, path)
        except OSError as error:
            part.unlink(missing_ok=True)
            raise StoreError("COPY_FAILED", f"{type(error).__name__}: {str(error)[:200]}") from None

    def drop(self, name: str) -> None:
        (self.root / name).unlink(missing_ok=True)

    def digest(self, name: str) -> str | None:
        path, hasher = self.root / name, hashlib.sha256()
        try:
            with open(path, "rb") as held:
                while chunk := held.read(COPY_CHUNK_BYTES):
                    hasher.update(chunk)
        except FileNotFoundError:
            return None
        return hasher.hexdigest()

    def write_once(self, name: str, body: bytes) -> bool:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with open(path, "xb") as out:
                out.write(body)
        except FileExistsError:
            return False
        return True

    def read(self, name: str) -> bytes | None:
        path = self.root / name
        return path.read_bytes() if path.is_file() else None

    def names(self, prefix: str) -> list[str]:
        top = self.root / prefix.rpartition("/")[0]
        found = (p.relative_to(self.root).as_posix() for p in top.rglob("*") if p.is_file()) if top.is_dir() else ()
        return sorted(n for n in found if n.startswith(prefix) and not n.endswith(".part"))

    def link(self, name: str, ttl_s: int) -> str:
        return (self.root / name).resolve().as_uri()


def new_world_id() -> str:
    return "w_" + secrets.token_hex(10)


def scope_of(raw: Any) -> str:
    if raw is None:
        return DEFAULT_SCOPE
    if not isinstance(raw, str) or not TAG_RE.fullmatch(raw):
        raise RenderRefusal("BAD_REQUEST", "scope is 1-63 of [A-Za-z0-9_.-]")
    return raw


def version_number(value: Any) -> bool:
    """A version number: an int from 0, never a bool."""
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def unreadable(what: str, *, detail: str | None = None) -> RenderRefusal:
    """The one refusal of a linked copy that did not land as declared: a link the store does not copy for this caller,
    a source that is absent or unreadable, or bytes of another size or sha256. Its text never says which, nor any
    size, except an explicit redirect-hop refusal detail when provided."""
    base = f"{what}: its link could not be read as the declared sha256 and bytes"
    return RenderRefusal("INPUT_UNREADABLE", f"{base} ({detail})" if detail else base, 400)


def _linked(f: Mapping[str, Any], reads: Callable[[str], bool]) -> bool:
    return (set(f) == {"path", "url", "sha256", "bytes"} and isinstance(f["url"], str) and reads(f["url"])
            and isinstance(f["sha256"], str) and bool(SHA256_RE.fullmatch(f["sha256"]))
            and isinstance(f["bytes"], int) and not isinstance(f["bytes"], bool) and 0 <= f["bytes"] <= INPUT_MAX_BYTES)


def _inline(f: Mapping[str, Any]) -> bytes | None:
    """The bytes of ``{path, content_base64}`` decoded, or of ``{path, content}``, text written as UTF-8 (so an agent
    writes a script or a note as it is, without encoding it); None when it is neither shape within the bound. Text
    that is not UTF-8 (a lone surrogate from a JSON escape) is not that shape."""
    if set(f) == {"path", "content"}:
        text = f["content"]
        if not isinstance(text, str) or len(text) > INLINE_MAX_BYTES:
            return None
        try:
            data = text.encode("utf-8")
        except UnicodeEncodeError:
            return None
        return data if len(data) <= INLINE_MAX_BYTES else None
    raw = f.get("content_base64") if set(f) == {"path", "content_base64"} else None
    if not isinstance(raw, str) or len(raw) > (INLINE_MAX_BYTES + 2) // 3 * 4:
        return None
    try:
        content = base64.b64decode(raw, validate=True)
    except binascii.Error:
        return None
    return content if len(content) <= INLINE_MAX_BYTES else None


def checked_files(raw: Any, field: str, reads: Callable[[str], bool]) -> list[dict[str, Any]]:
    """The files a request names, at most ``MAX_FILES`` and no path twice. Each is ``{path, url, sha256, bytes}``
    with a link the store ``reads``, or ``{path, content_base64}`` or ``{path, content}`` (text), which answers as
    ``{path, sha256, bytes, content}`` with the bytes hashed here."""
    if not isinstance(raw, list) or len(raw) > MAX_FILES:
        raise RenderRefusal("BAD_REQUEST", f"{field} lists at most {MAX_FILES} files")
    files = []
    for f in raw:
        pathed = isinstance(f, dict) and valid_path(f.get("path"))
        content = _inline(f) if pathed else None
        if content is not None:
            files.append({"path": f["path"], "sha256": hashlib.sha256(content).hexdigest(), "bytes": len(content),
                          "content": content})
        elif pathed and _linked(f, reads):
            files.append(dict(f))
        else:
            raise RenderRefusal("BAD_REQUEST", f"a file of {field} is {{path, url (a link this engine reads), sha256, "
                                f"bytes up to {INPUT_MAX_BYTES}}}, {{path, content_base64 (up to "
                                f"{INLINE_MAX_BYTES} bytes decoded)}} or {{path, content (text, up to "
                                f"{INLINE_MAX_BYTES} bytes as UTF-8)}}")
    if len({f["path"] for f in files}) != len(files):
        raise RenderRefusal("BAD_REQUEST", f"{field} names a path twice")
    return files


def checked_moves(raw: Any) -> list[dict[str, str]]:
    if (not isinstance(raw, list) or len(raw) > MAX_FILES
            or not all(isinstance(m, dict) and set(m) == {"from", "to"} and isinstance(m["from"], str)
                       and valid_path(m["to"]) for m in raw)):
        raise RenderRefusal("BAD_REQUEST", f"move lists at most {MAX_FILES} of {{from, to}}, to a tree path")
    return raw


def checked_deletes(raw: Any) -> list[str]:
    if not isinstance(raw, list) or len(raw) > MAX_FILES or not all(isinstance(p, str) for p in raw):
        raise RenderRefusal("BAD_REQUEST", f"delete lists at most {MAX_FILES} paths")
    return raw


def next_files(base: Sequence[Mapping[str, Any]], write: Sequence[Mapping[str, Any]],
               move: Sequence[Mapping[str, str]], delete: Sequence[str]) -> list[dict[str, Any]]:
    """The base's files after the change: ``delete`` removed, then ``move`` renamed (each keeping its hash), then
    ``write`` added or replaced, by path. The three name each path once between them."""
    names = [*delete, *(p for m in move for p in (m["from"], m["to"])), *(f["path"] for f in write)]
    if not names:
        raise RenderRefusal("BAD_REQUEST", "a change writes, moves or deletes at least one file")
    if len(set(names)) != len(names):
        raise RenderRefusal("BAD_REQUEST", "a change names each path once across write, move and delete")
    held = {f["path"]: {"path": f["path"], "sha256": f["sha256"], "bytes": f["bytes"]} for f in base}
    missing = sorted({*delete, *(m["from"] for m in move)} - set(held))
    if missing:
        raise RenderRefusal("WORLD_PATH_MISSING", f"the base version holds no {', '.join(missing)[:500]}", 400)
    for path in delete:
        del held[path]
    for m in move:
        held[m["to"]] = {**held.pop(m["from"]), "path": m["to"]}
    for f in write:
        held[f["path"]] = {"path": f["path"], "sha256": f["sha256"], "bytes": f["bytes"]}
    if len(held) > MAX_FILES:
        raise RenderRefusal("BAD_REQUEST", f"a version lists at most {MAX_FILES} files, not {len(held)}")
    return sorted(held.values(), key=lambda f: f["path"])


def touched(base_files: Sequence[Mapping[str, Any]], head_files: Sequence[Mapping[str, Any]]) -> set[str]:
    """The paths touched between two file lists: those whose hash differs, counting a path only one of them holds. A
    path changed and changed back to the same bytes is not touched."""
    base = {f["path"]: f["sha256"] for f in base_files}
    head = {f["path"]: f["sha256"] for f in head_files}
    return {path for path in base.keys() | head.keys() if base.get(path) != head.get(path)}


def named(write: Sequence[Mapping[str, Any]], move: Sequence[Mapping[str, str]], delete: Sequence[str]) -> set[str]:
    """The paths a change names: every write path, every delete, both ends of every move."""
    return {*delete, *(p for m in move for p in (m["from"], m["to"])), *(f["path"] for f in write)}


def actor_of(raw: Any) -> str | None:
    """The caller's ``actor`` label, or None: a label for cooperating agents, never trusted and never an identity."""
    if raw is None:
        return None
    if not isinstance(raw, str) or not TAG_RE.fullmatch(raw):
        raise RenderRefusal("BAD_REQUEST", "actor is 1-63 of [A-Za-z0-9_.-]")
    return raw


def _canonical(doc: Any) -> bytes:
    return json.dumps(doc, sort_keys=True, separators=(",", ":")).encode()


def version_record(world: str, version: int, parent: Mapping[str, Any] | None, files: Sequence[Mapping[str, Any]],
                   images: Mapping[str, str], at: str, *, actor: str | None = None,
                   by: Mapping[str, Any] | None = None) -> dict[str, Any]:
    return {"kind": KIND, "world": world, "version": version, "parent": dict(parent) if parent else None,
            "files": [{"path": f["path"], "sha256": f["sha256"], "bytes": f["bytes"]} for f in files],
            "images": dict(images), "at": at, "actor": actor, "by": dict(by) if by is not None else None}


class Worlds:
    def __init__(self, store: WorldStore, *, clock: Callable[[], float] = time.time,
                 pool: Executor | None = None) -> None:
        self.store, self.clock, self.pool = store, clock, pool
        #: The change feed's waiters per (tenant, scope, world), woken in process by a version this object writes and
        #: by whoever calls ``wake`` (the dispatcher, when a writer opens, ends or detaches).
        self._watchers: dict[tuple[str, str, str], set[asyncio.Event]] = {}
        #: The sweep (module docstring): the scopes a delete or an import touched, each with when it last did, the
        #: sweeps started (a change compares the count across its write), the one running, and when the last ran.
        now = clock()
        self._touched: dict[tuple[str, str], float] = {}
        self._sweeps = 0
        self._sweeping: asyncio.Future | None = None
        #: The imports this process is copying now, (tenant, scope, world): the sweep never counts one as due, however
        #: long its copy runs; only an import a restart left behind comes due by its marker's age.
        self._importing: set[tuple[str, str, str]] = set()
        self._swept_at, self._full_at = now, now - RECLAIM_FULL_S + RECLAIM_EVERY_S

    # -- blocking, over the store --------------------------------------------------------------------------------

    def _listing(self, tenant: str, scope: str, world: str) -> tuple[list[int], set[str]]:
        """The world's versions, ascending, and the markers (``TOMBSTONE``, ``IMPORTING``) under its prefix: one
        listing."""
        prefix = f"worlds/{tenant}/{scope}/{world}/"
        tails = [name[len(prefix):] for name in self.store.names(prefix)]
        return (sorted(int(tail[:8]) for tail in tails if _VERSION_NAME.fullmatch(tail)),
                {tail for tail in tails if tail in (TOMBSTONE, IMPORTING)})

    def _versions(self, tenant: str, scope: str, world: str) -> list[int]:
        """Every version of the world, ascending; none for a world deleted or still being imported."""
        versions, marks = self._listing(tenant, scope, world)
        return [] if marks else versions

    def _get(self, tenant: str, scope: str, world: str, n: int) -> dict[str, Any]:
        raw = self.store.read(f"worlds/{tenant}/{scope}/{world}/{n:08d}.json")
        if raw is None:
            raise RenderRefusal("WORLD_NOT_FOUND", f"no world {world} version {n}", 404)
        return json.loads(raw)

    def _held(self, tenant: str, scope: str, world: str, version: int | None = None) -> list[int]:
        """The world's versions, refused ``WORLD_NOT_FOUND`` when it has none here or lacks ``version``."""
        named = isinstance(world, str) and WORLD_ID_RE.fullmatch(world)
        versions = self._versions(tenant, scope, world) if named else []
        if not versions or (version is not None and version not in versions):
            at = "" if version is None else f" version {version}"
            raise RenderRefusal("WORLD_NOT_FOUND", f"no world {world}{at}", 404)
        return versions

    def _record(self, tenant: str, scope: str, world: str, version: int | None) -> dict[str, Any]:
        versions = self._held(tenant, scope, world, version)
        return self._get(tenant, scope, world, versions[-1] if version is None else version)

    def _hold(self, tenant: str, scope: str, f: Mapping[str, Any]) -> bool:
        """Bring one file's bytes in; True when they were held already and nothing was copied. A linked file is
        copied only from the link the store allows this caller (``WorldStore.source``, asked before anything else)
        and kept only when its size and sha256 are the declared ones; a link refused, a source absent or unreadable,
        and other bytes are one refusal with one text (``unreadable``), so no answer tells whether another tenant's
        or scope's object exists, nor its size."""
        name = f"blobs/{tenant}/{scope}/{f['sha256']}"
        url = self.store.source(f["url"], tenant, scope) if "url" in f else None
        if "url" in f and url is None:
            raise unreadable(f["path"])
        if self.store.held(name) == f["bytes"]:
            return True
        if "content" in f:   # sent inline and hashed here: a name already written holds these bytes
            self.store.write_once(name, f["content"])
            return False
        try:   # one byte past the declared size at most: more is the same refusal as other bytes, sooner
            self.store.copy_in(name, url, length=f["bytes"] + 1)
        except StoreError as error:
            if error.code == "UNREADABLE":
                raise unreadable(f["path"]) from None
            raise RenderRefusal("INPUT_COPY_FAILED", f"{f['path']}: the copy into the world failed ({error.code})",
                                502) from None
        if self.store.held(name) != f["bytes"] or self.store.digest(name) != f["sha256"]:
            self.store.drop(name)
            raise unreadable(f["path"])
        return False

    def _rehold(self, tenant: str, scope: str, skipped: Sequence[Mapping[str, Any]]) -> None:
        """The files a change skipped as held, brought in again if a sweep took one before its version was written."""
        for f in skipped:
            if self.store.held(f"blobs/{tenant}/{scope}/{f['sha256']}") != f["bytes"]:
                self._hold(tenant, scope, f)

    def _put(self, tenant: str, scope: str, record: Mapping[str, Any]) -> bool:
        """Write the version record create-only: False when that version exists already."""
        body = _canonical(record)
        return self.store.write_once(f"worlds/{tenant}/{scope}/{record['world']}/{record['version']:08d}.json", body)

    def _moved(self, tenant: str, scope: str, world: str, wanted: int | None,
               paths: Sequence[str] = (), head: int | None = None) -> RenderRefusal:
        """The ``WORLD_MOVED`` refusal, its document carrying ``head`` and ``paths``: with ``paths`` a conflict (those
        paths of the change were touched since version ``wanted``), without them a lost race. ``head`` is the head
        the caller already read (the one a conflict's ``paths`` were worked out against); absent, it is listed now."""
        if head is None:
            head = self._held(tenant, scope, world)[-1]   # WORLD_NOT_FOUND once it was deleted meanwhile
        paths = sorted(paths)
        if paths:
            said = f": these paths changed since version {wanted}: {', '.join(paths)[:500]}"
        else:
            said = "" if wanted is None else f", not {wanted}"
        return RenderRefusal("WORLD_MOVED", f"world {world} is at version {head}{said}", 409,
                             details={"head": head, "paths": paths})

    def _base(self, tenant: str, scope: str, world: str, if_version: int | None) -> dict[str, Any] | None:
        """The record a change's ``if_version`` names, None when it names none; a version above the head is a lost
        race, since nothing can have been read there. One read of the store: the world is listed only when that
        version is not there."""
        if if_version is None:
            return None
        known = isinstance(world, str) and WORLD_ID_RE.fullmatch(world)
        raw = self.store.read(f"worlds/{tenant}/{scope}/{world}/{if_version:08d}.json") if known else None
        if raw is None:
            versions = self._held(tenant, scope, world)   # WORLD_NOT_FOUND when the world is not here at all
            raise self._moved(tenant, scope, world, if_version, head=versions[-1])
        return json.loads(raw)

    def _unclashed(self, tenant: str, scope: str, world: str, base: Mapping[str, Any] | None,
                   head: Mapping[str, Any], names: set[str]) -> None:
        """Refuse the change as a conflict when a path it names was touched between its ``if_version`` and the head."""
        clash = names & touched(base["files"], head["files"]) if base is not None else set()
        if clash:
            raise self._moved(tenant, scope, world, base["version"], sorted(clash), head["version"])

    def _write(self, tenant: str, scope: str, record: Mapping[str, Any]) -> dict[str, Any]:
        if not self._put(tenant, scope, record):
            raise self._moved(tenant, scope, record["world"], None)
        return dict(record)

    def _change(self, tenant: str, scope: str, world: str, write: Sequence[Mapping[str, Any]],
                move: Sequence[Mapping[str, str]], delete: Sequence[str], base: Mapping[str, Any] | None,
                images: Mapping[str, str], actor: str | None, by: Mapping[str, Any]) -> dict[str, Any]:
        """``base`` is the record the change's ``if_version`` named (``_base``), read once by the caller. Each try
        checks the named paths against the head it is about to write on, so a path another change took after the
        caller's own check is still a conflict, never an overwrite."""
        names = named(write, move, delete)
        for _ in range(CHANGE_TRIES):
            head = self._record(tenant, scope, world, None)
            self._unclashed(tenant, scope, world, base, head, names)
            files = next_files(head["files"], write, move, delete)
            record = version_record(world, head["version"] + 1, {"world": world, "version": head["version"]}, files,
                                    images, iso(self.clock()), actor=actor, by=by)
            if self._put(tenant, scope, record):
                return record
        raise self._moved(tenant, scope, world, None)   # a lost race: every try lost its version to another change

    # -- loading a version as inputs, blocking ------------------------------------------------------------------

    def record(self, tenant: str, scope: Any, world: Any, version: int | None) -> dict[str, Any]:
        """The record of ``version`` (None is the head now), without links: what a call or a session that loads the
        world takes as its inputs. One listing and one read of the store, on the caller's thread."""
        scope = scope_of(scope)
        try:
            return self._record(tenant, scope, world, version)
        except StoreError as error:
            raise RenderRefusal("STAGING_UNAVAILABLE", f"the world store did not answer: {error}", 503) from None

    def link(self, tenant: str, scope: Any, sha256: str, ttl_s: int) -> str:
        """A read link lasting ``ttl_s`` to the file this tenant and scope hold at ``sha256``."""
        try:
            return self.store.link(f"blobs/{tenant}/{scope_of(scope)}/{sha256}", ttl_s)
        except StoreError as error:
            raise RenderRefusal("STAGING_UNAVAILABLE", f"the world store did not answer: {error}", 503) from None

    # -- what the engine asks ------------------------------------------------------------------------------------

    async def _run(self, fn: Callable[[], Any]) -> Any:
        self._sweep_soon()
        try:
            return await asyncio.get_running_loop().run_in_executor(self.pool, fn)
        except StoreError as error:
            raise RenderRefusal("STAGING_UNAVAILABLE", f"the world store did not answer: {error}", 503) from None

    async def _hold_all(self, tenant: str, scope: str, files: Sequence[Mapping[str, Any]]) -> list[Mapping[str, Any]]:
        """Bring every file in; the files that were held already."""
        skipped = await asyncio.gather(*(self._run(lambda f=f: self._hold(tenant, scope, f)) for f in files))
        return [f for f, held in zip(files, skipped) if held]

    async def _held_still(self, tenant: str, scope: str, skipped: Sequence[Mapping[str, Any]], sweeps: int) -> None:
        """After a version is written: when a sweep started since ``sweeps`` (or is running), check the skipped files
        again (``_rehold``)."""
        if skipped and (self._sweeps != sweeps or self._sweeping is not None):
            if self._sweeping is not None:
                await asyncio.wait({self._sweeping})   # a sweep in progress may still drop a file checked just now
            await self._run(lambda: self._rehold(tenant, scope, skipped))

    async def create(self, tenant: str, scope: Any, files: Any, images: Mapping[str, str], *,
                     actor: Any = None) -> dict[str, Any]:
        """A new world whose version 0 holds ``files``."""
        scope, files, actor = scope_of(scope), checked_files(files, "files", self.store.reads), actor_of(actor)
        sweeps = self._sweeps
        skipped = await self._hold_all(tenant, scope, files)
        record = version_record(new_world_id(), 0, None, sorted(files, key=lambda f: f["path"]), images,
                                iso(self.clock()), actor=actor, by={"create": True})
        written = await self._run(lambda: self._write(tenant, scope, record))
        await self._held_still(tenant, scope, skipped, sweeps)
        self.wake(tenant, scope, written["world"])
        return written

    async def fork(self, tenant: str, scope: Any, world: str, version: int,
                   images: Mapping[str, str], *, actor: Any = None) -> dict[str, Any]:
        """A new world whose version 0 lists the files of ``world`` at ``version``; no file is touched."""
        scope, actor = scope_of(scope), actor_of(actor)

        def make() -> dict[str, Any]:
            source = self._record(tenant, scope, world, version)
            record = version_record(new_world_id(), 0, {"world": world, "version": version}, source["files"], images,
                                    iso(self.clock()), actor=actor, by={"fork": {"world": world, "version": version}})
            return self._write(tenant, scope, record)
        written = await self._run(make)
        self.wake(tenant, scope, written["world"])
        return written

    async def change(self, tenant: str, scope: Any, world: str, *, write: Any = None, move: Any = None,
                     delete: Any = None, if_version: Any = None, images: Mapping[str, str], actor: Any = None,
                     by: Mapping[str, Any] | None = None) -> dict[str, Any]:
        """The world's next version: the head's files with ``delete`` removed, then ``move`` renamed, then ``write``
        added or replaced. A lost create-only write applies again on the new head, up to ``CHANGE_TRIES`` times, then
        ``WORLD_MOVED`` with no ``paths``. ``if_version`` guards the paths the change names: when one of them was
        touched between that version and the head, the change is refused ``WORLD_MOVED`` naming those ``paths``.
        ``actor`` and ``by`` go on the record (``by`` is ``{"file": true}`` unless the engine names its own save)."""
        scope, actor, by = scope_of(scope), actor_of(actor), {"file": True} if by is None else by
        write = checked_files([] if write is None else write, "write", self.store.reads)
        move = checked_moves([] if move is None else move)
        delete = checked_deletes([] if delete is None else delete)
        if if_version is not None and not version_number(if_version):
            raise RenderRefusal("BAD_REQUEST", "if_version is a version number from 0")
        def check() -> dict[str, Any] | None:   # refuse a change that cannot apply before any byte is copied
            base = self._base(tenant, scope, world, if_version)
            head = self._record(tenant, scope, world, None)
            self._unclashed(tenant, scope, world, base, head, named(write, move, delete))
            next_files(head["files"], write, move, delete)
            return base
        base = await self._run(check)
        sweeps = self._sweeps
        skipped = await self._hold_all(tenant, scope, write)
        written = await self._run(lambda: self._change(tenant, scope, world, write, move, delete, base, images, actor,
                                                       by))
        await self._held_still(tenant, scope, skipped, sweeps)
        self.wake(tenant, scope, world)
        return written

    async def files(self, tenant: str, scope: Any, world: str, version: int | None,
                    prefix: Any = "") -> dict[str, Any]:
        """``{world, version, files: [{path, sha256, bytes}]}``: the version's files whose path starts with
        ``prefix``, without links."""
        scope = scope_of(scope)
        if not isinstance(prefix, str):
            raise RenderRefusal("BAD_REQUEST", "prefix is a path prefix")

        def read() -> dict[str, Any]:
            record = self._record(tenant, scope, world, version)
            return {"world": world, "version": record["version"],
                    "files": [f for f in record["files"] if f["path"].startswith(prefix)]}
        return await self._run(read)

    async def file(self, tenant: str, scope: Any, world: str, version: int | None, path: Any) -> dict[str, Any]:
        """``{world, version, path, sha256, bytes, url}``: one file of the version with a read link lasting an hour,
        ``WORLD_PATH_MISSING`` (404) when the version holds no such path."""
        scope = scope_of(scope)

        def read() -> dict[str, Any]:
            record = self._record(tenant, scope, world, version)
            found = next((f for f in record["files"] if f["path"] == path), None)
            if found is None:
                raise RenderRefusal("WORLD_PATH_MISSING", f"world {world} version {record['version']} holds no "
                                    f"{str(path)[:255]}", 404)
            return {"world": world, "version": record["version"], **found,
                    "url": self.store.link(f"blobs/{tenant}/{scope}/{found['sha256']}", LINK_TTL_S)}
        return await self._run(read)

    async def version(self, tenant: str, scope: Any, world: str, version: int | None) -> dict[str, Any]:
        """The record of ``version`` (None is the head), each file with a read link lasting an hour."""
        scope = scope_of(scope)

        def read() -> dict[str, Any]:
            record = self._record(tenant, scope, world, version)
            files = [{**f, "url": self.store.link(f"blobs/{tenant}/{scope}/{f['sha256']}", LINK_TTL_S)}
                     for f in record["files"]]
            return {**record, "files": files}
        return await self._run(read)

    async def history(self, tenant: str, scope: Any, world: str) -> dict[str, Any]:
        """``{world, head, versions: [{version, at, parent, files, bytes, actor, by}]}``, oldest first."""
        scope = scope_of(scope)

        def read() -> dict[str, Any]:
            rows = []
            for n in self._held(tenant, scope, world):
                r = self._get(tenant, scope, world, n)
                rows.append({"version": n, "at": r["at"], "parent": r["parent"], "files": len(r["files"]),
                             "bytes": sum(f["bytes"] for f in r["files"]), "actor": r.get("actor"),
                             "by": r.get("by")})
            return {"world": world, "head": rows[-1]["version"], "versions": rows}
        return await self._run(read)

    # -- deleting, and the sweep ---------------------------------------------------------------------------------

    async def delete(self, tenant: str, scope: Any, world: str, *, if_version: Any = None,
                     actor: Any = None) -> dict[str, Any]:
        """``render.world_deleted.v1`` ``{kind, world, deleted, head, versions, at, actor, already}``: the tombstone,
        written create-only, from which on every verb answers ``WORLD_NOT_FOUND`` for the world. A world already
        deleted answers its tombstone with ``already: true``, also after the sweep and when two deletes race; one
        still being imported is not found. With ``if_version`` it is ``WORLD_MOVED`` unless the head is that version.
        Who holds the world (a session, a running call) is the engine's to refuse first."""
        scope, actor = scope_of(scope), actor_of(actor)
        if if_version is not None and not version_number(if_version):
            raise RenderRefusal("BAD_REQUEST", "if_version is a version number from 0")
        name = f"worlds/{tenant}/{scope}/{world}/{TOMBSTONE}"

        def stored() -> dict[str, Any]:
            return {**json.loads(self.store.read(name)), "deleted": True, "already": True}

        def remove() -> dict[str, Any]:
            known = isinstance(world, str) and WORLD_ID_RE.fullmatch(world)
            versions, marks = self._listing(tenant, scope, world) if known else ([], set())
            if TOMBSTONE in marks:
                return stored()
            if not versions or marks:
                raise RenderRefusal("WORLD_NOT_FOUND", f"no world {world}", 404)
            if if_version is not None and versions[-1] != if_version:
                raise self._moved(tenant, scope, world, if_version, head=versions[-1])
            doc = {"kind": DELETED_KIND, "world": world, "head": versions[-1], "versions": len(versions),
                   "at": iso(self.clock()), "actor": actor}
            if not self.store.write_once(name, _canonical(doc)):
                return stored()   # a delete that raced this one wrote it first
            return {**doc, "deleted": True, "already": False}
        answer = await self._run(remove)
        self._touched[(tenant, scope)] = self.clock()
        self.wake(tenant, scope, world)
        return answer

    def _sweep_soon(self) -> None:
        """Start a sweep off the loop when one is due (``RECLAIM_EVERY_S`` since the last) and none is running."""
        now = self.clock()
        if self._sweeping is not None or now - self._swept_at < RECLAIM_EVERY_S:
            return
        self._swept_at = now
        self._sweeping = asyncio.get_running_loop().run_in_executor(self.pool, self.reclaim_due)
        self._sweeping.add_done_callback(self._swept)

    def _swept(self, _future: asyncio.Future) -> None:
        self._sweeping = None

    def reclaim_due(self) -> None:
        """One sweep: every scope when the daily full pass is due, else the scopes a delete or an import touched. A
        scope with nothing left waiting for its grace leaves the touched set, unless it was touched again meanwhile;
        a scope whose store did not answer stays for the next sweep."""
        self._sweeps += 1
        started = self.clock()
        if started - self._full_at >= RECLAIM_FULL_S:
            self._full_at = started
            scopes = {tuple(name.split("/")[1:3]) for name in self.store.names("worlds/") if name.count("/") >= 4}
        else:
            scopes = set(self._touched)
        for tenant, scope in sorted(scopes):
            try:
                waiting = self.reclaim(tenant, scope)["waiting"]
            except StoreError:
                continue
            if not waiting and self._touched.get((tenant, scope), started) < started:
                self._touched.pop((tenant, scope), None)

    def reclaim(self, tenant: str, scope: str) -> dict[str, int]:
        """Sweep one tenant and scope: ``{worlds, blobs, waiting}``, the worlds swept, the files dropped, and the
        deleted or unfinished worlds still inside their grace. A world is due once its tombstone (or its unfinished
        import's marker) is ``DELETE_GRACE_S`` old: its version records go, and each file it lists that no world
        not due lists (in any version, or in an unfinished import's marker) goes with them. The tombstone stays."""
        now, prefix = self.clock(), f"worlds/{tenant}/{scope}/"
        tails: dict[str, list[str]] = {}
        for name in self.store.names(prefix):
            world, _, tail = name[len(prefix):].partition("/")
            tails.setdefault(world, []).append(tail)
        live: set[str] = set()
        due: dict[str, tuple[list[int], set[str], set[str]]] = {}
        waiting = 0
        for world, names in tails.items():
            versions = sorted(int(t[:8]) for t in names if _VERSION_NAME.fullmatch(t))
            marks = {t for t in names if t in (TOMBSTONE, IMPORTING)}
            mark = json.loads(self.store.read(f"{prefix}{world}/{TOMBSTONE if TOMBSTONE in marks else IMPORTING}")
                              or b"{}") if marks else {}
            hashes = set(mark.get("files") or ())   # an unfinished import's marker lists its files
            for n in versions:
                hashes |= {f["sha256"] for f in self._get(tenant, scope, world, n)["files"]}
            if (marks and (tenant, scope, world) not in self._importing
                    and now - (unix_of(mark.get("at")) or now) >= DELETE_GRACE_S):
                due[world] = (versions, marks, hashes)
            else:
                waiting += bool(marks)
                live |= hashes
        dropped = set()
        for world, (versions, marks, hashes) in due.items():
            for sha in hashes - live - dropped:
                self.store.drop(f"blobs/{tenant}/{scope}/{sha}")
                dropped.add(sha)
            for n in versions:
                self.store.drop(f"{prefix}{world}/{n:08d}.json")
            if IMPORTING in marks:
                self.store.drop(f"{prefix}{world}/{IMPORTING}")
        return {"worlds": sum(1 for versions, marks, _ in due.values() if versions or IMPORTING in marks),
                "blobs": len(dropped), "waiting": waiting}

    # -- moving a world between engines (bundle) ----------------------------------------------------------------

    async def export(self, tenant: str, scope: Any, world: str, versions: Any = "all") -> dict[str, Any]:
        """The bundle of the world's versions (``versions``: ``all``, ``head``, or ``{from, to}``, both ends kept) as
        ``{bundle, content, versions, files, total, parts}``: ``parts`` is the tar in order, each ``bytes`` to write
        or ``(link, length)``, a store link to one file's bytes lasting ``EXPORT_LINK_TTL_S``."""
        scope = scope_of(scope)
        ranged = isinstance(versions, dict) and set(versions) == {"from", "to"} and all(
            version_number(versions[k]) for k in ("from", "to"))
        if versions not in ("all", "head") and not ranged:
            raise RenderRefusal("BAD_REQUEST", "versions is all, head, or {from, to}")

        def lay_out() -> dict[str, Any]:
            held = self._held(tenant, scope, world)
            picked = (held if versions == "all" else held[-1:] if versions == "head"
                      else [n for n in held if versions["from"] <= n <= versions["to"]])
            if not picked:
                raise RenderRefusal("WORLD_NOT_FOUND", f"world {world} holds no version from {versions['from']} to "
                                    f"{versions['to']}", 404)
            packed = bundle.pack(world, [self._get(tenant, scope, world, n) for n in picked])
            parts = [part if isinstance(part, bytes) else
                     (self.store.link(f"blobs/{tenant}/{scope}/{part[0]}", EXPORT_LINK_TTL_S), part[1])
                     for part in packed.parts]
            return {"bundle": packed.bundle, "content": packed.doc["content"], "versions": len(picked),
                    "files": len(packed.doc["files"]), "total": packed.total, "parts": parts}
        return await self._run(lay_out)

    def _copy_range(self, name: str, url: str, offset: int, length: int, what: str) -> None:
        """The ``length`` bytes at ``offset`` of the bundle into ``name``, refused as a link that could not be read
        or a copy of another size."""
        try:
            self.store.copy_in(name, url, offset=offset, length=length)
        except StoreError as error:
            if error.code == "UNREADABLE":
                raise unreadable("the bundle") from None
            raise RenderRefusal("INPUT_COPY_FAILED", f"{what}: the copy out of the bundle failed ({error.code})",
                                502) from None
        if self.store.held(name) != length:
            self.store.drop(name)
            raise unreadable("the bundle")

    def _manifest(self, tenant: str, scope: str, url: str) -> bytes:
        """The bundle's ``manifest.json``, read by two ranged copies into a scratch name (its first block, then the
        manifest), each dropped once read: the engine never fetches the bundle itself."""
        scratch = f"imports/{tenant}/{scope}/reading/{secrets.token_hex(8)}"
        try:
            self._copy_range(scratch, url, 0, bundle.BLOCK, "the first block")
            size = bundle.manifest_size(self.store.read(scratch) or b"")
            self._copy_range(scratch, url, bundle.BLOCK, size, bundle.MANIFEST)
            return self.store.read(scratch) or b""
        finally:
            self.store.drop(scratch)

    async def import_bundle(self, tenant: str, scope: Any, url: Any, total: Any, *, actor: Any = None) -> dict[str, Any]:
        """A new world from the bundle of ``total`` bytes at ``url`` (a link the store reads): its head's record, plus
        ``imported: {bundle, source_world, versions, already}``. ``BUNDLE_INVALID`` (400) when the manifest is not
        whole; a repeat of the same bundle in this tenant and scope answers the world the first made."""
        scope, actor = scope_of(scope), actor_of(actor)
        if not isinstance(url, str) or not self.store.reads(url):
            raise RenderRefusal("BAD_REQUEST", "bundle.url is a link this engine reads")
        if not isinstance(total, int) or isinstance(total, bool) or total <= 0:
            raise RenderRefusal("BAD_REQUEST", "bundle.bytes is the bundle's size in bytes")
        url = await self._run(lambda: self.store.source(url, tenant, scope))
        if url is None:
            raise unreadable("the bundle")
        doc, bundle_id = await self._run(lambda: bundle.read(self._manifest(tenant, scope, url), total))
        made = f"imports/{tenant}/{scope}/{bundle_id}/"
        source = doc["source"]["world"]

        def answer(world: str, versions: Sequence[int], already: bool) -> dict[str, Any]:
            head = self._get(tenant, scope, world, versions[-1])
            return {**head, "imported": {"bundle": bundle_id, "source_world": source, "versions": len(versions),
                                         "already": already}}

        def earlier() -> dict[str, Any] | None:
            for name in self.store.names(made):
                world = name[len(made):].removesuffix(".json")
                versions = self._versions(tenant, scope, world) if WORLD_ID_RE.fullmatch(world) else []
                if versions:
                    return answer(world, versions, True)
            return None
        found = await self._run(earlier)
        if found is not None:
            return found
        world, at = new_world_id(), iso(self.clock())
        marker = f"worlds/{tenant}/{scope}/{world}/{IMPORTING}"
        hold = {"kind": IMPORTING_KIND, "world": world, "bundle": bundle_id,
                "files": [f["sha256"] for f in doc["files"]], "at": at}
        await self._run(lambda: self.store.write_once(marker, _canonical(hold)))
        self._touched[(tenant, scope)] = self.clock()

        def take(row: Mapping[str, Any]) -> None:
            name = f"blobs/{tenant}/{scope}/{row['sha256']}"
            if self.store.held(name) == row["bytes"]:
                return
            if row["bytes"] == 0:
                self.store.write_once(name, b"")
                return
            self._copy_range(name, url, row["offset"], row["bytes"], f"file {row['sha256']}")
            if self.store.digest(name) != row["sha256"]:   # bytes that are not the file the name says
                self.store.drop(name)
                raise RenderRefusal("BUNDLE_INVALID", f"file {row['sha256']} in the bundle holds other bytes", 400)
        self._importing.add((tenant, scope, world))
        try:
            await asyncio.gather(*(self._run(lambda row=row: take(row)) for row in doc["files"]))
            records = bundle.imported(doc, world, bundle_id)

            def finish() -> dict[str, Any]:
                for record in records:
                    if not self._put(tenant, scope, record):
                        raise RenderRefusal("WORLD_MOVED", f"world {world} version {record['version']} was taken", 409)
                self.store.drop(marker)
                self.store.write_once(f"{made}{world}.json", _canonical({"world": world, "at": at, "actor": actor}))
                return answer(world, [r["version"] for r in records], False)
            written = await self._run(finish)
        finally:
            self._importing.discard((tenant, scope, world))
        self.wake(tenant, scope, world)
        return written

    # -- the change feed -------------------------------------------------------------------------------------

    def watch(self, tenant: str, scope: Any, world: str) -> asyncio.Event:
        """An event set by the world's next ``wake``; give it back with ``unwatch``."""
        event = asyncio.Event()
        self._watchers.setdefault((tenant, scope_of(scope), world), set()).add(event)
        return event

    def unwatch(self, tenant: str, scope: Any, world: str, event: asyncio.Event) -> None:
        key = (tenant, scope_of(scope), world)
        self._watchers.get(key, set()).discard(event)
        if not self._watchers.get(key):
            self._watchers.pop(key, None)

    def wake(self, tenant: str, scope: Any, world: str) -> None:
        """Every waiter on the world answers now: a version landed, or its writer opened, ended or detached."""
        for event in self._watchers.get((tenant, scope_of(scope), world), ()):
            event.set()

    async def events(self, tenant: str, scope: Any, world: str, since: int | None) -> dict[str, Any]:
        """``{world, head, since, events: [{version, at, actor, by, changed}], more}``: the versions after ``since``
        (None is the head now), oldest first, at most ``EVENTS_MAX``. ``changed`` is each version's file list beside
        its parent's, ``[{path, op: write, sha256, bytes} or {path, op: delete}]`` by path (a move is a delete and a
        write of the same hash). Derived from the version records, so it stores nothing and cannot disagree with the
        history."""
        scope = scope_of(scope)
        if since is not None and not version_number(since):
            raise RenderRefusal("BAD_REQUEST", "since is a version number from 0, or head")

        def read() -> dict[str, Any]:
            versions = self._held(tenant, scope, world)
            start = versions[-1] if since is None else since
            later = [n for n in versions if n > start]
            rows, before = [], None
            for n in later[:EVENTS_MAX]:
                record = self._get(tenant, scope, world, n)
                parent = record.get("parent") or {}
                if before is None or before["version"] != parent.get("version"):
                    held = parent.get("world") == world and parent.get("version") in versions
                    before = self._get(tenant, scope, world, parent["version"]) if held else {"version": None,
                                                                                               "files": []}
                rows.append({"version": n, "at": record["at"], "actor": record.get("actor"), "by": record.get("by"),
                             "changed": _changed(before["files"], record["files"])})
                before = record
            return {"world": world, "head": versions[-1], "since": start, "events": rows,
                    "more": len(later) > EVENTS_MAX}
        return await self._run(read)


def _changed(base: Sequence[Mapping[str, Any]], files: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """A version's files beside its parent's, by path: each written path with its hash and size, each deleted one."""
    old = {f["path"]: f for f in base}
    new = {f["path"]: f for f in files}
    rows: list[dict[str, Any]] = []
    for path in sorted(old.keys() | new.keys()):
        if path not in new:
            rows.append({"path": path, "op": "delete"})
        elif path not in old or old[path]["sha256"] != new[path]["sha256"]:
            rows.append({"path": path, "op": "write", "sha256": new[path]["sha256"], "bytes": new[path]["bytes"]})
    return rows
