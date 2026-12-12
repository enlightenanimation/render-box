"""World diff and file-level three-way merge: pure functions over file lists and bytes. ``world`` stores; this module
decides.

The merge rule (Bell, 8 Dec 2026): merge the source, then rebuild what derives from it. Per path, with ``b``, ``o`` and
``t`` the hashes at the merge base, ours and theirs (absent is None):

- ``o == t``: taken (``same``). ``o == b``: theirs taken. ``t == b``: ours taken. A one-sided change, a deletion
  included, is taken whole.
- Changed differently on both sides:
  - a ``derived`` path (``world.types.json`` says so, or it lies under ``derived/``) is a conflict of rule
    ``rebuild``: it is absent from the result until it is rebuilt from the merged sources;
  - a never-merge type (``.blend``, bakes and caches, images and video, audio mixes and stems; ``NEVER_TYPES``) is a
    conflict of rule ``never_merge``, the base's bytes left at the path;
  - one side deleted what the other changed: ``delete_modify``, the base's bytes left at the path;
  - a typed file (``world.types.json`` gives it a type of ``worldtypes.TYPES``: curves, cues, MIDI regions,
    panels, timelines, any keyed JSON, MuJoCo XML, Ink stories, pins) is merged by its units
    (``worldtypes.merge3``): different channels, notes, elements, knots or pins always merge, and units changed
    differently on both sides are a conflict of rule ``typed``, the file holding ours at each and the record listing
    base, ours and theirs per unit; a side that does not parse as its type falls back to the line merge;
  - text (UTF-8, no NUL, at most ``TEXT_MAX_BYTES``) is merged line by line (``merge3``, diff3): disjoint hunks land,
    and hunks that overlap or touch are a conflict of rule ``diff3``, the file written with conflict markers;
  - any other bytes are ``never_merge``.
- A ``derived`` path changed on one side only is still rebuilt when the other side changed a source it derives from
  (``derived_from`` globs; with none declared, any path that is not derived): a parent's build of other sources is
  never copied into the merge.

``world.types.json`` is a JSON list ``[{glob, type, derived?, derived_from?: [glob], recipe?, merge?, interface?}]``,
the first matching entry deciding, before the built-in types by extension. ``merge: false`` marks a type never merged.
``interface: true`` marks paths an asset world offers the worlds that pin it (a rig, its channel names, a cue sheet's
keys, never its renders): ``interface_of`` hashes them, ``world_tag`` records that hash and ``world_pin_bump`` says
whether a bump changed it.
``owners.json`` is ``{owners: [{glob, branch}], shared?: [glob]}``: the first matching ``owners`` entry names the
branch that owns a path (``owns``), and a ``shared`` path (and both control files themselves) is changed only with
``if_version``. ``inbox/`` is never owned and never shared: anyone drops requests there.

Public API: ``TYPES_FILE``, ``OWNERS_FILE``, ``CONTROL``, ``INBOX``, ``LOCKS``, ``CONFLICTS``, ``DERIVED``,
``CONFLICT_KIND``, ``CHOICES``, ``NEVER_TYPES``, ``TEXT_MAX_BYTES``, ``PINS_FILE``; ``glob_match``, ``types_of``,
``owners_of``, ``kind_of``, ``owner_of``, ``owns``, ``shared``, ``text_of``, ``interface_of``, ``merge3``, ``hunks``,
``plan``, ``Plan``.
"""
from __future__ import annotations

import difflib
import hashlib
import json
from dataclasses import dataclass, field
from fnmatch import fnmatchcase
from typing import Any, Callable, Mapping, Sequence

from . import worldtypes
from .protocol import RenderRefusal

