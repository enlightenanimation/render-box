"""A world bundle: one deterministic tar that carries a world's versions from one engine to another.

The file is a plain POSIX tar (ustar), uncompressed. Every member has mtime 0, uid and gid 0, mode 0644 and empty
owner names, and the members come in a fixed order:

1. ``manifest.json``: canonical JSON (sorted keys, no spaces), ``render.world_bundle.v1``:
   ``{kind, source: {world, head}, versions: [each version record exactly as stored, ascending], files: [{sha256,
   bytes, offset}] by sha256, content}``. ``files`` lists each distinct file once, ``offset`` where its bytes start in
   this tar. It names no tenant and no scope, and carries no time of its own, so two exports of the same versions are
   the same bytes.
2. ``blobs/<sha256>``, one member for each row of ``files``, in that order.
3. The two zero blocks that end a tar.

The **bundle id** is the sha256 of ``manifest.json``; it covers every byte through the file hashes. ``content`` is the
sha256 of the canonical ``[[version, parent, [[path, sha256, bytes]]]]`` list, with a parent inside the bundle written
``{version}`` and one outside it ``{world, version}``: it leaves out the world id, times, actors and tools, so the
same versions have the same ``content`` on every engine, before and after a move.

Since the layout is fixed, every offset is known before a byte is written, so an engine assembles the tar from
small headers and server-side copies of the file bytes (``pack``), and reads it back by its manifest alone
(``manifest_size``, ``read``), copying each file out by its range. Pure functions: this module imports ``protocol``
only and reads no store.

Public API: ``pack(world, records) -> Packed``; ``manifest_size(head) -> int``; ``read(raw, total) -> (doc,
bundle_id)``; ``imported(doc, world, bundle_id) -> [record]``; ``content(world, records)``; ``KIND``, ``BLOCK``,
``MANIFEST_MAX_BYTES``, ``BUNDLE_MAX_FILES``, ``BUNDLE_MAX_BYTES``. A refusal is ``BUNDLE_INVALID`` or
``BUNDLE_TOO_LARGE`` (400).
"""
from __future__ import annotations

import hashlib
import json
import tarfile
from dataclasses import dataclass
from typing import Any, Mapping, Sequence

from .protocol import INPUT_MAX_BYTES, SHA256_RE, TAG_RE, WORLD_MAX_FILES, RenderRefusal, valid_path

KIND = "render.world_bundle.v1"
VERSION_KIND = "render.world_version.v1"
BLOCK = 512
MANIFEST = "manifest.json"
MANIFEST_MAX_BYTES = 16 * 1024 * 1024
BUNDLE_MAX_FILES = 4096
BUNDLE_MAX_BYTES = 50 * 1024 ** 3
#: The fields a version record in a bundle may carry: those ``world.version_record`` writes (a merge's or a promote's
#: ``merged``, a branch's ``branch``), and ``origin``, which an import adds. A bundle lists every version's files
#: whole; the store's tree manifests stay inside the engine.
RECORD_FIELDS = frozenset({"kind", "world", "version", "parent", "files", "images", "at", "actor", "by", "origin",
                           "merged", "branch"})
_REQUIRED = frozenset({"kind", "world", "version", "parent", "files"})


@dataclass(frozen=True)
class Packed:
    """A bundle's layout: ``manifest`` (the bytes of ``manifest.json``), ``bundle`` (its sha256), ``doc`` (the
    manifest as an object), ``total`` (the tar's size) and ``parts``, the tar in order: ``bytes`` the engine writes, or
    ``(sha256, bytes)`` for a file's bytes, copied from the store."""
    manifest: bytes
    bundle: str
    doc: dict[str, Any]
    total: int
    parts: tuple[bytes | tuple[str, int], ...]


def _canonical(doc: Any) -> bytes:
    return json.dumps(doc, sort_keys=True, separators=(",", ":")).encode()


def _pad(size: int) -> bytes:
    return b"\0" * (-size % BLOCK)


