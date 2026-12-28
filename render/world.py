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
- ``trees/<tenant>/<scope>/<sha256>``: a tree manifest, ``render.world_tree.v1``, one per folder (``tree_of``),
  named by the hash of its body, so versions that share a folder share its manifest.
- ``worlds/<tenant>/<scope>/<world_id>/<version as 8 digits>.json``: one version record, ``render.world_version.v1``:
  ``{kind, world, version, parent, tree: {sha256, files, bytes}, images, at, actor, by}``; every reader gets it with
  ``files: [{path, sha256, bytes}]`` by path, read from its manifests (``_load``). A record written before manifests
  (8 Dec 2026) carries that ``files`` list inline and is read and compared as its own tree. ``parent`` is the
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
- ``worlds/<tenant>/<scope>/<world_id>/groups/<name>/<rev as 8 digits>.json``: a group's revisions,
  ``render.group.v1``, each written create-only (``group_open``).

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
  tries ran out, or N is above the head) lists none, and sending it again can. The head is found without a listing:
  a hint (``head.json`` and the process's own) that is never above the head, probed forward one version at a time.
  Shared paths, owners and expiring path locks are opt-in control files (``owners.json``, ``locks/``); branches,
  tags, promotion and the three-way file merge (``worldmerge``) build on the same create-only records.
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
- Deleting (``delete``) writes the tombstone only. The sweep (``reclaim``) runs at least
  ``retention.POLICY["deleted_world_s"]`` (an hour) after it: it drops the world's version records and each manifest
  and file of it that no kept version of the tenant and scope reaches (a fork, its source, an unrelated world holding
  the same bytes), counting from the records themselves, and keeps the tombstone. The files of an app's job, kept
  without being asked and used by nobody in ``retention.POLICY["unused_job_version_s"]`` (30 days), leave the same way,
  tombstone and all (``_lapse``). The same pass expires the old
  intermediate versions of live worlds (``retention``): their records stay, their unshared manifests and files go,
  and reading one is ``WORLD_VERSION_EXPIRED``. An import that never finished is swept by the same rule from its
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
pool=None)`` with ``create(tenant, scope, files, images, *, actor, idempotency_key)``, ``fork(tenant, scope, world, version, images,
*, actor)``, ``change(tenant, scope, world, *, write, move, delete, if_version, images, actor, by)``, ``files(tenant, scope, world, version,
prefix)``, ``file(tenant, scope, world, version, path)``, ``version(tenant, scope, world, version)`` (None is the
head everywhere) and ``history(tenant, scope, world)``; ``create`` takes files of either shape, so a world can start
from typed text; and, blocking on the caller's thread, ``record(tenant, scope, world, version)`` and ``link(tenant,
scope, sha256, ttl_s)``, which load a version as inputs; ``next_files``, ``touched``, ``named``, ``version_number``, ``actor_of``; the change feed, ``events(tenant, scope, world, since)`` and its in-process
waiters (``watch``, ``unwatch``, ``wake``); ``MAX_FILES``, ``EVENTS_MAX``,
``INLINE_MAX_BYTES``, ``WORLD_ID_RE``; ``delete(tenant, scope, world, *, if_version, actor)``, ``reclaim(tenant, scope)``
and ``reclaim_due()``, the sweep; ``export(tenant, scope, world, versions)`` and ``import_bundle(tenant, scope, url,
total, *, actor)``; ``open_range`` and ``copy_bytes``, a ranged read for the stores; ``TOMBSTONE``, ``IMPORTING``, ``RECLAIM_EVERY_S``,
``RECLAIM_FULL_S``; ``tree_of`` and ``tree_summary``; ``wait(tenant, scope, world, until, wait_s)``, one held request
with no session; the groups, ``group_open``, ``group_members``, ``group_get`` and ``group_close``, and
``admission(tenant, scope, world)``, what the dispatcher reads of a member branch's group; ``read_files(tenant,
scope, world, version, paths, *, max_bytes)``, a few small files' bytes (``world_compare``'s reports); and for the
merge queue (``worldqueue``), ``blocking(fn)``, ``merge_base``, ``blob`` and ``compose(tenant, scope, world, files, *,
if_head, by, images, actor)``, a version written from held bytes on the head it names.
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
import threading
import time
import urllib.parse
import urllib.request
from collections import OrderedDict
from concurrent.futures import Executor, ThreadPoolExecutor
from pathlib import Path
from typing import Any, Callable, Mapping, Protocol, Sequence

from . import bundle, perf, retention, worldmerge, worldtypes
from .protocol import (IDEMPOTENCY_RE, INPUT_MAX_BYTES, PRIORITIES, SHA256_RE, TAG_RE, WORLD_MAX_FILES,
                       RenderRefusal, https_host, iso, unix_of, valid_path)

KIND = "render.world_version.v1"
MAX_FILES = WORLD_MAX_FILES
INLINE_MAX_BYTES = 256 * 1024
#: ``read_files``: at most this many paths a read, each at most this many bytes by default.
READ_FILES_MAX = 64
READ_FILE_MAX_BYTES = 256 * 1024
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
RECLAIM_EVERY_S = 3600
RECLAIM_FULL_S = 24 * 3600
#: How long the store links an export names for each file's bytes last: the staging copies them while it lays the
#: bundle out, which for a large bundle takes a while.
EXPORT_LINK_TTL_S = 6 * 3600
#: How often opening a version an app's job left notes that it was (``Worlds._opened``), so its time to leave is exact to
#: the hour.
SEEN_EVERY_S = 3600
#: The most job versions whose file lists stay in process for the workspace's total (``Worlds._room``).
LEFT_CACHE_MAX = 20_000
#: Short TTL for each workspace's live world-id set used by ``Worlds._room``. Local creates, deletes, lapses,
#: stays, imports, and sweeps update or invalidate immediately, and a potential ``WORKSPACE_FULL`` refusal always
#: re-lists fresh from the store so multi-replica deletes never cause a false refusal.
SCOPE_WORLDS_TTL_S = 300.0
SCOPE_CACHE_MAX = 256
#: How many of them are read at once, so a workspace with thousands is counted in seconds after a restart.
LEFT_READS = 16
_VERSION_NAME = re.compile(r"\d{8}\.json")
#: The head hint beside a world's versions: the last version this engine wrote or found, never above the head.
HEAD = "head.json"
#: A world's named branches and immutable tags, one create-only record each, beside its versions.
BRANCHES = "branches/"
TAGS = "tags/"
BRANCH_KIND = "render.world_branch.v1"
TAG_KIND = "render.world_tag.v1"
PIN_BUMP_KIND = "render.world_pin_bump.v1"
#: The consumers one ``world_pin_bump`` moves.
PIN_BUMP_MAX = 32
GROUPS = "groups/"
GROUP_KIND = "render.group.v1"
WAIT_KIND = "render.world_wait.v1"
#: A group's members in all and per call, its nesting depth, a brief's size, and the states ``wait`` and
#: ``group_get`` name. ``VERDICT_FILE`` at a branch's root is what makes a member settled.
GROUP_MEMBERS_MAX = 1024
GROUP_ADD_MAX = 256
GROUP_LEVELS_MAX = 5
BRIEF_MAX_CHARS = 8000
VERDICT_FILE = "verdict.json"
MEMBER_STATES = ("open", "changed", "settled", "removed", "deleted")
WAIT_STATES = ("changed", "settled", "deleted")
WAIT_WORLDS_MAX = 256
#: How often a wait reads the store again with no wake in this process (a write another engine process made).
WAIT_RECHECK_S = 10.0
LOCK_KIND = "render.world_lock.v1"
MERGE_KIND = "render.world_merge.v1"
DIFF_KIND = "render.world_diff.v1"
TREE_KIND = "render.world_tree.v1"
#: Tree manifests and expanded file lists kept in process, by hash: both are immutable, so a cache never goes stale.
TREE_CACHE_MAX = 8192
LIST_CACHE_MAX = 512
#: How long a lock lasts: at most half an hour, then any writer may take the path.
LOCK_S = 1800
#: A text file at most this large is diffed by lines in ``diff``; the answer carries at most ``DIFF_LINES_MAX`` lines.
DIFF_TEXT_MAX_BYTES = 256 * 1024
DIFF_LINES_MAX = 4000
#: The most version records one lineage walk reads (``_merge_base``, ``_holds``).
LINEAGE_MAX = 20_000
TAG_CHECKS_MAX = 64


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
        # Publish the complete object atomically. A losing writer can read it immediately, including on another
        # process. Opening the final path with "xb" exposed an empty or partial record before the write closed.
        part = path.with_name(f"{path.name}.{secrets.token_hex(8)}.part")
        out = open(part, "xb")
        try:
            with out:
                out.write(body)
            os.link(part, path)
        except FileExistsError:
            return False
        finally:
            part.unlink(missing_ok=True)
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


# One recipe is the editable source for a project render. Older worlds without
# this control file keep their existing file and session semantics.
RECIPE = "world.render.json"
RECIPE_STEPS_MAX = 16
_DERIVED = re.compile(r"^(?:out(?:puts?)?|renders?|results?|derived|logs?|metrics?|reports?|intermediates?|previews?|proxies|cache|tmp|temp|build|dist|exports?|reviews?|bakes?|scratch|__pycache__)(?:[._-]|$)", re.I)


def _recipe_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    value = dict(pairs)
    if len(value) != len(pairs):
        raise ValueError("duplicate field")
    return value


#: A world's name (``create(name=)``): its id is derived from it, so a name finds one world per tenant and scope.
WORLD_NAME_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,63}")


def check_world_name(name: Any) -> None:
    if not isinstance(name, str) or not WORLD_NAME_RE.fullmatch(name):
        raise RenderRefusal("BAD_REQUEST", "a world name is 1-64 of [A-Za-z0-9_.:-], starting with a letter or digit")


def named_world_id(tenant: str, scope: str, name: str) -> str:
    """The id of the world named ``name`` in this tenant's ``scope``."""
    return "w_" + hashlib.sha256(_canonical(["world_name.v1", tenant, scope, name])).hexdigest()[:20]


_CONFLICT_RECORD = re.compile(re.escape(worldmerge.CONFLICTS) + r"[1-9][0-9]*\.json")


def _project_paths(files: Sequence[Mapping[str, Any]], previous: Sequence[Mapping[str, Any]] = ()) -> bool:
    paths = {f["path"] for f in files}
    if RECIPE not in paths:
        if any(f["path"] == RECIPE for f in previous):
            raise RenderRefusal("BAD_REQUEST", "Keep world.render.json on the project branch. Edit it in place.")
        return False
    if any(f["path"] == RECIPE and f["bytes"] > INLINE_MAX_BYTES for f in files):
        raise RenderRefusal("BAD_REQUEST", "world.render.json exceeds 256 KiB")
    # A conflicted merge's own records (conflicts/<n>.json) sit beside the sources until the session resolves them;
    # world_promote refuses a branch that still holds one, so none reaches the project branch.
    refused = sorted(p for p in paths - {RECIPE} if not _source_path(p) and not _CONFLICT_RECORD.fullmatch(p))
    if refused:
        raise RenderRefusal("BAD_REQUEST", f"Keep only src/ code and assets/ sources here. Review results outside the "
                            f"world. {refused[0]} is not one: a source sits under src/ or assets/, and no folder or "
                            f"data file there is named like a result (out, log, metrics, report, render, cache, ...); "
                            f"rename it, for example a recorded motion as assets/<name>.tracks.json.")
    return True


def _source_path(path: Any) -> bool:
    if path == "index.html":  # Web captures need this precise root entry point.
        return True
    if not isinstance(path, str) or not valid_path(path) or not path.startswith(("src/", "assets/")):
        return False
    parts = path.split("/")[1:]
    # Code often has names like render.py. Reserve derived directories even for code.
    if path.startswith("src/") and path.endswith((".py", ".ts", ".js", ".mjs", ".html", ".sh", ".lua")):
        parts.pop()
    return not any(_DERIVED.match(part.lstrip(".")) for part in parts)


def same_params(left: Any, right: Any) -> bool:
    """JSON numbers round-trip through a JS client. Booleans and numbers must stay distinct."""
    if isinstance(right, dict):
        return isinstance(left, dict) and left.keys() == right.keys() and all(
            same_params(left[k], v) for k, v in right.items())
    if isinstance(right, list):
        return isinstance(left, list) and len(left) == len(right) and all(
            same_params(a, b) for a, b in zip(left, right))
    return isinstance(left, bool) == isinstance(right, bool) and left == right


#: A recipe's optional ``route``: the route it follows, ``{id, plan?, steps: [{ops: [op], check?}]}``. ``plan`` is the
#: caller's short id for the plan the route came from, never a receipt. A route step with no ops is one done outside the
#: engine (a script or rig the agent writes); ``check`` is what its result must show.
_ROUTE_ID = re.compile(r"rt_[0-9a-f]{12}")
_OP_NAME = re.compile(r"[a-z0-9_][a-z0-9_.-]{0,63}")
ROUTE_STEPS_MAX, ROUTE_CHECK_MAX = 64, 1000


def _route_shape(route: Any) -> bool:
    if (not isinstance(route, dict) or not {"id", "steps"} <= set(route) <= {"id", "plan", "steps"}
            or not isinstance(route["id"], str) or not _ROUTE_ID.fullmatch(route["id"])
            or "plan" in route and not (isinstance(route["plan"], str) and TAG_RE.fullmatch(route["plan"]))
            or not isinstance(route["steps"], list) or not 1 <= len(route["steps"]) <= ROUTE_STEPS_MAX):
        return False
    return all(isinstance(s, dict) and {"ops"} <= set(s) <= {"ops", "check"} and isinstance(s["ops"], list)
               and all(isinstance(op, str) and _OP_NAME.fullmatch(op) for op in s["ops"])
               and ("check" not in s or isinstance(s["check"], str) and s["check"].strip()
                    and len(s["check"]) <= ROUTE_CHECK_MAX) for s in route["steps"])


def recipe_steps(recipe: Mapping[str, Any]) -> list[Mapping[str, Any]]:
    """The recipe's engine steps in order: its chain, or its one operation."""
    return list(recipe["steps"]) if "steps" in recipe else [recipe]


def route_places(recipe: Mapping[str, Any]) -> list[list[int]]:
    """For each recipe step, every step of the recipe's route it may be, counted from 1. The recipe follows the route
    in order and may leave route steps out (one done elsewhere, or not reached yet); several recipe steps may serve one
    route step. A route may use one op twice, so a step can have more than one place. A recipe step with no place
    refuses the recipe, ``ROUTE_MISMATCH``."""
    route, steps = recipe["route"], recipe_steps(recipe)
    ops = [set(s["ops"]) for s in route["steps"]]
    first, at = [], 0
    for step in steps:
        found = next((n for n in range(at, len(ops)) if step["op"] in ops[n]), None)
        if found is None:
            name = f"step {step['id']} ({step['op']})" if "id" in step else step["op"]
            why = "comes later in the recipe than in the route" if any(step["op"] in o for o in ops) else "is not in it"
            raise RenderRefusal("ROUTE_MISMATCH", f"world.render.json names route {route['id']}, but {name} {why}. Follow "
                                "the route's steps in order, or plan again and save the new route.",
                                details={"route": route["id"], "op": step["op"],
                                         **({"step": step["id"]} if "id" in step else {})})
        first.append(found)
        at = found
    places, end = [], len(ops) - 1
    for step, start in zip(reversed(steps), reversed(first)):
        fits = [n for n in range(start, end + 1) if step["op"] in ops[n]]
        places.append([n + 1 for n in fits])
        end = fits[-1]
    return places[::-1]


def project_recipe(raw: bytes | None, files: Sequence[Mapping[str, Any]], *, complete: bool = False) -> dict[str, Any]:
    """Source declarations may precede an authenticated transfer. A render needs every declared file."""
    def words(value: Any) -> bool:
        return isinstance(value, str) and bool(value.strip())

    try:
        if not raw or len(raw) > INLINE_MAX_BYTES:
            raise ValueError
        plan = json.loads(raw.decode("utf-8"), object_pairs_hook=_recipe_object)
        json.dumps(plan, allow_nan=False, ensure_ascii=False).encode("utf-8")
    except (ValueError, RecursionError):
        raise RenderRefusal("BAD_REQUEST", "Use one UTF-8 world.render.json up to 256 KiB with unique keys") from None
    def run(step: Any) -> bool:
        return (isinstance(step.get("params"), dict) and words(step.get("op"))
                and bool(_OP_NAME.fullmatch(step["op"])))

    def chain(steps: Any) -> bool:
        """An ordered chain: each step one op with its params, its extra inputs outputs of earlier steps only."""
        if not isinstance(steps, list) or not 1 <= len(steps) <= RECIPE_STEPS_MAX:
            return False
        seen: list[str] = []
        for step in steps:
            if (not isinstance(step, dict) or not {"id", "op", "params"} <= set(step) <= {"id", "op", "params", "inputs"}
                    or not isinstance(step["id"], str) or not TAG_RE.fullmatch(step["id"]) or step["id"] in seen
                    or not run(step) or any(step["op"] == s["op"] and same_params(step["params"], s["params"])
                                            and same_params(s["params"], step["params"]) for s in steps if s is not step)):
                return False
            wired = step.get("inputs", [])
            if (not isinstance(wired, list) or len(wired) > RECIPE_STEPS_MAX * 4
                    or not all(isinstance(i, dict) and set(i) == {"name", "step", "path"} and valid_path(i["name"])
                               and not _source_path(i["name"]) and i["name"] != RECIPE and i["step"] in seen
                               and valid_path(i["path"]) for i in wired)
                    or len({i["name"] for i in wired}) != len(wired)):
                return False
            seen.append(step["id"])
        return True
    base = {"goal", "style", "checks", "sources"}
    if (not isinstance(plan, dict) or set(plan) - {"route"} not in (base | {"op", "params"}, base | {"steps"})
            or not words(plan["goal"]) or not words(plan["style"])
            or not isinstance(plan["checks"], list) or not plan["checks"] or not all(map(words, plan["checks"]))
            or not (chain(plan["steps"]) if "steps" in plan else run(plan))
            or not isinstance(plan["sources"], list) or len(plan["sources"]) >= MAX_FILES
            or not all(map(_source_path, plan["sources"])) or len(set(plan["sources"])) != len(plan["sources"])):
        raise RenderRefusal("BAD_REQUEST", "world.render.json needs goal, style, checks (nonempty text list), "
                            "op, params (object) and sources (unique src/ or assets/ paths); or, in place of op "
                            "and params, steps: [{id, op, params, inputs?: [{name, step, path}]}], each input an "
                            "output of an earlier step. See docs/world-render.md.")
    if "route" in plan:
        if not _route_shape(plan["route"]):
            raise RenderRefusal("BAD_REQUEST", "The route in world.render.json is {id: rt_<12 hex>, plan?: a short id, "
                                "steps: [{ops: [op names, none for a step done outside the engine], check?: text}]}. "
                                "See docs/world-render.md.")
        route_places(plan)
    actual = {f["path"] for f in files if not _CONFLICT_RECORD.fullmatch(f["path"])} - {RECIPE}
    declared = set(plan["sources"])
    if actual - declared:
        raise RenderRefusal("BAD_REQUEST", "Undeclared project file. Keep results outside the world and declare each source.")
    if complete and declared - actual:
        raise RenderRefusal("WORLD_PATH_MISSING", f"Missing declared sources: {', '.join(sorted(declared - actual))[:500]}")
    return plan


