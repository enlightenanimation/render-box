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

One kind of whole world leaves by itself: the version an app's job left without being asked (``JOB_ACTOR``), once it is
``POLICY["unused_job_version_s"]`` old and nobody has touched it (``unused``). Opening it
starts the time over. Anything anyone did with it keeps it for good.

Every other version expires once it is ``POLICY["intermediate_version_s"]`` old by its record's ``at``; a record
with no readable time never expires. Pure functions: this module reads no store and imports only ``protocol``.

Public API: ``POLICY``; ``protected(records, tags, groups) -> {(world, version)}``; ``expired(world, records,
protected, now) -> {version}``; ``unused(world, records, names, protected, now) -> bool``; ``JOB_ACTOR``;
``JOB_VERSIONS_MAX_BYTES``; ``USED``; ``seen_name``; ``seen_at``.
"""
from __future__ import annotations

import re
from typing import Any, Iterable, Mapping

from .protocol import unix_of

#: The ages, in seconds. ``deleted_world_s``: how long a deleted world (its tombstone) or an import a restart left
#: unfinished waits before the sweep frees it. ``intermediate_version_s``: how long a version no rule above keeps
#: stays readable. ``unused_job_version_s``: how long the files of an app's job, kept without being asked, wait for someone
#: to use them.
POLICY: dict[str, int] = {
    "deleted_world_s": 3600,
    "intermediate_version_s": 7 * 24 * 3600,
    "unused_job_version_s": 30 * 24 * 3600,
}
#: The most bytes that the versions app jobs left without being asked may hold together in one workspace, each file once
#: (``world.Worlds._room``): past it a job's files are not kept and its answer says ``WORKSPACE_FULL``. Set on
#: 23 December 2026 with the 30 days above and the 256 MiB a job in ``_render_engine.KEEP_SOURCES_MAX_BYTES``.
JOB_VERSIONS_MAX_BYTES = 100 * 1024 ** 3
#: The actor of a version the Runtime keeps by itself (``_render_engine._keep_sources``); it lets no caller use the name.
JOB_ACTOR = "render-job"
#: The mark ``world.Worlds.use`` leaves on such a world when a job or a session names it.
USED = "used.json"
#: When an app's job last sent these very files again (``world.Worlds.create``), or someone last opened, read or exported
#: the world (``world.Worlds._opened``): its time starts over.
#: The second is in the name, so the newest is always listed: a newer one is written before an older one goes.
SEEN_RE = re.compile(r"seen-(\d{12})\.json")
#: What a world nobody touched holds. Any other name is something someone did.
_UNTOUCHED = frozenset({"00000000.json", "head.json"})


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


def seen_name(at: float) -> str:
    return f"seen-{int(at):012d}.json"


def seen_at(names: Iterable[str]) -> int | None:
    """The newest second a ``seen_name`` among ``names`` carries."""
    return max((int(found[1]) for found in map(SEEN_RE.fullmatch, names) if found), default=None)


def unused(world: str, records: Mapping[int, Mapping[str, Any]], names: Iterable[str], kept: set[tuple[str, int]],
           now: float) -> bool:
    """Whether ``world`` is an app's job's own files, kept without being asked, that nobody used in time: still only its
    version 0, by ``JOB_ACTOR`` under a key, with no other name under it (no tag, branch, group or ``USED`` mark; ``names``
    is every name the store lists for it) and no other world, tag or group that names it (``kept``). Its time runs from
    when it was made, or the files were last sent again, or it was last opened (``seen_at``)."""
    first, names = records.get(0), set(names)
    if (first is None or len(records) != 1 or (world, 0) in kept
            or any(name not in _UNTOUCHED and not SEEN_RE.fullmatch(name) for name in names)):
        return False
    at = unix_of(first.get("at"))
    return (first.get("actor") == JOB_ACTOR and "keyHash" in (first.get("by") or {}) and at is not None
            and now - max(at, seen_at(names) or 0) >= POLICY["unused_job_version_s"])
