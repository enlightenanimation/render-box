"""How long the engine keeps what a world no longer needs: the one place its ages are declared.

The sweep (``world.Worlds.reclaim``) asks this module which versions of a live world have expired. An expired version
keeps its record, so lineage (parents, merges, branch bases) still walks, but its tree manifests and the file bytes
that no kept version lists are freed, and a read of it is ``WORLD_VERSION_EXPIRED`` (410). Kept, whatever their age:

- every world's head and version 0, so a branch tip is kept while its branch world lives (a closed branch is a
  deleted one: the world goes after ``POLICY["deleted_world_s"]``);
- every tagged version (``tags/<name>.json``): a tag is how a caller keeps a version, and the checks it carries;
- promoted and merged heads: a version written by ``world_promote`` or ``world_merge`` (it carries ``merged``) and
  the version it took in (its ``merged``);
- a version another live world starts from (a fork's or branch's version 0 names it as ``parent``), the nearest
  common version a later merge reads;
- business evidence: each version a group names (``groups``: its base, each member's result head and the winner).

Every other version expires once it is ``POLICY["intermediate_version_s"]`` old by its record's ``at``; a record
with no readable time never expires. Pure functions: this module reads no store and imports only ``protocol``.

Public API: ``POLICY``; ``protected(records, tags, groups) -> {(world, version)}``; ``expired(world, records,
protected, now) -> {version}``.
"""
from __future__ import annotations

from typing import Any, Iterable, Mapping

from .protocol import unix_of

#: The ages, in seconds. ``deleted_world_s``: how long a deleted world (its tombstone) or an import a restart left
#: unfinished waits before the sweep frees it. ``intermediate_version_s``: how long a version no rule above keeps
#: stays readable.
POLICY: dict[str, int] = {
    "deleted_world_s": 3600,
    "intermediate_version_s": 7 * 24 * 3600,
}


def _node(ref: Any) -> tuple[str, int] | None:
    if (isinstance(ref, Mapping) and isinstance(ref.get("world"), str) and isinstance(ref.get("version"), int)
            and not isinstance(ref.get("version"), bool)):
        return ref["world"], ref["version"]
    return None


def protected(records: Mapping[str, Mapping[int, Mapping[str, Any]]], tags: Iterable[Mapping[str, Any]],
              groups: Iterable[Mapping[str, Any]]) -> set[tuple[str, int]]:
    """The versions kept by name across a scope's live worlds: ``records`` is ``{world: {version: record}}``, ``tags``
    the tag records (``{world, version}``), ``groups`` the group records' current revisions."""
    kept: set[tuple[str, int]] = set()
    for world, versions in records.items():
        for record in versions.values():
            parent, merged = _node(record.get("parent")), _node(record.get("merged"))
            if parent is not None and parent[0] != world:
                kept.add(parent)
            if merged is not None:
                kept.add(merged)
    for tag in tags:
        node = _node(tag)
        if node is not None:
            kept.add(node)
    for group in groups:
        for ref in (group.get("base"), *((group.get("results") or {}).values())):
            node = _node(ref)
            if node is not None:
                kept.add(node)
    return kept


def expired(world: str, records: Mapping[int, Mapping[str, Any]], kept: set[tuple[str, int]],
            now: float) -> set[int]:
    """The versions of ``world`` (``{version: record}``) whose files the sweep frees now."""
    if not records:
        return set()
    head, age = max(records), POLICY["intermediate_version_s"]
    gone = set()
    for n, record in records.items():
        if n in (0, head) or (world, n) in kept or record.get("merged"):
            continue
        at = unix_of(record.get("at"))
        if at is not None and now - at >= age:
            gone.add(n)
    return gone