def _canonical(doc: Any) -> bytes:
    return json.dumps(doc, sort_keys=True, separators=(",", ":")).encode()


def version_record(world: str, version: int, parent: Mapping[str, Any] | None, files: Sequence[Mapping[str, Any]],
                   images: Mapping[str, str], at: str, *, actor: str | None = None,
                   by: Mapping[str, Any] | None = None, merged: Mapping[str, Any] | None = None,
                   branch: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """``merged`` is a merge's or a promote's second parent; ``branch`` the name a branch world carries on every
    version (``Worlds.branch``). Both are left out when there is none, so every other record keeps its shape."""
    return {"kind": KIND, "world": world, "version": version, "parent": dict(parent) if parent else None,
            "files": [{"path": f["path"], "sha256": f["sha256"], "bytes": f["bytes"]} for f in files],
            "images": dict(images), "at": at, "actor": actor, "by": dict(by) if by is not None else None,
            **({"merged": dict(merged)} if merged else {}), **({"branch": dict(branch)} if branch else {})}


def tree_of(files: Sequence[Mapping[str, Any]]) -> tuple[str, dict[str, bytes]]:
    """A file list as tree manifests, one per folder (``render.world_tree.v1``): ``(root sha256, {sha256: body})``.
    A manifest lists its folder's entries by name, ``[name, "file", sha256, bytes]`` or ``[name, "tree", sha256,
    bytes, files]`` (a folder's hash, total bytes and file count), and is named by the sha256 of its canonical body,
    so two versions that share a folder share its manifest, and an empty list is one empty root."""
    nested: dict[str, Any] = {}
    for f in files:
        *folders, leaf = f["path"].split("/")
        at = nested
        for folder in folders:
            at = at.setdefault(folder + "/", {})
        at[leaf] = f
    objects: dict[str, bytes] = {}

    def build(node: Mapping[str, Any]) -> tuple[str, int, int]:
        entries, total, count = [], 0, 0
        for name in sorted(node):
            child = node[name]
            if name.endswith("/"):
                sha, size, n = build(child)
                entries.append([name[:-1], "tree", sha, size, n])
            else:
                sha, size, n = child["sha256"], child["bytes"], 1
                entries.append([name, "file", sha, size])
            total, count = total + size, count + n
        body = _canonical({"kind": TREE_KIND, "entries": entries})
        sha = hashlib.sha256(body).hexdigest()
        objects[sha] = body
        return sha, total, count
    root, total, count = build(nested)
    return root, objects


def tree_summary(files: Sequence[Mapping[str, Any]], root: str) -> dict[str, Any]:
    """What a version record keeps of its files: the root manifest's hash, the file count and the total bytes."""
    return {"sha256": root, "files": len(files), "bytes": sum(f["bytes"] for f in files)}


def _ref(record: Mapping[str, Any]) -> dict[str, Any]:
    return {"world": record["world"], "version": record["version"]}


def lock_path(path: str) -> str:
    return f"{worldmerge.LOCKS}{path}.json"


def _bytes_of(data: bytes) -> dict[str, Any]:
    """A file the engine writes itself, in ``checked_files``' inline shape."""
    return {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data), "content": data}


#: Where an identity pack lives in a world: ``packs/<name>/pack.json`` beside its reference files.
PACKS_DIR, PACK_FILE, PACK_SCHEMA = "packs", "pack.json", "render.identity_pack.v1"
#: A voice reference is a real recording of the person (``raw``) or made by a model (``generated``).
VOICE_TAGS = ("raw", "generated")
_SHA = re.compile(r"[0-9a-f]{64}")


def pack_manifest(data: bytes | None, name: str) -> dict[str, Any]:
    """An identity pack's manifest, checked: ``{schema, name, identity, references: [{slot, path, sha256}],
    required: [slot], face_match: {op, min_similarity}, sets?: [str], voice?: {path, sha256, tag, source, consent}}``,
    where the voice's ``tag`` is ``raw`` (a real recording of the person) or ``generated`` and ``consent`` is the
    ``{path, sha256}`` of the record it rests on; ``PACK_INVALID`` otherwise."""
    def bad(why: str) -> RenderRefusal:
        return RenderRefusal("PACK_INVALID", f"{PACKS_DIR}/{name}/{PACK_FILE}: {why}", 422, details={"pack": name})
    try:
        doc = json.loads(data or b"")
    except ValueError:
        raise bad("not JSON") from None
    if not isinstance(doc, dict) or not {"schema", "name", "identity", "references", "required", "face_match"} <= set(doc) \
            or not set(doc) <= {"schema", "name", "identity", "references", "required", "face_match", "sets", "voice"}:
        raise bad("the manifest is {schema, name, identity, references, required, face_match, sets?, voice?}")
    if doc["schema"] != PACK_SCHEMA or doc["name"] != name:
        raise bad(f"schema is {PACK_SCHEMA} and name is the folder's, {name}")
    if not isinstance(doc["identity"], str) or not doc["identity"].strip():
        raise bad("identity is the paragraph every shot of this person carries")
    refs = doc["references"]
    if (not isinstance(refs, list) or not refs or not all(
            isinstance(r, dict) and set(r) == {"slot", "path", "sha256"} and isinstance(r["slot"], str) and r["slot"]
            and isinstance(r["path"], str) and isinstance(r["sha256"], str) and _SHA.fullmatch(r["sha256"])
            for r in refs) or len({r["slot"] for r in refs}) != len(refs)):
        raise bad("references are [{slot, path, sha256}], one per slot")
    slots = {r["slot"] for r in refs}
    if not isinstance(doc["required"], list) or not doc["required"] or not set(doc["required"]) <= slots:
        raise bad("required names slots of references")
    match = doc["face_match"]
    if (not isinstance(match, dict) or set(match) != {"op", "min_similarity"} or not isinstance(match["op"], str)
            or not isinstance(match["min_similarity"], (int, float)) or isinstance(match["min_similarity"], bool)
            or not 0 < match["min_similarity"] <= 1):
        raise bad("face_match is {op, min_similarity}, the pass line: a similarity above 0, at most 1")
    if "sets" in doc and not (isinstance(doc["sets"], list) and all(isinstance(x, str) for x in doc["sets"])):
        raise bad("sets are names")
    voice = doc.get("voice")
    if "voice" in doc and not (
            isinstance(voice, dict) and set(voice) == {"path", "sha256", "tag", "source", "consent"}
            and isinstance(voice["path"], str) and isinstance(voice["sha256"], str) and _SHA.fullmatch(voice["sha256"])
            and voice["tag"] in VOICE_TAGS and isinstance(voice["source"], str) and voice["source"].strip()
            and isinstance(voice["consent"], dict) and set(voice["consent"]) == {"path", "sha256"}
            and isinstance(voice["consent"]["path"], str) and isinstance(voice["consent"]["sha256"], str)
            and _SHA.fullmatch(voice["consent"]["sha256"])):
        raise bad("voice is {path, sha256, tag: raw or generated, source, consent: {path, sha256}}")
    return doc


def pack_answer(manifest: Mapping[str, Any], files: Mapping[str, str], inputs: Any, voiced: Any = False) -> dict[str, Any]:
    """Which of the pack's slots a planned shot's ``inputs`` (``[{slot, sha256}]``) fill. Refuses
    ``PACK_FILE_CHANGED`` when a pack file in the world or an input's hash is not the manifest's,
    ``PACK_SLOT_UNKNOWN`` for a slot the pack does not hold, and ``PACK_SLOT_EMPTY`` (409) when a required slot is
    left empty; a ``voiced`` shot (the person speaks) needs the pack's voice reference to be a real recording, else
    ``PACK_VOICE_NOT_RECORDED`` (409). Otherwise answers the filled and empty slots, the identity paragraph, the sets,
    the pass line and the voice reference."""
    if not isinstance(voiced, bool):
        raise RenderRefusal("BAD_REQUEST", "voiced is true when the person speaks in the shot")
    name = manifest["name"]
    if not isinstance(inputs, list) or not all(
            isinstance(i, dict) and set(i) == {"slot", "sha256"} and isinstance(i["slot"], str)
            and isinstance(i["sha256"], str) for i in inputs):
        raise RenderRefusal("BAD_REQUEST", "inputs are [{slot, sha256}], the planned shot's files by slot")
    refs = {r["slot"]: r for r in manifest["references"]}
    voice = manifest.get("voice")
    held = list(refs.values()) + ([voice, voice["consent"]] if voice else [])
    moved = [r["path"] for r in held if files.get(r["path"]) != r["sha256"]]
    if moved:
        raise RenderRefusal("PACK_FILE_CHANGED", f"pack {name}: {', '.join(moved)} is missing from the world or not the "
                            "file the manifest names; save the pack again", 409, details={"pack": name, "paths": moved})
    unknown = sorted({i["slot"] for i in inputs} - set(refs))
    if unknown:
        raise RenderRefusal("PACK_SLOT_UNKNOWN", f"pack {name} holds no slot {', '.join(unknown)}",
                            details={"pack": name, "slots": unknown})
    wrong = sorted(i["slot"] for i in inputs if i["sha256"] != refs[i["slot"]]["sha256"])
    if wrong:
        raise RenderRefusal("PACK_FILE_CHANGED", f"pack {name}: the shot's {', '.join(wrong)} is not the pack's file",
                            409, details={"pack": name, "slots": wrong})
    filled = [s for s in refs if s in {i["slot"] for i in inputs}]
    empty = [s for s in refs if s not in filled]
    missing = [s for s in manifest["required"] if s in empty]
    if missing:
        raise RenderRefusal("PACK_SLOT_EMPTY", f"pack {name}: required {', '.join(missing)} empty; send every "
                            "required reference", 409, details={"pack": name, "empty": missing, "filled": filled})
    if voiced and (voice is None or voice["tag"] != "raw"):
        why = "has no voice reference" if voice is None else f"voice is generated ({voice['source']})"
        raise RenderRefusal("PACK_VOICE_NOT_RECORDED", f"pack {name} {why}: a voiced shot needs a real recording of "
                            "the person, tagged raw, with its consent record", 409,
                            details={"pack": name, "voice": None if voice is None else voice["tag"]})
    return {"pack": name, "filled": filled, "empty": empty, "identity": manifest["identity"],
            "voice": None if voice is None else {**voice, "consent": dict(voice["consent"])},
            "references": [dict(r) for r in manifest["references"]], "sets": list(manifest.get("sets", [])),
            "face_match": dict(manifest["face_match"])}


def _control_doc(path: str, data: bytes | None) -> None:
    """Refuse a control file that does not parse (``worldmerge.types_of``, ``worldmerge.owners_of``)."""
    (worldmerge.owners_of if path == worldmerge.OWNERS_FILE else worldmerge.types_of)(data)


def _budget(raw: Any, whose: str) -> dict[str, float]:
    """A declared budget, ``{machine_s?, credits?}``, each a number from 0. The world keeps it; the dispatcher
    spends against it."""
    if raw is None:
        return {}
    if (not isinstance(raw, dict) or not set(raw) <= {"machine_s", "credits"}
            or not all(isinstance(v, (int, float)) and not isinstance(v, bool) and 0 <= v < 1e12
                       for v in raw.values())):
        raise RenderRefusal("BAD_REQUEST", f"{whose} budget is {{machine_s?, credits?}}, each a number from 0")
    return dict(raw)


def _admission(raw: Any, *, max_in_flight_cap: int | None = None) -> dict[str, Any]:
    """How fast the dispatcher admits a group's sessions onto machines, declared on the group: ``per_minute``
    (sessions admitted a minute, 1 to 1000), ``max_in_flight`` (sessions open at once, null for no cap of the
    group's own) and ``priority`` (``protocol.PRIORITIES``). Absent fields are null: the dispatcher's own rule.
    When ``max_in_flight_cap`` is set, an omitted ``max_in_flight`` defaults to the cap and a value above it is
    refused with 422 ``BAD_REQUEST`` (``GROUP_PARALLEL_LIMIT``)."""
    raw = {} if raw is None else raw
    if not isinstance(raw, dict) or not set(raw) <= {"per_minute", "max_in_flight", "priority"}:
        raise RenderRefusal("BAD_REQUEST", "admission is {per_minute?, max_in_flight?, priority?}")
    out = {"per_minute": raw.get("per_minute"), "max_in_flight": raw.get("max_in_flight"),
           "priority": raw.get("priority")}
    for key, top in (("per_minute", 1000), ("max_in_flight", GROUP_MEMBERS_MAX)):
        value = out[key]
        if value is not None and (not isinstance(value, int) or isinstance(value, bool) or not 1 <= value <= top):
            raise RenderRefusal("BAD_REQUEST", f"admission.{key} is a whole number from 1 to {top}")
    if out["priority"] is not None and out["priority"] not in PRIORITIES:
        raise RenderRefusal("BAD_REQUEST", f"admission.priority is one of {', '.join(PRIORITIES)}")
    if max_in_flight_cap is not None:
        if not isinstance(max_in_flight_cap, int) or isinstance(max_in_flight_cap, bool) or max_in_flight_cap < 1:
            raise RenderRefusal("BAD_REQUEST", "max_in_flight_cap is a whole number from 1", 422)
        if out["max_in_flight"] is None:
            out["max_in_flight"] = min(max_in_flight_cap, GROUP_MEMBERS_MAX)
        elif out["max_in_flight"] > max_in_flight_cap:
            raise RenderRefusal(
                "BAD_REQUEST",
                f"GROUP_PARALLEL_LIMIT: admission.max_in_flight ({out['max_in_flight']}) exceeds cap ({max_in_flight_cap})",
                422,
                details={"reason": "GROUP_PARALLEL_LIMIT", "max_in_flight_cap": max_in_flight_cap},
            )
    return out


