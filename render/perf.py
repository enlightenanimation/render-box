"""One performance timeline and the cheap checks on it (``perf_check``): pure functions over a timeline document and a
reader of the world's files. No render, no machine; each lane costs milliseconds of CPU, so the checks can run on
every merge.

**The timeline** (``studio.timeline.v1``, ``perf/<shot>/timeline.json``) is the one clock of a shot. Face, body,
voice, cues and cameras are lanes on it, every time an integer frame at ``fps``::

    {"kind": "studio.timeline.v1", "fps": 24, "frames": 240,
     "tolerance": {"sync_frames": 1, "line_frames": 1},
     "limits": {"<bone>.<ch>": [low, high]},
     "lanes": [{"id": "cam", "kind": "camera", "clips": [{"id": "c1", "start": 0, "end": 120, "src": "camera/s1a.json"}]},
               {"id": "mara.voice", "kind": "voice", "character": "mara",
                "clips": [{"id": "l001", "start": 12, "end": 60, "src": "voice/mara/l001.wav"}]},
               {"id": "mara.lipsync", "kind": "face", "character": "mara", "layer": "lipsync",
                "clips": [{"id": "ls1", "start": 12, "end": 60, "src": "perf/mara/face/lipsync.curves.jsonl",
                           "sync": "l001", "derived_from": {"path": "voice/mara/l001.wav", "sha256": "..."}}]}]}

A lane's ``kind`` is one of ``LANE_KINDS``; its order in ``lanes`` is the layer order. A clip covers frames
``start`` (inclusive) to ``end`` (exclusive) inside ``[0, frames]`` and places ``src``, a path of the same world
version; ``offset`` (default 0) is the source frame at ``start``, so a curve key at frame ``f`` of its file plays at
timeline frame ``start + f - offset``. ``sync`` names a clip of another lane this one must start and end with (a
lip-sync layer and its line); ``derived_from`` names the source a derived layer was built from, by hash. A lane is
``exclusive`` (no two clips overlap) by default for ``voice`` and ``camera``, and ``contiguous`` (no frame of the
shot uncovered) by default for ``camera``. Other keys are kept and ignored.

**The lanes of the check** (``LANES``), each giving ``{checked, failed}`` and named failures:

- ``schema``: the timeline parses as above; every ``src`` is held; each ``derived_from`` hash is the source's current
  hash (``DERIVED_STALE`` otherwise: rebuild the layer).
- ``sync``: a clip with ``sync`` starts and ends within ``tolerance.sync_frames`` (default 1) of its target.
- ``gaps_overlaps``: no two clips of an exclusive lane overlap; a contiguous lane covers every frame.
- ``curves``: every ``.curves.jsonl`` a face or body clip places parses, has no repeated key, holds finite values,
  face channels are ARKit-52 names with values in [0, 1] on a lane whose ``op`` is ``set`` (the default) and in
  [-1, 1] on an ``add`` lane (deltas; the composite is clamped), body values within ``limits`` where declared, and
  every key falls inside its clip.
- ``line_length``: every voice clip's length matches its WAV within ``tolerance.line_frames`` (default 1). Another
  audio format is ``LINE_NOT_MEASURED``, a failure: an unmeasured check never passes.

``score`` is the mean over the lanes that checked anything of the share of their items that passed, and ``pass`` is
true only with no failure. A file over ``READ_MAX_BYTES``, or reads past ``READ_TOTAL_BYTES``, are
``PERF_READ_LIMIT`` failures, never skipped.

Public API: ``KIND``, ``TIMELINE_KIND``, ``LANE_KINDS``, ``LANES``, ``READ_MAX_BYTES``, ``READ_TOTAL_BYTES``,
``FAILURES_MAX``, ``check``.
"""
from __future__ import annotations

import json
import math
import struct
from typing import Any, Callable, Mapping

from .worldtypes import ARKIT52, CURVE_INTERP, curve_rows, timeline_overlaps

KIND = "render.perf_check.v1"
TIMELINE_KIND = "studio.timeline.v1"
LANE_KINDS = ("face", "body", "voice", "cue", "camera", "music", "light")
LANES = ("schema", "sync", "gaps_overlaps", "curves", "line_length")
READ_MAX_BYTES = 32 * 1024 * 1024
READ_TOTAL_BYTES = 256 * 1024 * 1024
FAILURES_MAX = 200
TIMELINE_MAX_BYTES = 1024 * 1024


