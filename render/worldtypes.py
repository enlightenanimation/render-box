"""Typed diff and three-way merge drivers for the small keyed text files a film is written in: pure functions over
bytes. ``worldmerge`` calls them for a path ``world.types.json`` gives one of ``TYPES``; anything else stays a line
merge.

Line diff3 conflicts when two sessions touch neighbouring lines, which in a curve file or a JSON document are often
different channels, notes or panels. These drivers merge by the unit a person edits (part 6 section 9 of the Render
Box map), so edits to different units always merge, and a true clash, the same unit changed differently on both
sides, is listed with both sides. The merged file then holds ours at each clashing unit; the conflict record holds
base, ours and theirs, and a merge session settles each unit.

- ``curves``: JSON lines ``{bone?, ch, f, v, interp?}`` (``.curves.jsonl``; face channels are ARKit-52 names, frames
  are integers at the timeline's rate, local to the clip that places the file). A key is ``(bone, ch, f)``. Per
  channel, the keys each side changed are taken; when both sides changed keys of one channel and the frame spans they
  changed overlap (and the changes differ), the channel is one clash.
- ``json`` (also ``cue``, ``panels``, ``timeline``): a JSON document merged by object key and by list item, a list of
  objects with unique ``id`` keyed by it (a list of ``{cc, t}`` objects by ``cc`` and ``t``); a field changed on one
  side is taken, on both sides differently it is a clash at its path (``/lanes/cam/clips/c2/end``). Any other list,
  and any scalar, is one unit. A ``timeline`` also clashes when the merged file overlaps two clips on an exclusive lane
  that neither side overlapped.
- ``midi_region`` (``studio.midi_region.v1``, one region a file, ``music/regions/<id>.region.json``): the ``json``
  merge, whose ``notes``, ``cc`` and ``bend`` are objects keyed by stable ids, so each note and lane merges by itself;
  and new notes from both sides in one bar (``start_beat`` + a note's ``start``, quarter-note beats as numbers or
  ``"a/b"`` strings, ``beats_per_bar`` default 4) clash: harmony is not additive. The tempo, meter and key map is its
  own one-owner file, typed ``merge: false``, so two changes to it always conflict.

Public API: ``TYPES``, ``ARKIT52``, ``CURVE_INTERP``, ``CLASH_VALUE_MAX``, ``curve_rows``, ``timeline_overlaps``,
``merge3``, ``diff``.
"""
from __future__ import annotations

import hashlib
import json
import math
from fractions import Fraction
from typing import Any, Mapping, Sequence

#: The types this module merges, as ``world.types.json`` names them.
TYPES = ("curves", "json", "cue", "panels", "timeline", "midi_region")
#: The 52 ARKit blendshape names, the channels of a face curve file.
ARKIT52 = frozenset((
    "eyeBlinkLeft", "eyeLookDownLeft", "eyeLookInLeft", "eyeLookOutLeft", "eyeLookUpLeft", "eyeSquintLeft",
    "eyeWideLeft", "eyeBlinkRight", "eyeLookDownRight", "eyeLookInRight", "eyeLookOutRight", "eyeLookUpRight",
    "eyeSquintRight", "eyeWideRight", "jawForward", "jawLeft", "jawRight", "jawOpen", "mouthClose", "mouthFunnel",
    "mouthPucker", "mouthLeft", "mouthRight", "mouthSmileLeft", "mouthSmileRight", "mouthFrownLeft", "mouthFrownRight",
    "mouthDimpleLeft", "mouthDimpleRight", "mouthStretchLeft", "mouthStretchRight", "mouthRollLower", "mouthRollUpper",
    "mouthShrugLower", "mouthShrugUpper", "mouthPressLeft", "mouthPressRight", "mouthLowerDownLeft",
    "mouthLowerDownRight", "mouthUpperUpLeft", "mouthUpperUpRight", "browDownLeft", "browDownRight", "browInnerUp",
    "browOuterUpLeft", "browOuterUpRight", "cheekPuff", "cheekSquintLeft", "cheekSquintRight", "noseSneerLeft",
    "noseSneerRight", "tongueOut"))
CURVE_INTERP = ("constant", "linear", "bezier")
#: A clash value larger than this, as JSON, is recorded by its hash and size instead.
CLASH_VALUE_MAX = 4096
_MISSING = object()


def _text(data: bytes | None) -> str | None:
    try:
        return data.decode("utf-8") if data is not None else None
    except UnicodeDecodeError:
        return None


