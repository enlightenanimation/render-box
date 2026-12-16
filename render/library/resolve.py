"""Library inputs to plain render inputs (design-v5 section 5, "Inputs by address" and "Attribution in the result").

``resolve_inputs(raw_inputs, index, sign, *, ttl_s)`` takes a call's ``inputs`` as sent, where an item is either the
usual ``{name, url, sha256, bytes}`` or ``{name, ref}`` / ``{name, ref, sha256}`` naming a library file, and returns
``Resolution(inputs, library, refusals)``:

- ``inputs``: every item as ``{name, url, sha256, bytes}``. A ref becomes a read link to ``files/<sha256>`` lasting
  ``ttl_s``, and its companions (a glTF's ``.bin`` and textures) follow beside ``name`` at their relative paths.
- ``library``: one row per input that is a library file, ``{name, ref, sha256, collection, spdx, verdict,
  attribution, source_url, flags, via}``; ``via`` is ``ref`` for an input named by address and ``hash`` for a URL
  input whose sha256 the catalogue holds.
- ``refusals``: ``[{ref, code}]`` for refs that are malformed (``LIBRARY_ADDRESS_INVALID``), absent
  (``LIBRARY_NOT_FOUND``), taken down (``LIBRARY_TAKEN_DOWN``) or pinned to another hash (``LIBRARY_REF_CHANGED``).

``resolve_refs`` answers ``POST /render/library/resolve``; ``relink`` signs fresh links for a frozen resolution (a
retry's attempt reuses its hashes). Pure: the index and the signer are passed in.
"""
from __future__ import annotations

import posixpath
from dataclasses import dataclass, field
from typing import Any, Callable, Mapping, Sequence

from .catalogue import SHA256_RE, LibraryRefusal, Takedown, parse_address
from .index import Index

Signer = Callable[[str, int], "tuple[str, float]"]
REF_FIELDS = ({"name", "ref"}, {"name", "ref", "sha256"})
TTL_MIN, TTL_MAX, TTL_DEFAULT = 60, 3600, 900
REFS_MAX = 100


@dataclass
class Resolution:
    inputs: list[dict[str, Any]] = field(default_factory=list)
    library: list[dict[str, Any]] = field(default_factory=list)
    refusals: list[dict[str, str]] = field(default_factory=list)


def _row(name: str, entry: Mapping[str, Any], via: str) -> dict[str, Any]:
    return {"name": name, "ref": entry["address"], "sha256": entry["sha256"], "bytes": entry["bytes"],
            "collection": entry["collection"],
            "spdx": entry["spdx"], "verdict": entry["verdict"], "attribution": entry["attribution"],
            "source_url": entry["source_url"], "flags": list(entry["flags"]), "via": via}


def _lookup(index: Index, ref: Any, pin: Any = None) -> tuple[dict[str, Any] | None, str | None]:
    """``(entry, None)`` or ``(None, code)``."""
    try:
        parse_address(ref)
    except LibraryRefusal:
        return None, "LIBRARY_ADDRESS_INVALID"
    if pin is not None and not (isinstance(pin, str) and SHA256_RE.fullmatch(pin)):
        return None, "LIBRARY_ADDRESS_INVALID"
    i = index.by_address.get(ref)
    if i is None:
        return None, ("LIBRARY_TAKEN_DOWN" if ref in index.taken_down else "LIBRARY_NOT_FOUND")
    entry = index.entries[i]
    if pin is not None and pin != entry["sha256"]:
        return None, ("LIBRARY_TAKEN_DOWN" if pin in index.takedown.shas else "LIBRARY_REF_CHANGED")
    return entry, None


def companions_of(index: Index, entry: Mapping[str, Any]) -> list[tuple[str, dict[str, Any] | None]]:
    """``[(relative path, entry or None)]`` for an entry's companions. A companion's relative path is the one the file
    itself names (a glTF's buffer or image URI), so it is looked up by its original path in the same pack, and the
    worker receives it under that same name."""
    base = posixpath.dirname(entry["pack"]["path"])
    out = []
    for rel in entry["companions"]:
        key = (entry["collection"], entry["pack"]["id"], posixpath.normpath(posixpath.join(base, rel)))
        i = index.by_pack.get(key)
        out.append((rel, index.entries[i] if i is not None else None))
    return out