def _int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


class _Report:
    def __init__(self) -> None:
        self.lanes = {name: {"checked": 0, "failed": 0} for name in LANES}
        self.failures: list[dict[str, Any]] = []
        self.more = 0

    def item(self, lane: str, failures: list[dict[str, Any]]) -> None:
        """One checked item of ``lane``, failed when ``failures`` is not empty."""
        self.lanes[lane]["checked"] += 1
        if failures:
            self.lanes[lane]["failed"] += 1
        for failure in failures:
            if len(self.failures) < FAILURES_MAX:
                self.failures.append({"lane": lane, **failure})
            else:
                self.more += 1

    def answer(self) -> dict[str, Any]:
        shares = [1 - lane["failed"] / lane["checked"] for lane in self.lanes.values() if lane["checked"]]
        return {"score": round(sum(shares) / len(shares), 4) if shares else 0.0,
                "pass": not self.failures and not self.more and bool(shares),
                "lanes": self.lanes, "failures": self.failures, "more": self.more}


def check(timeline_path: str, read: Callable[[str], bytes | None], sha_of: Callable[[str], str | None],
          size_of: Callable[[str], int | None]) -> dict[str, Any]:
    """``{score, pass, lanes, failures, more}`` for the timeline at ``timeline_path`` (module docstring).
    ``read(path)`` answers a file's bytes, ``sha_of(path)`` and ``size_of(path)`` its hash and size, each None for a
    path the version does not hold."""
    report = _Report()
    budget = [READ_TOTAL_BYTES]

    def load(path: str) -> tuple[bytes | None, dict[str, Any] | None]:
        size = size_of(path)
        if size is None:
            return None, {"code": "SRC_MISSING", "path": path, "detail": "the version holds no such file"}
        if size > READ_MAX_BYTES or size > budget[0]:
            return None, {"code": "PERF_READ_LIMIT", "path": path,
                          "detail": f"{size} bytes is past the check's read limit"}
        budget[0] -= size
        return read(path), None

    size = size_of(timeline_path)
    raw = read(timeline_path) if size is not None and size <= TIMELINE_MAX_BYTES else None
    try:
        doc = json.loads(raw) if raw is not None else None
    except ValueError:
        doc = None
    failures = _schema(doc, timeline_path, size)
    report.item("schema", failures)
    if failures:
        return report.answer()
    fps, frames = doc["fps"], doc["frames"]
    tolerance = doc.get("tolerance") if isinstance(doc.get("tolerance"), dict) else {}
    sync_frames = tolerance.get("sync_frames", 1)
    line_frames = tolerance.get("line_frames", 1)
    limits = doc.get("limits") if isinstance(doc.get("limits"), dict) else {}
    clips = {c["id"]: (lane, c) for lane in doc["lanes"] for c in lane["clips"]}

    for clip_id, (lane, clip) in clips.items():
        found = []
        if clip.get("src") is not None and size_of(clip["src"]) is None:
            found.append({"code": "SRC_MISSING", "clip": clip_id, "path": clip["src"],
                          "detail": "the version holds no such file"})
        source = clip.get("derived_from")
        if isinstance(source, dict):
            now = sha_of(source.get("path")) if isinstance(source.get("path"), str) else None
            if now is None:
                found.append({"code": "SRC_MISSING", "clip": clip_id, "path": source.get("path"),
                              "detail": "derived_from names a file the version does not hold"})
            elif now != source.get("sha256"):
                found.append({"code": "DERIVED_STALE", "clip": clip_id, "path": source["path"],
                              "detail": "the source changed since this layer was built: rebuild it"})
        report.item("schema", found)

    for clip_id, (lane, clip) in clips.items():
        target = clip.get("sync")
        if target is None:
            continue
        if target not in clips or clips[target][0] is lane:
            report.item("sync", [{"code": "SYNC_TARGET_MISSING", "clip": clip_id,
                                  "detail": f"sync names {str(target)[:64]}, no clip of another lane"}])
            continue
        other = clips[target][1]
        drift = max(abs(clip["start"] - other["start"]), abs(clip["end"] - other["end"]))
        report.item("sync", [] if drift <= sync_frames else [
            {"code": "SYNC_DRIFT", "clip": clip_id, "drift_frames": drift,
             "detail": f"{drift} frames from {target} (tolerance {sync_frames})"}])

    overlaps = timeline_overlaps(doc)
    for lane in doc["lanes"]:
        exclusive = lane.get("exclusive", lane["kind"] in ("voice", "camera"))
        contiguous = lane.get("contiguous", lane["kind"] == "camera")
        if not exclusive and not contiguous:
            continue
        found = [{"code": "OVERLAP", "lane_id": lane["id"], "clips": [a, c],
                  "detail": f"{a} and {c} overlap on an exclusive lane"}
                 for lane_id, a, c in sorted(overlaps) if lane_id == str(lane["id"])]
        if contiguous:
            at = 0
            for clip in sorted(lane["clips"], key=lambda c: (c["start"], c["end"])):
                if clip["start"] > at:
                    found.append({"code": "GAP", "lane_id": lane["id"], "frames": [at, clip["start"]],
                                  "detail": f"frames {at} to {clip['start']} are uncovered"})
                at = max(at, clip["end"])
            if at < frames:
                found.append({"code": "GAP", "lane_id": lane["id"], "frames": [at, frames],
                              "detail": f"frames {at} to {frames} are uncovered"})
        report.item("gaps_overlaps", found)

    for clip_id, (lane, clip) in clips.items():
        src = clip.get("src")
        if lane["kind"] not in ("face", "body") or not isinstance(src, str) or not src.endswith(".curves.jsonl"):
            continue
        if size_of(src) is None:
            continue    # SRC_MISSING already
        data, refused = load(src)
        report.item("curves", [{**refused, "clip": clip_id}] if refused else
                    _curves(clip_id, clip, lane["kind"], lane.get("op", "set"), data, limits))

    for clip_id, (lane, clip) in clips.items():
        src = clip.get("src")
        if lane["kind"] != "voice" or not isinstance(src, str) or size_of(src) is None:
            continue
        length_s = (clip["end"] - clip["start"]) / fps
        if not src.lower().endswith(".wav"):
            report.item("line_length", [{"code": "LINE_NOT_MEASURED", "clip": clip_id, "path": src,
                                         "detail": "only a WAV's length is measured here"}])
            continue
        data, refused = load(src)
        if refused:
            report.item("line_length", [{**refused, "clip": clip_id}])
            continue
        audio_s = _wav_seconds(data)
        if audio_s is None:
            report.item("line_length", [{"code": "LINE_NOT_MEASURED", "clip": clip_id, "path": src,
                                         "detail": "the WAV header does not read"}])
            continue
        off = abs(audio_s - length_s) * fps
        report.item("line_length", [] if off <= line_frames + 1e-6 else [
            {"code": "LINE_LENGTH_MISMATCH", "clip": clip_id, "path": src, "audio_s": round(audio_s, 4),
             "clip_s": round(length_s, 4), "detail": f"the clip is {off:.2f} frames off its audio"}])
    return report.answer()