class Worlds:
    def __init__(self, store: WorldStore, *, clock: Callable[[], float] = time.time,
                 pool: Executor | None = None, bus: Any = None) -> None:
        self.store, self.clock, self.pool = store, clock, pool
        #: The wakes of the other gateways (``bus.Bus``): a ``wake`` here is published to them, and their wakes reach
        #: this process's waiters. None for an engine that is the only one.
        self.bus = bus
        self._bus_task: asyncio.Task | None = None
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
        #: The head hint in process, per (tenant, scope, world): never above the head, so a read probes forward.
        self._heads: dict[tuple[str, str, str], int] = {}
        #: Tree manifests by (tenant, scope, sha256): ``(entries, stored)``, ``stored`` False for one built here from
        #: an older record's inline list and never written; and expanded file lists by root. The sweep evicts what it
        #: frees, so a cached manifest is one the store holds.
        self._trees: OrderedDict[tuple[str, str, str], tuple[list[list[Any]], bool]] = OrderedDict()
        self._lists: OrderedDict[tuple[str, str, str], list[dict[str, Any]]] = OrderedDict()
        #: What each version an app's job left holds, by (tenant, scope, world): ``((sha256, bytes), ...)``, empty for a
        #: world made on purpose. A version 0 never changes, so an entry is right for as long as the world is listed.
        self._left: OrderedDict[tuple[str, str, str], tuple[tuple[str, int], ...]] = OrderedDict()
        #: Cached live world-id sets per (tenant, scope) for ``_room``: ``(loaded_at, set[world_id])``.
        #: Guarded by ``_scope_gen`` so a listing that started before a local mutation never overwrites it,
        #: and coalesced via ``_scope_inflight`` so concurrent jobs share one listing instead of fanning out.
        self._scope_worlds: OrderedDict[tuple[str, str], tuple[float, set[str]]] = OrderedDict()
        self._scope_gen: dict[tuple[str, str], int] = {}
        self._scope_inflight: dict[tuple[str, str], threading.Event] = {}
        self._cache_lock = threading.Lock()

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
        return self._load(tenant, scope, self._raw(tenant, scope, world, n), world, n)

    def _raw(self, tenant: str, scope: str, world: str, n: int) -> dict[str, Any]:
        """The version record as stored: a tree record names its manifest and carries no ``files``."""
        raw = self.store.read(f"worlds/{tenant}/{scope}/{world}/{n:08d}.json")
        if raw is None:
            raise RenderRefusal("WORLD_NOT_FOUND", f"no world {world} version {n}", 404)
        return json.loads(raw)

    # -- tree manifests --------------------------------------------------------------------------------------------

    def _cache(self, table: OrderedDict, key: tuple[str, str, str], value: Any, most: int) -> None:
        with self._cache_lock:
            table[key] = value
            table.move_to_end(key)
            while len(table) > most:
                table.popitem(last=False)

    def _cached(self, table: OrderedDict, key: tuple[str, str, str]) -> Any:
        with self._cache_lock:
            value = table.get(key)
            if value is not None:
                table.move_to_end(key)
            return value

    def _evict(self, tenant: str, scope: str, shas: set[str]) -> None:
        with self._cache_lock:
            for sha in shas:
                self._trees.pop((tenant, scope, sha), None)
                self._lists.pop((tenant, scope, sha), None)

    def _tree_rows(self, tenant: str, scope: str, sha: str) -> list[list[Any]] | None:
        """One manifest's entries, None when the store does not hold it (its version expired)."""
        hit = self._cached(self._trees, (tenant, scope, sha))
        if hit is not None:
            return hit[0]
        raw = self.store.read(f"trees/{tenant}/{scope}/{sha}")
        if raw is None:
            return None
        rows = json.loads(raw)["entries"]
        self._cache(self._trees, (tenant, scope, sha), (rows, True), TREE_CACHE_MAX)
        return rows

    def _root(self, tenant: str, scope: str, record: Mapping[str, Any]) -> str:
        """The root manifest of a record: its ``tree``, or for a record written before manifests (its ``files``
        inline) the manifests of that list, built and cached here, never written."""
        if isinstance(record.get("tree"), dict):
            return record["tree"]["sha256"]
        root, objects = tree_of(record["files"])
        for sha, body in objects.items():
            if self._cached(self._trees, (tenant, scope, sha)) is None:
                self._cache(self._trees, (tenant, scope, sha), (json.loads(body)["entries"], False), TREE_CACHE_MAX)
        return root

    def _expired(self, world: str, n: Any) -> RenderRefusal:
        return RenderRefusal("WORLD_VERSION_EXPIRED", f"world {world} version {n} has expired: its files were freed by "
                             "the retention policy (a tag, a promote or a merge keeps a version)", 410)

    def _listed(self, tenant: str, scope: str, root: str) -> list[dict[str, Any]] | None:
        """The file list under a root manifest, by path; None when a manifest of it is gone."""
        hit = self._cached(self._lists, (tenant, scope, root))
        if hit is not None:
            return hit
        out: list[dict[str, Any]] = []
        stack = [(root, "")]
        while stack:
            sha, at = stack.pop()
            rows = self._tree_rows(tenant, scope, sha)
            if rows is None:
                return None
            for row in rows:
                if row[1] == "tree":
                    stack.append((row[2], f"{at}{row[0]}/"))
                else:
                    out.append({"path": at + row[0], "sha256": row[2], "bytes": row[3]})
        out.sort(key=lambda f: f["path"])
        self._cache(self._lists, (tenant, scope, root), out, LIST_CACHE_MAX)
        return out

    def _load(self, tenant: str, scope: str, record: dict[str, Any], world: str, n: Any) -> dict[str, Any]:
        """A stored record with its ``files`` read from its manifests; ``WORLD_VERSION_EXPIRED`` when they were
        freed."""
        if "files" in record:
            return record
        files = self._listed(tenant, scope, record["tree"]["sha256"])
        if files is None:
            raise self._expired(world, n)
        return {**record, "files": [dict(f) for f in files]}

    def _store_trees(self, tenant: str, scope: str, files: Sequence[Mapping[str, Any]], *,
                     again: bool = False) -> str:
        """Write the manifests of ``files`` the store does not hold yet (each create-only, by hash) and answer the
        root. ``again`` writes every one, for a version written while a sweep ran."""
        root, objects = tree_of(files)
        for sha, body in objects.items():
            hit = self._cached(self._trees, (tenant, scope, sha))
            if again or hit is None or not hit[1]:
                self.store.write_once(f"trees/{tenant}/{scope}/{sha}", body)
                self._cache(self._trees, (tenant, scope, sha), (json.loads(body)["entries"], True), TREE_CACHE_MAX)
        self._cache(self._lists, (tenant, scope, root),
                    sorted(({"path": f["path"], "sha256": f["sha256"], "bytes": f["bytes"]} for f in files),
                           key=lambda f: f["path"]), LIST_CACHE_MAX)
        return root

    def _walk(self, tenant: str, scope: str, a: str | None, b: str | None,
              prefix: str = "") -> tuple[list[tuple[str, dict[str, Any] | None, dict[str, Any] | None]], int]:
        """Two trees side by side under ``prefix``: the files that differ, ``(path, a's {sha256, bytes} or None, b's)``
        by path, and the count of files the same in both. A folder whose manifest hash is the same on both sides is
        counted from its manifest and never opened."""
        out: list[tuple[str, dict[str, Any] | None, dict[str, Any] | None]] = []
        same = 0

        def rows(sha: str | None) -> list[list[Any]]:
            if sha is None:
                return []
            found = self._tree_rows(tenant, scope, sha)
            if found is None:
                raise RenderRefusal("WORLD_VERSION_EXPIRED", "a version compared has expired: its files were freed "
                                    "by the retention policy", 410)
            return found

        def go(sa: str | None, sb: str | None, at: str) -> None:
            nonlocal same
            if sa is not None and sa == sb:
                if at.startswith(prefix):
                    same += sum(row[4] if row[1] == "tree" else 1 for row in rows(sa))
                    return
                if not prefix.startswith(at):
                    return
            A = {row[0]: row for row in rows(sa)}
            B = {row[0]: row for row in rows(sb)}
            for name in sorted(A.keys() | B.keys()):
                ea, eb, path = A.get(name), B.get(name), at + name
                fa = {"sha256": ea[2], "bytes": ea[3]} if ea is not None and ea[1] == "file" else None
                fb = {"sha256": eb[2], "bytes": eb[3]} if eb is not None and eb[1] == "file" else None
                if (fa or fb) and path.startswith(prefix):
                    if fa and fb and fa["sha256"] == fb["sha256"]:
                        same += 1
                    else:
                        out.append((path, fa, fb))
                ta = ea[2] if ea is not None and ea[1] == "tree" else None
                tb = eb[2] if eb is not None and eb[1] == "tree" else None
                sub = path + "/"
                if ta is not None and ta == tb and sub.startswith(prefix):
                    same += eb[4]   # counted from the entry: the folder's own manifest is never read
                elif (ta or tb) and (sub.startswith(prefix) or prefix.startswith(sub)):
                    go(ta, tb, sub)
        go(a, b, "")
        out.sort(key=lambda row: row[0])
        return out, same

    def _held(self, tenant: str, scope: str, world: str, version: int | None = None) -> list[int]:
        """The world's versions, refused ``WORLD_NOT_FOUND`` when it has none here or lacks ``version``."""
        named = isinstance(world, str) and WORLD_ID_RE.fullmatch(world)
        versions = self._versions(tenant, scope, world) if named else []
        if not versions or (version is not None and version not in versions):
            at = "" if version is None else f" version {version}"
            raise RenderRefusal("WORLD_NOT_FOUND", f"no world {world}{at}", 404)
        return versions

    def _name(self, tenant: str, scope: str, world: str, n: int) -> str:
        return f"worlds/{tenant}/{scope}/{world}/{n:08d}.json"

    def _alive(self, tenant: str, scope: str, world: str) -> bool:
        """A world id with neither a tombstone nor an unfinished import: two point reads, no listing."""
        prefix = f"worlds/{tenant}/{scope}/{world}/"
        return bool(WORLD_ID_RE.fullmatch(world)) and all(self.store.held(prefix + mark) is None
                                                           for mark in (TOMBSTONE, IMPORTING))

    def _note_head(self, tenant: str, scope: str, world: str, head: int, *, stored: bool) -> None:
        """Keep ``head`` as the hint in process and, when ``stored``, in the store (dropped and written again: a
        racing writer may leave an older number there, never one above the head, which is all a hint promises)."""
        key = (tenant, scope, world)
        if self._heads.get(key, -1) < head:
            self._heads[key] = head
        if stored:
            name = f"worlds/{tenant}/{scope}/{world}/{HEAD}"
            self.store.drop(name)
            self.store.write_once(name, _canonical({"head": head}))

    def _head(self, tenant: str, scope: str, world: str) -> int:
        """The head version without listing the world: from the hint (in process, else stored), probing forward one
        version at a time, since versions are written one above the head and never removed while the world lives. A
        world with no hint yet (one made before the hint, or imported) is listed once and its hint stored."""
        if not isinstance(world, str) or not self._alive(tenant, scope, world):
            raise RenderRefusal("WORLD_NOT_FOUND", f"no world {world}", 404)
        hint = self._heads.get((tenant, scope, world))
        if hint is None:
            raw = self.store.read(f"worlds/{tenant}/{scope}/{world}/{HEAD}")
            try:
                hint = int(json.loads(raw)["head"]) if raw is not None else None
            except (ValueError, KeyError, TypeError):
                hint = None
        if hint is None or self.store.held(self._name(tenant, scope, world, hint)) is None:
            versions = self._versions(tenant, scope, world)
            if not versions:
                raise RenderRefusal("WORLD_NOT_FOUND", f"no world {world}", 404)
            self._note_head(tenant, scope, world, versions[-1], stored=True)
            return versions[-1]
        head = hint
        while self.store.held(self._name(tenant, scope, world, head + 1)) is not None:
            head += 1
        self._note_head(tenant, scope, world, head, stored=head - hint >= 8)
        return head

    def _record(self, tenant: str, scope: str, world: str, version: int | None) -> dict[str, Any]:
        """The record of ``version`` (None is the head), with no listing: ``WORLD_NOT_FOUND`` for a world deleted or
        not here, or a version it does not hold."""
        found = self._record_raw(tenant, scope, world, version)
        return self._load(tenant, scope, found, world, found["version"])

    def _record_raw(self, tenant: str, scope: str, world: str, version: int | None) -> dict[str, Any]:
        """``_record`` as stored: a tree record's files are not read."""
        if version is None:
            return self._raw(tenant, scope, world, self._head(tenant, scope, world))
        if not isinstance(world, str) or not self._alive(tenant, scope, world):
            raise RenderRefusal("WORLD_NOT_FOUND", f"no world {world}", 404)
        return self._raw(tenant, scope, world, version)

    def _top(self, tenant: str, scope: str, record: Mapping[str, Any], path: str) -> dict[str, Any] | None:
        """A file at the root of a version, ``{path, sha256, bytes}``, read from its root manifest alone."""
        rows = self._tree_rows(tenant, scope, self._root(tenant, scope, record))
        if rows is None:
            raise self._expired(record["world"], record["version"])
        row = next((r for r in rows if r[0] == path and r[1] == "file"), None)
        return {"path": path, "sha256": row[2], "bytes": row[3]} if row is not None else None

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
        """Write the version record create-only: False when that version exists already. Its file list goes into
        tree manifests first (``_store_trees``), and the record keeps ``tree: {sha256, files, bytes}`` in its place,
        so a version that changes one file writes the manifests of that file's folders and no other."""
        # Check the final combined tree as well as the incoming edit. Concurrent
        # changes, forks, merges and imports must obey the same source boundary.
        self.recipe(tenant, scope, record["files"])
        root = self._store_trees(tenant, scope, record["files"])
        body = _canonical({**{k: v for k, v in record.items() if k != "files"},
                           "tree": tree_summary(record["files"], root)})
        if not self.store.write_once(self._name(tenant, scope, record["world"], record["version"]), body):
            return False
        if record["version"] == 0 and (tenant, scope, record["world"]) not in self._importing:
            self._note_scope_world(tenant, scope, record["world"])
        self._note_head(tenant, scope, record["world"], record["version"], stored=True)
        return True

    def _moved(self, tenant: str, scope: str, world: str, wanted: int | None,
               paths: Sequence[str] = (), head: int | None = None) -> RenderRefusal:
        """The ``WORLD_MOVED`` refusal, its document carrying ``head`` and ``paths``: with ``paths`` a conflict (those
        paths of the change were touched since version ``wanted``), without them a lost race. ``head`` is the head
        the caller already read (the one a conflict's ``paths`` were worked out against); absent, it is listed now."""
        if head is None:
            head = self._head(tenant, scope, world)   # WORLD_NOT_FOUND once it was deleted meanwhile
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
        raw = self.store.read(self._name(tenant, scope, world, if_version)) if known else None
        if raw is None:
            head = self._head(tenant, scope, world)   # WORLD_NOT_FOUND when the world is not here at all
            raise self._moved(tenant, scope, world, if_version, head=head)
        return self._load(tenant, scope, json.loads(raw), world, if_version)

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

    def _blob(self, tenant: str, scope: str, sha256: str) -> bytes | None:
        return self.store.read(f"blobs/{tenant}/{scope}/{sha256}")

    def _control(self, tenant: str, scope: str, files: Sequence[Mapping[str, Any]], path: str) -> bytes | None:
        """The bytes of a control file (``owners.json``, ``world.types.json``) a file list holds, None without one."""
        found = next((f for f in files if f["path"] == path), None)
        return self._blob(tenant, scope, found["sha256"]) if found is not None else None

    def recipe(self, tenant: str, scope: Any, files: Sequence[Mapping[str, Any]], *,
               complete: bool = False) -> dict[str, Any] | None:
        if not _project_paths(files):
            return None
        try:
            return project_recipe(self._control(tenant, scope_of(scope), files, RECIPE), files, complete=complete)
        except StoreError:
            raise RenderRefusal("STAGING_UNAVAILABLE", "Could not read the project recipe", 503) from None

    def _lock(self, tenant: str, scope: str, files: Sequence[Mapping[str, Any]], path: str) -> dict[str, Any] | None:
        """The live lock on ``path`` a file list holds (``locks/<path>.json``), None when there is none or it ended."""
        found = next((f for f in files if f["path"] == lock_path(path)), None)
        if found is None:
            return None
        try:
            doc = json.loads(self._blob(tenant, scope, found["sha256"]) or b"{}")
        except ValueError:
            return None
        ends = unix_of(doc.get("expires_at"))
        return doc if ends is not None and ends > self.clock() else None

    def _guard(self, tenant: str, scope: str, world: str, head: Mapping[str, Any], base: Mapping[str, Any] | None,
               names: set[str], locking: Sequence[str], unlocking: Sequence[str], actor: str | None) -> None:
        """The shared-path rules against the head a change lands on: a ``shared`` path (``owners.json``) needs
        ``if_version`` (``WORLD_IF_VERSION_REQUIRED``); on a named branch, a path ``owners.json`` gives another branch
        is ``PATH_NOT_OWNED`` (a merge branch writes anything); a path another actor holds a live lock on is
        ``WORLD_PATH_LOCKED``, and so is taking or releasing that lock."""
        files = head["files"]
        owners = worldmerge.owners_of(self._control(tenant, scope, files, worldmerge.OWNERS_FILE))
        plain = {p for p in names if not p.startswith(worldmerge.LOCKS)}
        unguarded = sorted(p for p in plain if worldmerge.shared(p, owners)) if base is None else []
        if unguarded:
            raise RenderRefusal("WORLD_IF_VERSION_REQUIRED", f"{', '.join(unguarded)[:500]} is shared: send the "
                                "version you read as if_version", 400, details={"paths": unguarded})
        branch = head.get("branch") or {}
        if branch.get("name") and not branch.get("merge"):
            foreign = sorted(p for p in {*plain, *locking, *unlocking}
                             if (owner := worldmerge.owner_of(p, owners)) is not None
                             and not worldmerge.owns(branch["name"], owner))
            if foreign:
                raise RenderRefusal("PATH_NOT_OWNED", f"branch {branch['name']} does not own "
                                    f"{', '.join(foreign)[:500]}: owners.json gives it to another branch; send the "
                                    "request to its inbox/", 403, details={"paths": foreign})
        if not any(f["path"].startswith(worldmerge.LOCKS) for f in files):
            return
        for path in sorted({*plain, *locking, *unlocking}):
            held = self._lock(tenant, scope, files, path)
            if held is not None and held.get("holder") != actor:
                raise RenderRefusal("WORLD_PATH_LOCKED", f"{path} is locked by {held.get('holder')} until "
                                    f"{held.get('expires_at')}", 409,
                                    details={"path": path, "holder": held.get("holder"),
                                             "expires_at": held.get("expires_at")})
        stale = sorted(p for p in unlocking if not any(f["path"] == lock_path(p) for f in files))
        if stale:
            raise RenderRefusal("WORLD_PATH_MISSING", f"no lock on {', '.join(stale)[:500]}", 400)

    def _change(self, tenant: str, scope: str, world: str, write: Sequence[Mapping[str, Any]],
                move: Sequence[Mapping[str, str]], delete: Sequence[str], base: Mapping[str, Any] | None,
                images: Mapping[str, str], actor: str | None, by: Mapping[str, Any],
                locking: Sequence[str] = (), unlocking: Sequence[str] = ()) -> dict[str, Any]:
        """``base`` is the record the change's ``if_version`` named (``_base``), read once by the caller. Each try
        checks the named paths against the head it is about to write on (``_unclashed``, ``_guard``), so a path
        another change took after the caller's own check is still a conflict, never an overwrite. A lock released
        on a head that no longer holds it is not deleted again."""
        names = named(write, move, delete)
        for _ in range(CHANGE_TRIES):
            head = self._record(tenant, scope, world, None)
            self._unclashed(tenant, scope, world, base, head, names)
            self._guard(tenant, scope, world, head, base, names, locking, unlocking, actor)
            files = next_files(head["files"], write, move, delete)
            if _project_paths(files, head["files"]) and (base is None or head["version"] != base["version"]):
                raise self._moved(tenant, scope, world, base["version"] if base else None, head=head["version"])
            record = version_record(world, head["version"] + 1, {"world": world, "version": head["version"]}, files,
                                    images, iso(self.clock()), actor=actor, by=by, branch=head.get("branch"))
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

    def use(self, tenant: str, scope: Any, record: Mapping[str, Any]) -> None:
        """A job, a session or a fork names this version (``record``, as ``record`` answered it): a world an app's job
        left without being asked is marked used, so it never leaves by itself (``retention.unused``). Any other world is
        left alone. The mark goes in before the world is looked at once more, and the sweep looks for it after its
        tombstone, so of a use and a sweep that race one always sees the other."""
        if record.get("actor") != retention.JOB_ACTOR or record.get("version") != 0:
            return
        scope, world = scope_of(scope), record["world"]
        try:
            self.store.write_once(f"worlds/{tenant}/{scope}/{world}/{retention.USED}", _canonical({"at": iso(self.clock())}))
            alive = self._alive(tenant, scope, world)
        except StoreError as error:
            raise RenderRefusal("STAGING_UNAVAILABLE", f"the world store did not answer: {error}", 503) from None
        if not alive:
            raise RenderRefusal("WORLD_NOT_FOUND", f"no world {world}", 404)

    def _opened(self, tenant: str, scope: str, record: dict[str, Any]) -> dict[str, Any]:
        """``record``, which someone just opened, read or took out: a world an app's job left without being asked starts
        its time over (``retention.unused``), as when the same files are sent again. Noted at most once in
        ``SEEN_EVERY_S``, so reading writes little."""
        if record.get("actor") == retention.JOB_ACTOR and record["version"] == 0:
            seen = self._last_seen(tenant, scope, record["world"])
            if self.clock() - max(unix_of(record["at"]) or 0, seen or 0) >= SEEN_EVERY_S:
                self._seen(tenant, scope, record["world"])
        return record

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

    async def _held_still(self, tenant: str, scope: str, skipped: Sequence[Mapping[str, Any]], sweeps: int,
                          records: Sequence[Mapping[str, Any]] = ()) -> None:
        """After versions are written: when a sweep started since ``sweeps`` (or is running), check the skipped files
        again (``_rehold``) and write the records' manifests again, since a sweep that read the store before these
        versions were written may have freed a byte or a manifest they share with an expired version."""
        if (skipped or records) and (self._sweeps != sweeps or self._sweeping is not None):
            if self._sweeping is not None:
                await asyncio.wait({self._sweeping})   # a sweep in progress may still drop a file checked just now

            def again() -> None:
                self._rehold(tenant, scope, skipped)
                for record in records:
                    self._store_trees(tenant, scope, record["files"], again=True)
            await self._run(again)

    async def create(self, tenant: str, scope: Any, files: Any, images: Mapping[str, str], *,
                     actor: Any = None, idempotency_key: str | None = None, name: str | None = None) -> dict[str, Any]:
        """Make version 0. A keyed create uses that immutable record as its receipt, even after a restart or edit. A
        named create is keyed by its name (``named_world_id``): the same name and files answer the first version 0,
        other files ``WORLD_NAME_TAKEN`` naming the world, and ``named`` finds it by that name."""
        if name is not None:
            check_world_name(name)
        if idempotency_key is not None and (not isinstance(idempotency_key, str) or not IDEMPOTENCY_RE.fullmatch(idempotency_key)):
            raise RenderRefusal("BAD_REQUEST", "idempotency_key is 8-128 of [A-Za-z0-9_.:-]")
        scope, files, actor = scope_of(scope), checked_files(files, "files", self.store.reads), actor_of(actor)
        if _project_paths(files):
            recipe = next(f for f in files if f["path"] == RECIPE)
            if "content" in recipe:
                project_recipe(recipe["content"], files)
        by: dict[str, Any] = {"create": True}
        key_hash = (hashlib.sha256(_canonical(["world_create.v1", tenant, scope, idempotency_key])).hexdigest()
                    if idempotency_key is not None else None)
        if key_hash is not None:
            by["keyHash"] = key_hash
        if name is not None:
            world, by["name"] = named_world_id(tenant, scope, name), name
        elif key_hash is not None:
            world = "w_" + key_hash[:20]
        else:
            world = new_world_id()
        record = version_record(world, 0, None, sorted(files, key=lambda f: f["path"]), images,
                                iso(self.clock()), actor=actor, by=by)

        def keyed(*, write: bool) -> dict[str, Any] | None:
            # The tombstone survives reclaim, even when version 0 is gone. Never reuse a deleted id.
            if not self._alive(tenant, scope, world):
                raise RenderRefusal("WORLD_NOT_FOUND", f"no world {world}", 404)
            if write:
                if self._put(tenant, scope, record):
                    return record
                # A concurrent creator won. Compare its original files, never a later head.
            elif self.store.held(self._name(tenant, scope, world, 0)) is None:
                return None
            first = self._get(tenant, scope, world, 0)
            if any(first.get(k) != record[k] for k in ("world", "version", "files", "actor", "by", "parent")):
                if name is not None:
                    raise RenderRefusal("WORLD_NAME_TAKEN", f"the name {name} already names world {world}; change "
                                        "that world, or pick another name", 409)
                raise RenderRefusal("IDEMPOTENCY_CONFLICT", "the key already names another world creation", 409)
            first.pop("tree", None)  # the storage manifest is absent from the public create answer
            return first

        once = idempotency_key is not None or name is not None
        earlier = await self._run(lambda: keyed(write=False)) if once else None
        if actor == retention.JOB_ACTOR and earlier is None:
            await self._run(lambda: self._room(tenant, scope, record["files"]))
        sweeps = self._sweeps
        # A repeat still checks link ownership, including for files already held at their hash.
        skipped = await self._hold_all(tenant, scope, files)
        if earlier is not None:
            if actor == retention.JOB_ACTOR:
                await self._run(lambda: self._seen(tenant, scope, world))
            return earlier
        written = await self._run(lambda: self._write(tenant, scope, record) if not once else keyed(write=True))
        await self._held_still(tenant, scope, skipped, sweeps, [written])
        self.wake(tenant, scope, written["world"])
        return written

    async def fork(self, tenant: str, scope: Any, world: str, version: int,
                   images: Mapping[str, str], *, actor: Any = None) -> dict[str, Any]:
        """A new world whose version 0 lists the files of ``world`` at ``version``; no file is touched."""
        scope, actor = scope_of(scope), actor_of(actor)

        def make() -> dict[str, Any]:
            source = self._record(tenant, scope, world, version)
            self.use(tenant, scope, source)
            record = version_record(new_world_id(), 0, {"world": world, "version": version}, source["files"], images,
                                    iso(self.clock()), actor=actor, by={"fork": {"world": world, "version": version}})
            return self._write(tenant, scope, record)
        sweeps = self._sweeps
        written = await self._run(make)
        await self._held_still(tenant, scope, (), sweeps, [written])
        self.wake(tenant, scope, written["world"])
        return written

    async def change(self, tenant: str, scope: Any, world: str, *, write: Any = None, move: Any = None,
                     delete: Any = None, if_version: Any = None, images: Mapping[str, str], actor: Any = None,
                     by: Mapping[str, Any] | None = None, lock: Any = None, unlock: Any = None) -> dict[str, Any]:
        """The world's next version: the head's files with ``delete`` removed, then ``move`` renamed, then ``write``
        added or replaced. A lost create-only write applies again on the new head, up to ``CHANGE_TRIES`` times, then
        ``WORLD_MOVED`` with no ``paths``. ``if_version`` guards the paths the change names: when one of them was
        touched between that version and the head, the change is refused ``WORLD_MOVED`` naming those ``paths``.
        ``actor`` and ``by`` go on the record (``by`` is ``{"file": true}`` unless the engine names its own save).
        ``lock`` takes paths for ``LOCK_S`` in the actor's name (``locks/<path>.json``, ``render.world_lock.v1``)
        and ``unlock`` releases them; both need ``actor``, and ``locks/`` is written only this way. The shared-path
        rules are ``_guard``'s; a written control file must parse (``WORLD_CONTROL_INVALID``)."""
        scope, actor, by = scope_of(scope), actor_of(actor), {"file": True} if by is None else by
        write = checked_files([] if write is None else write, "write", self.store.reads)
        move = checked_moves([] if move is None else move)
        delete = checked_deletes([] if delete is None else delete)
        locking, unlocking = checked_deletes([] if lock is None else lock), checked_deletes([] if unlock is None else unlock)
        if if_version is not None and not version_number(if_version):
            raise RenderRefusal("BAD_REQUEST", "if_version is a version number from 0")
        if any(p.startswith(worldmerge.LOCKS) for p in named(write, move, delete)):
            raise RenderRefusal("BAD_REQUEST", "locks/ is written by lock and unlock, never as files")
        if (locking or unlocking) and actor is None:
            raise RenderRefusal("BAD_REQUEST", "a lock is held in a name: send actor with lock or unlock")
        if not all(valid_path(p) and valid_path(lock_path(p)) for p in [*locking, *unlocking]):
            raise RenderRefusal("BAD_REQUEST", "lock and unlock name tree paths")
        at = self.clock()
        write = [*write, *(
            {"path": lock_path(p), **_bytes_of(_canonical({"kind": LOCK_KIND, "path": p, "holder": actor,
                                                         "at": iso(at), "expires_at": iso(at + LOCK_S)}))}
            for p in locking)]
        delete = [*delete, *(lock_path(p) for p in unlocking)]
        for f in write:
            if f["path"] in worldmerge.CONTROL and "content" in f:
                _control_doc(f["path"], f["content"])

        def check() -> dict[str, Any] | None:   # refuse a change that cannot apply before any byte is copied
            base = self._base(tenant, scope, world, if_version)
            head = self._record(tenant, scope, world, None)
            self._unclashed(tenant, scope, world, base, head, named(write, move, delete))
            self._guard(tenant, scope, world, head, base, named(write, move, delete), locking, unlocking, actor)
            proposed = next_files(head["files"], write, move, delete)
            if _project_paths(proposed, head["files"]):
                if base is None or head["version"] != if_version:
                    raise self._moved(tenant, scope, world, if_version, head=head["version"])
                recipe = next((f for f in write if f["path"] == RECIPE), None)
                if recipe is None:
                    self.recipe(tenant, scope, proposed)
                elif "content" in recipe:
                    project_recipe(recipe["content"], proposed)
            return base
        base = await self._run(check)
        sweeps = self._sweeps
        skipped = await self._hold_all(tenant, scope, write)
        linked = [f for f in write if f["path"] in worldmerge.CONTROL and "content" not in f]
        if linked:
            await self._run(lambda: [_control_doc(f["path"], self._blob(tenant, scope, f["sha256"])) for f in linked])
        written = await self._run(lambda: self._change(tenant, scope, world, write, move, delete, base, images, actor,
                                                       by, locking, unlocking))
        await self._held_still(tenant, scope, skipped, sweeps, [written])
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
            record = self._opened(tenant, scope, self._record(tenant, scope, world, version))
            recipe, render_error = None, None
            if not prefix:
                try:
                    recipe = self.recipe(tenant, scope, record["files"])
                except RenderRefusal as error:
                    if error.code == "STAGING_UNAVAILABLE":
                        raise
                    render_error = error.message
            return {"world": world, "version": record["version"],
                    **({"render": recipe} if recipe else {}),
                    **({"render_error": render_error} if render_error else {}),
                    "files": [f for f in record["files"] if f["path"].startswith(prefix)]}
        return await self._run(read)

    async def file(self, tenant: str, scope: Any, world: str, version: int | None, path: Any) -> dict[str, Any]:
        """``{world, version, path, sha256, bytes, url}``: one file of the version with a read link lasting an hour,
        ``WORLD_PATH_MISSING`` (404) when the version holds no such path."""
        scope = scope_of(scope)

        def read() -> dict[str, Any]:
            record = self._opened(tenant, scope, self._record(tenant, scope, world, version))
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
            record = self._opened(tenant, scope, self._record(tenant, scope, world, version))
            files = [{**f, "url": self.store.link(f"blobs/{tenant}/{scope}/{f['sha256']}", LINK_TTL_S)}
                     for f in record["files"]]
            return {**record, "files": files}
        return await self._run(read)

    async def named(self, tenant: str, scope: Any, name: Any) -> dict[str, Any]:
        """The world a named create made, found by its name: ``history`` with ``name``; ``WORLD_NOT_FOUND`` when no
        world of this tenant and scope carries it (the name's world never made, or deleted)."""
        check_world_name(name)
        found = await self.history(tenant, scope, named_world_id(tenant, scope_of(scope), name))
        return {**found, "name": name}

    async def pack_check(self, tenant: str, scope: Any, world: str, version: int | None, pack: Any,
                         inputs: Any, voiced: Any = False) -> dict[str, Any]:
        """Check a planned shot of one identity against the pack saved at ``packs/<pack>/pack.json``
        (``pack_answer``): which slots it fills and which stay empty, refusing a required slot left empty or a file
        whose hash is not the pack's."""
        scope = scope_of(scope)
        check_world_name(pack)

        def read() -> dict[str, Any]:
            record = self._opened(tenant, scope, self._record(tenant, scope, world, version))
            files = {f["path"]: f["sha256"] for f in record["files"]}
            path = f"{PACKS_DIR}/{pack}/{PACK_FILE}"
            if path not in files:
                raise RenderRefusal("PACK_NOT_FOUND", f"world {world} version {record['version']} holds no {path}",
                                    404, details={"pack": pack, "path": path})
            manifest = pack_manifest(self._blob(tenant, scope, files[path]), pack)
            return {"world": world, "version": record["version"],
                    **pack_answer(manifest, files, inputs, voiced)}
        return await self._run(read)

    async def history(self, tenant: str, scope: Any, world: str) -> dict[str, Any]:
        """``{world, head, versions: [{version, at, parent, files, bytes, actor, by}]}``, oldest first."""
        scope = scope_of(scope)

        def read() -> dict[str, Any]:
            rows = []
            for n in self._held(tenant, scope, world):
                # counts from the record's tree summary: no manifest read
                r = self._opened(tenant, scope, self._raw(tenant, scope, world, n))
                files, size = ((r["tree"]["files"], r["tree"]["bytes"]) if "tree" in r
                               else (len(r["files"]), sum(f["bytes"] for f in r["files"])))
                rows.append({"version": n, "at": r["at"], "parent": r["parent"], "files": files, "bytes": size,
                             "actor": r.get("actor"), "by": r.get("by"),
                             **({"merged": r["merged"]} if r.get("merged") else {})})
            prefix = f"worlds/{tenant}/{scope}/{world}/"
            named_records = {kind: [json.loads(self.store.read(name) or b"{}")
                                    for name in self.store.names(prefix + kind) if name.endswith(".json")]
                             for kind in (BRANCHES, TAGS)}
            return {"world": world, "head": rows[-1]["version"], "versions": rows,
                    "branch": self._raw(tenant, scope, world, rows[-1]["version"]).get("branch"),
                    "branches": named_records[BRANCHES], "tags": named_records[TAGS]}
        return await self._run(read)

    # -- branches, diff, merge, promote and tags -------------------------------------------------------------

    def _maybe(self, tenant: str, scope: str, node: tuple[str, int]) -> dict[str, Any] | None:
        raw = self.store.read(self._name(tenant, scope, node[0], node[1])) if WORLD_ID_RE.fullmatch(node[0]) else None
        return json.loads(raw) if raw is not None else None

    @staticmethod
    def _parents(record: Mapping[str, Any] | None) -> list[tuple[str, int]]:
        """A version's parents as nodes: its ``parent``, then a merge's or a promote's ``merged``."""
        if record is None:
            return []
        return [(p["world"], p["version"]) for p in (record.get("parent"), record.get("merged"))
                if isinstance(p, dict) and isinstance(p.get("world"), str) and version_number(p.get("version"))]

    def _ancestors(self, tenant: str, scope: str, node: tuple[str, int]) -> set[tuple[str, int]]:
        """Every version ``node`` descends from, itself included, by ``parent`` and ``merged``."""
        seen, frontier = {node}, [node]
        while frontier:
            if len(seen) > LINEAGE_MAX:
                raise RenderRefusal("WORLD_LINEAGE_TOO_LONG", f"more than {LINEAGE_MAX} versions of history", 400)
            for parent in self._parents(self._maybe(tenant, scope, frontier.pop(0))):
                if parent not in seen:
                    seen.add(parent)
                    frontier.append(parent)
        return seen

    def _merge_base(self, tenant: str, scope: str, a: tuple[str, int], b: tuple[str, int]) -> dict[str, Any] | None:
        """The nearest common version of ``a`` and ``b``: every version ``b`` descends from, then a walk back from
        ``a`` that stops at each one it meets; of those met, one that no other met descends from (the first so met,
        when two lineages crossed twice). None for two unrelated lineages; ``WORLD_LINEAGE_TOO_LONG`` past
        ``LINEAGE_MAX`` versions."""
        theirs = self._ancestors(tenant, scope, b)
        met, seen, frontier = [], {a}, [a]
        while frontier:
            node = frontier.pop(0)
            if node in theirs:
                met.append(node)
                continue
            if len(seen) > LINEAGE_MAX:
                raise RenderRefusal("WORLD_LINEAGE_TOO_LONG", f"more than {LINEAGE_MAX} versions of history", 400)
            for parent in self._parents(self._maybe(tenant, scope, node)):
                if parent not in seen:
                    seen.add(parent)
                    frontier.append(parent)
        best = [c for c in met if not any(d != c and self._holds(tenant, scope, d, c) for d in met)]
        if not best:
            return None
        found = self._maybe(tenant, scope, best[0])
        return self._load(tenant, scope, found, *best[0]) if found is not None else None

    def _holds(self, tenant: str, scope: str, head: tuple[str, int], wanted: tuple[str, int]) -> bool:
        """Whether ``wanted`` is ``head`` or one of its ancestors. A version of ``wanted``'s world below it cannot lead
        back up to it, so the walk stops there."""
        frontier, seen, reads = [head], {head}, 0
        while frontier:
            node = frontier.pop(0)
            if node == wanted:
                return True
            if node[0] == wanted[0] and node[1] < wanted[1]:
                continue
            reads += 1
            if reads > LINEAGE_MAX:
                raise RenderRefusal("WORLD_LINEAGE_TOO_LONG", f"no answer within {LINEAGE_MAX} versions of history",
                                    400)
            for parent in self._parents(self._maybe(tenant, scope, node)):
                if parent not in seen:
                    seen.add(parent)
                    frontier.append(parent)
        return False

    @staticmethod
    def _conflicted(record: Mapping[str, Any]) -> list[str]:
        return [f["path"] for f in record["files"] if f["path"].startswith(worldmerge.CONFLICTS)]

    def _new_branch(self, tenant: str, scope: str, source: Mapping[str, Any], name: str, group: str | None,
                    images: Mapping[str, str], actor: str | None, *, merge: bool = False) -> dict[str, Any]:
        """Claim ``name`` under the source's world (``branches/<name>.json``, create-only) and write the branch's
        version 0, which lists the source version's files and copies no byte. A taken name is
        ``WORLD_BRANCH_EXISTS`` naming the world it went to."""
        world, at = new_world_id(), iso(self.clock())
        of = _ref(source)
        doc = {"kind": BRANCH_KIND, "name": name, "trunk": of["world"], "world": world, "base": of, "group": group,
               "merge": merge, "at": at, "actor": actor}
        claim = f"worlds/{tenant}/{scope}/{of['world']}/{BRANCHES}{name}.json"
        if not self.store.write_once(claim, _canonical(doc)):
            taken = json.loads(self.store.read(claim) or b"{}")
            raise RenderRefusal("WORLD_BRANCH_EXISTS", f"world {of['world']} already has a branch {name}", 409,
                                details={"branch": taken})
        branch = {"name": name, "trunk": of["world"], **({"group": group} if group else {}),
                  **({"merge": True} if merge else {})}
        record = version_record(world, 0, of, source["files"], images, at, actor=actor,
                                by={"branch": {"name": name, **of}}, branch=branch)
        return self._write(tenant, scope, record)

    async def branch(self, tenant: str, scope: Any, world: str, version: Any, name: Any, *, group: Any = None,
                     images: Mapping[str, str], actor: Any = None) -> dict[str, Any]:
        """A named branch of ``world`` at ``version`` (None is the head): a new world whose version 0 lists that
        version's files, every version of it carrying ``branch: {name, trunk, group?}``. One name record and one
        version record; no byte is copied."""
        scope, actor = scope_of(scope), actor_of(actor)
        if not isinstance(name, str) or not TAG_RE.fullmatch(name):
            raise RenderRefusal("BAD_REQUEST", "a branch name is 1-63 of [A-Za-z0-9_.-]")
        if group is not None and (not isinstance(group, str) or not TAG_RE.fullmatch(group)):
            raise RenderRefusal("BAD_REQUEST", "group is 1-63 of [A-Za-z0-9_.-]")
        if version is not None and not version_number(version):
            raise RenderRefusal("BAD_REQUEST", "version is a version number from 0, or head")
        sweeps = self._sweeps
        written = await self._run(lambda: self._new_branch(tenant, scope, self._record(tenant, scope, world, version),
                                                           name, group, images, actor))
        await self._held_still(tenant, scope, (), sweeps, [written])
        self.wake(tenant, scope, written["world"])
        return written

    async def tag(self, tenant: str, scope: Any, world: str, version: Any, name: Any, *, checks: Any = None,
                  actor: Any = None) -> dict[str, Any]:
        """``render.world_tag.v1`` ``{kind, world, version, name, checks, interface, at, actor, already}``: an
        immutable name for one version (``tags/<name>.json``, create-only), a target children rebase onto. ``checks``
        are what passed before the tag, ``[{id, status: pass, fail or not_measured, report_sha256?}]``; ``interface``
        is that version's ``worldmerge.interface_of`` (``{sha256, paths}``, null when its ``world.types.json`` marks
        no interface), which ``world_pin_bump`` compares. The same name on the same version answers the first tag,
        ``already: true``; on another version it is ``WORLD_TAG_EXISTS``."""
        scope, actor = scope_of(scope), actor_of(actor)
        if not isinstance(name, str) or not TAG_RE.fullmatch(name):
            raise RenderRefusal("BAD_REQUEST", "a tag name is 1-63 of [A-Za-z0-9_.-]")
        if not version_number(version):
            raise RenderRefusal("BAD_REQUEST", "a tag names one version number")
        checks = [] if checks is None else checks
        if (not isinstance(checks, list) or len(checks) > TAG_CHECKS_MAX
                or not all(isinstance(c, dict) and set(c) <= {"id", "status", "report_sha256"}
                           and isinstance(c.get("id"), str) and 0 < len(c["id"]) <= 128
                           and c.get("status") in ("pass", "fail", "not_measured")
                           and (c.get("report_sha256") is None or (isinstance(c["report_sha256"], str)
                                                                   and SHA256_RE.fullmatch(c["report_sha256"])))
                           for c in checks)):
            raise RenderRefusal("BAD_REQUEST", f"checks lists at most {TAG_CHECKS_MAX} {{id, status: pass, fail or "
                                "not_measured, report_sha256?}")

        def make() -> dict[str, Any]:
            record = self._record(tenant, scope, world, version)
            rules = worldmerge.types_of(self._control(tenant, scope, record["files"], worldmerge.TYPES_FILE))
            doc = {"kind": TAG_KIND, "world": world, "version": version, "name": name, "checks": checks,
                   "interface": worldmerge.interface_of(record["files"], rules), "at": iso(self.clock()),
                   "actor": actor}
            name_of = f"worlds/{tenant}/{scope}/{world}/{TAGS}{name}.json"
            if self.store.write_once(name_of, _canonical(doc)):
                return {**doc, "already": False}
            held = json.loads(self.store.read(name_of) or b"{}")
            if held.get("version") != version:
                raise RenderRefusal("WORLD_TAG_EXISTS", f"tag {name} names version {held.get('version')} of world "
                                    f"{world}: a tag never moves", 409, details={"tag": held})
            return {**held, "already": True}
        answer = await self._run(make)
        self.wake(tenant, scope, world)   # a wait on this tag answers now
        return answer

    async def pin_bump(self, tenant: str, scope: Any, world: str, tag: Any, consumers: Any, *,
                       images: Mapping[str, str], actor: Any = None) -> dict[str, Any]:
        """``render.world_pin_bump.v1``: move each consumer's pin on this asset world to its tag ``tag``, one branch a
        consumer (part 5 number 15; the blast-radius rule: a shared asset goes out one consumer at a time, and a
        consumer that regresses stays on its old pin). ``consumers`` is ``[{world, pin}]``, at most
        ``PIN_BUMP_MAX``: each world's head must hold a ``pins.json`` (``worldtypes`` type ``pins``) whose pin
        ``pin`` names this world. All are checked before anything is written. For each, a branch
        ``pin-<pin>-<tag>`` of the consumer's head is made and its ``pins.json`` rewritten with that pin alone moved
        to ``{name, world, version, tag, interface?}`` (``if_version`` 0, ``by: {pin_bump}``). It answers per
        consumer ``{world, pin, from, branch, interface_changed, already}``: ``interface_changed`` compares the pin's
        recorded interface hash with the tag's (null when either has none), ``already`` when the pin stands at the
        tag (no branch) or the branch exists (its record). It never merges or promotes: the consumer's owner checks
        the branch and lands it with ``world_promote``. A tag not on this world is ``WORLD_TAG_NOT_FOUND``."""
        scope, actor = scope_of(scope), actor_of(actor)
        if not isinstance(tag, str) or not TAG_RE.fullmatch(tag):
            raise RenderRefusal("BAD_REQUEST", "tag is a tag name of this world, 1-63 of [A-Za-z0-9_.-]")
        if (not isinstance(consumers, list) or not 1 <= len(consumers) <= PIN_BUMP_MAX
                or not all(isinstance(c, dict) and set(c) == {"world", "pin"} and isinstance(c["world"], str)
                           and isinstance(c["pin"], str) and TAG_RE.fullmatch(c["pin"])
                           and TAG_RE.fullmatch(f"pin-{c['pin']}-{tag}") for c in consumers)
                or len({(c["world"], c["pin"]) for c in consumers}) != len(consumers)):
            raise RenderRefusal("BAD_REQUEST", f"consumers lists 1 to {PIN_BUMP_MAX} distinct {{world, pin}}, each pin "
                                "a name of [A-Za-z0-9_.-] short enough that pin-<pin>-<tag> is at most 63")

        def check() -> tuple[dict[str, Any], list[tuple[dict, dict, dict[str, str], dict]]]:
            raw = self.store.read(f"worlds/{tenant}/{scope}/{world}/{TAGS}{tag}.json")
            if raw is None:
                raise RenderRefusal("WORLD_TAG_NOT_FOUND", f"world {world} has no tag {tag}", 404)
            held, rows = json.loads(raw), []
            for c in consumers:
                head = self._record(tenant, scope, c["world"], None)
                data = self._control(tenant, scope, head["files"], worldmerge.PINS_FILE)
                pins = worldtypes.pins_of(data) if data is not None else None
                if pins is None:
                    raise RenderRefusal("BAD_REQUEST", f"world {c['world']} holds no {worldmerge.PINS_FILE} of "
                                        "{pins: [{name, world, version, tag?, interface?}]}")
                if c["pin"] not in pins:
                    raise RenderRefusal("BAD_REQUEST", f"{worldmerge.PINS_FILE} of world {c['world']} has no pin "
                                        f"{c['pin']}")
                now = json.loads(pins[c["pin"]])
                if now["world"] != world:
                    raise RenderRefusal("BAD_REQUEST", f"pin {c['pin']} of world {c['world']} names world "
                                        f"{now['world']}, not {world}")
                rows.append((c, head, pins, now))
            return held, rows
        held, rows = await self._run(check)
        interface = held.get("interface")
        moved = {"world": world, "version": held["version"], "tag": tag,
                 **({"interface": interface["sha256"]} if interface else {})}
        answers = []
        for c, head, pins, now in rows:
            row: dict[str, Any] = {"world": c["world"], "pin": c["pin"], "from": now, "branch": None,
                                   "interface_changed": (now["interface"] != interface["sha256"]
                                                         if interface and now.get("interface") else None),
                                   "already": False}
            if now["version"] == held["version"] and now.get("tag") == tag:
                answers.append({**row, "already": True})
                continue
            name = f"pin-{c['pin']}-{tag}"
            try:
                branch = await self.branch(tenant, scope, c["world"], head["version"], name, images=images,
                                           actor=actor)
            except RenderRefusal as refusal:
                if refusal.code != "WORLD_BRANCH_EXISTS":
                    raise
                answers.append({**row, "branch": refusal.details.get("branch"), "already": True})
                continue
            pins = {**pins, c["pin"]: json.dumps({"name": c["pin"], **moved}, sort_keys=True)}
            written = await self.change(tenant, scope, branch["world"],
                                        write=[{"path": worldmerge.PINS_FILE,
                                                "content": worldtypes.pins_bytes(pins).decode("utf-8")}],
                                        if_version=0, images=images, actor=actor,
                                        by={"pin_bump": {"world": world, "tag": tag, "pin": c["pin"]}})
            answers.append({**row, "branch": {"world": branch["world"], "name": name, "version": written["version"]}})
        return {"kind": PIN_BUMP_KIND, "world": world, "tag": tag, "version": held["version"], "interface": interface,
                "consumers": answers}

    async def diff(self, tenant: str, scope: Any, world: str, version: Any, to_world: Any, to_version: Any, *,
                   prefix: Any = "", text: bool = True) -> dict[str, Any]:
        """``render.world_diff.v1``: version ``a`` (``world`` at ``version``) against ``b`` (``to_world``, the same
        world when None, at ``to_version``), from the two records alone: ``added`` and ``removed`` ``[{path, sha256,
        bytes}]``, ``changed`` ``[{path, a: {sha256, bytes}, b: {sha256, bytes}, type, derived, hunks?}]`` and the
        count ``unchanged``, under ``prefix``. With ``text``, a changed file that is text on both sides and at most
        ``DIFF_TEXT_MAX_BYTES`` carries unified ``hunks`` (``worldmerge.hunks``), and a typed file (``worldtypes``) its
        changed ``units`` instead, at most ``DIFF_LINES_MAX`` lines and units in all (``cut: true`` past that). Types come from ``b``'s ``world.types.json``."""
        scope = scope_of(scope)
        if not isinstance(prefix, str):
            raise RenderRefusal("BAD_REQUEST", "prefix is a path prefix")

        def read() -> dict[str, Any]:
            a = self._opened(tenant, scope, self._record_raw(tenant, scope, world, version))
            b = self._opened(tenant, scope, self._record_raw(tenant, scope, world if to_world is None else to_world,
                                                              to_version))
            types = self._top(tenant, scope, b, worldmerge.TYPES_FILE)
            rules = worldmerge.types_of(self._blob(tenant, scope, types["sha256"]) if types else None)
            pairs, unchanged = self._walk(tenant, scope, self._root(tenant, scope, a), self._root(tenant, scope, b),
                                          prefix)
            changed, lines, cut = [], 0, False
            for path, fa, fb in pairs:
                if fa is None or fb is None:
                    continue
                kind = worldmerge.kind_of(path, rules)
                row = {"path": path, "a": fa, "b": fb, "type": kind["type"], "derived": kind["derived"]}
                small = max(fa["bytes"], fb["bytes"]) <= DIFF_TEXT_MAX_BYTES
                if text and small and not kind["never"] and not cut:
                    raw = [self._blob(tenant, scope, f["sha256"]) for f in (fa, fb)]
                    units = (worldtypes.diff(kind["type"], raw[0] or b"", raw[1] or b"",
                                             limit=DIFF_LINES_MAX - lines + 1)
                             if kind["type"] in worldtypes.TYPES else None)
                    old, new = (worldmerge.text_of(data) for data in raw)
                    if units is not None:
                        if lines + len(units) > DIFF_LINES_MAX:
                            cut = True
                        else:
                            row["units"], lines = units, lines + len(units)
                    elif old is not None and new is not None:
                        found = worldmerge.hunks(old, new)
                        size = sum(len(h["lines"]) for h in found)
                        if lines + size > DIFF_LINES_MAX:
                            cut = True
                        else:
                            row["hunks"], lines = found, lines + size
                changed.append(row)
            return {"kind": DIFF_KIND, "a": _ref(a), "b": _ref(b), "prefix": prefix,
                    "added": [{"path": p, **fb} for p, fa, fb in pairs if fa is None],
                    "removed": [{"path": p, **fa} for p, fa, fb in pairs if fb is None], "changed": changed,
                    "unchanged": unchanged, "cut": cut}
        return await self._run(read)

    async def read_files(self, tenant: str, scope: Any, world: str, version: int | None, paths: Any, *,
                         max_bytes: int = READ_FILE_MAX_BYTES) -> dict[str, bytes]:
        """``{path: bytes}`` of up to ``READ_FILES_MAX`` files of a version (None is the head): ``WORLD_PATH_MISSING``
        (404) for a path it does not hold, ``BAD_REQUEST`` naming a file over ``max_bytes``, checked from the record
        before any byte is read."""
        scope = scope_of(scope)
        if (not isinstance(paths, (list, tuple)) or not 1 <= len(paths) <= READ_FILES_MAX
                or not all(isinstance(p, str) and valid_path(p) for p in paths)):
            raise RenderRefusal("BAD_REQUEST", f"paths lists 1 to {READ_FILES_MAX} file paths")

        def read() -> dict[str, bytes]:
            record = self._opened(tenant, scope, self._record(tenant, scope, world, version))
            files = {f["path"]: f for f in record["files"]}
            for path in paths:
                if path not in files:
                    raise RenderRefusal("WORLD_PATH_MISSING", f"world {world} version {record['version']} holds no "
                                        f"{path[:255]}", 404)
                if files[path]["bytes"] > max_bytes:
                    raise RenderRefusal("BAD_REQUEST", f"{path[:255]} is {files[path]['bytes']} bytes; at most "
                                        f"{max_bytes} are read")
            found = {}
            for path in dict.fromkeys(paths):
                data = self._blob(tenant, scope, files[path]["sha256"])
                if data is None:
                    raise RenderRefusal("WORLD_PATH_MISSING", f"world {world} version {record['version']} lost the "
                                        f"bytes of {path[:255]}", 404)
                found[path] = data
            return found
        return await self._run(read)

    async def perf_check(self, tenant: str, scope: Any, world: str, version: Any, timeline: Any) -> dict[str, Any]:
        """``render.perf_check.v1``: the cheap checks of one timeline of a version (``perf.check``), reading only the
        files that timeline places: ``{world, version, timeline, score, pass, lanes, failures, more}``."""
        scope = scope_of(scope)
        if not isinstance(timeline, str) or not valid_path(timeline):
            raise RenderRefusal("BAD_REQUEST", "timeline is the path of a studio.timeline.v1 file in the world")

        def run() -> dict[str, Any]:
            record = self._opened(tenant, scope, self._record(tenant, scope, world, version))
            files = {f["path"]: f for f in record["files"]}
            held = lambda path: files.get(path) if isinstance(path, str) else None  # noqa: E731
            report = perf.check(timeline,
                                lambda path: self._blob(tenant, scope, files[path]["sha256"]) if held(path) else None,
                                lambda path: held(path)["sha256"] if held(path) else None,
                                lambda path: held(path)["bytes"] if held(path) else None)
            return {"kind": perf.KIND, **_ref(record), "timeline": timeline, **report}
        return await self._run(run)

    async def promote(self, tenant: str, scope: Any, world: str, branch: Any, if_head: Any, *,
                      images: Mapping[str, str], actor: Any = None) -> dict[str, Any]:
        """The base world's next version holding the branch head's files, ``by: {promote: {world, version}}``, with
        the branch head as its second parent (``merged``): only while the base's head is ``if_head`` (else
        ``WORLD_MOVED`` with ``head``), only when the branch head holds that very version (else ``WORLD_MOVED`` with
        ``merge: true``: merge the base into the branch first), and never while the branch holds ``conflicts/``
        (``MERGE_CONFLICTED``). Locks travel with the files. Two promotes racing on one head: one lands, the other
        is ``WORLD_MOVED``."""
        scope, actor = scope_of(scope), actor_of(actor)
        if not version_number(if_head):
            raise RenderRefusal("BAD_REQUEST", "if_head is the base's head version you read")
        if not isinstance(branch, str) or not WORLD_ID_RE.fullmatch(branch):
            raise RenderRefusal("BAD_REQUEST", "branch is the branch's world id (the world that world_branch answered), "
                                "not the branch's name")

        def land() -> dict[str, Any]:
            base = self._record(tenant, scope, world, None)
            if base["version"] != if_head:
                raise self._moved(tenant, scope, world, if_head, head=base["version"])
            source = self._record(tenant, scope, branch, None)
            conflicted = self._conflicted(source)
            if conflicted:
                raise RenderRefusal("MERGE_CONFLICTED", f"branch {branch} still holds {len(conflicted)} conflict "
                                    "record(s): resolve each, delete its conflicts/ file, then promote", 409,
                                    details={"paths": conflicted})
            if not self._holds(tenant, scope, (branch, source["version"]), (world, if_head)):
                raise RenderRefusal("WORLD_MOVED", f"branch {branch} does not hold version {if_head} of world {world}: "
                                    "merge the base into the branch (world_merge), then promote", 409,
                                    details={"head": if_head, "paths": [], "merge": True})
            _project_paths(source["files"], base["files"])
            record = version_record(world, if_head + 1, _ref(base), source["files"], images, iso(self.clock()),
                                    actor=actor, by={"promote": _ref(source)}, merged=_ref(source),
                                    branch=base.get("branch"))
            if not self._put(tenant, scope, record):
                raise self._moved(tenant, scope, world, if_head)
            return record
        sweeps = self._sweeps
        written = await self._run(land)
        await self._held_still(tenant, scope, (), sweeps, [written])
        self.wake(tenant, scope, world)
        return written

    def _merge_fork(self, tenant: str, scope: str, ours: Mapping[str, Any], name: str, images: Mapping[str, str],
                    actor: str | None) -> dict[str, Any]:
        """The merge branch ``name`` forked from ours' head (``_new_branch``). A merge branch of that name forked from
        the same version that never got its conflicted version 1 (an earlier merge that failed after claiming it) is
        taken again; any other branch of that name stays ``WORLD_BRANCH_EXISTS``."""
        try:
            return self._new_branch(tenant, scope, ours, name, None, images, actor, merge=True)
        except RenderRefusal as refusal:
            taken = (refusal.details or {}).get("branch") if refusal.code == "WORLD_BRANCH_EXISTS" else None
            if not taken or not taken.get("merge") or taken.get("base") != _ref(ours) or not taken.get("world"):
                raise
            try:
                fork = self._record(tenant, scope, taken["world"], None)
            except RenderRefusal:
                raise refusal from None
            if fork["version"] != 0:
                raise
            return fork

    async def merge(self, tenant: str, scope: Any, world: str, theirs: Any, *, if_head: Any = None,
                    into: Any = None, images: Mapping[str, str], actor: Any = None) -> dict[str, Any]:
        """``render.world_merge.v1``: ``theirs`` (``{world, version?}``) merged into ``world``'s head at file level
        (``worldmerge.plan`` against the nearest common version, ``_merge_base``):

        - ``already``: theirs is already part of ours; nothing is written.
        - ``merged``: no conflict; ours' next version, its parents ours' head and theirs (``merged``), ``by: {merge}``.
        - ``conflicted``: a merge branch (``into``, else ``merge-<theirs>-<version>``) forked from ours' head, whose
          version 1 holds every path that merged, the conflicted text with markers, and one ``conflicts/<n>.json``
          (``render.world_conflict.v1``) per conflict; ``world_promote`` refuses it until they are gone.

        A side that still holds ``conflicts/`` is ``MERGE_CONFLICTED``. Types come from ours' ``world.types.json``
        (else theirs'). With ``if_head`` it is ``WORLD_MOVED`` unless ours' head is that version; without it, a merge
        that lost ours' next version to another writer is worked out again on the new head."""
        scope, actor = scope_of(scope), actor_of(actor)
        if (not isinstance(theirs, dict) or not set(theirs) <= {"world", "version"}
                or not isinstance(theirs.get("world"), str)
                or (theirs.get("version") is not None and not version_number(theirs["version"]))):
            raise RenderRefusal("BAD_REQUEST", "theirs is {world, version?}")
        if if_head is not None and not version_number(if_head):
            raise RenderRefusal("BAD_REQUEST", "if_head is ours' head version you read")
        if into is not None and (not isinstance(into, str) or not TAG_RE.fullmatch(into)):
            raise RenderRefusal("BAD_REQUEST", "into is a branch name, 1-63 of [A-Za-z0-9_.-]")

        def work() -> dict[str, Any]:
            for _ in range(CHANGE_TRIES):
                ours = self._record(tenant, scope, world, None)
                if if_head is not None and ours["version"] != if_head:
                    raise self._moved(tenant, scope, world, if_head, head=ours["version"])
                other = self._record(tenant, scope, theirs["world"], theirs.get("version"))
                held = {side: self._conflicted(r) for side, r in (("ours", ours), ("theirs", other))}
                if held["ours"] or held["theirs"]:
                    raise RenderRefusal("MERGE_CONFLICTED", "a side still holds conflicts/ records: resolve them "
                                        "first", 409, details=held)
                base = self._merge_base(tenant, scope, (world, ours["version"]), (other["world"], other["version"]))
                answer = {"kind": MERGE_KIND, "ours": _ref(ours), "theirs": _ref(other),
                          "base": _ref(base) if base is not None else None}
                if base is not None and _ref(base) == _ref(other):
                    return {**answer, "state": "already", "version": None, "branch": None, "conflicts": [],
                            "taken": {"ours": [], "theirs": [], "same": [], "merged": []}}
                raw = (self._control(tenant, scope, ours["files"], worldmerge.TYPES_FILE)
                       or self._control(tenant, scope, other["files"], worldmerge.TYPES_FILE))
                done = worldmerge.plan(base["files"] if base is not None else [], ours["files"], other["files"],
                                       worldmerge.types_of(raw), lambda sha: self._blob(tenant, scope, sha))
                files = dict(done.files)
                conflicts = [{**c, "n": n} for n, c in enumerate(done.conflicts, 1)]
                for c in conflicts:
                    path = f"{worldmerge.CONFLICTS}{c['n']}.json"
                    files[path] = {"path": path, "content": _canonical(c)}
                for path, f in list(files.items()):
                    if "content" in f:   # bytes made here: merged text, conflict records
                        made = {"path": path, **_bytes_of(f["content"])}
                        self.store.write_once(f"blobs/{tenant}/{scope}/{made['sha256']}", made["content"])
                        files[path] = {k: made[k] for k in ("path", "sha256", "bytes")}
                listed = sorted(files.values(), key=lambda f: f["path"])
                if len(listed) > MAX_FILES:
                    raise RenderRefusal("BAD_REQUEST", f"the merge would list {len(listed)} files, over {MAX_FILES}")
                by, at = {"merge": _ref(other)}, iso(self.clock())
                answer["taken"] = done.taken
                if conflicts:
                    name = into or f"merge-{other['world']}-{other['version']}"
                    # Every check the conflicted version's write makes, before any branch is claimed: a merge that
                    # cannot be written leaves no branch behind.
                    self.recipe(tenant, scope, listed)
                    fork = self._merge_fork(tenant, scope, ours, name, images, actor)
                    record = version_record(fork["world"], 1, _ref(fork), listed, images, at, actor=actor, by=by,
                                            merged=_ref(other), branch=fork["branch"])
                    self._write(tenant, scope, record)
                    return {**answer, "state": "conflicted", "version": None,
                            "branch": {"name": name, "world": fork["world"], "version": 1}, "conflicts": conflicts}
                _project_paths(listed, ours["files"])
                record = version_record(world, ours["version"] + 1, _ref(ours), listed, images, at, actor=actor, by=by,
                                        merged=_ref(other), branch=ours.get("branch"))
                if self._put(tenant, scope, record):
                    return {**answer, "state": "merged", "version": record, "branch": None, "conflicts": []}
                if if_head is not None:
                    raise self._moved(tenant, scope, world, if_head)
            raise self._moved(tenant, scope, world, None)
        sweeps = self._sweeps
        answer = await self._run(work)
        await self._held_still(tenant, scope, (), sweeps, [answer["version"]] if answer["version"] else [])
        self.wake(tenant, scope, world)
        if answer["branch"] is not None:
            self.wake(tenant, scope, answer["branch"]["world"])
        return answer

    # -- groups: a coordinator's members, each on its own branch --------------------------------------------------

    def _group_revs(self, tenant: str, scope: str, world: str, name: str) -> list[int]:
        prefix = f"worlds/{tenant}/{scope}/{world}/{GROUPS}{name}/"
        return sorted(int(n[len(prefix):][:8]) for n in self.store.names(prefix)
                      if _VERSION_NAME.fullmatch(n[len(prefix):]))

    def _group(self, tenant: str, scope: str, world: str, name: Any) -> dict[str, Any]:
        """A group's current revision, ``GROUP_NOT_FOUND`` (404) without one."""
        revs = self._group_revs(tenant, scope, world, name) if isinstance(name, str) and TAG_RE.fullmatch(name) else []
        if not revs or not self._alive(tenant, scope, world):
            raise RenderRefusal("GROUP_NOT_FOUND", f"world {world} has no group {str(name)[:63]}", 404)
        raw = self.store.read(f"worlds/{tenant}/{scope}/{world}/{GROUPS}{name}/{revs[-1]:08d}.json")
        return json.loads(raw or b"{}")

    def _group_heads(self, tenant: str, scope: str, world: str, names: Sequence[str]) -> list[dict[str, Any]]:
        """Every group of a world at its current revision, from the world's listing (``reclaim``)."""
        latest: dict[str, str] = {}
        for tail in names:
            if tail.startswith(GROUPS) and tail.count("/") == 2 and _VERSION_NAME.fullmatch(tail.rsplit("/", 1)[1]):
                group = tail.split("/")[1]
                latest[group] = max(latest.get(group, ""), tail)
        return [json.loads(self.store.read(f"worlds/{tenant}/{scope}/{world}/{tail}") or b"{}")
                for tail in latest.values()]

    def _put_group(self, tenant: str, scope: str, doc: Mapping[str, Any]) -> bool:
        return self.store.write_once(f"worlds/{tenant}/{scope}/{doc['world']}/{GROUPS}{doc['name']}/"
                                     f"{doc['rev']:08d}.json", _canonical(doc))

    def _member_state(self, tenant: str, scope: str, member: Mapping[str, Any]) -> dict[str, Any]:
        """A member as it stands, read from its branch: ``open`` (version 0), ``changed``, ``settled`` (its head
        holds ``verdict.json`` at the root), ``removed`` from the group, or ``deleted`` (the branch world is gone)."""
        row = {k: member[k] for k in ("name", "world") if k in member}
        if member.get("removed"):
            return {**row, "state": "removed"}
        try:
            head = self._head(tenant, scope, member["world"])
        except RenderRefusal:
            return {**row, "state": "deleted"}
        record = self._raw(tenant, scope, member["world"], head)
        rows = (self._tree_rows(tenant, scope, record["tree"]["sha256"]) or [] if "tree" in record
                else [[f["path"], "file", f["sha256"], f["bytes"]] for f in record["files"]])
        verdict = next((r for r in rows if r[0] == VERDICT_FILE and r[1] == "file"), None)
        state = "settled" if verdict is not None else "changed" if head > 0 else "open"
        return {**row, "state": state, "head": head,
                **({"verdict": {"sha256": verdict[2], "bytes": verdict[3]}} if verdict is not None else {})}

    def _group_view(self, tenant: str, scope: str, doc: Mapping[str, Any]) -> dict[str, Any]:
        """The group record with each member's state computed now and the count per state."""
        members = [self._member_state(tenant, scope, m) for m in doc["members"]]
        counts = {state: sum(1 for m in members if m["state"] == state) for state in MEMBER_STATES}
        return {**doc, "status": {"members": members, "counts": counts}}

    @staticmethod
    def _checked_members(raw: Any) -> list[dict[str, Any]]:
        if not isinstance(raw, list) or len(raw) > GROUP_ADD_MAX:
            raise RenderRefusal("BAD_REQUEST", f"members lists at most {GROUP_ADD_MAX} {{name, brief?, budget?, env?}} "
                                "a call")
        out = []
        for m in raw:
            if (not isinstance(m, dict) or not set(m) <= {"name", "brief", "budget", "env"}
                    or not isinstance(m.get("name"), str) or not TAG_RE.fullmatch(m["name"])
                    or (m.get("brief") is not None and (not isinstance(m["brief"], str)
                                                         or len(m["brief"]) > BRIEF_MAX_CHARS))
                    or (m.get("env") is not None and (not isinstance(m["env"], str) or not 0 < len(m["env"]) <= 128))):
                raise RenderRefusal("BAD_REQUEST", "a member is {name: 1-63 of [A-Za-z0-9_.-], brief?: text of at "
                                    f"most {BRIEF_MAX_CHARS} characters, budget?, env?: an id of at most 128}}")
            out.append({"name": m["name"], "brief": m.get("brief"), "budget": _budget(m.get("budget"), "a member's"),
                        "env": m.get("env")})
        if len({m["name"] for m in out}) != len(out):
            raise RenderRefusal("BAD_REQUEST", "a member name appears twice")
        return out

    def _add_members(self, tenant: str, scope: str, doc: dict[str, Any], add: Sequence[Mapping[str, Any]],
                     images: Mapping[str, str], actor: str | None) -> None:
        """Fork one branch per new member from the group's base (``<group>.<member>``, its every version carrying
        ``branch.group``) and list it on ``doc``. A name the group already lists is ``GROUP_MEMBER_EXISTS``."""
        listed = {m["name"] for m in doc["members"]}
        taken = sorted(listed & {m["name"] for m in add})
        if taken:
            raise RenderRefusal("GROUP_MEMBER_EXISTS", f"group {doc['name']} already lists {', '.join(taken)[:300]}",
                                409, details={"members": taken})
        if len(listed) + len(add) > GROUP_MEMBERS_MAX:
            raise RenderRefusal("BAD_REQUEST", f"a group lists at most {GROUP_MEMBERS_MAX} members")
        source = self._get(tenant, scope, doc["base"]["world"], doc["base"]["version"])
        for m in add:
            branch_name = f"{doc['name']}.{m['name']}"
            if not TAG_RE.fullmatch(branch_name):
                raise RenderRefusal("BAD_REQUEST", f"the branch name {branch_name[:80]} is over 63 characters: use a "
                                    "shorter group or member name")
            fork = self._new_branch(tenant, scope, source, branch_name, doc["name"], images, actor)
            doc["members"].append({**m, "world": fork["world"], "at": iso(self.clock())})

    async def group_open(self, tenant: str, scope: Any, world: str, name: Any, *, version: Any = None,
                         parent: Any = None, target: Any = None, budget: Any = None, admission: Any = None,
                         members: Any = None, images: Mapping[str, str], actor: Any = None,
                         max_in_flight_cap: int | None = None) -> dict[str, Any]:
        """``render.group.v1`` at ``groups/<name>/<rev>.json`` in the base world, revision 0: the group's base
        (``world`` at ``version``, head when None), ``parent`` (``{world, name}`` of an open group, nesting it a level
        deeper, at most ``GROUP_LEVELS_MAX``), ``target`` (the world its results land in, the base world when absent),
        ``budget`` and ``admission`` (declared for the dispatcher: ``{per_minute, max_in_flight, priority}``), and one
        branch per member. A taken name is ``GROUP_EXISTS``."""
        scope, actor = scope_of(scope), actor_of(actor)
        if not isinstance(name, str) or not TAG_RE.fullmatch(name):
            raise RenderRefusal("BAD_REQUEST", "a group name is 1-63 of [A-Za-z0-9_.-]")
        if version is not None and not version_number(version):
            raise RenderRefusal("BAD_REQUEST", "version is a version number from 0, or head")
        if parent is not None and (not isinstance(parent, dict) or set(parent) != {"world", "name"}
                                   or not isinstance(parent["world"], str)):
            raise RenderRefusal("BAD_REQUEST", "parent is {world, name} of an open group")
        if target is not None and (not isinstance(target, str) or not WORLD_ID_RE.fullmatch(target)):
            raise RenderRefusal("BAD_REQUEST", "target is a world id")
        added = self._checked_members([] if members is None else members)
        budget, admission = _budget(budget, "the group's"), _admission(admission, max_in_flight_cap=max_in_flight_cap)

        def make() -> dict[str, Any]:
            base = self._record(tenant, scope, world, version)
            level = 0
            if parent is not None:
                above = self._group(tenant, scope, parent["world"], parent["name"])
                if above["state"] != "open":
                    raise RenderRefusal("GROUP_CLOSED", f"group {parent['name']} is closed", 409)
                level = above["level"] + 1
                if level >= GROUP_LEVELS_MAX:
                    raise RenderRefusal("BAD_REQUEST", f"groups nest at most {GROUP_LEVELS_MAX} levels")
            if target is not None:
                self._head(tenant, scope, target)
            if self._group_revs(tenant, scope, world, name):
                raise RenderRefusal("GROUP_EXISTS", f"world {world} already has a group {name}", 409)
            doc = {"kind": GROUP_KIND, "name": name, "world": world, "rev": 0, "state": "open", "base": _ref(base),
                   "parent": dict(parent) if parent else None, "level": level, "target": target or world,
                   "budget": budget, "admission": admission, "members": [], "results": None, "winner": None,
                   "at": iso(self.clock()), "actor": actor}
            self._add_members(tenant, scope, doc, added, images, actor)
            if not self._put_group(tenant, scope, doc):
                raise RenderRefusal("GROUP_EXISTS", f"world {world} already has a group {name}", 409)
            return self._group_view(tenant, scope, doc)
        answer = await self._run(make)
        for m in answer["members"]:
            self.wake(tenant, scope, m["world"])
        self.wake(tenant, scope, world)
        return answer

    def _group_next(self, tenant: str, scope: str, world: str, name: Any, if_rev: Any,
                    edit: Callable[[dict[str, Any]], None]) -> dict[str, Any]:
        """Write the group's next revision as ``edit`` makes it from the current one: ``GROUP_CLOSED`` once closed,
        ``GROUP_MOVED`` (409, with ``rev``) when ``if_rev`` is not the current revision; a lost race reads again."""
        for _ in range(CHANGE_TRIES):
            doc = self._group(tenant, scope, world, name)
            if doc["state"] != "open":
                raise RenderRefusal("GROUP_CLOSED", f"group {name} is closed", 409)
            if if_rev is not None and doc["rev"] != if_rev:
                raise RenderRefusal("GROUP_MOVED", f"group {name} is at revision {doc['rev']}, not {if_rev}", 409,
                                    details={"rev": doc["rev"]})
            doc = {**doc, "members": [dict(m) for m in doc["members"]], "rev": doc["rev"] + 1}
            edit(doc)
            if self._put_group(tenant, scope, doc):
                return self._group_view(tenant, scope, doc)
        raise RenderRefusal("GROUP_MOVED", f"group {name} kept moving: read it and send again", 409)

    async def group_members(self, tenant: str, scope: Any, world: str, name: Any, *, add: Any = None,
                            remove: Any = None, if_rev: Any = None, images: Mapping[str, str],
                            actor: Any = None) -> dict[str, Any]:
        """The group's next revision with ``add`` (members, each forked a branch from the group's base) and
        ``remove`` (member names, marked ``removed: true``; their branches stay until deleted)."""
        scope, actor = scope_of(scope), actor_of(actor)
        added = self._checked_members([] if add is None else add)
        removed = [] if remove is None else remove
        if not isinstance(removed, list) or not all(isinstance(n, str) for n in removed):
            raise RenderRefusal("BAD_REQUEST", "remove lists member names")
        if not added and not removed:
            raise RenderRefusal("BAD_REQUEST", "send add or remove")
        if if_rev is not None and not version_number(if_rev):
            raise RenderRefusal("BAD_REQUEST", "if_rev is the group revision you read")

        def edit(doc: dict[str, Any]) -> None:
            live = {m["name"]: m for m in doc["members"] if not m.get("removed")}
            missing = sorted(set(removed) - set(live))
            if missing:
                raise RenderRefusal("GROUP_MEMBER_MISSING", f"group {doc['name']} lists no {', '.join(missing)[:300]}",
                                    404, details={"members": missing})
            for n in removed:
                live[n]["removed"] = True
            self._add_members(tenant, scope, doc, added, images, actor)
            doc["at"], doc["actor"] = iso(self.clock()), actor
        answer = await self._run(lambda: self._group_next(tenant, scope, world, name, if_rev, edit))
        self.wake(tenant, scope, world)
        return answer

    async def group_get(self, tenant: str, scope: Any, world: str, name: Any) -> dict[str, Any]:
        """The group's current revision with ``status``: each member's state from its branch, and the counts."""
        scope = scope_of(scope)
        return await self._run(lambda: self._group_view(tenant, scope, self._group(tenant, scope, world, name)))

    async def group_close(self, tenant: str, scope: Any, world: str, name: Any, *, winner: Any = None,
                          actor: Any = None) -> dict[str, Any]:
        """The group's last revision, ``state: closed``: ``results`` is each member's branch head as it stands
        (``{member: {world, version}}``; a deleted branch has none) and ``winner`` a member name or null. Results
        and the winner are business evidence: the retention policy keeps those versions. Closing again is
        ``GROUP_CLOSED``; the branches stay until deleted."""
        scope, actor = scope_of(scope), actor_of(actor)
        if winner is not None and not isinstance(winner, str):
            raise RenderRefusal("BAD_REQUEST", "winner is a member name")

        def edit(doc: dict[str, Any]) -> None:
            states = {m["name"]: self._member_state(tenant, scope, m) for m in doc["members"]}
            if winner is not None and (winner not in states or states[winner]["state"] in ("removed", "deleted")):
                raise RenderRefusal("GROUP_MEMBER_MISSING", f"group {doc['name']} has no live member {winner[:63]}",
                                    404, details={"members": [winner]})
            doc["results"] = {n: {"world": st["world"], "version": st["head"]} for n, st in states.items()
                              if "head" in st and st["state"] != "removed"}
            doc["state"], doc["winner"], doc["at"], doc["actor"] = "closed", winner, iso(self.clock()), actor
        answer = await self._run(lambda: self._group_next(tenant, scope, world, name, None, edit))
        self.wake(tenant, scope, world)
        return answer

    def admission(self, tenant: str, scope: Any, world: str) -> dict[str, Any] | None:
        """What the dispatcher reads to admit a session on ``world``, blocking: when the world is a member branch of
        a group, ``{group, world, state, per_minute, max_in_flight, priority, budget}`` from the group's current
        revision (``world`` is the group's base world), else None."""
        scope = scope_of(scope)
        try:
            branch = self._raw(tenant, scope, world, self._head(tenant, scope, world)).get("branch") or {}
            if not branch.get("group"):
                return None
            doc = self._group(tenant, scope, branch["trunk"], branch["group"])
        except RenderRefusal:
            return None
        except StoreError as error:
            raise RenderRefusal("STAGING_UNAVAILABLE", f"the world store did not answer: {error}", 503) from None
        return {"group": doc["name"], "world": doc["world"], "state": doc["state"], **doc["admission"],
                "budget": doc["budget"]}

    # -- waiting on a world, with no session ---------------------------------------------------------------------

    def _until(self, raw: Any) -> dict[str, Any]:
        """A wait's condition, checked: exactly one of ``head_above`` (a version number), ``tag`` (a name), or
        ``branches`` (``{worlds?: [world id], group?: name, state, need: all or any}``)."""
        if not isinstance(raw, dict) or len(raw) != 1:
            raise RenderRefusal("BAD_REQUEST", "until is one of {head_above}, {tag} or {branches}")
        (key, value), = raw.items()
        if key == "head_above" and version_number(value):
            return {key: value}
        if key == "tag" and isinstance(value, str) and TAG_RE.fullmatch(value):
            return {key: value}
        if (key == "branches" and isinstance(value, dict) and set(value) <= {"worlds", "group", "state", "need"}
                and (("worlds" in value) != ("group" in value)) and value.get("state") in WAIT_STATES
                and value.get("need", "all") in ("all", "any")):
            worlds, group = value.get("worlds"), value.get("group")
            if worlds is not None and (not isinstance(worlds, list) or not 0 < len(worlds) <= WAIT_WORLDS_MAX
                                       or not all(isinstance(w, str) and WORLD_ID_RE.fullmatch(w) for w in worlds)):
                raise RenderRefusal("BAD_REQUEST", f"branches.worlds lists 1 to {WAIT_WORLDS_MAX} world ids")
            if group is not None and (not isinstance(group, str) or not TAG_RE.fullmatch(group)):
                raise RenderRefusal("BAD_REQUEST", "branches.group is a group name of this world")
            return {key: {**value, "need": value.get("need", "all")}}
        raise RenderRefusal("BAD_REQUEST", "until is {head_above: version} or {tag: name} or {branches: {worlds or "
                            "group, state: changed, settled or deleted, need: all or any}}")

    def _watched(self, tenant: str, scope: str, world: str, until: Mapping[str, Any]) -> list[str]:
        if "branches" not in until:
            return [world]
        spec = until["branches"]
        if "worlds" in spec:
            return [world, *spec["worlds"]]
        doc = self._group(tenant, scope, world, spec["group"])
        return [world, *(m["world"] for m in doc["members"] if not m.get("removed"))]

    def _met(self, tenant: str, scope: str, world: str, until: Mapping[str, Any],
             watched: Sequence[str]) -> dict[str, Any]:
        """``{met, head, ...}``: the condition read once from storage."""
        if "branches" in until:
            spec = until["branches"]
            rows = [self._member_state(tenant, scope, {"name": w, "world": w}) for w in watched[1:]]
            hits = [r for r in rows if r["state"] == spec["state"] or (spec["state"] == "changed"
                                                                        and r["state"] == "settled")]
            met = len(hits) == len(rows) if spec["need"] == "all" else bool(hits)
            return {"met": met, "branches": [{k: r[k] for k in ("world", "state", "head") if k in r} for r in rows]}
        head = self._head(tenant, scope, world)
        if "head_above" in until:
            return {"met": head > until["head_above"], "head": head}
        raw = self.store.read(f"worlds/{tenant}/{scope}/{world}/{TAGS}{until['tag']}.json")
        tag = json.loads(raw) if raw is not None else None
        return {"met": tag is not None, "head": head, **({"tag": tag} if tag is not None else {})}

    async def wait(self, tenant: str, scope: Any, world: str, until: Any, wait_s: float) -> dict[str, Any]:
        """``render.world_wait.v1`` ``{kind, world, until, met, waited_s, head?, tag?, branches?}``: holds the request
        up to ``wait_s`` until ``until`` holds, answering as soon as it does; no session or machine is held, only this
        request. A version landing, a tag, or a delete on any watched world in this process wakes it; with no wake it
        reads the store again every ``WAIT_RECHECK_S``. ``met: false`` when the time ran out."""
        scope, until = scope_of(scope), self._until(until)
        started = self.clock()
        watched = await self._run(lambda: self._watched(tenant, scope, world, until))
        if "branches" not in until:
            await self._run(lambda: self._head(tenant, scope, world))   # WORLD_NOT_FOUND before any wait
        events = [(w, self.watch(tenant, scope, w)) for w in dict.fromkeys(watched)]
        loop = asyncio.get_running_loop()
        ends = loop.time() + max(0.0, wait_s)
        try:
            while True:
                for _w, event in events:
                    event.clear()
                answer = await self._run(lambda: self._met(tenant, scope, world, until, watched))
                left = ends - loop.time()
                if answer["met"] or left <= 0:
                    break
                waits = [asyncio.ensure_future(event.wait()) for _w, event in events]
                try:
                    await asyncio.wait(waits, timeout=min(left, WAIT_RECHECK_S), return_when=asyncio.FIRST_COMPLETED)
                finally:
                    for w in waits:
                        w.cancel()
        finally:
            for w, event in events:
                self.unwatch(tenant, scope, w, event)
        return {"kind": WAIT_KIND, "world": world, "until": until, **answer,
                "waited_s": round(max(0.0, self.clock() - started), 1)}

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
                if not stored().get("expired") or not versions:
                    return stored()
                self.store.drop(name)   # it was leaving by itself, which can be taken back: its person's word is final
                marks = marks - {TOMBSTONE}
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
        self._drop_scope_world(tenant, scope, world)
        self._touched[(tenant, scope)] = self.clock()
        self.wake(tenant, scope, world)
        return answer

    async def live(self, tenant: str, scope: Any) -> tuple[list[str], int]:
        """``(worlds, importing)``: every world of exactly this tenant and scope that is not deleted, by id, one that is
        leaving unused included (that can be taken back), and how many more an import is still writing. For the erasure
        of a deleted account's scope (``service.Engine.erase_scope``)."""
        prefix = f"worlds/{tenant}/{scope_of(scope)}/"

        def read() -> tuple[list[str], int]:
            tails: dict[str, set[str]] = {}
            for name in self.store.names(prefix):
                world, _, tail = name[len(prefix):].partition("/")
                if WORLD_ID_RE.fullmatch(world):
                    tails.setdefault(world, set()).add(tail)
            kept = {world: names for world, names in tails.items() if TOMBSTONE not in names
                    or json.loads(self.store.read(f"{prefix}{world}/{TOMBSTONE}") or b"{}").get("expired")}
            return (sorted(w for w, names in kept.items() if IMPORTING not in names
                           and any(_VERSION_NAME.fullmatch(t) for t in names)),
                    sum(IMPORTING in names for names in kept.values()))
        return await self._run(read)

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
        """Sweep one tenant and scope: ``{worlds, versions, trees, blobs, waiting}``, the worlds swept, the versions
        that expired, the manifests and files freed, and the deleted or unfinished worlds still inside their grace.

        A deleted world is due once its tombstone (or an unfinished import's marker) is ``retention.POLICY
        ["deleted_world_s"]`` old: its version records, head hint, branch names, tags and groups go; the tombstone
        stays. A job's own files that nobody used in time (``retention.unused``) get a tombstone of their own (``_lapse``)
        and go the same way, that tombstone with them. In a live world, ``retention.expired`` names the versions whose
        files go: their records stay, so
        lineage still walks, and a read of one is ``WORLD_VERSION_EXPIRED``. Freed are the manifests and files those
        reach that no kept version reaches (an unfinished import's marker keeps its files too). The walk is
        incremental: each manifest is read once a sweep, wherever many versions share it, and one that is kept is
        never opened from the side being freed."""
        now, prefix = self.clock(), f"worlds/{tenant}/{scope}/"
        tails: dict[str, list[str]] = {}
        for name in self.store.names(prefix):
            world, _, tail = name[len(prefix):].partition("/")
            tails.setdefault(world, []).append(tail)
        alive: dict[str, dict[int, dict[str, Any]]] = {}
        due: dict[str, tuple[list[int], set[str], list[dict[str, Any]], set[str], list[str]]] = {}
        kept_blobs: set[str] = set()
        tags: list[dict[str, Any]] = []
        groups: list[dict[str, Any]] = []
        waiting = 0
        lapsed: dict[str, dict[int, dict[str, Any]]] = {}   # left unused, their hour over: freed unless someone used one since
        grace = retention.POLICY["deleted_world_s"]
        for world, names in tails.items():
            versions = sorted(int(t[:8]) for t in names if _VERSION_NAME.fullmatch(t))
            marks = {t for t in names if t in (TOMBSTONE, IMPORTING)}
            mark = json.loads(self.store.read(f"{prefix}{world}/{TOMBSTONE if TOMBSTONE in marks else IMPORTING}")
                              or b"{}") if marks else {}
            records = {}
            for n in versions:
                raw = self.store.read(f"{prefix}{world}/{n:08d}.json")
                if raw is not None:
                    records[n] = json.loads(raw)
            hashes = set(mark.get("files") or ())   # an unfinished import's marker lists its files
            if (marks and (tenant, scope, world) not in self._importing
                    and now - (unix_of(mark.get("at")) or now) >= grace):
                extras = [t for t in names if t in (HEAD, retention.USED) or retention.SEEN_RE.fullmatch(t) or t.startswith((BRANCHES, TAGS, GROUPS))]
                if mark.get("expired"):
                    lapsed[world] = records
                    tails[world] = [t for t in names if t != TOMBSTONE]
                else:
                    due[world] = (versions, marks, list(records.values()), hashes, extras)
                    continue
            waiting += bool(marks)
            kept_blobs |= hashes
            alive[world] = records
            for tail in names:
                if tail.startswith(TAGS) and tail.endswith(".json"):
                    tags.append(json.loads(self.store.read(f"{prefix}{world}/{tail}") or b"{}"))
            groups.extend(self._group_heads(tenant, scope, world, names))
        keep = retention.protected(alive, tags, groups)

        def unused(world: str, records: dict[int, dict[str, Any]]) -> bool:
            return retention.unused(world, records, tails[world], keep, now)
        for world, records in lapsed.items():
            waiting -= 1
            if not records or unused(world, records):
                due[world] = (sorted(records), {TOMBSTONE}, list(records.values()), set(),
                              [HEAD, *filter(retention.SEEN_RE.fullmatch, tails[world])])
                del alive[world]
            else:
                self._stay(tenant, scope, world)   # used while it was leaving
        for world, records in alive.items():
            if world not in lapsed and unused(world, records):
                self._lapse(tenant, scope, world)
                waiting += 1
        kept_roots, freed_roots, freed_lists, expired = set(), set(), [], 0
        for world, records in alive.items():
            gone = retention.expired(world, records, keep, now)
            expired += len(gone)
            for n, record in records.items():
                if "files" in record and n in gone:   # a record written before manifests lists its files inline
                    freed_lists.append(record["files"])
                elif "files" in record:
                    kept_blobs |= {f["sha256"] for f in record["files"]}
                else:
                    (freed_roots if n in gone else kept_roots).add(record["tree"]["sha256"])
        for _world, (_versions, _marks, records, _hashes, _extras) in due.items():
            for record in records:
                if "files" in record:
                    freed_lists.append(record["files"])
                else:
                    freed_roots.add(record["tree"]["sha256"])
        kept_trees: set[str] = set()
        self._reach(tenant, scope, kept_roots, kept_trees, kept_blobs, stop=set())
        freed_trees: set[str] = set()
        freed_blobs = {f["sha256"] for files in freed_lists for f in files}
        for _world, (_versions, _marks, _records, hashes, _extras) in due.items():
            freed_blobs |= hashes
        self._reach(tenant, scope, freed_roots - kept_trees, freed_trees, freed_blobs, stop=kept_trees)
        freed_trees -= kept_trees
        freed_blobs -= kept_blobs
        for sha in sorted(freed_trees):
            self.store.drop(f"trees/{tenant}/{scope}/{sha}")
        self._evict(tenant, scope, freed_trees)
        for sha in sorted(freed_blobs):
            self.store.drop(f"blobs/{tenant}/{scope}/{sha}")
        for world, (versions, marks, _records, _hashes, extras) in due.items():
            for n in versions:
                self.store.drop(f"{prefix}{world}/{n:08d}.json")
            for tail in sorted(extras):
                self.store.drop(f"{prefix}{world}/{tail}")   # its head hint, branch names, tags and groups
            if IMPORTING in marks:
                self.store.drop(f"{prefix}{world}/{IMPORTING}")
            if world in lapsed:   # nobody deleted it: the same files may be kept again
                self.store.drop(f"{prefix}{world}/{TOMBSTONE}")
        self._invalidate_scope(tenant, scope)
        return {"worlds": sum(1 for versions, marks, *_ in due.values() if versions or IMPORTING in marks),
                "versions": expired, "trees": len(freed_trees), "blobs": len(freed_blobs), "waiting": waiting}

    def _note_scope_world(self, tenant: str, scope: str, world: str) -> None:
        key = (tenant, scope)
        with self._cache_lock:
            self._scope_gen[key] = self._scope_gen.get(key, 0) + 1
            entry = self._scope_worlds.get(key)
            if entry is not None:
                entry[1].add(world)
                self._scope_worlds.move_to_end(key)

    def _drop_scope_world(self, tenant: str, scope: str, world: str) -> None:
        key = (tenant, scope)
        with self._cache_lock:
            self._scope_gen[key] = self._scope_gen.get(key, 0) + 1
            entry = self._scope_worlds.get(key)
            if entry is not None:
                entry[1].discard(world)
                self._scope_worlds.move_to_end(key)

    def _invalidate_scope(self, tenant: str, scope: str) -> None:
        key = (tenant, scope)
        with self._cache_lock:
            self._scope_gen[key] = self._scope_gen.get(key, 0) + 1
            self._scope_worlds.pop(key, None)

    def _scope_worlds_for(self, tenant: str, scope: str, *, fresh: bool = False) -> tuple[list[str], bool]:
        """Live world IDs in ``(tenant, scope)`` plus whether they came from cache (single-flight per scope)."""
        key = (tenant, scope)
        must_refresh = fresh
        while True:
            with self._cache_lock:
                if not must_refresh:
                    entry = self._scope_worlds.get(key)
                    if entry is not None and self.clock() - entry[0] < SCOPE_WORLDS_TTL_S:
                        self._scope_worlds.move_to_end(key)
                        return list(entry[1]), True
                waiter = self._scope_inflight.get(key)
                if waiter is None:
                    waiter = threading.Event()
                    self._scope_inflight[key] = waiter
                    gen = self._scope_gen.get(key, 0)
                    owner = True
                else:
                    owner = False
            if not owner:
                waiter.wait()
                continue
            try:
                must_refresh = False
                prefix = f"worlds/{tenant}/{scope}/"
                tails: dict[str, set[str]] = {}
                for name in self.store.names(prefix):
                    world, _, tail = name[len(prefix):].partition("/")
                    tails.setdefault(world, set()).add(tail)
                worlds = {w for w, names in tails.items()
                          if "00000000.json" in names and not names & {TOMBSTONE, IMPORTING}}
                loaded_at = self.clock()
                with self._cache_lock:
                    if self._scope_gen.get(key, 0) == gen:
                        self._scope_worlds[key] = (loaded_at, worlds)
                        self._scope_worlds.move_to_end(key)
                        while len(self._scope_worlds) > SCOPE_CACHE_MAX:
                            self._scope_worlds.popitem(last=False)
                return list(worlds), False
            finally:
                with self._cache_lock:
                    if self._scope_inflight.get(key) is waiter:
                        del self._scope_inflight[key]
                    waiter.set()

    def _room_exceeds(self, tenant: str, scope: str, worlds: Sequence[str],
                      files: Sequence[Mapping[str, Any]]) -> bool:
        held = {f["sha256"]: int(f["bytes"]) for f in files}
        with ThreadPoolExecutor(LEFT_READS) as readers:
            for left in readers.map(lambda world: self._left_by_a_job(tenant, scope, world), worlds):
                held.update(left)
        return sum(held.values()) > retention.JOB_VERSIONS_MAX_BYTES

    def _room(self, tenant: str, scope: str, files: Sequence[Mapping[str, Any]]) -> None:
        """Refuse ``WORKSPACE_FULL`` when the files of every version app jobs left in this workspace, with ``files``
        added, would pass ``retention.JOB_VERSIONS_MAX_BYTES``. A file held by several versions counts once, as it is
        stored. Versions made on purpose are neither counted nor refused. The workspace's live world-id set is cached
        for ``SCOPE_WORLDS_TTL_S`` (updated on local writes/deletes and invalidated on sweeps/imports/stays), and any
        potential ``WORKSPACE_FULL`` refusal confirms against one fresh listing first. Jobs that end at the same moment
        do not see each other, so together they may pass the limit by their own files."""
        worlds, from_cache = self._scope_worlds_for(tenant, scope, fresh=False)
        if self._room_exceeds(tenant, scope, worlds, files):
            if from_cache:
                worlds, _ = self._scope_worlds_for(tenant, scope, fresh=True)
                if not self._room_exceeds(tenant, scope, worlds, files):
                    return
            raise RenderRefusal("WORKSPACE_FULL", "the versions kept by themselves in this workspace would pass "
                                f"{retention.JOB_VERSIONS_MAX_BYTES} bytes; delete some with world_delete, or make this "
                                "one with world_create", 409)

    def _left_by_a_job(self, tenant: str, scope: str, world: str) -> tuple[tuple[str, int], ...]:
        """``((sha256, bytes), ...)`` of a version an app's job left; empty for one made on purpose or gone meanwhile."""
        left = self._cached(self._left, (tenant, scope, world))
        if left is not None:
            return left
        try:
            first = self._raw(tenant, scope, world, 0)
            left = (tuple((f["sha256"], int(f["bytes"])) for f in self._load(tenant, scope, first, world, 0)["files"])
                    if first.get("actor") == retention.JOB_ACTOR else ())
        except RenderRefusal as refusal:
            if refusal.code == "STAGING_UNAVAILABLE":
                raise
            return ()
        self._cache(self._left, (tenant, scope, world), left, LEFT_CACHE_MAX)
        return left

    def _seen(self, tenant: str, scope: str, world: str) -> None:
        """An app's job sent this world's files again, or someone opened it: note when. The new mark is written before
        the older ones go, and the world is taken back if a sweep took it out meanwhile, so of an opening and a sweep that
        race one always sees the other."""
        prefix, mark = f"worlds/{tenant}/{scope}/{world}/", retention.seen_name(self.clock())
        self.store.write_once(prefix + mark, b"{}")
        for name in self.store.names(prefix + "seen-"):
            if name < prefix + mark:
                self.store.drop(name)
        self._stay(tenant, scope, world)

    def _last_seen(self, tenant: str, scope: str, world: str) -> int | None:
        prefix = f"worlds/{tenant}/{scope}/{world}/"
        return retention.seen_at(name[len(prefix):] for name in self.store.names(prefix + "seen-"))

    def _lapse(self, tenant: str, scope: str, world: str) -> None:
        """Take a job's unused files out of use: a tombstone that says ``expired``. For the hour every deleted world
        waits it can still be taken back: a use, a change, a tag or a fork that landed meanwhile keeps the world."""
        prefix = f"worlds/{tenant}/{scope}/{world}/"
        doc = {"kind": DELETED_KIND, "world": world, "head": 0, "versions": 1, "at": iso(self.clock()), "actor": None,
               "expired": True}
        if not self.store.write_once(prefix + TOMBSTONE, _canonical(doc)):
            return   # its person deleted it just now, for good
        self._drop_scope_world(tenant, scope, world)
        self._touched[(tenant, scope)] = self.clock()
        seen = self._last_seen(tenant, scope, world)
        if (self.store.held(prefix + retention.USED) is not None   # a job named it, or someone opened it, just now
                or seen is not None and self.clock() - seen < retention.POLICY["unused_job_version_s"]):
            self._stay(tenant, scope, world)

    def _stay(self, tenant: str, scope: str, world: str) -> None:
        """Take a job's files back that were leaving unused. Its person's own delete, made meanwhile, stands."""
        name = f"worlds/{tenant}/{scope}/{world}/{TOMBSTONE}"
        if json.loads(self.store.read(name) or b"{}").get("expired"):
            self.store.drop(name)
            self._invalidate_scope(tenant, scope)

    def _reach(self, tenant: str, scope: str, roots: set[str], trees: set[str], blobs: set[str], *,
               stop: set[str]) -> None:
        """Add to ``trees`` and ``blobs`` every manifest and file the ``roots`` reach, opening each manifest once and
        none in ``stop``; a manifest the store no longer holds (freed by an earlier sweep) adds nothing."""
        stack = [r for r in roots if r not in stop]
        while stack:
            sha = stack.pop()
            if sha in trees or sha in stop:
                continue
            rows = self._tree_rows(tenant, scope, sha)
            if rows is None:
                continue
            trees.add(sha)
            for row in rows:
                if row[1] == "tree":
                    stack.append(row[2])
                else:
                    blobs.add(row[2])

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
            records = [self._opened(tenant, scope, self._get(tenant, scope, world, n)) for n in picked]
            packed = bundle.pack(world, [{k: v for k, v in r.items() if k != "tree"} for r in records])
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
        sweeps = self._sweeps
        try:
            await asyncio.gather(*(self._run(lambda row=row: take(row)) for row in doc["files"]))
            records = bundle.imported(doc, world, bundle_id)

            def finish() -> dict[str, Any]:
                for record in records:
                    if not self._put(tenant, scope, record):
                        raise RenderRefusal("WORLD_MOVED", f"world {world} version {record['version']} was taken", 409)
                self.store.drop(marker)
                self._invalidate_scope(tenant, scope)
                self.store.write_once(f"{made}{world}.json", _canonical({"world": world, "at": at, "actor": actor}))
                return answer(world, [r["version"] for r in records], False)
            written = await self._run(finish)
            await self._held_still(tenant, scope, (), sweeps, records)
        finally:
            self._importing.discard((tenant, scope, world))
        self.wake(tenant, scope, world)
        return written

    # -- the change feed -------------------------------------------------------------------------------------

    def watch(self, tenant: str, scope: Any, world: str) -> asyncio.Event:
        """An event set by the world's next ``wake``; give it back with ``unwatch``."""
        event = asyncio.Event()
        self._watchers.setdefault((tenant, scope_of(scope), world), set()).add(event)
        if self.bus is not None and (self._bus_task is None or self._bus_task.done()):
            # the other gateways' wakes for the worlds watched here, listened for from the first watch on
            self._bus_task = asyncio.get_running_loop().create_task(
                self.bus.run(lambda: list(self._watchers), self._wake_here))
        return event

    def unwatch(self, tenant: str, scope: Any, world: str, event: asyncio.Event) -> None:
        key = (tenant, scope_of(scope), world)
        self._watchers.get(key, set()).discard(event)
        if not self._watchers.get(key):
            self._watchers.pop(key, None)

    def wake(self, tenant: str, scope: Any, world: str) -> None:
        """Every waiter on the world answers now: a version landed, or its writer opened, ended or detached. The other
        gateways' waiters are told through the bus, off the loop (a lost note costs a wake, never a fact)."""
        self._wake_here(tenant, scope, world)
        if self.bus is None:
            return
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            return
        future = loop.run_in_executor(self.pool, self.bus.publish, tenant, scope_of(scope), world)
        future.add_done_callback(lambda f: f.cancelled() or f.exception())

    def _wake_here(self, tenant: str, scope: Any, world: str) -> None:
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
            head = self._head(tenant, scope, world)
            start = head if since is None else since
            if start < head and self.store.held(self._name(tenant, scope, world, start + 1)) is None:
                later = [n for n in self._versions(tenant, scope, world) if n > start]   # an imported range's gap
            else:
                later = list(range(start + 1, head + 1))
            rows = []
            empty = self._root(tenant, scope, {"files": []})
            for n in later[:EVENTS_MAX]:
                record = self._raw(tenant, scope, world, n)
                parent = record.get("parent") or {}
                raw = (self.store.read(self._name(tenant, scope, world, parent["version"]))
                       if parent.get("world") == world and version_number(parent.get("version")) else None)
                row = {"version": n, "at": record["at"], "actor": record.get("actor"), "by": record.get("by")}
                try:   # a folder the same on both sides is never opened (``_walk``)
                    pairs, _ = self._walk(tenant, scope, self._root(tenant, scope, json.loads(raw)) if raw else empty,
                                          self._root(tenant, scope, record))
                    row["changed"] = [{"path": p, "op": "delete"} if fb is None else {"path": p, "op": "write", **fb}
                                      for p, _fa, fb in pairs]
                except RenderRefusal as refusal:
                    if refusal.code != "WORLD_VERSION_EXPIRED":
                        raise
                    row["changed"], row["expired"] = None, True
                rows.append(row)
            return {"world": world, "head": head, "since": start, "events": rows, "more": len(later) > EVENTS_MAX}
        return await self._run(read)


    # -- what the merge queue (``worldqueue``) reads and writes, on the caller's thread except ``blocking`` --------

    async def blocking(self, fn: Callable[[], Any]) -> Any:
        """``fn`` off the loop on the store's pool, a store failure answered ``STAGING_UNAVAILABLE``."""
        return await self._run(fn)

    def merge_base(self, tenant: str, scope: Any, a: tuple[str, int], b: tuple[str, int]) -> dict[str, Any] | None:
        """The nearest common version of two ``(world, version)`` nodes, with its files; None for unrelated ones."""
        return self._merge_base(tenant, scope_of(scope), a, b)

    def blob(self, tenant: str, scope: Any, sha256: str) -> bytes | None:
        """A held file's bytes by hash, None when the tenant and scope hold none."""
        return self._blob(tenant, scope_of(scope), sha256)

    def compose(self, tenant: str, scope: Any, world: str, files: Sequence[Mapping[str, Any]], *, if_head: int,
                by: Mapping[str, Any], images: Mapping[str, str], actor: Any = None) -> dict[str, Any]:
        """The world's version ``if_head + 1`` listing exactly ``files``, ``by`` as given: each row ``{path, sha256,
        bytes}`` held at that size here, or ``{path, content}``, bytes the caller made (merged text), written once at
        their hash. ``WORLD_MOVED`` when the head is not ``if_head`` or another writer took the version;
        ``INPUT_UNREADABLE`` for a row not held. It copies nothing and applies no owner or lock rule: its caller, the
        queue, checks them first, as ``promote`` lands a branch whose writes were checked when they were made."""
        scope, actor = scope_of(scope), actor_of(actor)
        head = self._record(tenant, scope, world, None)
        if head["version"] != if_head:
            raise self._moved(tenant, scope, world, if_head, head=head["version"])
        listed = []
        for f in sorted(files, key=lambda row: row["path"]):
            if "content" in f:
                made = {"path": f["path"], **_bytes_of(f["content"])}
                self.store.write_once(f"blobs/{tenant}/{scope}/{made['sha256']}", made["content"])
                listed.append({k: made[k] for k in ("path", "sha256", "bytes")})
                continue
            if self.store.held(f"blobs/{tenant}/{scope}/{f['sha256']}") != f["bytes"]:
                raise unreadable(f["path"])
            listed.append({k: f[k] for k in ("path", "sha256", "bytes")})
        if len(listed) > MAX_FILES or len({f["path"] for f in listed}) != len(listed):
            raise RenderRefusal("BAD_REQUEST", f"a version lists at most {MAX_FILES} files, each path once")
        _project_paths(listed, head["files"])
        record = version_record(world, if_head + 1, _ref(head), listed, images, iso(self.clock()), actor=actor,
                                by=by, branch=head.get("branch"))
        if not self._put(tenant, scope, record):
            raise self._moved(tenant, scope, world, if_head)
        return record