def resolve_inputs(raw_inputs: Sequence[Any], index: Index, sign: Signer, *, ttl_s: int) -> Resolution:
    out = Resolution()
    names: dict[str, str] = {}

    def add(name: str, url: str, sha: str, size: int) -> None:
        if names.get(name, sha) != sha:
            out.refusals.append({"ref": name, "code": "LIBRARY_ADDRESS_INVALID"})
            return
        if name not in names:
            names[name] = sha
            out.inputs.append({"name": name, "url": url, "sha256": sha, "bytes": size})

    for item in raw_inputs:
        if isinstance(item, Mapping) and set(item) in REF_FIELDS:
            entry, code = _lookup(index, item["ref"], item.get("sha256"))
            if entry is None:
                out.refusals.append({"ref": str(item["ref"])[:500], "code": code or "LIBRARY_NOT_FOUND"})
                continue
            name = item["name"]
            add(name, sign(f"files/{entry['sha256']}", ttl_s)[0], entry["sha256"], entry["bytes"])
            out.library.append(_row(name, entry, "ref"))
            for rel, companion in companions_of(index, entry):
                if companion is None:
                    out.refusals.append({"ref": f"{entry['address']} companion {rel}", "code": "LIBRARY_NOT_FOUND"})
                    continue
                cname = posixpath.normpath(posixpath.join(posixpath.dirname(name), rel))
                add(cname, sign(f"files/{companion['sha256']}", ttl_s)[0], companion["sha256"], companion["bytes"])
                out.library.append(_row(cname, companion, "ref"))
            continue
        out.inputs.append(dict(item) if isinstance(item, Mapping) else item)
        if isinstance(item, Mapping) and isinstance(item.get("sha256"), str) and "url" in item:
            names.setdefault(str(item.get("name")), item["sha256"])
            entry = index.by_sha(item["sha256"])
            if entry is not None:
                out.library.append(_row(str(item.get("name")), entry, "hash"))
    return out


def resolve_refs(body: Any, index: Index, sign: Signer) -> dict[str, Any]:
    """``{refs: [address], ttl_s?}`` -> ``{resolved: [...], refused: [{ref, code}]}``."""
    if not isinstance(body, Mapping) or not set(body) <= {"refs", "ttl_s"} or "refs" not in body:
        raise LibraryRefusal("LIBRARY_QUERY_INVALID", "the body is {refs: [address], ttl_s?}")
    refs, ttl = body["refs"], body.get("ttl_s", TTL_DEFAULT)
    if not isinstance(refs, list) or not 1 <= len(refs) <= REFS_MAX:
        raise LibraryRefusal("LIBRARY_QUERY_INVALID", f"refs lists 1 to {REFS_MAX} addresses")
    if not isinstance(ttl, int) or isinstance(ttl, bool) or not TTL_MIN <= ttl <= TTL_MAX:
        raise LibraryRefusal("LIBRARY_QUERY_INVALID", f"ttl_s is {TTL_MIN} to {TTL_MAX}")
    resolved, refused = [], []
    for ref in refs:
        entry, code = _lookup(index, ref)
        if entry is None:
            refused.append({"ref": str(ref)[:500], "code": code or "LIBRARY_NOT_FOUND"})
            continue
        url, expiry = sign(f"files/{entry['sha256']}", ttl)
        resolved.append({"ref": entry["address"], "sha256": entry["sha256"], "bytes": entry["bytes"],
                         "media_type": entry["media_type"], "url": url, "expires_at": expiry, "spdx": entry["spdx"],
                         "verdict": entry["verdict"], "attribution": entry["attribution"]})
    return {"catalogue_version": index.version, "resolved": resolved, "refused": refused}


def relink(frozen: Sequence[Mapping[str, Any]], library_rows: Sequence[Mapping[str, Any]], sign: Signer, *,
           ttl_s: int, takedown: Takedown | None = None) -> list[dict[str, Any]]:
    """A retry's inputs: the frozen ones with a fresh link for each library file, by its frozen hash. A file taken
    down since refuses ``LIBRARY_TAKEN_DOWN``."""
    library_names = {row["name"] for row in library_rows if row["via"] == "ref"}
    out = []
    for item in frozen:
        if item["name"] in library_names:
            if takedown is not None and item["sha256"] in takedown.shas:
                raise LibraryRefusal("LIBRARY_TAKEN_DOWN", f"{item['name']} was taken down", 410)
            item = {**item, "url": sign(f"files/{item['sha256']}", ttl_s)[0]}
        out.append(dict(item))
    return out