def _schema(doc: Any, path: str, size: int | None) -> list[dict[str, Any]]:
    """The timeline's own failures; ``TIMELINE_INVALID`` stops the check."""
    def invalid(detail: str) -> list[dict[str, Any]]:
        return [{"code": "TIMELINE_INVALID", "path": path, "detail": detail}]
    if size is None:
        return [{"code": "SRC_MISSING", "path": path, "detail": "the version holds no timeline there"}]
    if size > TIMELINE_MAX_BYTES:
        return invalid(f"a timeline is at most {TIMELINE_MAX_BYTES} bytes")
    if not isinstance(doc, dict) or doc.get("kind") != TIMELINE_KIND:
        return invalid(f"a timeline is a JSON object of kind {TIMELINE_KIND}")
    fps, frames, lanes = doc.get("fps"), doc.get("frames"), doc.get("lanes")
    if not _number(fps) or not math.isfinite(fps) or fps <= 0 or not _int(frames) or frames <= 0:
        return invalid("fps is a positive number and frames a positive integer")
    if not isinstance(lanes, list) or not lanes:
        return invalid("lanes is a list of {id, kind, clips}")
    tolerance = doc.get("tolerance", {})
    if not isinstance(tolerance, dict) or not all(_number(v) and v >= 0 for v in tolerance.values()):
        return invalid("tolerance is {sync_frames?, line_frames?}, each a number at least 0")
    limits = doc.get("limits", {})
    if not isinstance(limits, dict) or not all(isinstance(v, list) and len(v) == 2 and all(map(_number, v))
                                               and v[0] <= v[1] for v in limits.values()):
        return invalid("limits is {\"<bone>.<ch>\": [low, high]}")
    lane_ids, clip_ids = set(), set()
    for lane in lanes:
        if (not isinstance(lane, dict) or not isinstance(lane.get("id"), str) or lane["id"] in lane_ids
                or lane.get("kind") not in LANE_KINDS or not isinstance(lane.get("clips"), list)):
            return invalid(f"each lane is {{id (unique), kind: {'|'.join(LANE_KINDS)}, clips: [...]}}")
        lane_ids.add(lane["id"])
        if lane.get("op", "set") not in ("set", "add"):
            return invalid(f"lane {lane['id']}: op is set or add")
        for flag in ("exclusive", "contiguous"):
            if not isinstance(lane.get(flag, False), bool):
                return invalid(f"lane {lane['id']}: {flag} is true or false")
        for clip in lane["clips"]:
            if (not isinstance(clip, dict) or not isinstance(clip.get("id"), str) or clip["id"] in clip_ids
                    or not _int(clip.get("start")) or not _int(clip.get("end"))
                    or not 0 <= clip["start"] < clip["end"] <= frames
                    or not isinstance(clip.get("src", ""), str) or not _int(clip.get("offset", 0))
                    or not isinstance(clip.get("sync", ""), str)
                    or not isinstance(clip.get("derived_from", {}), dict)):
                return invalid(f"lane {lane['id']}: each clip is {{id (unique), start, end (0 <= start < end <= "
                               "frames), src?, offset?, sync?, derived_from?: {path, sha256}}")
            clip_ids.add(clip["id"])
    return []