TYPES_FILE = "world.types.json"
#: The asset versions a world builds on (``worldtypes`` type ``pins``; ``world_pin_bump`` writes it).
PINS_FILE = "pins.json"
OWNERS_FILE = "owners.json"
CONTROL = (OWNERS_FILE, TYPES_FILE)
INBOX = "inbox/"
LOCKS = "locks/"
CONFLICTS = "conflicts/"
DERIVED = "derived/"
CONFLICT_KIND = "render.world_conflict.v1"
#: The merge session's closed list of decisions (``render-box-merge``); there is no default side.
CHOICES = ("take_ours", "take_theirs", "take_both", "recompute", "regenerate", "escalate")
#: A text file is merged line by line up to this size; a larger one is never merged.
TEXT_MAX_BYTES = 1024 * 1024
RULES_MAX = 256
#: Built-in types by extension. Every one is never merged: a .blend is rebuilt from the scripts that make it, a bake
#: or cache is re-simulated, generated media are taken or regenerated, never blended.
_EXTENSIONS = {
    "blender": (".blend", ".blend1"),
    "bake": (".vdb", ".abc", ".bphys", ".bgeo", ".usdc", ".ptc", ".npz", ".npy", ".parquet"),
    "image": (".png", ".jpg", ".jpeg", ".exr", ".tif", ".tiff", ".webp", ".gif", ".hdr", ".bmp"),
    "video": (".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v"),
    "audio": (".wav", ".flac", ".mp3", ".aac", ".ogg", ".m4a", ".opus", ".aif", ".aiff"),
}
NEVER_TYPES = frozenset(_EXTENSIONS)


def glob_match(pattern: str, path: str) -> bool:
    """``fnmatch`` over the whole path (``*`` crosses ``/``), and a leading ``**/`` also matches at the top."""
    return fnmatchcase(path, pattern) or (pattern.startswith("**/") and fnmatchcase(path, pattern[3:]))


def _globs(raw: Any, what: str) -> list[str]:
    if not isinstance(raw, list) or len(raw) > RULES_MAX or not all(isinstance(g, str) and 0 < len(g) <= 255
                                                                     for g in raw):
        raise RenderRefusal("WORLD_CONTROL_INVALID", f"{what} is a list of at most {RULES_MAX} globs")
    return raw


def _json(raw: bytes | None, name: str) -> Any:
    try:
        return json.loads(raw) if raw is not None else None
    except ValueError:
        raise RenderRefusal("WORLD_CONTROL_INVALID", f"{name} is not JSON") from None


def types_of(raw: bytes | None) -> list[dict[str, Any]]:
    """The rules of a ``world.types.json`` (none when absent), checked whole: ``WORLD_CONTROL_INVALID`` otherwise."""
    doc = _json(raw, TYPES_FILE)
    if doc is None:
        return []
    if not isinstance(doc, list) or len(doc) > RULES_MAX:
        raise RenderRefusal("WORLD_CONTROL_INVALID", f"{TYPES_FILE} is a list of at most {RULES_MAX} "
                            "{glob, type, derived?, derived_from?, recipe?, merge?}")
    rules = []
    for entry in doc:
        if (not isinstance(entry, dict) or not set(entry) <= {"glob", "type", "derived", "derived_from", "recipe",
                                                               "merge", "interface"}
                or not isinstance(entry.get("interface", False), bool)
                or not isinstance(entry.get("glob"), str) or not isinstance(entry.get("type"), str)
                or not isinstance(entry.get("derived", False), bool) or not isinstance(entry.get("merge", True), bool)
                or not isinstance(entry.get("recipe", ""), str)):
            raise RenderRefusal("WORLD_CONTROL_INVALID", f"each entry of {TYPES_FILE} is {{glob, type, derived?: "
                                "bool, derived_from?: [glob], recipe?: path, merge?: bool, interface?: bool}")
        rules.append({"glob": entry["glob"], "type": entry["type"], "derived": entry.get("derived", False),
                      "derived_from": _globs(entry.get("derived_from", []), "derived_from"),
                      "recipe": entry.get("recipe"), "merge": entry.get("merge", True),
                      "interface": entry.get("interface", False)})
    return rules


def interface_of(files: Sequence[Mapping[str, Any]], rules: Sequence[Mapping[str, Any]]) -> dict[str, Any] | None:
    """``{sha256, paths}`` for the interface of a version: the paths whose first matching ``world.types.json`` rule
    says ``interface: true``, hashed as the sorted ``path NUL sha256`` lines. None when no rule declares an interface;
    a declared interface with no file yet hashes the empty list."""
    if not any(rule.get("interface") for rule in rules):
        return None
    chosen = []
    for f in files:
        rule = next((r for r in rules if glob_match(r["glob"], f["path"])), None)
        if rule is not None and rule.get("interface"):
            chosen.append(f"{f['path']}\0{f['sha256']}\n")
    return {"sha256": hashlib.sha256("".join(sorted(chosen)).encode("utf-8")).hexdigest(), "paths": len(chosen)}