def curve_rows(data: bytes | None) -> list[dict[str, Any]] | None:
    """The rows of a curve file, or None when any line is not ``{bone?: str, ch: str, f: int, v: number,
    interp?: str}`` or a key ``(bone, ch, f)`` repeats. Blank lines are skipped."""
    text = _text(data)
    if text is None:
        return None
    rows, seen = [], set()
    for line in text.splitlines():
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except ValueError:
            return None
        if (not isinstance(row, dict) or not isinstance(row.get("ch"), str)
                or not isinstance(row.get("f"), int) or isinstance(row.get("f"), bool)
                or not isinstance(row.get("v"), (int, float)) or isinstance(row.get("v"), bool)
                or not isinstance(row.get("bone", ""), str) or not isinstance(row.get("interp", "linear"), str)):
            return None
        key = _curve_key(row)
        if key in seen:
            return None
        seen.add(key)
        rows.append(row)
    return rows


def _curve_key(row: Mapping[str, Any]) -> tuple[str, str, int]:
    return row.get("bone", ""), row["ch"], row["f"]


def _curve_bytes(rows: Sequence[Mapping[str, Any]]) -> bytes:
    ordered = sorted(rows, key=_curve_key)
    return "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in ordered).encode("utf-8")


def _bounded(value: Any) -> Any:
    """A clash value as recorded: itself, or ``{truncated, sha256, bytes}`` when its JSON is large."""
    if value is _MISSING:
        return None
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True).encode("utf-8")
    if len(raw) <= CLASH_VALUE_MAX:
        return value
    return {"truncated": True, "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)}


def _merge_curves(b: bytes | None, o: bytes, t: bytes) -> tuple[bytes, list[dict[str, Any]]] | None:
    rows = [curve_rows(x) if x is not None else [] for x in (b, o, t)]
    if any(r is None for r in rows):
        return None
    B, O, T = ({_curve_key(r): r for r in side} for side in rows)
    co = {k for k in B.keys() | O.keys() if B.get(k) != O.get(k)}
    ct = {k for k in B.keys() | T.keys() if B.get(k) != T.get(k)}
    channels = {k[:2] for k in B.keys() | O.keys() | T.keys()}
    out: dict[tuple[str, str, int], dict[str, Any]] = {}
    clashes = []
    for chan in sorted(channels):
        so, st = {k for k in co if k[:2] == chan}, {k for k in ct if k[:2] == chan}
        keys = {k for k in B.keys() | O.keys() | T.keys() if k[:2] == chan}
        span = lambda ks: [min(k[2] for k in ks), max(k[2] for k in ks)]  # noqa: E731
        if so and st and any(O.get(k) != T.get(k) for k in so | st):
            (o0, o1), (t0, t1) = span(so), span(st)
            if o0 <= t1 and t0 <= o1:
                lo, hi = min(o0, t0), max(o1, t1)
                pick = lambda side: [side[k] for k in sorted(side) if k[:2] == chan and lo <= k[2] <= hi]  # noqa: E731
                clashes.append({"unit": {"bone": chan[0], "ch": chan[1]} if chan[0] else {"ch": chan[1]},
                                "frames": {"ours": [o0, o1], "theirs": [t0, t1]},
                                "base": _bounded(pick(B)), "ours": _bounded(pick(O)), "theirs": _bounded(pick(T))})
                out.update({k: O[k] for k in keys if k in O})
                continue
        for k in keys:
            row = O.get(k) if k in co else T.get(k) if k in ct else B.get(k)
            if row is not None:
                out[k] = row
    return _curve_bytes(list(out.values())), clashes


def _item_key(item: Any) -> Any:
    if isinstance(item, dict):
        if isinstance(item.get("id"), (str, int)) and not isinstance(item.get("id"), bool):
            return str(item["id"])
        if "id" not in item and isinstance(item.get("cc"), int) and isinstance(item.get("t"), (int, float, str)):
            return f"cc{item['cc']}@{item['t']}"
    return None


def _keyed(value: Any) -> dict[str, Any] | None:
    """A list of objects with unique keys as ``{key: item}`` in order; None for any other value."""
    if not isinstance(value, list):
        return None
    keys = [_item_key(item) for item in value]
    if any(k is None for k in keys) or len(set(keys)) != len(keys):
        return None
    return dict(zip(keys, value))


def _order(o: Sequence[str], t: Sequence[str], keep: set[str]) -> list[str]:
    """Ours' order, with each key only theirs holds placed after the key before it in theirs, and after anything only
    ours added there."""
    out, theirs = [k for k in o if k in keep], set(t)
    for i, k in enumerate(t):
        if k in keep and k not in out:
            prev = next((p for p in reversed(t[:i]) if p in out), None)
            at = out.index(prev) + 1 if prev is not None else 0
            while at < len(out) and out[at] not in theirs:
                at += 1
            out.insert(at, k)
    out.extend(k for k in keep if k not in out)
    return out


def _merge_value(b: Any, o: Any, t: Any, path: str, clashes: list[dict[str, Any]]) -> Any:
    if o == t:
        return o
    if o == b:
        return t
    if t == b:
        return o
    empty_base = b is _MISSING
    if all(isinstance(x, dict) for x in (o, t)) and (empty_base or isinstance(b, dict)):
        bd = {} if empty_base else b
        out = {}
        for k in _order(list(o), list(t), set(o) | set(t)):
            merged = _merge_value(bd.get(k, _MISSING), o.get(k, _MISSING), t.get(k, _MISSING), f"{path}/{k}",
                                  clashes)
            if merged is not _MISSING:
                out[k] = merged
        return out
    ko, kt = _keyed(o), _keyed(t)
    kb = {} if empty_base else _keyed(b)
    if ko is not None and kt is not None and kb is not None:
        out_items = {}
        for k in set(ko) | set(kt) | set(kb):
            merged = _merge_value(kb.get(k, _MISSING), ko.get(k, _MISSING), kt.get(k, _MISSING), f"{path}/{k}",
                                  clashes)
            if merged is not _MISSING:
                out_items[k] = merged
        return [out_items[k] for k in _order(list(ko), list(kt), set(out_items))]
    clashes.append({"unit": path or "/", "base": _bounded(b), "ours": _bounded(o), "theirs": _bounded(t)})
    return o


def timeline_overlaps(doc: Any) -> set[tuple[str, str, str]]:
    """``(lane, clip, clip)`` for every pair of clips that overlap in time on an exclusive lane of a timeline document
    (``studio.timeline.v1``); clips without integer ``start`` < ``end`` are left to the schema check."""
    found = set()
    lanes = doc.get("lanes") if isinstance(doc, dict) else None
    for lane in lanes if isinstance(lanes, list) else ():
        if not isinstance(lane, dict) or not lane.get("exclusive", lane.get("kind") in ("voice", "camera")):
            continue
        clips = sorted((c for c in lane.get("clips") or () if isinstance(c, dict)
                        and _frame(c.get("start")) and _frame(c.get("end")) and c["start"] < c["end"]),
                       key=lambda c: (c["start"], c["end"]))
        for i, a in enumerate(clips):
            for c in clips[i + 1:]:
                if c["start"] >= a["end"]:
                    break
                found.add((str(lane.get("id")), str(a.get("id")), str(c.get("id"))))
    return found


def _frame(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _beat(value: Any) -> Fraction | None:
    """A beat position: a number or an ``"a/b"`` string."""
    try:
        if isinstance(value, bool):
            return None
        if isinstance(value, (int, float)) and math.isfinite(value):
            return Fraction(value).limit_denominator(1 << 16)
        if isinstance(value, str):
            return Fraction(value)
    except (ValueError, ZeroDivisionError):
        return None
    return None


def _new_note_bars(base: Any, side: Any) -> dict[int, list[str]]:
    """``bar -> [note id]`` for the notes ``side`` added to ``base`` in a ``studio.midi_region.v1`` region: a note at
    beat ``start_beat + start``, bars of ``beats_per_bar`` (default 4) quarter-note beats."""
    def notes(doc: Any) -> dict[str, int]:
        if not isinstance(doc, dict) or not isinstance(doc.get("notes"), dict):
            return {}
        per_bar = doc.get("beats_per_bar", 4)
        per_bar = per_bar if isinstance(per_bar, int) and not isinstance(per_bar, bool) and per_bar > 0 else 4
        origin = _beat(doc.get("start_beat", 0)) or Fraction(0)
        out = {}
        for note_id, note in doc["notes"].items():
            at = _beat(note.get("start")) if isinstance(note, dict) else None
            if at is not None:
                out[note_id] = math.floor((origin + at) / per_bar)
        return out
    before, bars = notes(base), {}
    for note_id, bar in notes(side).items():
        if note_id not in before:
            bars.setdefault(bar, []).append(note_id)
    return bars


def _merge_json(kind: str, b: bytes | None, o: bytes, t: bytes) -> tuple[bytes, list[dict[str, Any]]] | None:
    docs = []
    for data in (b, o, t):
        text = _text(data) if data is not None else ""
        if text is None:
            return None
        try:
            docs.append(json.loads(text) if data is not None else _MISSING)
        except ValueError:
            return None
    bd, od, td = docs
    clashes: list[dict[str, Any]] = []
    if kind == "midi_region" and all(isinstance(d, dict) for d in (od, td)):
        base = bd if isinstance(bd, dict) else {}
        ours_bars, theirs_bars = _new_note_bars(base, od), _new_note_bars(base, td)
        for bar in sorted(ours_bars.keys() & theirs_bars.keys()):
            clashes.append({"unit": f"/notes/bar/{bar}", "rule": "new_notes_both_sides", "ours": ours_bars[bar],
                            "theirs": theirs_bars[bar]})
    merged = _merge_value(bd, od, td, "", clashes)
    if kind == "timeline":
        fresh = timeline_overlaps(merged) - timeline_overlaps(od) - timeline_overlaps(td)
        clashes.extend({"unit": f"/lanes/{lane}", "rule": "overlap", "clips": [a, c]} for lane, a, c in sorted(fresh))
    seen, unique = set(), []
    for clash in clashes:
        if clash["unit"] not in seen:
            seen.add(clash["unit"])
            unique.append(clash)
    return (json.dumps(merged, ensure_ascii=False, indent=2) + "\n").encode("utf-8"), unique


def merge3(kind: str, base: bytes | None, ours: bytes, theirs: bytes) -> tuple[bytes, list[dict[str, Any]]] | None:
    """``(merged bytes, clashes)`` for a file of type ``kind`` (one of ``TYPES``) changed on both sides; ``base`` is
    None for a file both sides added. None when a side does not parse as that type: the caller merges by lines."""
    if kind == "curves":
        return _merge_curves(base, ours, theirs)
    if kind in TYPES:
        return _merge_json(kind, base, ours, theirs)
    return None


def _leaves(a: Any, b: Any, path: str, out: list[dict[str, Any]], limit: int) -> None:
    if len(out) >= limit or a == b:
        return
    if isinstance(a, dict) and isinstance(b, dict):
        for k in _order(list(a), list(b), set(a) | set(b)):
            _leaves(a.get(k, _MISSING), b.get(k, _MISSING), f"{path}/{k}", out, limit)
        return
    ka, kb = _keyed(a), _keyed(b)
    if ka is not None and kb is not None:
        for k in _order(list(ka), list(kb), set(ka) | set(kb)):
            _leaves(ka.get(k, _MISSING), kb.get(k, _MISSING), f"{path}/{k}", out, limit)
        return
    op = "add" if a is _MISSING else "remove" if b is _MISSING else "change"
    row: dict[str, Any] = {"unit": path or "/", "op": op}
    if a is not _MISSING:
        row["a"] = _bounded(a)
    if b is not _MISSING:
        row["b"] = _bounded(b)
    out.append(row)


def diff(kind: str, a: bytes, b: bytes, *, limit: int = 4000) -> list[dict[str, Any]] | None:
    """The units that differ between two files of type ``kind``: ``[{unit, op: add|remove|change, a?, b?}]``, at most
    ``limit``; a curve unit is ``{bone?, ch, f}``. None when either side does not parse as that type."""
    out: list[dict[str, Any]] = []
    if kind == "curves":
        rows = [curve_rows(x) for x in (a, b)]
        if rows[0] is None or rows[1] is None:
            return None
        A, B = ({_curve_key(r): r for r in side} for side in rows)
        for k in sorted(A.keys() | B.keys()):
            if A.get(k) == B.get(k):
                continue
            if len(out) >= limit:
                break
            unit = {"bone": k[0], "ch": k[1], "f": k[2]} if k[0] else {"ch": k[1], "f": k[2]}
            row: dict[str, Any] = {"unit": unit, "op": "add" if k not in A else "remove" if k not in B else "change"}
            if k in A:
                row["a"] = A[k]
            if k in B:
                row["b"] = B[k]
            out.append(row)
        return out
    if kind not in TYPES:
        return None
    try:
        da, db = (json.loads(_text(x) or "\0") for x in (a, b))
    except ValueError:
        return None
    _leaves(da, db, "", out, limit)
    return out