def _curves(clip_id: str, clip: Mapping[str, Any], kind: str, op: str, data: bytes | None,
            limits: Mapping[str, Any]) -> list[dict[str, Any]]:
    src = clip["src"]
    rows = curve_rows(data)
    if rows is None:
        return [{"code": "CURVE_INVALID", "clip": clip_id, "path": src,
                 "detail": "each line is {bone?, ch, f: integer, v: number, interp?} with no key twice"}]
    found: list[dict[str, Any]] = []
    span = clip["end"] - clip["start"]
    offset = clip.get("offset", 0)
    low = -1 if op == "add" else 0
    bad: dict[str, list[Any]] = {}
    for row in rows:
        name = f"{row['bone']}.{row['ch']}" if row.get("bone") else row["ch"]
        v, local = row["v"], row["f"] - offset
        if not math.isfinite(v):
            bad.setdefault("CURVE_NOT_FINITE", []).append(name)
        elif kind == "face" and row["ch"] not in ARKIT52:
            bad.setdefault("CURVE_UNKNOWN_CHANNEL", []).append(name)
        elif kind == "face" and not low <= v <= 1:
            bad.setdefault("CURVE_OUT_OF_RANGE", []).append(name)
        elif kind == "body" and name in limits and not limits[name][0] <= v <= limits[name][1]:
            bad.setdefault("CURVE_OUT_OF_RANGE", []).append(name)
        if not 0 <= local < span:
            bad.setdefault("CURVE_OUTSIDE_CLIP", []).append(f"{name}@{row['f']}")
        if row.get("interp", "linear") not in CURVE_INTERP:
            bad.setdefault("CURVE_INVALID", []).append(name)
    for code, names in sorted(bad.items()):
        unique = sorted(set(names))
        found.append({"code": code, "clip": clip_id, "path": src, "channels": unique[:20], "count": len(names),
                      "detail": f"{len(names)} key(s) on {', '.join(unique[:5])}"})
    return found


def _wav_seconds(data: bytes | None) -> float | None:
    """A RIFF WAV's duration from its ``fmt `` and ``data`` chunk headers (any sample format), None when they do not
    read."""
    if data is None or len(data) < 12 or data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        return None
    at, rate, align = 12, 0, 0
    while at + 8 <= len(data):
        name, size = data[at:at + 4], struct.unpack_from("<I", data, at + 4)[0]
        if name == b"fmt " and size >= 16 and at + 24 <= len(data):
            _, _, rate, _, align = struct.unpack_from("<HHIIH", data, at + 8)
        elif name == b"data":
            return (size // align) / rate if rate > 0 and align > 0 else None
        at += 8 + size + (size & 1)
    return None