def owners_of(raw: bytes | None) -> dict[str, Any]:
    """The ``owners.json`` of a world (empty when absent), checked whole."""
    doc = _json(raw, OWNERS_FILE)
    if doc is None:
        return {"owners": [], "shared": []}
    if not isinstance(doc, dict) or not set(doc) <= {"owners", "shared"}:
        raise RenderRefusal("WORLD_CONTROL_INVALID", f"{OWNERS_FILE} is {{owners: [{{glob, branch}}], shared?: [glob]}}")
    owners = doc.get("owners", [])
    if (not isinstance(owners, list) or len(owners) > RULES_MAX
            or not all(isinstance(o, dict) and set(o) == {"glob", "branch"} and isinstance(o["glob"], str)
                       and isinstance(o["branch"], str) and o["branch"] for o in owners)):
        raise RenderRefusal("WORLD_CONTROL_INVALID", f"owners is a list of at most {RULES_MAX} {{glob, branch}}")
    return {"owners": owners, "shared": _globs(doc.get("shared", []), "shared")}


def kind_of(path: str, rules: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """``{type, derived, derived_from, recipe, never}`` for a path: the first matching rule, else the built-in type by
    extension, else ``file``. A path under ``derived/`` is always derived."""
    under = path.startswith(DERIVED)
    for rule in rules:
        if glob_match(rule["glob"], path):
            return {"type": rule["type"], "derived": rule["derived"] or under, "derived_from": rule["derived_from"],
                    "recipe": rule["recipe"],
                    "never": rule["derived"] or under or not rule["merge"] or rule["type"] in NEVER_TYPES}
    lower = path.lower()
    kind = next((name for name, ends in _EXTENSIONS.items() if lower.endswith(ends)), "file")
    return {"type": kind, "derived": under, "derived_from": [], "recipe": None, "never": under or kind != "file"}


def owner_of(path: str, owners: Mapping[str, Any]) -> str | None:
    """The branch that owns ``path`` by the first matching ``owners`` entry; None for an unowned path and for anything
    under ``inbox/`` or ``locks/``."""
    if path.startswith((INBOX, LOCKS)):
        return None
    return next((o["branch"] for o in owners["owners"] if glob_match(o["glob"], path)), None)


def owns(branch: str, owner: str) -> bool:
    """Whether a branch named ``branch`` writes what ``owner`` owns: the same name, a name below it (``s07.layout``
    below ``s07``, a worker's fork ``s07.layout.w3`` below that), or a name the owner's pattern matches."""
    return branch == owner or branch.startswith(owner + ".") or fnmatchcase(branch, owner)


def shared(path: str, owners: Mapping[str, Any]) -> bool:
    """A path changed only with ``if_version``: the two control files and every ``shared`` glob, never ``inbox/``."""
    if path.startswith(INBOX):
        return False
    return path in CONTROL or any(glob_match(g, path) for g in owners["shared"])


def text_of(data: bytes | None) -> str | None:
    """The text of bytes that are UTF-8 with no NUL, at most ``TEXT_MAX_BYTES``; None for anything else."""
    if data is None or len(data) > TEXT_MAX_BYTES or b"\0" in data:
        return None
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return None


def _changes(base: Sequence[str], side: Sequence[str]) -> list[tuple[int, int, int, int]]:
    """The side's hunks against base, ``(b0, b1, s0, s1)``: base lines ``b0:b1`` became side lines ``s0:s1``."""
    matcher = difflib.SequenceMatcher(None, base, side, autojunk=False)
    return [(i1, i2, j1, j2) for tag, i1, i2, j1, j2 in matcher.get_opcodes() if tag != "equal"]


def merge3(base: str, ours: str, theirs: str) -> tuple[str, list[dict[str, list[int]]]]:
    """diff3 by lines: ``(merged, conflicts)``. Hunks of one side land; hunks of both sides whose base ranges overlap
    or touch are one conflict (as git's), unless both sides wrote the same lines. A conflict is written with markers
    (``<<<<<<< ours``, ``||||||| base``, ``=======``, ``>>>>>>> theirs``) and listed as ``{base, ours, theirs}``,
    each ``[first line, last line]`` from 1 (an empty range is ``[n + 1, n]``)."""
    b, o, t = (s.splitlines(keepends=True) for s in (base, ours, theirs))
    tagged = sorted([(h[0], h[1], 0, h) for h in _changes(b, o)] + [(h[0], h[1], 1, h) for h in _changes(b, t)],
                    key=lambda e: (e[0], e[1]))
    out: list[str] = []
    conflicts: list[dict[str, list[int]]] = []
    pos = i = 0
    while i < len(tagged):
        start, end = tagged[i][0], tagged[i][1]
        group = [tagged[i]]
        i += 1
        while i < len(tagged) and tagged[i][0] <= end:
            end = max(end, tagged[i][1])
            group.append(tagged[i])
            i += 1
        segments = []
        for side, lines in ((0, o), (1, t)):
            mine = [h for _, _, s, h in group if s == side]
            if not mine:
                segments.append((None, b[start:end]))
                continue
            first, last = mine[0], mine[-1]
            s0, s1 = first[2] - (first[0] - start), last[3] + (end - last[1])
            segments.append(((s0, s1), lines[s0:s1]))
        out.extend(b[pos:start])
        (o_range, o_lines), (t_range, t_lines) = segments
        if o_range is None or o_lines == t_lines:
            out.extend(t_lines)
        elif t_range is None:
            out.extend(o_lines)
        else:
            conflicts.append({"base": [start + 1, end], "ours": [o_range[0] + 1, o_range[1]],
                              "theirs": [t_range[0] + 1, t_range[1]]})
            out.append("<<<<<<< ours\n")
            out.extend(_ended(o_lines))
            out.append("||||||| base\n")
            out.extend(_ended(b[start:end]))
            out.append("=======\n")
            out.extend(_ended(t_lines))
            out.append(">>>>>>> theirs\n")
        pos = end
    out.extend(b[pos:])
    return "".join(out), conflicts


def _ended(lines: Sequence[str]) -> list[str]:
    """The lines with the last one ended, so a marker never joins a file's unended last line."""
    return [*lines[:-1], lines[-1] if lines[-1].endswith("\n") else lines[-1] + "\n"] if lines else []


def hunks(a: str, b: str, *, context: int = 3) -> list[dict[str, Any]]:
    """Unified hunks from ``a`` to ``b``: ``[{a: [start, count], b: [start, count], lines: [" x", "-y", "+z"]}]``,
    starts from 1."""
    al, bl = a.splitlines(), b.splitlines()
    rows = []
    for group in difflib.SequenceMatcher(None, al, bl, autojunk=False).get_grouped_opcodes(context):
        i1, i2, j1, j2 = group[0][1], group[-1][2], group[0][3], group[-1][4]
        lines: list[str] = []
        for tag, a1, a2, b1, b2 in group:
            if tag == "equal":
                lines.extend(" " + line for line in al[a1:a2])
                continue
            lines.extend("-" + line for line in al[a1:a2])
            lines.extend("+" + line for line in bl[b1:b2])
        rows.append({"a": [i1 + 1, i2 - i1], "b": [j1 + 1, j2 - j1], "lines": lines})
    return rows


def _held(f: Mapping[str, Any] | None) -> dict[str, Any] | None:
    return {"sha256": f["sha256"], "bytes": f["bytes"]} if f is not None else None


def _suggestion(rule: str, kind: Mapping[str, Any]) -> tuple[str, list[str]]:
    """What a merge session may do with a conflict of this rule, in words, and the choices that fit it."""
    if rule == "rebuild":
        recipe = f" with {kind['recipe']}" if kind.get("recipe") else ""
        return (f"derived from sources that changed: rebuild it from the merged sources{recipe}; never copy it from a "
                "parent", ["recompute", "regenerate", "escalate"])
    if rule == "diff3":
        return ("overlapping lines changed on both sides: keep both intents (take_both in a stated order), or take one "
                "side and state what the other wanted; never keep both hunks just to clear the markers",
                ["take_ours", "take_theirs", "take_both", "recompute", "escalate"])
    if rule == "typed":
        return ("units (channels and frame spans, notes, fields of panels, cues or clips, XML elements and attributes, "
                "Ink knots and stitches, pins) changed differently on both sides: the file holds ours at each unit in "
                "keys, with base, ours and theirs beside it (and a pin's own suggestion); settle each unit by intent "
                "and write the file", ["take_ours", "take_theirs", "take_both", "recompute", "escalate"])
    if rule == "delete_modify":
        return ("one side deleted the file the other changed: take_ours or take_theirs, stating what the dropped side "
                "wanted", ["take_ours", "take_theirs", "escalate"])
    if kind["type"] in ("image", "video", "audio"):
        return ("generated media: take_ours, take_theirs or regenerate from merged prompts and references; never blend "
                "pixels or audio", ["take_ours", "take_theirs", "regenerate", "escalate"])
    if kind["type"] in ("blender", "bake"):
        return ("never splice it: merge the scripts and cards that build it, then rebuild it (recompute)",
                ["take_ours", "take_theirs", "recompute", "escalate"])
    return ("bytes that do not merge: take_ours or take_theirs, or rebuild it from merged sources",
            ["take_ours", "take_theirs", "recompute", "escalate"])


@dataclass
class Plan:
    """A merge's result before it is stored: ``files`` by path (``{path, sha256, bytes}``, or ``{path, content}`` for
    bytes made here), the ``conflicts`` (records without their number) and what each side gave (``taken``)."""
    files: dict[str, dict[str, Any]] = field(default_factory=dict)
    conflicts: list[dict[str, Any]] = field(default_factory=list)
    taken: dict[str, list[str]] = field(default_factory=lambda: {"ours": [], "theirs": [], "same": [], "merged": []})


def plan(base: Sequence[Mapping[str, Any]], ours: Sequence[Mapping[str, Any]], theirs: Sequence[Mapping[str, Any]],
         rules: Sequence[Mapping[str, Any]], read: Callable[[str], bytes | None]) -> Plan:
    """The file-level three-way merge of three file lists (module docstring). ``read(sha256)`` answers held bytes,
    asked only for text changed on both sides."""
    B, O, T = ({f["path"]: f for f in files} for files in (base, ours, theirs))
    sha = lambda files, p: files[p]["sha256"] if p in files else None  # noqa: E731
    changed_o = {p for p in B.keys() | O.keys() if sha(B, p) != sha(O, p)}
    changed_t = {p for p in B.keys() | T.keys() if sha(B, p) != sha(T, p)}
    kinds = {p: kind_of(p, rules) for p in B.keys() | O.keys() | T.keys()}
    result = Plan()

    def keep(files: Mapping[str, Any], p: str) -> None:
        if p in files:
            result.files[p] = {"path": p, "sha256": files[p]["sha256"], "bytes": files[p]["bytes"]}
        else:
            result.files.pop(p, None)

    def conflict(p: str, rule: str, keys: Sequence[Mapping[str, Any]] = ()) -> None:
        said, choices = _suggestion(rule, kinds[p])
        result.conflicts.append({"kind": CONFLICT_KIND, "path": p, "type": kinds[p]["type"],
                                 "derived": kinds[p]["derived"], "recipe": kinds[p]["recipe"],
                                 "base": _held(B.get(p)), "ours": _held(O.get(p)), "theirs": _held(T.get(p)),
                                 "keys": list(keys), "rule": rule, "suggestion": said, "choices": choices})

    def sources_changed(p: str, changed: set[str]) -> bool:
        globs = kinds[p]["derived_from"]
        return any(not kinds[q]["derived"] and (not globs or any(glob_match(g, q) for g in globs)) for q in changed)

    for p in sorted(B.keys() | O.keys() | T.keys()):
        b, o, t, kind = sha(B, p), sha(O, p), sha(T, p), kinds[p]
        keep(B, p)
        if kind["derived"] and ((o != b and t != b and o != t)
                                or (o != b and t == b and sources_changed(p, changed_t))
                                or (t != b and o == b and sources_changed(p, changed_o))):
            result.files.pop(p, None)   # absent until rebuilt from the merged sources
            conflict(p, "rebuild")
            continue
        if o == t:
            keep(O, p)
            if o != b:
                result.taken["same"].append(p)
        elif o == b:
            keep(T, p)
            result.taken["theirs"].append(p)
        elif t == b:
            keep(O, p)
            result.taken["ours"].append(p)
        elif kind["never"]:
            conflict(p, "never_merge")
        elif o is None or t is None:
            conflict(p, "delete_modify")
        else:
            if kind["type"] in worldtypes.TYPES:
                typed = worldtypes.merge3(kind["type"], read(b) if b is not None else None, read(o), read(t))
                if typed is not None:
                    data, clashes = typed
                    result.files[p] = {"path": p, "content": data}
                    if clashes:
                        conflict(p, "typed", clashes)
                    else:
                        result.taken["merged"].append(p)
                    continue
            texts = [text_of(read(s)) if s is not None else "" for s in (b, o, t)]
            if any(text is None for text in texts):
                conflict(p, "never_merge")
                continue
            merged, clashes = merge3(*texts)
            data = merged.encode("utf-8")
            result.files[p] = {"path": p, "content": data}
            if clashes:
                conflict(p, "diff3", clashes)
            else:
                result.taken["merged"].append(p)
    return result