def _blocks(size: int) -> int:
    return -(-size // BLOCK)


def _header(name: str, size: int) -> bytes:
    info = tarfile.TarInfo(name)
    info.size, info.mtime, info.mode, info.uid, info.gid, info.uname, info.gname = size, 0, 0o644, 0, 0, "", ""
    return info.tobuf(format=tarfile.USTAR_FORMAT, encoding="utf-8", errors="strict")


def _invalid(reason: str) -> RenderRefusal:
    return RenderRefusal("BUNDLE_INVALID", f"the bundle is not a world bundle this engine reads: {reason}"[:500])


def _parent(parent: Mapping[str, Any] | None, world: str, held: set[int]) -> dict[str, Any] | None:
    if parent is None:
        return None
    if parent["world"] == world and parent["version"] in held:
        return {"version": parent["version"]}
    return {"world": parent["world"], "version": parent["version"]}


def content(world: str, records: Sequence[Mapping[str, Any]]) -> str:
    """The hash to compare across engines: versions, parents and files only."""
    held = {r["version"] for r in records}
    rows = [[r["version"], _parent(r["parent"], world, held), [[f["path"], f["sha256"], f["bytes"]] for f in r["files"]]]
            for r in records]
    return hashlib.sha256(_canonical(rows)).hexdigest()


def pack(world: str, records: Sequence[Mapping[str, Any]]) -> Packed:
    """The bundle of ``records`` (ascending, all of world ``world``). ``BUNDLE_TOO_LARGE`` past
    ``BUNDLE_MAX_FILES`` distinct files or ``BUNDLE_MAX_BYTES``."""
    sizes: dict[str, int] = {}
    for r in records:
        for f in r["files"]:
            sizes[f["sha256"]] = f["bytes"]
    files = sorted(sizes.items())
    data = sum(n for _, n in files)
    if len(files) > BUNDLE_MAX_FILES or data > BUNDLE_MAX_BYTES:
        raise RenderRefusal("BUNDLE_TOO_LARGE", f"the bundle would hold {len(files)} files of {data} bytes, over "
                            f"{BUNDLE_MAX_FILES} files or {BUNDLE_MAX_BYTES} bytes: export head or a range of versions")
    versions = [dict(r) for r in records]
    summary = content(world, records)
    blocks = 1
    while True:   # the offsets depend on the manifest's size in blocks, which depends on the offsets: grow to a fit
        at, rows = BLOCK + blocks * BLOCK, []
        for sha, n in files:
            at += BLOCK
            rows.append({"sha256": sha, "bytes": n, "offset": at})
            at += n + len(_pad(n))
        doc = {"kind": KIND, "source": {"world": world, "head": records[-1]["version"]}, "versions": versions,
               "files": rows, "content": summary}
        raw = _canonical(doc)
        if _blocks(len(raw)) <= blocks:
            break
        blocks = _blocks(len(raw))
    if len(raw) > MANIFEST_MAX_BYTES:
        raise RenderRefusal("BUNDLE_TOO_LARGE", f"the bundle's manifest would be {len(raw)} bytes, over "
                            f"{MANIFEST_MAX_BYTES}: export head or a range of versions")
    parts: list[bytes | tuple[str, int]] = []
    pending = _header(MANIFEST, len(raw)) + raw + _pad(len(raw))
    for sha, n in files:
        pending += _header(f"blobs/{sha}", n)
        if n:
            parts += [pending, (sha, n)]
            pending = b""
        pending += _pad(n)
    parts.append(pending + b"\0" * (2 * BLOCK))
    return Packed(raw, hashlib.sha256(raw).hexdigest(), doc, at + 2 * BLOCK, tuple(parts))


def manifest_size(head: bytes) -> int:
    """The size of ``manifest.json`` from the tar's first header block."""
    try:
        info = tarfile.TarInfo.frombuf(head[:BLOCK], encoding="utf-8", errors="strict")
    except (tarfile.HeaderError, UnicodeDecodeError, ValueError):
        raise _invalid("its first block is not a tar header") from None
    if info.name != MANIFEST or not info.isreg() or not 0 < info.size <= MANIFEST_MAX_BYTES:
        raise _invalid(f"its first member is not a {MANIFEST} of at most {MANIFEST_MAX_BYTES} bytes")
    return info.size


def _record_ok(r: Any, world: str) -> str | None:
    """Why ``r`` is not a version record of ``world``, or None."""
    if not isinstance(r, dict) or not _REQUIRED <= set(r) <= RECORD_FIELDS:
        return "a version is not a version record"
    if r["kind"] != VERSION_KIND or r["world"] != world:
        return "a version is not a render.world_version.v1 of the source world"
    parent = r["parent"]
    if parent is not None and not (isinstance(parent, dict) and {"world", "version"} <= set(parent) <= {
            "world", "version", "outside"} and isinstance(parent["world"], str)
            and isinstance(parent["version"], int) and not isinstance(parent["version"], bool)):
        return f"version {r['version']} has a parent that is not {{world, version}}"
    files = r["files"]
    if not isinstance(files, list) or len(files) > WORLD_MAX_FILES:
        return f"version {r['version']} lists more than {WORLD_MAX_FILES} files"
    for f in files:
        if (not isinstance(f, dict) or set(f) != {"path", "sha256", "bytes"} or not valid_path(f["path"])
                or not isinstance(f["sha256"], str) or not SHA256_RE.fullmatch(f["sha256"])
                or not isinstance(f["bytes"], int) or isinstance(f["bytes"], bool)
                or not 0 <= f["bytes"] <= INPUT_MAX_BYTES):
            return f"version {r['version']} lists a file that is not {{path, sha256, bytes}}"
    if [f["path"] for f in files] != sorted({f["path"] for f in files}):
        return f"version {r['version']} lists its paths out of order or twice"
    actor = r.get("actor")
    if actor is not None and not (isinstance(actor, str) and TAG_RE.fullmatch(actor)):
        return f"version {r['version']} has an actor that is not a label"
    if not all(r.get(k) is None or isinstance(r[k], dict) for k in ("images", "by", "origin", "merged", "branch")):
        return f"version {r['version']} has images, by, origin, merged or branch that is not an object"
    if r.get("at") is not None and not isinstance(r["at"], str):
        return f"version {r['version']} has an at that is not a time"
    return None


def read(raw: bytes, total: int) -> tuple[dict[str, Any], str]:
    """The manifest of a bundle of ``total`` bytes, checked whole, and the bundle id: the records are version records
    of the source world, ascending with no gap, each within the bounds a version has; and ``pack`` of those records
    gives exactly these manifest bytes and this total, which proves the file list, every offset and ``content``."""
    try:
        doc = json.loads(raw)
    except (ValueError, RecursionError):   # nested past the parser's depth is not a manifest either
        raise _invalid(f"{MANIFEST} is not JSON") from None
    if not isinstance(doc, dict) or doc.get("kind") != KIND or not isinstance(doc.get("source"), dict):
        raise _invalid(f"{MANIFEST} is not a {KIND}")
    world, records = doc["source"].get("world"), doc.get("versions")
    if not isinstance(world, str) or not isinstance(records, list) or not records:
        raise _invalid("it names no source world or no versions")
    for r in records:
        why = _record_ok(r, world)
        if why is not None:
            raise _invalid(why)
    numbers = [r["version"] for r in records]
    if not all(isinstance(n, int) and not isinstance(n, bool) and n >= 0 for n in numbers) \
            or numbers != list(range(numbers[0], numbers[0] + len(numbers))):
        raise _invalid("its versions are not ascending with no gap")
    sizes: dict[str, int] = {}
    for f in (f for r in records for f in r["files"]):
        if sizes.setdefault(f["sha256"], f["bytes"]) != f["bytes"]:
            raise _invalid(f"file {f['sha256']} is listed with two sizes")
    packed = pack(world, records)
    if packed.manifest != raw:
        raise _invalid(f"{MANIFEST} is not the one these versions make (files, offsets or content differ)")
    if packed.total != total:
        raise _invalid(f"it is {total} bytes, and these versions make a bundle of {packed.total}")
    return packed.doc, packed.bundle


def imported(doc: Mapping[str, Any], world: str, bundle_id: str) -> list[dict[str, Any]]:
    """The bundle's records as the new world ``world`` holds them: the same version numbers; ``world`` the new id; a
    parent inside the bundle on the new id, one outside it kept as written with ``outside: true``; and ``origin:
    {bundle, world, version}``, the source. ``at``, ``actor``, ``by`` and ``images`` are kept."""
    source = doc["source"]["world"]
    held = {r["version"] for r in doc["versions"]}
    out = []
    for r in doc["versions"]:
        parent = r["parent"]
        if parent is not None:
            inside = parent["world"] == source and parent["version"] in held
            parent = ({"world": world, "version": parent["version"]} if inside
                      else {"world": parent["world"], "version": parent["version"], "outside": True})
        out.append({**r, "world": world, "parent": parent,
                    "origin": {"bundle": bundle_id, "world": source, "version": r["version"]}})
    return out
