"""Cinematic sound and electronic music as small text, rendered and measured: the module behind ``sound.cues``,
``score.from_cuts``, ``music.midi``, ``music.render``, ``sound.patch``, ``sound.resample`` and ``sound.measure``.

The model writes text; this module turns it into the derived files and checks them. Nothing here is merged: the cue
files and the MIDI regions are the sources a world merges (key by key), and every ``.mid``, WAV, stem, bounce and
slice is rebuilt from them.

**The files a model writes.**

- ``music/tempo.json``, ``studio.tempo_map.v1``: ``{"bpm": [[beat, bpm], ...], "meter": [[beat, "4/4"], ...],
  "key": [[beat, "C major"], ...]}``. Beats are quarter-note beats from the start, written as rational strings
  (``"3"``, ``"7/2"``) or integers; the first entry of ``bpm`` and of ``meter`` is at beat 0. One owner: a tempo map
  always conflicts in a merge.
- ``music/regions/<id>.region.json``, ``studio.midi_region.v1``: ``{"id", "track", "channel", "start_beat",
  "length_beats", "instrument", "program"?, "notes": {note_id: {"pitch", "start", "dur", "vel"}}, "cc": {lane_id:
  {"cc", "points": [[beat, value], ...]}}, "bend": {lane_id: {"points": [[beat, value], ...]}}}``. Note and lane
  beats are relative to the region's start. Notes, CC lanes and bend lanes are keyed by ids that never change, so two
  sessions that edit different notes merge cleanly. ``instrument`` is ``gm:<program 0-127>`` (FluidSynth with the
  image's General MIDI soundfont), ``sf:<input path>`` (FluidSynth with the caller's .sf2 or .sf3, ``program``
  choosing the preset), ``sfz:<input path>`` (sfizz with the caller's SFZ and its samples), ``lib:<name>`` (sfizz
  with one of the image's open instruments, ``LIBRARY``) or ``surge:<input path>.surge.json`` (Surge XT, its own
  program, from a patch written as parameter paths and values: ``surge_patch``).
- ``sound/cues/<id>.cue.json``, ``studio.cue.v2``: ``{"id", "kind": "music"|"ambience"|"hit", "at": {"t_s"} |
  {"bar", "beat"} | {"event", "offset_s"?}, "length_s", "intent", "level_db", "track"?, "exclusive"?, "source"?,
  "onset"?}``. One file a cue is the merge unit; two exclusive cues on one track whose ranges overlap are a conflict,
  which ``resolve_cues`` reports and never settles.

**What each op writes.** ``resolve_cues`` (``out/cues.json``): every cue at its start and end in seconds, with the
anchor it came from, and the problems. ``compile_regions`` (``out/score.mid``, ``out/regions.json``): one Standard
MIDI File, format 1, 960 ticks a beat, a track per region, with the checks the queue can run in milliseconds (unique
ids, ranges, notes inside their region, CC steps). ``render`` (``music.render``): a stem per instrument from
sfizz_render or FluidSynth, summed to ``out/render.wav``. ``resample_slice`` (``sound.resample``): a bounce trimmed,
varispeed-resampled, stretched or reversed with FFmpeg, then cut at its transients or on a beat grid into
``out/slices/NNN.wav`` with an ``out/instrument.sfz`` that plays slice k on key ``root_key + k``. ``measure``
(``sound.measure``): integrated loudness by ITU-R BS.1770-4, sample and true peak, clipping, silence, and whether
onsets land within a tolerance of the cue times.

``score_from_cuts`` (``score.from_cuts``): the tempo map that puts a cut's hard-hit frames on beats (one base tempo,
changed only in a segment whose hit would miss its beat by more than the tolerance), the cue sheet placed on it, and,
against an earlier solution, which cues render again, which only shift and which stay (``out/tempo.json``,
``out/score.json``, ``out/metrics.json``).

``spatial_render`` (``sound.spatial``): sources placed on paths around a listener (a previs camera and its subjects'
heads, or keys), rendered binaural (a spherical head, or an open measured HRTF set) and first-order ambisonics.

Standard library plus numpy (``python.gfx``); FFmpeg, sfizz_render, FluidSynth, Pd and Surge XT run as separate
programs.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import os
import re
import struct
import subprocess
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

try:
    from .. import run_record as rr
except ImportError:   # loaded by path from tool_run.py (``-I``): the package's module beside the worker folder
    _spec = importlib.util.spec_from_file_location("render_run_record", Path(__file__).resolve().parent.parent / "run_record.py")
    rr = importlib.util.module_from_spec(_spec)
    sys.modules[_spec.name] = rr
    _spec.loader.exec_module(rr)

TEMPO_SCHEMA = "studio.tempo_map.v1"
REGION_SCHEMA = "studio.midi_region.v1"
CUE_SCHEMA = "studio.cue.v2"
CUES_OUT_SCHEMA = "studio.cue_sheet.v2"
CUE_KINDS = ("music", "ambience", "hit")
PPQ = 960
SAMPLE_RATE = 48000
#: The open instruments an image may carry for ``lib:<name>`` (``<tools.instruments>/<name>/<name>.sfz``), with their
#: declared licences. Only CC0 (or CC-BY written into THIRD_PARTY_NOTICES) may be listed.
LIBRARY_LICENCES = ("CC0-1.0", "CC-BY-3.0", "CC-BY-4.0")
ID = re.compile(r"^[A-Za-z0-9_.-]{1,64}$")
#: A CC ramp is written at this step (a 64th note) and only where the value changes.
CC_STEP = Fraction(1, 16)
#: The largest jump between two written CC values of one ramp that is not a zipper.
CC_ZIPPER = 16
#: Gate and window constants of ITU-R BS.1770-4: 400 ms blocks with 75 % overlap, -70 LUFS absolute, -10 LU relative.
BLOCK_S, ABS_GATE, REL_GATE = 0.4, -70.0, -10.0
MAX_SLICES = 128


class SoundRefusal(ValueError):
    """The text or the call cannot be rendered as asked, named for the caller (``OP_NOT_ALLOWED`` or ``BAD_REQUEST``)."""


class SoundAbsent(RuntimeError):
    """A program this call needs is not in the image (``NOT_IN_IMAGE``)."""


# -- beats and the tempo map ---------------------------------------------------------------------------------

def beat(value: Any, what: str) -> Fraction:
    """A beat written as an integer or a rational string (``"7/2"``); floats are refused so a merge compares exact text."""
    if isinstance(value, bool):
        raise SoundRefusal(f"{what} is a beat: an integer or a rational string such as \"7/2\"")
    if isinstance(value, int):
        return Fraction(value)
    if isinstance(value, str) and re.fullmatch(r"-?\d+(/\d+)?", value.strip()):
        result = Fraction(value.strip())
        return result
    raise SoundRefusal(f"{what} is a beat: an integer or a rational string such as \"7/2\", not {value!r}")


class TempoMap:
    """Beats to seconds and bars to beats: piecewise constant tempo, meter changes on the beat they are written at."""

    def __init__(self, data: Mapping[str, Any] | None = None) -> None:
        data = dict(data or {"schema": TEMPO_SCHEMA, "bpm": [[0, 120]], "meter": [[0, "4/4"]]})
        if data.get("schema", TEMPO_SCHEMA) != TEMPO_SCHEMA:
            raise SoundRefusal(f"the tempo map's schema is {TEMPO_SCHEMA}")
        self.bpm = self._points(data.get("bpm") or [[0, 120]], "bpm", lambda v: float(v))
        for _, bpm in self.bpm:
            if not 10 <= bpm <= 400:
                raise SoundRefusal("a tempo is 10 to 400 bpm")
        self.meter = self._points(data.get("meter") or [[0, "4/4"]], "meter", self._meter)
        self.key = [(beat(b, "key beat"), str(k)) for b, k in data.get("key") or []]

    @staticmethod
    def _meter(value: Any) -> tuple[int, int]:
        match = re.fullmatch(r"(\d{1,2})/(1|2|4|8|16|32)", str(value))
        if not match or not 1 <= int(match.group(1)) <= 32:
            raise SoundRefusal(f"a meter is written \"4/4\", \"6/8\" and so on, not {value!r}")
        return int(match.group(1)), int(match.group(2))

    @staticmethod
    def _points(raw: Any, what: str, cast: Callable[[Any], Any]) -> list[tuple[Fraction, Any]]:
        if not isinstance(raw, list) or not raw or not all(isinstance(p, list) and len(p) == 2 for p in raw):
            raise SoundRefusal(f"the tempo map's {what} is a list of [beat, value] pairs")
        points = sorted(((beat(b, f"a {what} beat"), cast(v)) for b, v in raw), key=lambda p: p[0])
        if points[0][0] != 0 or len({b for b, _ in points}) != len(points):
            raise SoundRefusal(f"the tempo map's {what} starts at beat 0 and names each beat once")
        return points

    def seconds(self, at: Fraction) -> float:
        """The time of beat ``at`` (beats before 0 run at the first tempo)."""
        total, prev_beat, prev_bpm = 0.0, Fraction(0), self.bpm[0][1]
        for b, bpm in self.bpm[1:]:
            if b >= at:
                break
            total += float(b - prev_beat) * 60.0 / prev_bpm
            prev_beat, prev_bpm = b, bpm
        return total + float(at - prev_beat) * 60.0 / prev_bpm

    def beat_of_bar(self, bar: int, beat_in_bar: Fraction) -> Fraction:
        """Bar ``bar`` (1 first), beat ``beat_in_bar`` (1 first, in the meter's own unit) as a quarter-note beat."""
        if bar < 1 or beat_in_bar < 1:
            raise SoundRefusal("bars and beats count from 1")
        at, current_bar = Fraction(0), 1
        meters = self.meter + [(None, None)]
        for (start, (num, den)), (nxt, _) in zip(meters, meters[1:]):
            bar_len = Fraction(4 * num, den)
            bars_here = math.inf if nxt is None else int((nxt - start) / bar_len)
            if bar - current_bar < bars_here:
                within = Fraction(4, den) * (beat_in_bar - 1)
                if within >= bar_len:
                    raise SoundRefusal(f"bar {bar} has {num} beats")
                return start + (bar - current_bar) * bar_len + within
            current_bar += bars_here
            at = nxt
        return at  # unreachable: the last meter runs for ever

    def bar_length(self, at: Fraction) -> Fraction:
        num, den = next(m for b, m in reversed(self.meter) if b <= at)
        return Fraction(4 * num, den)

    def bar_index(self, at: Fraction) -> int:
        """The 0-based bar that beat ``at`` falls in."""
        index, meters = 0, self.meter + [(None, None)]
        for (start, (num, den)), (nxt, _) in zip(meters, meters[1:]):
            bar_len = Fraction(4 * num, den)
            if nxt is None or at < nxt:
                return index + int((at - start) // bar_len)
            index += int((nxt - start) / bar_len)
        return index


def tempo_map(path: Path | None) -> TempoMap:
    return TempoMap(json.loads(path.read_text()) if path else None)


# -- cues ----------------------------------------------------------------------------------------------------

def _events(path: Path | None) -> dict[str, float]:
    """``events.jsonl`` rows ``{id?, t_s, frame?, kind, subject}``: an event is named by its ``id``, else
    ``<kind>:<subject>``, at ``t_s``."""
    found: dict[str, float] = {}
    if path is None:
        return found
    for line in path.read_text().splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        name = row.get("id") or f"{row.get('kind')}:{row.get('subject')}"
        if not isinstance(row.get("t_s"), (int, float)):
            raise SoundRefusal(f"event {name} has no t_s")
        found[str(name)] = float(row["t_s"])
    return found


def _music_fields(name: str, cue: Mapping[str, Any]) -> dict[str, Any]:
    """A music cue's optional ``bpm`` (20 to 400) and ``key`` (\"A minor\"), which ``sound.measure`` holds a render to."""
    found: dict[str, Any] = {}
    if "bpm" in cue:
        bpm = cue["bpm"]
        if isinstance(bpm, bool) or not isinstance(bpm, (int, float)) or not 20 <= bpm <= 400:
            raise SoundRefusal(f"{name}: bpm is a tempo from 20 to 400")
        found["bpm"] = float(bpm)
    if "key" in cue:
        try:
            found["key"] = parse_key(cue["key"])
        except SoundRefusal as bad:
            raise SoundRefusal(f"{name}: {bad}") from None
    return found


def resolve_cues(cues: Sequence[tuple[str, Mapping[str, Any]]], tempo: TempoMap, events: Mapping[str, float],
                 duration_s: float | None = None) -> dict[str, Any]:
    """Every cue at its start and end in seconds; ``problems`` names unresolved anchors, two cues with one id and
    overlapping exclusive cues on one track. A merge queue passes the sheet only when ``problems`` is empty."""
    rows, problems, seen = [], [], set()
    for name, cue in cues:
        if cue.get("schema", CUE_SCHEMA) != CUE_SCHEMA:
            raise SoundRefusal(f"{name}: a cue's schema is {CUE_SCHEMA}")
        cid = cue.get("id")
        if not isinstance(cid, str) or not ID.match(cid):
            raise SoundRefusal(f"{name}: a cue's id is 1 to 64 letters, digits, '.', '_' or '-'")
        if cid in seen:
            problems.append({"kind": "DUPLICATE_ID", "cue": cid, "file": name})
            continue
        seen.add(cid)
        if cue.get("kind") not in CUE_KINDS:
            raise SoundRefusal(f"{name}: kind is one of {', '.join(CUE_KINDS)}")
        length = cue.get("length_s")
        if isinstance(length, bool) or not isinstance(length, (int, float)) or not 0 < length <= 3600:
            raise SoundRefusal(f"{name}: length_s is a number of seconds above 0, at most 3600")
        level = cue.get("level_db", 0)
        if isinstance(level, bool) or not isinstance(level, (int, float)) or not -96 <= level <= 12:
            raise SoundRefusal(f"{name}: level_db is -96 to 12")
        at, anchor = cue.get("at"), None
        if not isinstance(at, dict):
            raise SoundRefusal(f"{name}: at is {{t_s}}, {{bar, beat}} or {{event, offset_s}}")
        start: float | None = None
        if "t_s" in at:
            anchor, start = "time", float(at["t_s"])
        elif "bar" in at:
            anchor = "bar"
            start = tempo.seconds(tempo.beat_of_bar(int(at["bar"]), beat(at.get("beat", 1), f"{name}: at.beat")))
        elif "event" in at:
            anchor = "event"
            if str(at["event"]) in events:
                start = events[str(at["event"])] + float(at.get("offset_s", 0))
            else:
                problems.append({"kind": "UNRESOLVED_ANCHOR", "cue": cid, "event": str(at["event"])})
        else:
            raise SoundRefusal(f"{name}: at is {{t_s}}, {{bar, beat}} or {{event, offset_s}}")
        if start is None:
            continue
        if start < 0 or (duration_s is not None and start >= duration_s):
            problems.append({"kind": "OUTSIDE_TIMELINE", "cue": cid, "start_s": round(start, 6)})
        rows.append({"id": cid, "kind": cue["kind"], "anchor": anchor, "start_s": round(start, 6),
                     "end_s": round(start + float(length), 6), "length_s": float(length), "level_db": float(level),
                     "track": str(cue.get("track") or cue["kind"]),
                     "exclusive": bool(cue.get("exclusive", cue["kind"] == "music")),
                     "intent": str(cue.get("intent") or ""), "source": cue.get("source"),
                     "onset": bool(cue.get("onset", cue["kind"] == "hit")), "file": name,
                     **_music_fields(name, cue)})
    rows.sort(key=lambda r: (r["start_s"], r["id"]))
    for i, a in enumerate(rows):
        for b in rows[i + 1:]:
            if b["start_s"] >= a["end_s"]:
                break
            if a["track"] == b["track"] and (a["exclusive"] or b["exclusive"]):
                problems.append({"kind": "EXCLUSIVE_OVERLAP", "track": a["track"], "cues": [a["id"], b["id"]],
                                 "overlap_s": round(min(a["end_s"], b["end_s"]) - b["start_s"], 6)})
    return {"schema": CUES_OUT_SCHEMA, "cues": rows, "problems": problems, "pass": not problems}


# -- MIDI regions --------------------------------------------------------------------------------------------

def _vlq(value: int) -> bytes:
    if not 0 <= value <= 0x0FFFFFFF:
        raise SoundRefusal("a MIDI delta or length must fit in four variable-length bytes")
    out = [value & 0x7F]
    value >>= 7
    while value:
        out.append(0x80 | (value & 0x7F))
        value >>= 7
    return bytes(reversed(out))


def _track(events: list[tuple[int, int, bytes]]) -> bytes:
    """A track chunk from ``(tick, order, message)``; note-offs sort before note-ons at one tick (order 0 before 1)."""
    body, last = bytearray(), 0
    for tick, _, message in sorted(events, key=lambda e: (e[0], e[1])):
        body += _vlq(tick - last) + message
        last = tick
    body += _vlq(0) + b"\xff\x2f\x00"
    return b"MTrk" + struct.pack(">I", len(body)) + bytes(body)


def _meta(kind: int, data: bytes) -> bytes:
    return bytes((0xFF, kind)) + _vlq(len(data)) + data


def _ticks(at: Fraction) -> tuple[int, bool]:
    exact = at * PPQ
    return int(round(exact)), exact.denominator == 1


def _int(value: Any, lo: int, hi: int, what: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or not lo <= value <= hi:
        raise SoundRefusal(f"{what} is an integer from {lo} to {hi}")
    return value


def check_region(name: str, region: Mapping[str, Any]) -> dict[str, Any]:
    """One region read and checked: what ``compile_regions`` writes, and its problems (each one a queue failure)."""
    if region.get("schema", REGION_SCHEMA) != REGION_SCHEMA:
        raise SoundRefusal(f"{name}: a region's schema is {REGION_SCHEMA}")
    rid = region.get("id")
    if not isinstance(rid, str) or not ID.match(rid):
        raise SoundRefusal(f"{name}: a region's id is 1 to 64 letters, digits, '.', '_' or '-'")
    start, length = beat(region.get("start_beat", 0), f"{name}: start_beat"), beat(region.get("length_beats"), f"{name}: length_beats")
    if start < 0 or length <= 0:
        raise SoundRefusal(f"{name}: start_beat is 0 or more and length_beats above 0")
    channel = _int(region.get("channel", 0), 0, 15, f"{name}: channel")
    instrument = str(region.get("instrument") or "gm:0")
    if not re.fullmatch(r"(gm:\d{1,3}|sf:.+|sfz:.+|lib:[A-Za-z0-9_.-]{1,64}|surge:.+\.surge\.json)", instrument):
        raise SoundRefusal(f"{name}: instrument is gm:<program>, sf:<path>, sfz:<path>, lib:<name> or surge:<path>.surge.json")
    program = region.get("program", int(instrument[3:]) if instrument.startswith("gm:") else None)
    if program is not None:
        _int(program, 0, 127, f"{name}: program")
    problems: list[dict[str, Any]] = []
    notes = region.get("notes", {})
    if not isinstance(notes, dict):
        raise SoundRefusal(f"{name}: notes is an object keyed by note id")
    out_notes = []
    for nid, note in notes.items():
        if not ID.match(str(nid)) or not isinstance(note, dict):
            raise SoundRefusal(f"{name}: note {nid!r}: a note id is 1 to 64 letters, digits, '.', '_' or '-', and a note an object")
        pitch = _int(note.get("pitch"), 0, 127, f"{name}: note {nid} pitch")
        vel = _int(note.get("vel", 96), 1, 127, f"{name}: note {nid} vel")
        n_start, dur = beat(note.get("start"), f"{name}: note {nid} start"), beat(note.get("dur"), f"{name}: note {nid} dur")
        if n_start < 0 or dur <= 0:
            raise SoundRefusal(f"{name}: note {nid} starts at 0 or later and lasts above 0")
        if n_start + dur > length:
            problems.append({"kind": "NOTE_OUTSIDE_REGION", "region": rid, "note": nid})
        out_notes.append({"id": nid, "pitch": pitch, "vel": vel, "start": n_start, "dur": dur})
    lanes = []
    for key, lo, hi in (("cc", 0, 127), ("bend", -8192, 8191)):
        raw = region.get(key, {})
        if not isinstance(raw, dict):
            raise SoundRefusal(f"{name}: {key} is an object keyed by lane id")
        for lid, lane in raw.items():
            if not ID.match(str(lid)) or not isinstance(lane, dict) or not isinstance(lane.get("points"), list):
                raise SoundRefusal(f"{name}: {key} lane {lid!r} is {{points: [[beat, value], ...]}}")
            number = _int(lane.get("cc"), 0, 127, f"{name}: cc lane {lid} cc") if key == "cc" else None
            points = sorted(((beat(b, f"{name}: lane {lid} beat"), _int(v, lo, hi, f"{name}: lane {lid} value"))
                             for b, v in lane["points"]), key=lambda p: p[0])
            # An empty lane has no final point. Negative beats can produce a negative MIDI delta.
            if not points or points[0][0] < 0:
                raise SoundRefusal(f"{name}: {key} lane {lid}: supply points at nonnegative beats")
            if any(b > length for b, _ in points):
                problems.append({"kind": "LANE_OUTSIDE_REGION", "region": rid, "lane": lid})
            lanes.append({"id": lid, "kind": key, "cc": number, "points": points,
                          "step": lane.get("step", "ramp") if lane.get("step") in ("ramp", "hold") else "ramp"})
    return {"id": rid, "file": name, "track": str(region.get("track") or rid), "channel": channel,
            "instrument": instrument, "program": program, "start": start, "length": length, "notes": out_notes,
            "lanes": lanes, "problems": problems}


def _lane_events(lane: Mapping[str, Any], origin: Fraction, channel: int) -> tuple[list[tuple[Fraction, int]], int]:
    """A lane's values at the beats they are written, a ramp stepped every ``CC_STEP``; the largest written jump."""
    values: list[tuple[Fraction, int]] = []
    points = lane["points"]
    for (b0, v0), (b1, v1) in zip(points, points[1:]):
        values.append((b0, v0))
        if lane["step"] == "ramp" and b1 > b0:
            k, steps = 1, int((b1 - b0) / CC_STEP)
            while k < steps:
                b = b0 + CC_STEP * k
                values.append((b, int(round(v0 + (v1 - v0) * float((b - b0) / (b1 - b0))))))
                k += 1
    values.append(points[-1])
    written, last, jump = [], None, 0
    for b, v in values:
        if v != last:
            if last is not None:
                jump = max(jump, abs(v - last) if lane["kind"] == "cc" else abs(v - last) // 64)
            written.append((origin + b, v))
            last = v
    return written, jump


def compile_regions(regions: Sequence[Mapping[str, Any]], tempo: TempoMap,
                    group: Callable[[Mapping[str, Any]], bool] = lambda _r: True) -> tuple[bytes, dict[str, Any]]:
    """One Standard MIDI File (format 1: a tempo track, then a track per region in id order) and its report.
    ``group`` keeps only the regions one render renders together (``render`` makes one file per instrument)."""
    tempo_events: list[tuple[int, int, bytes]] = []
    for b, bpm in tempo.bpm:
        tempo_events.append((_ticks(b)[0], 0, _meta(0x51, int(round(60_000_000 / bpm)).to_bytes(3, "big"))))
    for b, (num, den) in tempo.meter:
        tempo_events.append((_ticks(b)[0], 0, _meta(0x58, bytes((num, int(math.log2(den)), 24, 8)))))
    tracks, report_regions, problems, quantised = [_track(tempo_events)], [], [], 0
    for r in sorted((r for r in regions if group(r)), key=lambda r: r["id"]):
        ch = r["channel"]
        events: list[tuple[int, int, bytes]] = [(0, 0, _meta(0x03, r["id"].encode()[:64]))]
        if r["program"] is not None and r["instrument"].startswith(("gm:", "sf:")):
            events.append((0, 0, bytes((0xC0 | ch, r["program"]))))
        for n in r["notes"]:
            on, exact_on = _ticks(r["start"] + n["start"])
            off, exact_off = _ticks(r["start"] + n["start"] + n["dur"])
            quantised += (not exact_on) + (not exact_off)
            events.append((on, 2, bytes((0x90 | ch, n["pitch"], n["vel"]))))
            events.append((max(off, on + 1), 1, bytes((0x80 | ch, n["pitch"], 0))))
        lanes_report = []
        for lane in r["lanes"]:
            written, jump = _lane_events(lane, r["start"], ch)
            for b, v in written:
                tick = _ticks(b)[0]
                if lane["kind"] == "cc":
                    events.append((tick, 0, bytes((0xB0 | ch, lane["cc"], v))))
                else:
                    raw = v + 8192
                    events.append((tick, 0, bytes((0xE0 | ch, raw & 0x7F, raw >> 7))))
            lanes_report.append({"id": lane["id"], "kind": lane["kind"], "events": len(written), "max_step": jump})
            # A held pedal or switch (CC64–69) changes state discretely. Its jump is still reported.
            switch = lane["kind"] == "cc" and 64 <= lane["cc"] <= 69 and lane["step"] == "hold"
            if lane["kind"] == "cc" and not switch and jump > CC_ZIPPER:
                problems.append({"kind": "CC_ZIPPER", "region": r["id"], "lane": lane["id"], "max_step": jump})
        tracks.append(_track(events))
        problems += r["problems"]
        pitches = [n["pitch"] for n in r["notes"]]
        report_regions.append({
            "id": r["id"], "file": r["file"], "track": r["track"], "channel": ch, "instrument": r["instrument"],
            "start_beat": str(r["start"]), "length_beats": str(r["length"]),
            "start_s": round(tempo.seconds(r["start"]), 6), "end_s": round(tempo.seconds(r["start"] + r["length"]), 6),
            "notes": len(r["notes"]), "pitch_range": [min(pitches), max(pitches)] if pitches else None,
            "lanes": lanes_report})
    header = b"MThd" + struct.pack(">IHHH", 6, 1, len(tracks), PPQ)
    data = header + b"".join(tracks)
    end = max((tempo.seconds(r["start"] + r["length"]) for r in regions if group(r)), default=0.0)
    report = {"schema": "studio.midi_compile.v1", "ppq": PPQ, "regions": report_regions, "duration_s": round(end, 6),
              "quantised_events": quantised, "problems": problems, "pass": not problems,
              "sha256": hashlib.sha256(data).hexdigest()}
    return data, report


def read_regions(paths: Sequence[Path], base: Path) -> list[dict[str, Any]]:
    regions, ids = [], set()
    for path in paths:
        region = check_region(str(path.relative_to(base)) if path.is_absolute() else str(path), json.loads(path.read_text()))
        if region["id"] in ids:
            raise SoundRefusal(f"two regions have the id {region['id']}")
        ids.add(region["id"])
        regions.append(region)
    if not regions:
        raise SoundRefusal("name at least one region (a .region.json input)")
    return regions


# -- WAV in and out ------------------------------------------------------------------------------------------

def read_wav(path: Path):
    """A WAV's samples as float64 ``(frames, channels)`` and its rate: PCM 16, 24 or 32 bit and float 32 or 64."""
    import numpy as np  # noqa: PLC0415

    data = path.read_bytes()
    if data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        raise SoundRefusal(f"{path.name} is not a WAV file")
    pos, fmt, raw = 12, None, None
    while pos + 8 <= len(data):
        cid, size = data[pos:pos + 4], struct.unpack("<I", data[pos + 4:pos + 8])[0]
        body = data[pos + 8:pos + 8 + size]
        if cid == b"fmt ":
            fmt = struct.unpack("<HHIIHH", body[:16])
            if fmt[0] == 0xFFFE and len(body) >= 26:   # WAVE_FORMAT_EXTENSIBLE: the sub-format's first two bytes
                fmt = (struct.unpack("<H", body[24:26])[0],) + fmt[1:]
        elif cid == b"data":
            raw = body
        pos += 8 + size + (size & 1)
    if fmt is None or raw is None:
        raise SoundRefusal(f"{path.name} has no fmt or data chunk")
    tag, channels, rate, _, _, bits = fmt
    if tag == 1 and bits == 16:
        x = np.frombuffer(raw[:len(raw) // 2 * 2], "<i2") / 32768.0
    elif tag == 1 and bits == 24:
        b = np.frombuffer(raw[:len(raw) // 3 * 3], np.uint8).reshape(-1, 3).astype(np.int32)
        v = b[:, 0] | (b[:, 1] << 8) | (b[:, 2] << 16)
        x = np.where(v >= 1 << 23, v - (1 << 24), v) / float(1 << 23)
    elif tag == 1 and bits == 32:
        x = np.frombuffer(raw[:len(raw) // 4 * 4], "<i4") / 2147483648.0
    elif tag == 3 and bits in (32, 64):
        x = np.frombuffer(raw[:len(raw) // (bits // 8) * (bits // 8)], "<f4" if bits == 32 else "<f8").astype(np.float64)
    else:
        raise SoundRefusal(f"{path.name}: WAV format {tag} at {bits} bits is not read; give PCM or float")
    frames = len(x) // channels
    return x[:frames * channels].reshape(frames, channels).astype(np.float64), int(rate)


def write_wav(path: Path, x, rate: int, bits: int = 24) -> None:
    """``x`` ``(frames, channels)`` in [-1, 1] as PCM 16 or 24 bit, or float 32, clipped only at the format's limits."""
    import numpy as np  # noqa: PLC0415

    x = np.asarray(x, dtype=np.float64)
    if x.ndim == 1:
        x = x[:, None]
    frames, channels = x.shape
    if bits == 32:
        payload, tag = x.astype("<f4").tobytes(), 3
    elif bits == 16:
        payload, tag = np.clip(np.round(x * 32767.0), -32768, 32767).astype("<i2").tobytes(), 1
    else:
        v = np.clip(np.round(x * 8388607.0), -8388608, 8388607).astype(np.int32).reshape(-1)
        v = np.where(v < 0, v + (1 << 24), v).astype(np.uint32)
        payload = np.stack([(v & 0xFF), (v >> 8) & 0xFF, (v >> 16) & 0xFF], axis=1).astype(np.uint8).tobytes()
        tag, bits = 1, 24
    block = channels * bits // 8
    header = (b"RIFF" + struct.pack("<I", 36 + len(payload)) + b"WAVE" + b"fmt "
              + struct.pack("<IHHIIHH", 16, tag, channels, rate, rate * block, block, bits)
              + b"data" + struct.pack("<I", len(payload)))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(header + payload)


def decode(path: Path, ffmpeg: str | None, rate: int | None = None):
    """Any audio or video input as float samples: a WAV read directly when no rate change is asked, else FFmpeg to
    32-bit float WAV at ``rate`` (or the input's own)."""
    if path.suffix.lower() == ".wav" and rate is None:
        try:
            return read_wav(path)
        except SoundRefusal:
            if not ffmpeg:
                raise
    if not ffmpeg:
        raise SoundAbsent("this engine has no FFmpeg to decode a non-WAV input")
    tmp = Path("out") / f".decode-{os.getpid()}.wav"
    argv = [ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-protocol_whitelist", "file,pipe",
            "-i", str(path), "-vn", "-c:a", "pcm_f32le"] + (["-ar", str(rate)] if rate else []) + [str(tmp)]
    done = subprocess.run(argv, capture_output=True, text=True)
    if done.returncode != 0:
        raise SoundRefusal(f"{path.name} could not be decoded: {done.stderr.strip()[-300:]}")
    try:
        return read_wav(tmp)
    finally:
        tmp.unlink(missing_ok=True)


def decode_at(path: Path, ffmpeg: str | None, rate: int):
    """An input at ``rate``: read directly when it is a WAV at that rate already, else through FFmpeg."""
    if path.suffix.lower() == ".wav":
        try:
            x, r = read_wav(path)
            if r == rate:
                return x
        except SoundRefusal:
            pass
    return decode(path, ffmpeg, rate)[0]


# -- rendering regions: sfizz and FluidSynth ----------------------------------------------------------------

def _run(argv: list[str], what: str, timeout: float = 3000) -> None:
    done = subprocess.run(argv, capture_output=True, text=True, timeout=timeout)
    if done.returncode != 0:
        raise RuntimeError(f"{what} exited {done.returncode}: {(done.stderr or done.stdout).strip()[-400:]}")


def render(regions: Sequence[Mapping[str, Any]], tempo: TempoMap, tools: Mapping[str, str], out: Path,
           *, rate: int = SAMPLE_RATE, tail_s: float = 2.0, gain_db: float = 0.0) -> dict[str, Any]:
    """Each instrument's regions to a stem (``out/stems/<instrument>.wav``), the stems summed to ``out/render.wav``,
    the whole score to ``out/score.mid``; the report names each stem's engine, instrument and hash."""
    import numpy as np  # noqa: PLC0415

    def have(name: str) -> str:
        path = tools.get(name)
        if not path or not os.path.exists(path):
            raise SoundAbsent(f"this engine has no {name}, which instrument kind {kind} needs")
        return path

    out.mkdir(parents=True, exist_ok=True)
    score, report = compile_regions(regions, tempo)
    (out / "score.mid").write_bytes(score)
    work = out / ".stems"
    work.mkdir(exist_ok=True)
    stems, mixed = [], None
    for instrument in sorted({r["instrument"] for r in regions}):
        kind, ref = instrument.split(":", 1)
        data, part = compile_regions(regions, tempo, lambda r, i=instrument: r["instrument"] == i)
        mid = work / f"{len(stems):03d}.mid"
        mid.write_bytes(data)
        wav = work / f"{len(stems):03d}.wav"
        if kind in ("gm", "sf"):
            font = have("soundfont.gm") if kind == "gm" else ref
            if kind == "sf" and not os.path.isfile(ref):
                raise SoundRefusal(f"instrument {instrument}: {ref} is not one of the call's inputs")
            # Reverb and chorus off: the stem is dry and the same on every run; the mix adds space.
            _run([have("fluidsynth"), "-ni", "-q", "-R", "0", "-C", "0", "-r", str(rate), "-g", "0.5", "-T", "wav",
                  "-O", "float", "-F", str(wav), font, str(mid)], "FluidSynth")
            engine = "fluidsynth"
        elif kind == "surge":
            surge_render(regions, instrument, tempo, tools, wav, rate, report["duration_s"] + tail_s)
            engine = "surge-xt"
        else:
            if kind == "lib":
                root = Path(have("instruments"))
                sfz = root / ref / f"{ref}.sfz"
                if not sfz.is_file():
                    names = sorted(p.name for p in root.iterdir() if (p / f"{p.name}.sfz").is_file()) if root.is_dir() else []
                    raise SoundRefusal(f"instrument {instrument}: the image's instruments are {', '.join(names) or 'none'}")
            else:
                sfz = Path(ref)
                if not sfz.is_file() or sfz.suffix.lower() != ".sfz":
                    raise SoundRefusal(f"instrument {instrument}: {ref} is not one of the call's .sfz inputs")
            _run([have("sfizz_render"), "--sfz", str(sfz), "--midi", str(mid), "--wav", str(wav),
                  "--samplerate", str(rate), "--quality", "2", "--polyphony", "256"], "sfizz_render")
            engine = "sfizz"
        x, got_rate = read_wav(wav)
        if got_rate != rate:
            raise RuntimeError(f"{engine} wrote {got_rate} Hz, asked {rate}")
        if x.shape[1] == 1:
            x = np.repeat(x, 2, axis=1)
        x = x[:, :2]
        name = re.sub(r"[^A-Za-z0-9_.-]", "_", f"{kind}-{Path(ref).stem if kind in ('sf', 'sfz', 'surge') else ref}")
        write_wav(out / "stems" / f"{name}.wav", x, rate, 32)
        stems.append({"instrument": instrument, "engine": engine, "file": f"stems/{name}.wav",
                      "regions": [p["id"] for p in part["regions"]], "seconds": round(len(x) / rate, 4),
                      "sha256": hashlib.sha256((out / "stems" / f"{name}.wav").read_bytes()).hexdigest()})
        if mixed is None:
            mixed = x
        else:
            n = max(len(mixed), len(x))
            mixed = np.pad(mixed, ((0, n - len(mixed)), (0, 0))) + np.pad(x, ((0, n - len(x)), (0, 0)))
    for f in work.iterdir():
        f.unlink()
    work.rmdir()
    end = int(round((report["duration_s"] + tail_s) * rate))
    mixed = mixed[:end] if len(mixed) >= end else np.pad(mixed, ((0, end - len(mixed)), (0, 0)))
    mixed = mixed * (10 ** (gain_db / 20.0))
    write_wav(out / "render.wav", mixed, rate, 32)
    peak = float(np.max(np.abs(mixed))) if len(mixed) else 0.0
    return {"schema": "studio.music_render.v1", "rate": rate, "seconds": round(len(mixed) / rate, 4),
            "peak_dbfs": round(20 * math.log10(max(peak, 1e-12)), 2), "stems": stems, "score": report,
            "sha256": hashlib.sha256((out / "render.wav").read_bytes()).hexdigest()}


SURGE_PATCH_SCHEMA = "studio.surge_patch.v1"
SURGE_PATCH_PARAMS_MAX = 400
SURGE_DRIVER = Path(__file__).with_name("surge_xt_render.py")


def surge_patch(path: Path) -> dict[str, Any]:
    """A Surge XT patch as the small text the model writes (``studio.surge_patch.v1``): ``{"params": {path:
    number}}``, each path through Surge's patch tree (``scene/0/osc/0/type``) and each value in that parameter's own
    units. The shape is checked here; the paths and ranges by Surge itself (``surge_xt_render.py``)."""
    doc = _json_input(path)
    if doc.get("schema", SURGE_PATCH_SCHEMA) != SURGE_PATCH_SCHEMA:
        raise SoundRefusal(f"{path.name}: a Surge patch's schema is {SURGE_PATCH_SCHEMA}")
    params = doc.get("params", {})
    if not isinstance(params, dict) or len(params) > SURGE_PATCH_PARAMS_MAX:
        raise SoundRefusal(f"{path.name}: params is an object of up to {SURGE_PATCH_PARAMS_MAX} path: number pairs")
    for key, value in params.items():
        if not re.fullmatch(r"[A-Za-z0-9_]+(/[A-Za-z0-9_]+){0,7}", key) or isinstance(value, bool) \
                or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise SoundRefusal(f"{path.name}: params.{key} is a patch path (scene/0/osc/0/type) set to a number")
    return {"schema": SURGE_PATCH_SCHEMA, "params": params}


def surge_events(regions: Sequence[Mapping[str, Any]], tempo: TempoMap) -> list[list[Any]]:
    """The regions' notes, CC and bend as timed events in seconds, for the Surge program."""
    events: list[list[Any]] = []
    for r in regions:
        ch = r["channel"]
        for n in r["notes"]:
            on = tempo.seconds(r["start"] + n["start"])
            events.append([round(on, 6), "on", ch, n["pitch"], n["vel"]])
            events.append([round(max(tempo.seconds(r["start"] + n["start"] + n["dur"]), on + 1e-3), 6), "off", ch,
                           n["pitch"], 0])
        for lane in r["lanes"]:
            for b, v in _lane_events(lane, r["start"], ch)[0]:
                t = round(tempo.seconds(b), 6)
                events.append([t, "cc", ch, lane["cc"], v] if lane["kind"] == "cc" else [t, "bend", ch, v])
    return sorted(events, key=lambda e: (e[0], e[1] != "off"))


def surge_render(regions: Sequence[Mapping[str, Any]], instrument: str, tempo: TempoMap, tools: Mapping[str, str],
                 wav: Path, rate: int, seconds: float) -> None:
    """One ``surge:`` instrument's regions through Surge XT (GPL-3.0), run as its own program: the binding's folder
    (``tools.surgepy``) on ``PYTHONPATH`` of a separate interpreter running ``surge_xt_render.py``."""
    folder = tools.get("surgepy")
    if not folder or not os.path.isdir(folder):
        raise SoundAbsent("this engine has no Surge XT (surgepy), which instrument kind surge needs")
    ref = instrument.split(":", 1)[1]
    if not os.path.isfile(ref):
        raise SoundRefusal(f"instrument {instrument}: {ref} is not one of the call's inputs")
    patch_doc = surge_patch(Path(ref))
    mine = [r for r in regions if r["instrument"] == instrument]
    text = wav.with_suffix(".events.json")
    text.write_text(json.dumps({"seconds": round(seconds, 6), "events": surge_events(mine, tempo)}))
    patch_file = wav.with_suffix(".patch.json")
    patch_file.write_text(json.dumps(patch_doc))
    env = {**os.environ, "PYTHONPATH": folder}
    done = subprocess.run([sys.executable, "-s", str(SURGE_DRIVER), str(text), str(patch_file), str(wav),
                           str(rate)], capture_output=True, text=True, timeout=3000, env=env)
    if done.returncode == 2:
        raise SoundRefusal(f"instrument {instrument}: {done.stderr.strip()[-300:]}")
    if done.returncode != 0:
        raise RuntimeError(f"Surge XT exited {done.returncode}: {(done.stderr or done.stdout).strip()[-400:]}")


# -- Pure Data -----------------------------------------------------------------------------------------------

def patch(pd: str, patch_path: Path, out: Path, *, seconds: float, rate: int = SAMPLE_RATE,
          midi: Path | None = None, timeout: float = 3000) -> dict[str, Any]:
    """A Pd vanilla patch run in batch mode (faster than real time, no audio device). The patch receives, before its
    first DSP tick, ``[r render-out]`` the file to write (``out/patch.wav``), ``[r render-seconds]`` the length asked,
    ``[r render-rate]`` the rate and, when a score was given, ``[r render-midi]`` its path (for ``[seq]``); it writes
    the file with ``[writesf~]`` and ends the run with ``[; pd quit(``. The run stops at the wall otherwise."""
    out.mkdir(parents=True, exist_ok=True)
    target = out / "patch.wav"
    sends = [f"render-out symbol {target.resolve()}", f"render-seconds {seconds}", f"render-rate {rate}"]
    if midi is not None:
        sends.append(f"render-midi symbol {midi.resolve()}")
    argv = [pd, "-nogui", "-noaudio", "-nomidi", "-batch", "-r", str(rate), "-noprefs", "-nostdpath"]
    for s in sends:
        argv += ["-send", s]
    argv += ["-open", str(patch_path)]
    # writesf~ writes from its own thread, and in -batch mode Pd's logical time runs far ahead of it, so on a busy
    # machine the run can end with patch.wav created but its header not yet written (Pd bugs 194 and 455; 14 Dec 2026,
    # the canary's sound.patch read "patch.wav is not a WAV file" once in four runs). A patch is an offline render with
    # no outside effect, so a run that leaves a broken file is run again, at most twice; the third is refused by name.
    for attempt in range(3):
        target.unlink(missing_ok=True)
        _run(argv, "Pd", timeout)
        if not target.is_file():
            raise SoundRefusal("the patch wrote no out/patch.wav: write [r render-out] with writesf~ and end with [; pd quit(")
        try:
            x, got = read_wav(target)
            break
        except SoundRefusal:
            if attempt == 2:
                raise SoundRefusal("Pd ended three times before writesf~ finished out/patch.wav: stop writesf~ and quit "
                                   "later in the patch") from None
    return {"schema": "studio.sound_patch.v1", "rate": got, "seconds": round(len(x) / got, 4), "channels": x.shape[1],
            "sha256": hashlib.sha256(target.read_bytes()).hexdigest()}


# -- bounce, resample, slice ---------------------------------------------------------------------------------

def _atempo(ratio: float) -> list[str]:
    """FFmpeg's atempo takes 0.5 to 100 a stage; a slower stretch is a chain of halves."""
    stages = []
    while ratio < 0.5:
        stages.append("atempo=0.5")
        ratio /= 0.5
    stages.append(f"atempo={ratio:.9f}")
    return stages


def onsets(x, rate: int, *, sensitivity: float = 1.5, min_gap_s: float = 0.05) -> list[float]:
    """Onset times in seconds by half-wave rectified spectral flux (1024-sample frames, 256 hop) peak-picked above a
    moving median times ``sensitivity``; deterministic, numpy only."""
    import numpy as np  # noqa: PLC0415

    mono = x.mean(axis=1) if x.ndim == 2 else x
    n, hop = 1024, 256
    if len(mono) < n:
        return []
    frames = 1 + (len(mono) - n) // hop
    idx = np.arange(n)[None, :] + hop * np.arange(frames)[:, None]
    mag = np.abs(np.fft.rfft(mono[idx] * np.hanning(n), axis=1))
    mag = np.log1p(100.0 * mag)
    flux = np.concatenate([[0.0], np.maximum(mag[1:] - mag[:-1], 0).sum(axis=1)])
    level = float(np.max(np.abs(mono))) or 1.0
    floor = 0.02 * float(np.max(flux)) if np.max(flux) > 0 else 0.0
    w = 8
    found, last = [], -1e9
    for i in range(1, frames - 1):
        lo, hi = max(0, i - w), min(frames, i + w + 1)
        med = float(np.median(flux[lo:hi]))
        if flux[i] > flux[i - 1] and flux[i] >= flux[i + 1] and flux[i] > sensitivity * med + floor:
            # The peak frame says roughly where; the sample is the first in the frames around it whose level passes
            # a quarter of that stretch's peak (an attack, not the frame's centre).
            lo_s = max(0, (i - 1) * hop)
            seg = np.abs(mono[lo_s:i * hop + n])
            if not len(seg) or float(np.max(seg)) < 0.001 * level:
                continue
            t = (lo_s + int(np.argmax(seg >= 0.25 * float(np.max(seg))))) / rate
            if t - last >= min_gap_s:
                found.append(round(t, 4))
                last = t
    return found


def _zero_cross(mono, i: int, reach: int) -> int:
    """The sample nearest ``i`` (within ``reach``) where the signal crosses zero, so a slice starts without a click."""
    import numpy as np  # noqa: PLC0415

    lo, hi = max(1, i - reach), min(len(mono) - 1, i + reach)
    if hi <= lo:
        return i
    seg = mono[lo - 1:hi]
    cross = np.nonzero(np.signbit(seg[:-1]) != np.signbit(seg[1:]))[0]
    if not len(cross):
        return i
    return int(lo + cross[np.argmin(np.abs(cross + lo - i))])


def resample_slice(src: Path, out: Path, params: Mapping[str, Any], ffmpeg: str | None) -> dict[str, Any]:
    """The resampling loop's steps on one bounce: trim, varispeed (``rate`` or ``semitones``: pitch and time
    together, as a sampler does), ``stretch`` (time only, FFmpeg's atempo), ``reverse`` and ``gain_db``, written to
    ``out/resampled.wav``; then ``slice`` it at its transients (``onsets``) or every ``grid_beats`` at ``bpm`` into
    ``out/slices/NNN.wav`` and ``out/instrument.sfz`` (slice k on key ``root_key + k``) with ``out/slices.json``."""
    import numpy as np  # noqa: PLC0415

    rate_ratio = float(params.get("rate", 1.0))
    if "semitones" in params:
        rate_ratio *= 2.0 ** (float(params["semitones"]) / 12.0)
    stretch = float(params.get("stretch", 1.0))
    start_s, end_s = float(params.get("start_s", 0.0)), params.get("end_s")
    x, sr = decode(src, ffmpeg)
    src_seconds = len(x) / sr
    i0 = min(len(x), int(round(start_s * sr)))
    i1 = len(x) if end_s is None else min(len(x), int(round(float(end_s) * sr)))
    if i1 <= i0:
        raise SoundRefusal("the trim [start_s, end_s] holds no audio")
    x = x[i0:i1]
    steps: list[str] = []
    if abs(rate_ratio - 1.0) > 1e-12 or abs(stretch - 1.0) > 1e-12:
        if not ffmpeg:
            raise SoundAbsent("this engine has no FFmpeg, which rate, semitones and stretch need")
        tmp_in, tmp_out = out / ".rs-in.wav", out / ".rs-out.wav"
        out.mkdir(parents=True, exist_ok=True)
        write_wav(tmp_in, x, sr, 32)
        chain = []
        if abs(rate_ratio - 1.0) > 1e-12:
            # Varispeed: play the samples at rate * sr, then resample to sr (FFmpeg's swr with its default filter).
            chain += [f"asetrate={sr * rate_ratio:.6f}", f"aresample={sr}:filter_size=64:phase_shift=10:cutoff=0.97"]
            steps.append(f"varispeed {rate_ratio:.6f}")
        if abs(stretch - 1.0) > 1e-12:
            chain += _atempo(1.0 / stretch)
            steps.append(f"stretch {stretch:.6f}")
        _run([ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-protocol_whitelist", "file,pipe",
              "-i", str(tmp_in), "-af", ",".join(chain), "-c:a", "pcm_f32le", "-ar", str(sr), str(tmp_out)], "FFmpeg")
        x, _ = read_wav(tmp_out)
        tmp_in.unlink(missing_ok=True)
        tmp_out.unlink(missing_ok=True)
    if params.get("reverse"):
        x = x[::-1].copy()
        steps.append("reverse")
    if params.get("gain_db"):
        x = x * 10 ** (float(params["gain_db"]) / 20.0)
        steps.append(f"gain {float(params['gain_db'])} dB")
    write_wav(out / "resampled.wav", x, sr, 32)
    expected = (i1 - i0) / sr / rate_ratio * stretch
    result: dict[str, Any] = {
        "schema": "studio.resample.v1", "source": {"name": src.name, "seconds": round(src_seconds, 6), "rate": sr},
        "steps": steps, "seconds": round(len(x) / sr, 6), "expected_seconds": round(expected, 6),
        "duration_error_ms": round(abs(len(x) / sr - expected) * 1000, 3),
        "sha256": hashlib.sha256((out / "resampled.wav").read_bytes()).hexdigest(), "slices": []}
    mode = params.get("slice", "transients")
    if mode == "none":
        return result
    mono = x.mean(axis=1)
    if mode == "grid":
        bpm, grid = float(params.get("bpm", 120)), beat(params.get("grid_beats", "1"), "params.grid_beats")
        step = float(grid) * 60.0 / bpm
        cuts = [k * step for k in range(int(len(x) / sr / step) + 1)]
    else:
        cuts = onsets(x, sr, sensitivity=float(params.get("sensitivity", 1.5)))
        if not cuts or cuts[0] > 0.01:
            cuts = [0.0] + cuts
    limit = int(params.get("slices_max", 64))
    cuts = cuts[:limit]
    marks = [_zero_cross(mono, int(round(t * sr)), int(0.002 * sr)) if t > 0 else 0 for t in cuts] + [len(x)]
    root = int(params.get("root_key", 36))
    regions_sfz = ["// Slices of one resampled bounce, made by Render Box sound.resample; sample paths are relative.",
                   "<control> default_path=slices/", "<global> loop_mode=one_shot ampeg_release=0.01"]
    fade = int(0.002 * sr)
    for k, (a, b) in enumerate(zip(marks, marks[1:])):
        if b - a < int(0.005 * sr) or root + k > 127:
            continue
        piece = x[a:b].copy()
        ramp = np.linspace(0.0, 1.0, min(fade, len(piece)))[:, None]
        piece[-len(ramp):] *= ramp[::-1]
        name = f"{len(result['slices']):03d}.wav"
        write_wav(out / "slices" / name, piece, sr, 24)
        key = root + len(result["slices"])
        regions_sfz.append(f"<region> sample={name} key={key} pitch_keycenter={key}")
        result["slices"].append({"file": f"slices/{name}", "key": key, "start_s": round(a / sr, 6),
                                 "end_s": round(b / sr, 6),
                                 "sha256": hashlib.sha256((out / "slices" / name).read_bytes()).hexdigest()})
    (out / "instrument.sfz").write_text("\n".join(regions_sfz) + "\n")
    result["slice_mode"] = mode
    return result


# -- sound.measure -------------------------------------------------------------------------------------------

def _iir_impulse(b, a, n: int):
    """The first ``n`` samples of the impulse response of the IIR filter ``b``/``a`` of any orders (``a[0]`` scales
    both), by its difference equation: numpy only."""
    import numpy as np  # noqa: PLC0415

    b = np.asarray(b, dtype=np.float64) / float(a[0])
    a = np.asarray(a, dtype=np.float64) / float(a[0])
    h = np.zeros(n)
    for i in range(n):
        acc = b[i] if i < len(b) else 0.0
        for k in range(1, min(len(a), i + 1)):
            acc -= a[k] * h[i - k]
        h[i] = acc
    return h


def _lfilter(x, b, a):
    """``scipy.signal.lfilter(b, a, x, axis=0)`` where scipy is (the tool interpreter carries it); otherwise the filter's
    impulse response, 2**16 samples long (the K-weighting, ear and one-pole filters decay below 1e-12 well inside it),
    convolved by FFT. Any orders of ``b`` and ``a``, and ``x`` one channel (1-D) or several (2-D, time first)."""
    import numpy as np  # noqa: PLC0415

    try:
        from scipy.signal import lfilter  # noqa: PLC0415
    except ImportError:
        x = np.asarray(x, dtype=np.float64)
        n = 1 << 16
        h = _iir_impulse(b, a, n)
        size = 1 << int(math.ceil(math.log2(len(x) + n)))
        spectrum = np.fft.rfft(h, size)
        y = np.fft.irfft(np.fft.rfft(x, size, axis=0) * (spectrum if x.ndim == 1 else spectrum[:, None]), size, axis=0)
        return y[:len(x)]
    return lfilter(b, a, x, axis=0)


def k_weight(x, rate: int):
    """The two K-weighting stages of ITU-R BS.1770-4, designed for ``rate`` from the standard's analogue prototypes."""
    # Stage 1, the head's high shelf; stage 2, the RLB high-pass (coefficients as in pyloudnorm and libebur128).
    f0, g, q = 1681.974450955533, 3.999843853973347, 0.7071752369554196
    k = math.tan(math.pi * f0 / rate)
    vh = 10 ** (g / 20.0)
    vb = vh ** 0.4996667741545416
    a0 = 1.0 + k / q + k * k
    shelf_b = ((vh + vb * k / q + k * k) / a0, 2.0 * (k * k - vh) / a0, (vh - vb * k / q + k * k) / a0)
    shelf_a = (1.0, 2.0 * (k * k - 1.0) / a0, (1.0 - k / q + k * k) / a0)
    f0, q = 38.13547087602444, 0.5003270373238773
    k = math.tan(math.pi * f0 / rate)
    a0 = 1.0 + k / q + k * k
    hp_b = (1.0, -2.0, 1.0)
    hp_a = (1.0, 2.0 * (k * k - 1.0) / a0, (1.0 - k / q + k * k) / a0)
    return _lfilter(_lfilter(x, shelf_b, shelf_a), hp_b, hp_a)


def integrated_lufs(x, rate: int) -> float | None:
    """Integrated loudness (LUFS) by BS.1770-4 gating, channels weighted 1 (stereo and mono); None when every block
    is under the absolute gate."""
    import numpy as np  # noqa: PLC0415

    y = k_weight(x, rate)
    block, hop = int(BLOCK_S * rate), int(BLOCK_S * rate / 4)
    if len(y) < block:
        return None
    starts = range(0, len(y) - block + 1, hop)
    z = np.array([np.mean(y[s:s + block] ** 2, axis=0).sum() for s in starts])
    loud = -0.691 + 10 * np.log10(np.maximum(z, 1e-20))
    kept = z[loud > ABS_GATE]
    if not len(kept):
        return None
    rel = -0.691 + 10 * math.log10(float(np.mean(kept))) + REL_GATE
    kept = z[(loud > ABS_GATE) & (loud > rel)]
    return round(-0.691 + 10 * math.log10(float(np.mean(kept))), 2) if len(kept) else None


def true_peak_dbfs(x) -> float:
    """The 4x oversampled peak (BS.1770-4 annex 2's method): zero-stuffed by 4 and low-passed by a 97-tap
    Kaiser-windowed sinc, in blocks of 65536 samples that overlap by the filter's reach so no block edge rings."""
    import numpy as np  # noqa: PLC0415

    taps = np.arange(-48, 49)
    h = np.sinc(taps / 4.0) * np.kaiser(len(taps), 8.0)
    reach, n, peak = 16, 65536, float(np.max(np.abs(x))) if len(x) else 0.0
    for s in range(0, len(x), n):
        lo, hi = max(0, s - reach), min(len(x), s + n + reach)
        seg = x[lo:hi]
        up = np.zeros((len(seg) * 4, seg.shape[1]))
        up[::4] = seg
        size = 1 << int(math.ceil(math.log2(len(up) + len(h))))
        y = np.fft.irfft(np.fft.rfft(up, size, axis=0) * np.fft.rfft(h, size)[:, None], size, axis=0)
        y = y[48:48 + len(up)]
        keep = y[(s - lo) * 4:(s - lo + min(n, len(x) - s)) * 4]
        if len(keep):
            peak = max(peak, float(np.max(np.abs(keep))))
    return round(20 * math.log10(max(peak, 1e-12)), 2)


def _spans(mask: Any, sr: int, limit: int = 20) -> list[dict[str, float]]:
    """The first ``limit`` runs of a per-sample mask as ``{t0, t1}`` spans in seconds."""
    import numpy as np  # noqa: PLC0415

    m = np.asarray(mask, dtype=np.int8)
    if not len(m):
        return []
    edges = np.flatnonzero(np.diff(np.concatenate(([0], m, [0]))))
    return [{"t0": round(a / sr, 6), "t1": round(b / sr, 6)} for a, b in zip(edges[0::2][:limit], edges[1::2][:limit])]


def code_digest() -> str:
    h = hashlib.sha256()
    for path in (Path(__file__), Path(rr.__file__)):
        h.update(path.read_bytes())
    return h.hexdigest()


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


# -- music checks: tempo, key, the beat grid, spectral balance and repetition -------------------------------------

PITCHES = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
FLATS = {"Db": "C#", "Eb": "D#", "Gb": "F#", "Ab": "G#", "Bb": "A#", "Cb": "B", "Fb": "E", "E#": "F", "B#": "C"}
KEYS = tuple(f"{p} {m}" for m in ("major", "minor") for p in PITCHES)
#: Krumhansl and Kessler's key profiles (C major, C minor), rotated for the other keys.
KK_MAJOR = (6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88)
KK_MINOR = (6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17)
#: The params that ask ``sound.measure`` for its music lanes.
MUSIC_PARAMS = ("bpm", "key", "beat_offset_s", "grid_division", "beat_tolerance_ms", "min_on_grid", "tempo_tolerance_pct",
                "balance", "max_repetition", "music_cue")
BALANCE_EDGES = (20.0, 60.0, 250.0, 1000.0, 4000.0, 8000.0, 20000.0)
BALANCE_BANDS = ("sub", "bass", "low_mid", "mid", "presence", "air")
#: Each band's share of the programme's energy, in dB, per profile: starting ranges from common mixing practice, to be
#: tuned by listening, never a rule of taste. ``bed`` is music under dialogue, which leaves the 1 to 4 kHz band free.
BALANCE_PROFILES: dict[str, tuple[tuple[float, float], ...]] = {
    "music": ((-24.0, -5.0), (-12.0, -1.0), (-16.0, -3.0), (-22.0, -7.0), (-32.0, -12.0), (-42.0, -16.0)),
    "bed": ((-26.0, -5.0), (-13.0, -1.0), (-17.0, -3.0), (-32.0, -12.0), (-38.0, -15.0), (-46.0, -19.0)),
    "dialogue": ((-70.0, -25.0), (-26.0, -7.0), (-11.0, -1.0), (-17.0, -3.0), (-30.0, -11.0), (-48.0, -20.0)),
    "ambience": ((-45.0, -4.0), (-24.0, -1.0), (-22.0, -2.0), (-26.0, -5.0), (-34.0, -9.0), (-48.0, -14.0)),
}


def parse_key(value: Any) -> str:
    """``A minor``, ``Am``, ``a min``, ``Bb major``, ``C#`` (major) as one of ``KEYS``."""
    if not isinstance(value, str):
        raise SoundRefusal("a key is a pitch and a mode, e.g. \"A minor\", \"Bb major\" or \"F#m\"")
    m = re.fullmatch(r"\s*([A-Ga-g])([#b]?)\s*(major|maj|minor|min|m|M)?\s*", value)
    if not m:
        raise SoundRefusal(f"{value!r} is not a key: a pitch and a mode, e.g. \"A minor\", \"Bb major\" or \"F#m\"")
    pitch = m.group(1).upper() + m.group(2)
    pitch = FLATS.get(pitch, pitch)
    mode = "minor" if (m.group(3) or "major") in ("minor", "min", "m") else "major"
    return f"{pitch} {mode}"


def _relative(key: str) -> str:
    pitch, mode = key.split()
    i = PITCHES.index(pitch)
    return f"{PITCHES[(i + 9) % 12]} minor" if mode == "major" else f"{PITCHES[(i + 3) % 12]} major"


def _spectra(mono, rate: int, size: int, hop: int, each: Callable[[Any, Any], None]) -> None:
    """``each(magnitudes, freqs)`` over the signal's STFT in chunks of 256 frames, so a long render is never held as
    one spectrogram."""
    import numpy as np  # noqa: PLC0415

    window = np.hanning(size).astype(np.float32)
    freqs = np.fft.rfftfreq(size, 1 / rate)
    frames = max(0, (len(mono) - size) // hop + 1)
    for start in range(0, frames, 256):
        idx = np.arange(start, min(frames, start + 256))
        block = np.stack([mono[i * hop:i * hop + size] for i in idx]).astype(np.float32) * window
        each(np.abs(np.fft.rfft(block, axis=1)), freqs)


def music_features(mono, rate: int) -> dict[str, Any]:
    """The music readings of one mono signal: an onset-strength envelope at about 94 frames a second, chroma and band
    energy every 0.5 s, and the summed chroma."""
    import numpy as np  # noqa: PLC0415

    hop_env, size_env = 512, 1024
    flux: list[Any] = []
    prev = [None]

    def on_env(mag, _freqs):
        logm = np.log1p(100 * mag)
        first = prev[0] if prev[0] is not None else logm[0]
        d = np.diff(np.vstack([first[None, :], logm]), axis=0)
        flux.append(np.maximum(d, 0).sum(axis=1))
        prev[0] = logm[-1]

    _spectra(mono, rate, size_env, hop_env, on_env)
    env = np.concatenate(flux) if flux else np.zeros(0)
    size, hop = 8192, rate // 2
    chroma_rows, band_rows = [], []
    pc_cache: dict[str, Any] = {}

    def on_slow(mag, freqs):
        if "pc" not in pc_cache:
            use = (freqs >= 55) & (freqs <= 5000)
            pc = np.zeros(len(freqs), dtype=int)
            pc[use] = (np.round(12 * np.log2(freqs[use] / 440.0)).astype(int) + 9) % 12
            pc_cache.update(pc=pc, use=use, bands=[(freqs >= lo) & (freqs < hi) for lo, hi in
                                                   zip(BALANCE_EDGES[:-1], BALANCE_EDGES[1:])])
        pc, use = pc_cache["pc"], pc_cache["use"]
        ch = np.zeros((len(mag), 12))
        for k in range(12):
            ch[:, k] = mag[:, use & (pc == k)].sum(axis=1)
        chroma_rows.append(ch)
        power = mag.astype(np.float64) ** 2
        band_rows.append(np.stack([power[:, b].sum(axis=1) for b in pc_cache["bands"]], axis=1))

    _spectra(mono, rate, size, hop, on_slow)
    chroma = np.vstack(chroma_rows) if chroma_rows else np.zeros((0, 12))
    bands = np.vstack(band_rows) if band_rows else np.zeros((0, len(BALANCE_BANDS)))
    return {"env": env, "env_rate": rate / hop_env, "chroma": chroma, "bands": bands, "slow_rate": rate / hop}


def estimate_tempo(env, env_rate: float, lo: float = 50.0, hi: float = 220.0) -> tuple[float | None, float]:
    """The tempo whose beat period best repeats the onset envelope (autocorrelation, with the double period's echo
    added), refined between lags; and how clear it is (0 to 1)."""
    import numpy as np  # noqa: PLC0415

    if len(env) < env_rate * 4:
        return None, 0.0
    e = env - env.mean()
    n = 1 << (2 * len(e) - 1).bit_length()
    ac = np.fft.irfft(np.abs(np.fft.rfft(e, n)) ** 2, n)[: len(e)]
    if ac[0] <= 0:
        return None, 0.0
    ac = ac / ac[0]
    lags = np.arange(int(env_rate * 60 / hi), min(len(ac) // 2, int(env_rate * 60 / lo) + 1))
    if not len(lags):
        return None, 0.0
    score = ac[lags] + 0.5 * ac[np.minimum(2 * lags, len(ac) - 1)]
    k = int(np.argmax(score))
    lag = float(lags[k])
    if 0 < k < len(lags) - 1:
        a, b, c = score[k - 1], score[k], score[k + 1]
        if a - 2 * b + c:
            lag += 0.5 * (a - c) / (a - 2 * b + c)
    return round(float(60 * env_rate / lag), 2), round(float(max(0.0, min(1.0, ac[lags[k]]))), 3)


def estimate_key(chroma_sum) -> tuple[str | None, float, dict[str, float]]:
    """The key whose Krumhansl-Kessler profile best correlates with the summed chroma, the margin over the next key,
    and every key's correlation."""
    import numpy as np  # noqa: PLC0415

    if not np.any(chroma_sum > 0):
        return None, 0.0, {}
    corr = {}
    for mode, prof in (("major", KK_MAJOR), ("minor", KK_MINOR)):
        for i, p in enumerate(PITCHES):
            corr[f"{p} {mode}"] = float(np.corrcoef(chroma_sum, np.roll(prof, i))[0, 1])
    ranked = sorted(corr, key=corr.get, reverse=True)
    return ranked[0], round(corr[ranked[0]] - corr[ranked[1]], 4), corr


def beat_phase(env, env_rate: float, bpm: float) -> float:
    """The time of the first beat that puts the most onset strength on a grid of ``bpm``."""
    import numpy as np  # noqa: PLC0415

    period = env_rate * 60 / bpm
    best, best_s = 0.0, -1.0
    for phase in np.arange(0, period, 0.5):
        idx = np.round(np.arange(phase, len(env), period)).astype(int)
        s = float(env[idx[idx < len(env)]].sum())
        if s > best_s:
            best, best_s = float(phase), s
    return best / env_rate


def repetition_share(chroma, bands, slow_rate: float, min_lag_s: float = 4.0, span: int = 4) -> float | None:
    """The share of the piece (in 0.5 s frames) whose next ``span`` frames repeat, at cosine 0.995 or more, a stretch
    at least ``min_lag_s`` earlier: how much of it is a copy of itself."""
    import numpy as np  # noqa: PLC0415

    feats = np.hstack([chroma, np.log1p(bands)]) if len(chroma) else np.zeros((0, 1))
    m = len(feats) - span + 1
    min_lag = int(round(min_lag_s * slow_rate))
    if m <= min_lag:
        return None
    win = np.hstack([feats[i:i + m] for i in range(span)])
    win = win - win.mean(axis=1, keepdims=True)
    norm = np.linalg.norm(win, axis=1)
    loud = norm > 1e-9
    win = win / np.maximum(norm, 1e-12)[:, None]
    sim = win @ win.T
    repeated = 0
    for i in range(min_lag, m):
        if loud[i] and float(np.max(sim[i, : i - min_lag + 1])) >= 0.995:
            repeated += 1
    return round(repeated / m, 4)


def music_checks(x, rate: int, params: Mapping[str, Any], cue: Mapping[str, Any] | None, found_onsets: Sequence[float],
                 tool: str) -> tuple[list[dict[str, Any]], dict[str, float], dict[str, Any], dict[str, Any]]:
    """The music lanes of ``sound.measure``: tempo and key against the cue (or ``bpm`` and ``key``), onsets on the
    beat grid, spectral balance against a profile, and repetition. Returns checks, quality, thresholds and readings."""
    import numpy as np  # noqa: PLC0415

    mono = x.mean(axis=1)
    f = music_features(mono, rate)
    checks, quality, thresholds = [], {}, {}
    bpm_want = params.get("bpm", (cue or {}).get("bpm"))
    key_want = params.get("key", (cue or {}).get("key"))
    est_bpm, clarity = estimate_tempo(f["env"], f["env_rate"])
    chroma_sum = f["chroma"].sum(axis=0) if len(f["chroma"]) else np.zeros(12)
    est_key, margin, _ = estimate_key(chroma_sum)
    readings: dict[str, Any] = {"tempo_bpm": est_bpm, "tempo_clarity": clarity, "key": est_key, "key_margin": margin}
    if bpm_want is None:
        checks.append(rr.check("tempo_bpm", "blocker", "not_applicable", est_bpm, None, tool=tool,
                               reason="no bpm asked for (params.bpm or the music cue's bpm)"))
    else:
        bpm_want = float(bpm_want)
        tol = float(params.get("tempo_tolerance_pct", 2.0)) / 100
        window = [round(bpm_want * (1 - tol), 2), round(bpm_want * (1 + tol), 2)]
        thresholds["tempo_bpm"] = window
        if est_bpm is None:
            checks.append(rr.not_measured("tempo_bpm", "blocker", window, tool=tool,
                                          reason="under 4 s of audio, or no onsets to time"))
        else:
            folded = float(min((est_bpm * r for r in (0.5, 1.0, 2.0)), key=lambda b: abs(b - bpm_want)))
            ok = abs(folded - bpm_want) <= bpm_want * tol
            checks.append(rr.check("tempo_bpm", "blocker", "pass" if ok else "fail", round(folded, 2), window, tool=tool,
                                   reason=(None if ok and folded == est_bpm else
                                           f"heard at {est_bpm} bpm, half or double the asked tempo" if ok else
                                           "the render's beat is not the cue's tempo")))
            if ok:
                quality["tempo_bpm"] = 1.0 if folded == est_bpm else 0.75
    if key_want is None:
        checks.append(rr.check("key", "blocker", "not_applicable", est_key, None, tool=tool,
                               reason="no key asked for (params.key or the music cue's key)"))
    else:
        want = parse_key(key_want)
        thresholds["key"] = want
        if est_key is None:
            checks.append(rr.not_measured("key", "blocker", want, tool=tool, reason="no pitched energy from 55 Hz to 5 kHz"))
        else:
            same, relative = est_key == want, est_key == _relative(want)
            checks.append(rr.check("key", "blocker", "pass" if same or relative else "fail", est_key, want, tool=tool,
                                   reason=None if same else (f"heard as {est_key}, the relative key" if relative
                                                             else f"heard as {est_key}")))
            if same or relative:
                quality["key"] = 1.0 if same else 0.5
    if bpm_want is None:
        checks.append(rr.check("onsets_on_beat_grid", "warning", "not_applicable", None, None, tool=tool,
                               reason="no bpm asked for, so no grid to hold the onsets to"))
    else:
        beat_s = 60 / bpm_want
        if "beat_offset_s" in params:
            offset, anchored = float(params["beat_offset_s"]), "params.beat_offset_s"
        elif cue is not None:
            offset, anchored = float(cue["start_s"]), "the cue's start"
        else:
            offset, anchored = beat_phase(f["env"], f["env_rate"], bpm_want), "the best-fitting phase"
        grid = beat_s / int(params.get("grid_division", 4))
        tol_ms = float(params.get("beat_tolerance_ms", 35.0))
        off = [float(t) for t in found_onsets if abs(((t - offset) / grid) - round((t - offset) / grid)) * grid * 1000 > tol_ms]
        share = round(1 - len(off) / len(found_onsets), 4) if found_onsets else None
        want_share = float(params.get("min_on_grid", 0.8))
        thresholds["onsets_on_beat_grid"] = want_share
        readings["beat_offset_s"], readings["beat_anchor"] = round(offset, 4), anchored
        if share is None:
            checks.append(rr.check("onsets_on_beat_grid", "warning", "not_applicable", None, want_share, tool=tool,
                                   reason="no onsets were found"))
        else:
            checks.append(rr.check("onsets_on_beat_grid", "warning", "pass" if share >= want_share else "fail", share,
                                   [want_share, 1], tool=tool, where=[{"t0": round(t, 4), "t1": round(t, 4)} for t in off[:20]],
                                   reason=None if share >= want_share else
                                   f"{len(off)} onset(s) more than {tol_ms:g} ms off the 1/{int(params.get('grid_division', 4))} beat grid"))
            quality["onsets_on_beat_grid"] = share
    profile = params.get("balance")
    if profile is None:
        checks.append(rr.check("spectral_balance_db", "warning", "not_applicable", None, None, tool=tool,
                               reason="no balance profile asked for"))
    else:
        total = f["bands"].sum(axis=0)
        shares = 10 * np.log10(np.maximum(total, 1e-30) / max(float(total.sum()), 1e-30))
        ranges = BALANCE_PROFILES[profile]
        worst, outside = 0.0, []
        for name, value, (lo, hi) in zip(BALANCE_BANDS, shares, ranges):
            miss = lo - value if value < lo else value - hi if value > hi else 0.0
            if miss > 0:
                outside.append(f"{name} {value:.1f} dB outside [{lo:g}, {hi:g}]")
            worst = max(worst, float(miss))
        thresholds["spectral_balance_db"] = {"profile": profile, **{b: list(r) for b, r in zip(BALANCE_BANDS, ranges)}}
        readings["band_share_db"] = {b: round(float(v), 2) for b, v in zip(BALANCE_BANDS, shares)}
        checks.append(rr.check("spectral_balance_db", "warning", "pass" if not outside else "fail", round(worst, 2), 0,
                               tool=tool, reason="; ".join(outside) or None))
        quality["spectral_balance_db"] = max(0.0, 1 - worst / 12)
    rep = repetition_share(f["chroma"], f["bands"], f["slow_rate"])
    readings["repetition_share"] = rep
    max_rep = params.get("max_repetition")
    if max_rep is None and cue is None:
        checks.append(rr.check("repetition_share", "warning", "not_applicable", rep, None, tool=tool,
                               reason="no max_repetition asked for"))
    elif rep is None:
        checks.append(rr.check("repetition_share", "warning", "not_applicable", None, None, tool=tool,
                               reason="too short to repeat itself (under 6 s)"))
    else:
        limit = float(0.8 if max_rep is None else max_rep)
        thresholds["repetition_share"] = limit
        checks.append(rr.check("repetition_share", "warning", "pass" if rep <= limit else "fail", rep, limit, tool=tool,
                               reason=None if rep <= limit else "most of the piece is an exact copy of an earlier stretch"))
    return checks, quality, thresholds, readings


def measure(src: Path, params: Mapping[str, Any], ffmpeg: str | None, cues_path: Path | None = None,
            reference: Path | None = None) -> dict[str, Any]:
    """One render's health as a ``studio.report.v1`` (``render/run_record.py``'s ``metrics_doc``): loudness, true
    peak, clipping, silence and gaps, and, given a resolved cue sheet (``out/cues.json`` of ``sound.cues``), whether an
    onset lands within ``tolerance_frames`` at ``fps`` of each cue that expects one; given a ``reference`` render,
    whether the two are the same (render twice, equal). Score and verdict follow from the checks."""
    import numpy as np  # noqa: PLC0415

    tool = "render-box sound v1"
    x, sr = decode(src, ffmpeg)
    seconds = len(x) / sr if sr else 0.0
    checks: list[dict[str, Any]] = []
    quality: dict[str, float] = {}
    thresholds: dict[str, Any] = {}

    lufs = integrated_lufs(x, sr)
    target = params.get("target_lufs")
    if target is None:
        checks.append(rr.check("loudness_integrated_lufs", "warning", "not_applicable", lufs, None, tool=tool,
                               reason="no target_lufs was asked for"))
    else:
        tol = float(params.get("tolerance_lu", 1.0))
        window = [round(float(target) - tol, 3), round(float(target) + tol, 3)]
        thresholds["loudness_integrated_lufs"] = window
        if lufs is None:
            checks.append(rr.check("loudness_integrated_lufs", "warning", "fail", None, window, tool=tool,
                                   reason="every block is below the -70 LUFS absolute gate"))
        else:
            ok = abs(lufs - float(target)) <= tol
            checks.append(rr.check("loudness_integrated_lufs", "warning", "pass" if ok else "fail", lufs, window,
                                   tool=tool))
            if ok:
                quality["loudness_integrated_lufs"] = 1.0 - abs(lufs - float(target)) / tol if tol else 1.0

    tp, ceiling = true_peak_dbfs(x), float(params.get("max_true_peak_dbtp", -1.0))
    thresholds["true_peak_dbtp"] = ceiling
    checks.append(rr.check("true_peak_dbtp", "blocker", "pass" if tp <= ceiling else "fail", tp, ceiling, tool=tool,
                           reason=None if tp <= ceiling else "4x oversampled true peak above the ceiling"))

    clipped = np.abs(x).max(axis=1) >= 0.999 if len(x) else np.zeros(0, bool)
    n_clipped = int(clipped.sum())
    thresholds["clipping_samples"] = 0
    checks.append(rr.check("clipping_samples", "blocker", "pass" if n_clipped == 0 else "fail", n_clipped, 0,
                           tool=tool, where=_spans(clipped, sr),
                           reason=None if n_clipped == 0 else "samples at or above 0.999 of full scale"))

    gate = 10 ** (float(params.get("silence_dbfs", -60.0)) / 20.0)
    thresholds["silence_dbfs"] = float(params.get("silence_dbfs", -60.0))
    loud = np.abs(x).max(axis=1) > gate if len(x) else np.zeros(0, bool)
    checks.append(rr.check("silent_throughout", "blocker", "pass" if loud.any() else "fail", 0 if loud.any() else 1,
                           0, tool=tool, reason=None if loud.any() else "nothing rises above silence_dbfs"))
    lead = int(np.argmax(loud)) / sr if loud.any() else seconds
    trail = (len(loud) - 1 - int(np.argmax(loud[::-1]))) / sr if loud.any() else 0.0
    win = int(0.01 * sr) or 1
    frames = loud[:len(loud) // win * win].reshape(-1, win).any(axis=1) if len(loud) >= win else loud
    first = int(np.argmax(frames)) if frames.any() else len(frames)
    last = len(frames) - int(np.argmax(frames[::-1])) if frames.any() else 0
    gap, longest, longest_end = 0, 0, 0
    for k in range(first, last):
        gap = 0 if frames[k] else gap + 1
        if gap > longest:
            longest, longest_end = gap, k + 1
    longest_s = round(longest * win / sr, 4)
    max_gap = float(params.get("max_gap_s", 0)) or None
    gap_where = [{"t0": round((longest_end - longest) * win / sr, 4), "t1": round(longest_end * win / sr, 4)}] \
        if longest else []
    if max_gap is None:
        checks.append(rr.check("longest_gap_s", "warning", "not_applicable", longest_s, None, tool=tool,
                               where=gap_where, reason="no max_gap_s was asked for"))
    else:
        thresholds["longest_gap_s"] = max_gap
        checks.append(rr.check("longest_gap_s", "warning", "pass" if longest_s <= max_gap else "fail", longest_s,
                               max_gap, tool=tool, where=gap_where))

    found = onsets(x, sr, sensitivity=float(params.get("sensitivity", 1.5)))
    cue_rows = []
    if cues_path is None:
        checks.append(rr.check("cue_onsets_on_time", "blocker", "not_applicable", None, None, tool=tool,
                               reason="no cue sheet was sent"))
    else:
        sheet = json.loads(cues_path.read_text())
        fps, frames_tol = float(params.get("fps", 24)), float(params.get("tolerance_frames", 1))
        thresholds["cue_onset_tolerance_frames"], thresholds["fps"] = frames_tol, fps
        # A render named as one cue (music_cue) carries only that cue's track: the other tracks' onsets are not in it.
        own = next((c for c in sheet.get("cues") or [] if c.get("id") == params.get("music_cue")), None)
        for cue in sheet.get("cues") or []:
            if not cue.get("onset") or (own is not None and cue.get("track") != own.get("track")):
                continue
            t = float(cue["start_s"])
            near = min(found, key=lambda o: abs(o - t)) if found else None
            off = None if near is None else (near - t) * fps
            cue_rows.append({"cue": cue["id"], "start_s": t, "onset_s": near,
                             "offset_frames": None if off is None else round(off, 3),
                             "pass": off is not None and abs(off) <= frames_tol})
        hits = sum(1 for r in cue_rows if r["pass"])
        missed = [{"t0": r["start_s"], "t1": r["start_s"], "frame": round(r["start_s"] * fps)}
                  for r in cue_rows if not r["pass"]]
        if not cue_rows:
            checks.append(rr.check("cue_onsets_on_time", "blocker", "not_applicable", 0, 0, tool=tool,
                                   reason="no cue in the sheet expects an onset"))
        else:
            checks.append(rr.check("cue_onsets_on_time", "blocker", "pass" if hits == len(cue_rows) else "fail", hits,
                                   len(cue_rows), tool=tool, where=missed,
                                   reason=None if not missed else f"{len(missed)} cue(s) without an onset within "
                                                                  f"{frames_tol:g} frame(s)"))

    music = None
    cue = None
    if params.get("music_cue") is not None:
        if cues_path is None:
            raise SoundRefusal("params.music_cue names a cue of params.cues: send the cue sheet too")
        rows = json.loads(cues_path.read_text()).get("cues") or []
        cue = next((r for r in rows if r.get("id") == params["music_cue"]), None)
        if cue is None:
            raise SoundRefusal(f"the cue sheet has no cue {params['music_cue']!r}")
    if cue is not None or any(k in params for k in MUSIC_PARAMS):
        more, more_quality, more_thresholds, music = music_checks(x, sr, params, cue, found, tool)
        checks += more
        quality.update(more_quality)
        thresholds.update(more_thresholds)

    if reference is None:
        checks.append(rr.check("determinism_null_dbfs", "blocker", "not_applicable", None, None, tool=tool,
                               reason="no reference render was sent"))
    else:
        y, rate2 = decode(reference, ffmpeg)
        same_shape = rate2 == sr and y.shape == x.shape
        diff = float(np.max(np.abs(x - y))) if same_shape and len(x) else (0.0 if same_shape else None)
        null_db = None if diff is None else round(20 * math.log10(max(diff, 1e-12)), 2)
        limit = float(params.get("null_dbfs", -120.0))
        thresholds["determinism_null_dbfs"] = limit
        ok = null_db is not None and null_db <= limit
        checks.append(rr.check("determinism_null_dbfs", "blocker", "pass" if ok else "fail", null_db, limit,
                               tool=tool, reason=None if ok else ("the reference differs in rate or length"
                                                                  if null_db is None else "the renders differ")))

    peak = float(np.max(np.abs(x))) if len(x) else 0.0
    runs = len(_spans(clipped, sr, limit=1 << 30)) if len(x) else 0
    inputs = {src.name: _sha256(src)}
    for extra_input in (cues_path, reference):
        if extra_input is not None:
            inputs[extra_input.name] = _sha256(extra_input)
    doc = rr.metrics_doc("sound.measure", inputs=inputs, thresholds=thresholds, checks=checks,
                         code_digest=code_digest(), quality=quality, extra={
                             "subject": {"name": src.name, "sha256": inputs[src.name], "duration_s": round(seconds, 6),
                                         "sample_rate": sr, "channels": int(x.shape[1])},
                             "readings": {"integrated_lufs": lufs, "sample_peak_dbfs": round(20 * math.log10(max(peak, 1e-12)), 2),
                                          "true_peak_dbtp": tp, "clipping_runs": runs, "lead_silence_s": round(lead, 4),
                                          "tail_silence_s": round(max(0.0, seconds - trail - 1 / sr), 4),
                                          "longest_gap_s": longest_s},
                             "onsets_s": found[:2000], "cues": cue_rows, **({"music": music} if music else {})})
    problems = rr.metrics_problems(doc)
    if problems:   # a measure that breaks its own record's rules is a bug, never a report
        raise RuntimeError(f"the report breaks its rules: {problems[0]}")
    return doc


# -- designed sounds, foley from physics contacts, and the mix ------------------------------------------------------
#
# Every sound here is made by code (modal impacts, filtered noise, sweeps), so it carries no sample licence. A mix's
# room is a caller's IR input or a synthetic decaying-noise room built from its rt60.

DESIGN_SCHEMA = "studio.sound_design.v1"
FOLEY_MAP_SCHEMA = "studio.foley_map.v1"
MIX_SCHEMA = "studio.mix.v1"
DESIGN_KINDS = ("impact", "whoosh", "riser", "boom")
#: Modal presets: (fundamental Hz, [(frequency ratio, decay s, amplitude)], noise transient s, noise lowpass Hz).
MATERIALS: dict[str, tuple[float, tuple[tuple[float, float, float], ...], float, float]] = {
    "wood": (220.0, ((1.0, 0.09, 1.0), (2.57, 0.06, 0.55), (4.2, 0.035, 0.3), (6.3, 0.02, 0.15)), 0.004, 4000.0),
    "metal": (520.0, ((1.0, 1.2, 1.0), (2.76, 0.9, 0.7), (5.40, 0.6, 0.45), (8.93, 0.4, 0.3), (13.34, 0.3, 0.2)),
              0.002, 9000.0),
    "glass": (1250.0, ((1.0, 0.6, 1.0), (2.32, 0.4, 0.6), (4.25, 0.3, 0.35), (6.63, 0.2, 0.2)), 0.0015, 12000.0),
    "stone": (150.0, ((1.0, 0.05, 1.0), (1.8, 0.04, 0.6), (3.1, 0.03, 0.4), (4.7, 0.02, 0.25)), 0.008, 3000.0),
    "plastic": (400.0, ((1.0, 0.05, 1.0), (2.2, 0.035, 0.5), (3.9, 0.02, 0.25)), 0.003, 6000.0),
    "cloth": (0.0, (), 0.04, 1500.0),
    "flesh": (90.0, ((1.0, 0.06, 1.0), (2.1, 0.03, 0.3)), 0.012, 1200.0),
    "dirt": (60.0, ((1.0, 0.08, 1.0),), 0.09, 2000.0),
}
#: Delivery profiles: integrated loudness target (LUFS, whole programme), its tolerance (LU) and the true-peak ceiling.
PROFILES = {"film": (-27.0, 2.0, -2.0), "broadcast": (-23.0, 1.0, -1.0), "streaming": (-16.0, 1.0, -1.0),
            "social": (-14.0, 1.0, -1.0)}
MIX_LANES = ("dialogue", "music", "foley", "ambience")
#: Octave bands for the dialogue masking check, with ANSI S3.5 octave-band importance weights.
SPEECH_BANDS = ((250.0, 0.0617), (500.0, 0.1671), (1000.0, 0.2373), (2000.0, 0.2648), (4000.0, 0.2142))
MIX_SECONDS_MAX = 900.0
MIX_CLIPS_MAX = 400
FOLEY_HITS_MAX = 4000
DESIGN_SOUNDS_MAX = 64


def _rng(seed: Any):
    import numpy as np  # noqa: PLC0415

    return np.random.default_rng(int(hashlib.sha256(str(seed).encode()).hexdigest()[:15], 16))


def _num(spec: Mapping[str, Any], key: str, default: float, lo: float, hi: float, what: str) -> float:
    value = spec.get(key, default)
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not lo <= float(value) <= hi:
        raise SoundRefusal(f"{what}.{key} is a number from {lo:g} to {hi:g}")
    return float(value)


def _stft_noise(n: int, rate: int, centre_hz, width_oct: float, seed: Any):
    """White noise shaped, frame by frame, by a band of ``width_oct`` octaves around ``centre_hz`` (one value a
    frame): a time-varying band-pass by a 1024-point STFT, overlap-added back."""
    import numpy as np  # noqa: PLC0415

    hop, size = 256, 1024
    frames = max(1, (n + size) // hop)
    noise = _rng(seed).standard_normal(frames * hop + size)
    window = np.hanning(size)
    freqs = np.fft.rfftfreq(size, 1 / rate)
    logf = np.log2(np.maximum(freqs, 1.0))
    out = np.zeros(frames * hop + size)
    norm = np.zeros_like(out)
    centres = np.asarray(centre_hz, dtype=float)
    for k in range(frames):
        c = centres[min(len(centres) - 1, int(k * len(centres) / frames))]
        mask = np.exp(-0.5 * ((logf - math.log2(max(c, 20.0))) / max(width_oct / 2, 0.05)) ** 2)
        seg = np.fft.irfft(np.fft.rfft(noise[k * hop:k * hop + size] * window) * mask, size) * window
        out[k * hop:k * hop + size] += seg
        norm[k * hop:k * hop + size] += window ** 2
    y = out / np.maximum(norm, 1e-6)
    return y[size // 2:size // 2 + n]


def _onepole_lowpass(x, rate: int, hz: float):
    import numpy as np  # noqa: PLC0415

    if hz <= 0 or hz >= rate / 2:
        return x
    a = math.exp(-2 * math.pi * hz / rate)
    return _lfilter(x, np.array([1 - a]), np.array([1.0, -a]))


def design_one(spec: Mapping[str, Any], rate: int, where: str):
    """One designed sound as mono float64 samples, peak 1 before its level: a modal ``impact`` of a material, a
    band-swept noise ``whoosh``, a rising noise-and-sine ``riser`` or a falling sub ``boom``."""
    import numpy as np  # noqa: PLC0415

    kind = spec.get("kind")
    if kind not in DESIGN_KINDS:
        raise SoundRefusal(f"{where}.kind is one of {', '.join(DESIGN_KINDS)}")
    length = _num(spec, "length_s", {"impact": 0.8, "whoosh": 1.2, "riser": 4.0, "boom": 2.5}[kind], 0.02, 60.0, where)
    seed = spec.get("seed", 0)
    rng = _rng(seed)
    n = int(round(length * rate))
    t = np.arange(n) / rate
    if kind == "impact":
        material = spec.get("material", "wood")
        if material not in MATERIALS:
            raise SoundRefusal(f"{where}.material is one of {', '.join(MATERIALS)}")
        f0, modes, transient, lowpass = MATERIALS[material]
        f0 = _num(spec, "pitch_hz", f0 or 100.0, 20.0, 12000.0, where) if "pitch_hz" in spec else f0
        bright = _num(spec, "brightness", 0.5, 0.0, 1.0, where)
        y = np.zeros(n)
        for ratio, decay, amp in modes:
            f = f0 * ratio * (1 + rng.uniform(-0.03, 0.03))
            if f >= rate / 2:
                continue
            a = amp * rng.uniform(0.8, 1.2) * (bright + (1 - bright) / ratio)
            y += a * np.sin(2 * np.pi * f * t + rng.uniform(0, 2 * np.pi)) * np.exp(-t / decay)
        burst = rng.standard_normal(n) * np.exp(-t / transient)
        y += _onepole_lowpass(burst, rate, lowpass * (0.5 + bright)) * (1.5 if not modes else 0.6)
        attack = min(n, int(0.0005 * rate) + 1)
        y[:attack] *= np.linspace(0, 1, attack)
    elif kind == "whoosh":
        lo = _num(spec, "low_hz", 300.0, 20.0, 20000.0, where)
        hi = _num(spec, "high_hz", 3000.0, 20.0, 20000.0, where)
        peak_at = _num(spec, "peak_at", 0.6, 0.05, 0.95, where)
        u = np.linspace(0, 1, 200)
        centre = lo * (hi / lo) ** np.where(u < peak_at, u / peak_at, (1 - u) / (1 - peak_at))
        y = _stft_noise(n, rate, centre, 1.2, seed)
        env = np.where(t / length < peak_at, (t / length / peak_at) ** 2, ((1 - t / length) / (1 - peak_at)) ** 1.5)
        y = y * env
    elif kind == "riser":
        lo = _num(spec, "low_hz", 200.0, 20.0, 20000.0, where)
        hi = _num(spec, "high_hz", 6000.0, 20.0, 20000.0, where)
        u = np.linspace(0, 1, 400)
        y = _stft_noise(n, rate, lo * (hi / lo) ** u, 1.5, seed)
        sweep_lo, sweep_hi = lo / 2, min(hi / 2, rate / 2.5)
        phase = 2 * np.pi * sweep_lo * length / math.log(sweep_hi / sweep_lo) * ((sweep_hi / sweep_lo) ** (t / length) - 1)
        y = y / (np.max(np.abs(y)) or 1) + 0.5 * np.sin(phase)
        y = y * (np.exp(3 * t / length) - 1) / (math.e ** 3 - 1)
        tail = min(n, int(0.02 * rate))
        y[n - tail:] *= np.linspace(1, 0, tail)
    else:   # boom
        f_hi = _num(spec, "high_hz", 120.0, 20.0, 400.0, where)
        f_lo = _num(spec, "low_hz", 35.0, 15.0, 200.0, where)
        decay = _num(spec, "decay_s", length / 3, 0.02, 60.0, where)
        freq = f_lo + (f_hi - f_lo) * np.exp(-t / 0.08)
        y = np.sin(2 * np.pi * np.cumsum(freq) / rate) * np.exp(-t / decay)
        y += 0.3 * _onepole_lowpass(rng.standard_normal(n) * np.exp(-t / 0.01), rate, 2500.0)
    peak = float(np.max(np.abs(y))) if n else 0.0
    return y / peak if peak > 0 else y


def sound_design(doc: Mapping[str, Any], out: Path, rate: int) -> dict[str, Any]:
    """``out/design/<id>.wav`` for each designed sound of a ``studio.sound_design.v1`` text, each at its own sample
    peak (``peak_dbfs``, default -3), and ``out/metrics.json``: each sound sounds, reaches its peak within 0.1 dB
    without clipping, and is its asked length."""
    import numpy as np  # noqa: PLC0415

    if doc.get("schema", DESIGN_SCHEMA) != DESIGN_SCHEMA or not isinstance(doc.get("sounds"), list) or not doc["sounds"]:
        raise SoundRefusal(f"a design text is {{schema: {DESIGN_SCHEMA}, sounds: [{{id, kind, ...}}]}}")
    if len(doc["sounds"]) > DESIGN_SOUNDS_MAX:
        raise SoundRefusal(f"one design call makes at most {DESIGN_SOUNDS_MAX} sounds")
    tool, checks, made, seen = "render-box sound v1", [], [], set()
    for k, spec in enumerate(doc["sounds"]):
        where = f"sounds[{k}]"
        sid = spec.get("id") if isinstance(spec, Mapping) else None
        if not isinstance(sid, str) or not ID.match(sid) or sid in seen:
            raise SoundRefusal(f"{where}.id is a unique name of letters, digits, _ . -")
        seen.add(sid)
        level = _num(spec, "peak_dbfs", -3.0, -60.0, -0.1, where)
        y = design_one(spec, rate, where) * 10 ** (level / 20)
        path = out / "design" / f"{sid}.wav"
        write_wav(path, y, rate, 24)
        back, _ = read_wav(path)
        peak_db = round(20 * math.log10(max(float(np.max(np.abs(back))), 1e-12)), 2)
        audible = bool(np.max(np.abs(back)) > 10 ** (-60 / 20))
        checks.append(rr.check(f"{sid}.audible", "blocker", "pass" if audible else "fail", int(audible), 1, tool=tool))
        ok_peak = abs(peak_db - level) <= 0.1 and peak_db < 0
        checks.append(rr.check(f"{sid}.peak_dbfs", "blocker", "pass" if ok_peak else "fail", peak_db,
                               [round(level - 0.1, 2), round(level + 0.1, 2)], tool=tool))
        asked = len(y) / rate
        checks.append(rr.check(f"{sid}.length_s", "blocker", "pass" if len(back) == len(y) else "fail",
                               round(len(back) / rate, 6), round(asked, 6), tool=tool))
        made.append({"id": sid, "kind": spec["kind"], "path": f"design/{sid}.wav", "length_s": round(asked, 6),
                     "peak_dbfs": peak_db, "true_peak_dbtp": true_peak_dbfs(back), "sha256": _sha256(path)})
    return {"checks": checks, "extra": {"sounds": made, "rate": rate}}


# -- foley from contact events -----------------------------------------------------------------------------------

def read_contact_events(doc: Mapping[str, Any], row: Any) -> tuple[list[dict[str, Any]], int]:
    """Contact events as ``[{t, a, b, ga, gb, impulse_ns, pos}]`` from ``physics.measure``'s (or ``physics.run``'s)
    ``measures.json`` (one row: ``row`` names it, default the first) or from ``{"events": [{t, a, b, impulse_ns}]}``;
    and how many events the physics run had to drop."""
    if isinstance(doc.get("rows"), list):
        rows = doc["rows"]
        chosen = next((r for r in rows if str(r.get("id")) == str(row)), None) if row is not None else (rows[0] if rows else None)
        if chosen is None:
            raise SoundRefusal(f"the events input has no row {row!r}" if row is not None else "the events input has no rows")
        if "contact_events" not in chosen:
            raise SoundRefusal("this physics result was measured without contacts: measure it again with measures "
                               "contacts (physics.measure), sampled at stride 1 for sound")
        raw = [{"t": e.get("t"), "a": e.get("body1"), "b": e.get("body2"), "ga": e.get("geom1"), "gb": e.get("geom2"),
                "impulse_ns": e.get("impulse_ns"), "pos": e.get("pos")} for e in chosen["contact_events"]]
        dropped = int(chosen.get("contact_events_dropped") or 0)
    elif isinstance(doc.get("events"), list):
        raw = [{"t": e.get("t"), "a": e.get("a"), "b": e.get("b"), "ga": e.get("a"), "gb": e.get("b"),
                "impulse_ns": e.get("impulse_ns"), "pos": e.get("pos")} for e in doc["events"]]
        dropped = 0
    else:
        raise SoundRefusal("the events input is physics measures.json ({rows: [{contact_events}]}) or "
                           "{events: [{t, a, b, impulse_ns}]}")
    events = []
    for k, e in enumerate(raw):
        if not isinstance(e["t"], (int, float)) or e["t"] < 0 or not isinstance(e["impulse_ns"], (int, float)):
            raise SoundRefusal(f"event {k} needs a time t >= 0 and an impulse_ns")
        events.append(e)
    events.sort(key=lambda e: (e["t"], str(e["a"]), str(e["b"])))
    return events, dropped


def _material(names: Sequence[Any], materials: Mapping[str, str]) -> str | None:
    import fnmatch  # noqa: PLC0415

    for name in names:
        if isinstance(name, str):
            if name in materials:
                return materials[name]
            for pattern, material in materials.items():
                if pattern != "*" and fnmatch.fnmatchcase(name, pattern):
                    return material
    return materials.get("*")


def foley_events(events: Sequence[Mapping[str, Any]], fmap: Mapping[str, Any], inputs: Sequence[str], rate: int,
                 duration_s: float | None, ffmpeg: str | None):
    """Timed foley hits from contact events: each event's two materials (``materials``: a body or geom name, or a
    glob, to a material; ``*`` the default) choose a ``pairs`` entry (``"a+b"`` sorted, ``*`` wildcards): samples
    the call sent (one picked per hit, deterministically) or a designed impact of the pair's materials. The impulse
    sets the level: ``gain_db + db_per_decade * log10(impulse / ref_impulse_ns)``, at most ``max_db``; under
    ``floor_db`` it makes no sound. Hits of one pair closer than ``min_gap_s`` keep the stronger. Returns the stereo
    track and the hits."""
    import numpy as np  # noqa: PLC0415

    if fmap.get("schema", FOLEY_MAP_SCHEMA) != FOLEY_MAP_SCHEMA:
        raise SoundRefusal(f"a foley map is a {FOLEY_MAP_SCHEMA}")
    materials = fmap.get("materials") or {}
    if not isinstance(materials, Mapping) or not all(isinstance(v, str) for v in materials.values()):
        raise SoundRefusal("map.materials maps body or geom names (or globs, * for the rest) to a material name")
    pairs = fmap.get("pairs") or {}
    if not isinstance(pairs, Mapping):
        raise SoundRefusal("map.pairs maps a material pair \"a+b\" (or a wildcard *) to {samples: [...]} or {design: material}")
    level = fmap.get("level") or {}
    ref = _num(level, "ref_impulse_ns", 1.0, 1e-9, 1e9, "map.level")
    per_decade = _num(level, "db_per_decade", 20.0, 0.0, 60.0, "map.level")
    max_db = _num(level, "max_db", 0.0, -60.0, 12.0, "map.level")
    floor_db = _num(level, "floor_db", -45.0, -120.0, 0.0, "map.level")
    gain = _num(fmap, "gain_db", -6.0, -60.0, 12.0, "map")
    gap = _num(fmap, "min_gap_s", 0.03, 0.0, 2.0, "map")
    pan_width = _num(fmap, "pan_width_m", 0.0, 0.0, 1000.0, "map")
    cache: dict[str, Any] = {}

    def entry(ma: str, mb: str) -> Mapping[str, Any] | None:
        a, b = sorted((ma, mb))
        for key in (f"{a}+{b}", f"{a}+*", f"{b}+*", f"*+{a}", f"*+{b}", "*"):
            if key in pairs:
                return pairs[key]
        return None

    hits, unmapped, quiet, merged, last = [], [], 0, 0, {}
    for k, e in enumerate(events):
        ma, mb = _material((e["ga"], e["a"]), materials), _material((e["gb"], e["b"]), materials)
        if ma is None or mb is None:
            unmapped.append(e)
            continue
        impulse = max(float(e["impulse_ns"]), 1e-12)
        db = min(max_db, gain + per_decade * math.log10(impulse / ref))
        if db < floor_db:
            quiet += 1
            continue
        pair = "+".join(sorted((ma, mb)))
        prev = last.get(pair)
        if prev is not None and e["t"] - prev["t"] < gap:
            merged += 1
            if db > prev["gain_db"]:
                prev.update(gain_db=round(db, 2), impulse_ns=impulse)
            continue
        choice = entry(ma, mb)
        if choice is None:
            sound = {"design": ma if MATERIALS[ma][1] or not MATERIALS[mb][1] else mb, "with": mb}
        elif isinstance(choice.get("samples"), list) and choice["samples"]:
            names = choice["samples"]
            if not all(n in inputs for n in names):
                raise SoundRefusal(f"map.pairs[{pair}].samples lists the call's audio inputs")
            sound = {"sample": names[int(hashlib.sha256(f"{pair}:{k}".encode()).hexdigest(), 16) % len(names)]}
        elif isinstance(choice.get("design"), str) and choice["design"] in MATERIALS:
            sound = {"design": choice["design"], "with": None}
        else:
            raise SoundRefusal(f"map.pairs entry for {pair} is {{samples: [inputs]}} or {{design: material}}")
        x = e.get("pos")
        pan = max(-1.0, min(1.0, float(x[0]) / pan_width)) if pan_width and isinstance(x, list) and x else 0.0
        hit = {"t": round(float(e["t"]), 6), "a": e["a"], "b": e["b"], "materials": pair, "impulse_ns": impulse,
               "gain_db": round(db, 2), "pan": round(pan, 3), **sound, "seed": f"{pair}:{k}"}
        hits.append(hit)
        last[pair] = hit
    if len(hits) > FOLEY_HITS_MAX:
        raise SoundRefusal(f"{len(hits)} hits is more than {FOLEY_HITS_MAX}: raise floor_db or min_gap_s, or split the events")
    end = max((h["t"] for h in hits), default=0.0) + 1.5
    seconds = float(duration_s) if duration_s is not None else end
    n = int(round(seconds * rate))
    track = np.zeros((n, 2))
    for h in hits:
        if "sample" in h:
            if h["sample"] not in cache:
                cache[h["sample"]] = decode_at(Path(h["sample"]), ffmpeg, rate).mean(axis=1)
            y = cache[h["sample"]]
        else:
            y = design_one({"kind": "impact", "material": h["design"], "seed": h["seed"], "length_s": 1.5},
                           rate, "hit")
            if h.get("with") and h["with"] != h["design"]:
                y = 0.7 * y + 0.3 * design_one({"kind": "impact", "material": h["with"], "seed": h["seed"] + "b",
                                                "length_s": 1.5}, rate, "hit")
        start = int(round(h["t"] * rate))
        if start >= n:
            continue
        seg = y[: n - start] * 10 ** (h["gain_db"] / 20)
        theta = (h["pan"] + 1) * math.pi / 4
        track[start:start + len(seg), 0] += seg * math.cos(theta) * math.sqrt(2)
        track[start:start + len(seg), 1] += seg * math.sin(theta) * math.sqrt(2)
    return track, hits, {"unmapped": unmapped, "too_quiet": quiet, "merged": merged}


def foley_report(track, rate: int, hits: Sequence[Mapping[str, Any]], counts: Mapping[str, Any], dropped: int,
                 fps: float, tolerance_frames: float) -> dict[str, Any]:
    """The foley checks: every hit loud enough to stand out (within 24 dB of the loudest, 60 ms after the one
    before) has an onset within ``tolerance_frames`` at ``fps``; no clipping; every event mapped to a material; the
    physics run dropped none."""
    import numpy as np  # noqa: PLC0415

    tool, checks = "render-box sound v1", []
    found = onsets(track, rate)
    loudest = max((h["gain_db"] for h in hits), default=0.0)
    timed, misses, before = 0, [], -1.0
    for h in hits:
        if h["gain_db"] >= loudest - 24 and h["t"] - before >= 0.06:
            timed += 1
            near = min(found, key=lambda o: abs(o - h["t"])) if found else None
            if near is None or abs(near - h["t"]) * fps > tolerance_frames:
                misses.append({"t0": h["t"], "t1": h["t"], "frame": round(h["t"] * fps)})
        before = h["t"]
    if timed:
        checks.append(rr.check("hits_on_time", "blocker", "pass" if not misses else "fail", timed - len(misses), timed,
                               tool=tool, where=misses[:20],
                               reason=None if not misses else f"{len(misses)} hit(s) without an onset within "
                                                              f"{tolerance_frames:g} frame(s)"))
    else:
        checks.append(rr.check("hits_on_time", "blocker", "not_applicable", 0, 0, tool=tool,
                               reason="no event made a hit (none mapped, or all under floor_db)"))
    clipped = np.abs(track).max(axis=1) >= 0.999 if len(track) else np.zeros(0, bool)
    checks.append(rr.check("clipping_samples", "blocker", "pass" if not clipped.any() else "fail", int(clipped.sum()),
                           0, tool=tool, where=_spans(clipped, rate),
                           reason=None if not clipped.any() else "the hits sum past full scale: lower gain_db or max_db"))
    unmapped = counts["unmapped"]
    checks.append(rr.check("unmapped_events", "warning", "pass" if not unmapped else "fail", len(unmapped), 0,
                           tool=tool, where=[{"t0": e["t"], "t1": e["t"]} for e in unmapped[:20]],
                           reason=None if not unmapped else "an event's body or geom has no material (add * to map.materials)"))
    checks.append(rr.check("physics_events_dropped", "warning", "pass" if not dropped else "fail", dropped, 0,
                           tool="physics.measure", reason=None if not dropped else "the physics run kept only its first "
                           "events a row: some contacts have no sound"))
    return {"checks": checks, "extra": {"hits": len(hits), "too_quiet": counts["too_quiet"],
                                        "merged": counts["merged"], "onsets_found": len(found)}}


# -- the mix -----------------------------------------------------------------------------------------------------

def _profile(spec: Any) -> tuple[str, float, float, float]:
    if isinstance(spec, str) and spec in PROFILES:
        return (spec, *PROFILES[spec])
    if isinstance(spec, Mapping):
        return ("custom", _num(spec, "lufs", -16.0, -40.0, -5.0, "mix.profile"),
                _num(spec, "tolerance_lu", 1.0, 0.1, 6.0, "mix.profile"),
                _num(spec, "true_peak_dbtp", -1.0, -10.0, 0.0, "mix.profile"))
    raise SoundRefusal(f"mix.profile is one of {', '.join(PROFILES)} or {{lufs, tolerance_lu, true_peak_dbtp}}")


def synthetic_room(rate: int, rt60_s: float, predelay_ms: float, seed: Any):
    """A stereo room IR made by code: decorrelated noise under an exponential decay that falls 60 dB in ``rt60_s``,
    the highs decaying twice as fast, after ``predelay_ms``; unit energy a channel."""
    import numpy as np  # noqa: PLC0415

    n = int(rate * min(rt60_s * 1.2, 12.0)) + 1
    t = np.arange(n) / rate
    rng = _rng(seed)
    out = []
    for _ in range(2):
        noise = rng.standard_normal(n)
        low = _onepole_lowpass(noise, rate, 1500.0)
        high = noise - low
        ir = low * 10 ** (-3 * t / rt60_s) + high * 10 ** (-6 * t / rt60_s)
        ir = np.concatenate([np.zeros(int(rate * predelay_ms / 1000)), ir])
        out.append(ir / math.sqrt(float(np.sum(ir ** 2)) or 1.0))
    return np.stack(out, axis=1)


LIMIT_WARN_DB = 6.0
LIMIT_LOOKAHEAD_S = 0.005
LIMIT_RELEASE_S = 0.08


def limiter_curve(total, master_db: float, ceiling_db: float, rate: int):
    """The mix's gain a sample: ``master_db``, lowered wherever the sample peak would pass ``ceiling_db`` less 0.3 dB
    (room for intersample peaks), the drop starting ``LIMIT_LOOKAHEAD_S`` early and recovering over
    ``LIMIT_RELEASE_S``. Worked in 64-sample blocks: each block's gain is at most what every block within the
    look-ahead needs, so the interpolated curve never lets a sample through above the ceiling."""
    import numpy as np  # noqa: PLC0415

    g0 = 10 ** (master_db / 20)
    n = len(total)
    block = 64
    m = -(-n // block)
    peak = np.abs(total).max(axis=1) * g0
    padded = np.concatenate([peak, np.zeros(m * block - n)])
    need = np.minimum(1.0, (10 ** ((ceiling_db - 0.3) / 20)) / np.maximum(padded.reshape(m, block).max(axis=1), 1e-12))
    ahead = int(math.ceil(LIMIT_LOOKAHEAD_S * rate / block)) + 1
    padded_need = np.concatenate([np.ones(1), need, np.ones(ahead)])
    windows = np.lib.stride_tricks.sliding_window_view(padded_need, ahead + 2)[:m]
    target = windows.min(axis=1)
    rel = 1 - math.exp(-block / (LIMIT_RELEASE_S * rate))
    gains = np.empty(m)
    g = 1.0
    for k in range(m):
        g = target[k] if target[k] < g else g + (target[k] - g) * rel
        gains[k] = g
    centres = np.arange(m) * block + block / 2
    curve = np.interp(np.arange(n), centres, gains)
    return curve * g0


def _convolve(x, ir):
    import numpy as np  # noqa: PLC0415

    n = len(x) + len(ir) - 1
    size = 1 << (n - 1).bit_length()
    y = np.fft.irfft(np.fft.rfft(x, size, axis=0) * np.fft.rfft(ir, size, axis=0), size, axis=0)[: len(x)]
    return y


def _frame_db(x, hop: int):
    import numpy as np  # noqa: PLC0415

    m = len(x) // hop
    if m == 0:
        return np.zeros(0)
    e = (x[: m * hop] ** 2).reshape(m, hop, -1).mean(axis=(1, 2))
    return 10 * np.log10(np.maximum(e, 1e-20))


def masking_index(dialogue, rest, rate: int, min_index: float):
    """How well the dialogue stands above everything else in the speech bands: for each 50 ms frame where dialogue
    speaks (within 30 dB of its loudest frame and above -60 dBFS), each octave band's dialogue-to-rest ratio clamped
    to +-15 dB and mapped to 0..1, weighted by band importance. Returns the mean index, each band's mean ratio, and
    the spans under ``min_index``."""
    import numpy as np  # noqa: PLC0415

    hop = int(0.05 * rate)
    size = 1 << (2 * hop - 1).bit_length()
    d, r = dialogue.mean(axis=1), rest.mean(axis=1)
    m = (len(d) - size) // hop + 1
    if m <= 0:
        return None, {}, []
    window = np.hanning(size)
    freqs = np.fft.rfftfreq(size, 1 / rate)
    weights = np.array([w for _, w in SPEECH_BANDS])
    weights = weights / weights.sum()
    bands = [(freqs >= c / math.sqrt(2)) & (freqs < c * math.sqrt(2)) for c, _ in SPEECH_BANDS]
    frames_d = np.lib.stride_tricks.sliding_window_view(d, size)[::hop][:m] * window
    frames_r = np.lib.stride_tricks.sliding_window_view(r, size)[::hop][:m] * window
    pd_ = np.abs(np.fft.rfft(frames_d, axis=1)) ** 2
    pr = np.abs(np.fft.rfft(frames_r, axis=1)) ** 2
    level = 10 * np.log10(np.maximum(pd_.sum(axis=1) / (size * window.mean() ** 2 * size / 2), 1e-20))
    active = (level > -60) & (level > level.max() - 30)
    if not active.any():
        return None, {}, []
    snr = np.stack([10 * np.log10(np.maximum(pd_[:, b].sum(axis=1), 1e-20) / np.maximum(pr[:, b].sum(axis=1), 1e-20))
                    for b in bands], axis=1)
    idx = ((np.clip(snr, -15, 15) + 15) / 30) @ weights
    low = active & (idx < min_index)
    where, k = [], 0
    while k < m and len(where) < 20:
        if low[k]:
            j = k
            while j + 1 < m and low[j + 1]:
                j += 1
            where.append({"t0": round(k * hop / rate, 3), "t1": round((j * hop + size) / rate, 3)})
            k = j + 1
        else:
            k += 1
    per_band = {f"{int(c)}hz": round(float(snr[active, i].mean()), 2) for i, (c, _) in enumerate(SPEECH_BANDS)}
    return round(float(idx[active].mean()), 4), per_band, where


def _clip_list(lane: str, spec: Any, inputs: Sequence[str]) -> tuple[float, list[dict[str, Any]]]:
    if spec is None:
        return 0.0, []
    if not isinstance(spec, Mapping) or not isinstance(spec.get("clips", []), list):
        raise SoundRefusal(f"mix.lanes.{lane} is {{gain_db?, clips: [{{src, at_s, ...}}]}}")
    clips = []
    for k, c in enumerate(spec.get("clips", [])):
        where = f"mix.lanes.{lane}.clips[{k}]"
        if not isinstance(c, Mapping) or c.get("src") not in inputs:
            raise SoundRefusal(f"{where}.src is one of the call's audio inputs")
        clips.append({"src": c["src"], "at_s": _num(c, "at_s", 0.0, 0.0, MIX_SECONDS_MAX, where),
                      "in_s": _num(c, "in_s", 0.0, 0.0, 86400.0, where),
                      "dur_s": _num(c, "dur_s", 0.0, 0.0, MIX_SECONDS_MAX, where) or None,
                      "gain_db": _num(c, "gain_db", 0.0, -96.0, 24.0, where),
                      "pan": _num(c, "pan", 0.0, -1.0, 1.0, where),
                      "fade_in_s": _num(c, "fade_in_s", 0.005, 0.0, 60.0, where),
                      "fade_out_s": _num(c, "fade_out_s", 0.005, 0.0, 60.0, where)})
    return _num(spec, "gain_db", 0.0, -96.0, 24.0, f"mix.lanes.{lane}"), clips


def mix_build(doc: Mapping[str, Any], inputs: Sequence[str], out: Path, ffmpeg: str | None,
              reference: Path | None, bits: int = 24) -> dict[str, Any]:
    """One mix of a ``studio.mix.v1`` text: the four lanes' clips placed, faded, panned and gained; music and
    ambience ducked under dialogue; sends to a room (an IR input or a synthetic one); the whole brought to the
    delivery profile's loudness under its true-peak ceiling by one master gain. Writes ``out/stems/<lane>.wav``
    (float, master gain applied, so they sum to the mix), ``out/mix.wav`` and ``out/mix.json``; returns the checks:
    loudness and true peak against the profile, clipping, the stems null against the mix, dialogue masking by band,
    and, given ``reference``, the mix null against it."""
    import numpy as np  # noqa: PLC0415

    if doc.get("schema", MIX_SCHEMA) != MIX_SCHEMA or not isinstance(doc.get("lanes"), Mapping):
        raise SoundRefusal(f"a mix text is {{schema: {MIX_SCHEMA}, profile, lanes: {{dialogue, music, foley, ambience}}}}")
    unknown = sorted(set(doc["lanes"]) - set(MIX_LANES))
    if unknown:
        raise SoundRefusal(f"mix.lanes.{unknown[0]} is not a lane: the lanes are {', '.join(MIX_LANES)}")
    profile, target, tol, ceiling = _profile(doc.get("profile", "streaming"))
    rate = int(_num(doc, "rate", SAMPLE_RATE, 8000, 192000, "mix"))
    lanes = {lane: _clip_list(lane, doc["lanes"].get(lane), inputs) for lane in MIX_LANES}
    if sum(len(c) for _, c in lanes.values()) > MIX_CLIPS_MAX:
        raise SoundRefusal(f"a mix holds at most {MIX_CLIPS_MAX} clips")
    sources: dict[str, Any] = {}
    for _, clips in lanes.values():
        for c in clips:
            if c["src"] not in sources:
                y = decode_at(Path(c["src"]), ffmpeg, rate)
                if y.shape[1] > 2:
                    raise SoundRefusal(f"{c['src']} has {y.shape[1]} channels: a mix takes mono or stereo sources")
                sources[c["src"]] = (np.repeat(y, 2, axis=1) if y.shape[1] == 1 else y).astype(np.float32)
    ends = [c["at_s"] + (c["dur_s"] or (len(sources[c["src"]]) / rate - c["in_s"]))
            for _, clips in lanes.values() for c in clips]
    if not ends:
        raise SoundRefusal("a mix needs at least one clip")
    room = doc.get("room")
    tail = 0.0 if not room else 1.5
    seconds = _num(doc, "duration_s", max(ends) + tail, 0.1, MIX_SECONDS_MAX, "mix") if "duration_s" in doc \
        else min(max(ends) + tail, MIX_SECONDS_MAX)
    n = int(round(seconds * rate))
    stems: dict[str, Any] = {}
    for lane, (lane_gain, clips) in lanes.items():
        if not clips:
            continue
        buf = np.zeros((n, 2), dtype=np.float32)
        for c in clips:
            y = sources[c["src"]][int(round(c["in_s"] * rate)):]
            if c["dur_s"]:
                y = y[: int(round(c["dur_s"] * rate))]
            start = int(round(c["at_s"] * rate))
            y = y[: max(0, n - start)].astype(np.float64)
            if not len(y):
                continue
            env = np.ones(len(y))
            fi, fo = min(len(y), int(c["fade_in_s"] * rate)), min(len(y), int(c["fade_out_s"] * rate))
            if fi:
                env[:fi] = np.sin(np.linspace(0, math.pi / 2, fi)) ** 2
            if fo:
                env[len(y) - fo:] *= np.cos(np.linspace(0, math.pi / 2, fo)) ** 2
            theta = (c["pan"] + 1) * math.pi / 4
            g = 10 ** ((c["gain_db"] + lane_gain) / 20)
            buf[start:start + len(y), 0] += (y[:, 0] * env * g * math.cos(theta) * math.sqrt(2)).astype(np.float32)
            buf[start:start + len(y), 1] += (y[:, 1] * env * g * math.sin(theta) * math.sqrt(2)).astype(np.float32)
        stems[lane] = buf
    duck = doc.get("duck")
    duck_report = None
    if duck and "dialogue" in stems:
        depth = _num(duck, "depth_db", 9.0, 0.0, 40.0, "mix.duck")
        attack = _num(duck, "attack_ms", 30.0, 1.0, 2000.0, "mix.duck") / 1000
        release_s = _num(duck, "release_ms", 300.0, 1.0, 5000.0, "mix.duck") / 1000
        threshold = _num(duck, "threshold_dbfs", -45.0, -90.0, 0.0, "mix.duck")
        hold = _num(duck, "hold_ms", 150.0, 0.0, 5000.0, "mix.duck") / 1000
        targets = duck.get("lanes", ["music", "ambience"])
        if not isinstance(targets, list) or not set(targets) <= {"music", "foley", "ambience"}:
            raise SoundRefusal("mix.duck.lanes lists music, foley or ambience")
        hop = int(0.01 * rate)
        speaking = _frame_db(stems["dialogue"], hop) > threshold
        g, gains = 1.0, np.ones(len(speaking))
        floor = 10 ** (-depth / 20)
        quiet_for = hold + 1.0
        for k, on in enumerate(speaking):
            quiet_for = 0.0 if on else quiet_for + 0.01
            want = floor if quiet_for <= hold else 1.0
            tau = attack if want < g else release_s
            g += (want - g) * (1 - math.exp(-0.01 / tau))
            gains[k] = g
        curve = np.interp(np.arange(n), np.arange(len(gains)) * hop + hop / 2, gains, left=1.0, right=1.0)
        for lane in targets:
            if lane in stems:
                stems[lane] = (stems[lane] * curve[:, None]).astype(np.float32)
        duck_report = {"lanes": targets, "depth_db": depth, "speaking_s": round(float(speaking.sum()) * hop / rate, 3)}
    room_report = None
    if room:
        if not isinstance(room, Mapping) or not isinstance(room.get("sends", {}), Mapping):
            raise SoundRefusal("mix.room is {ir: <input> | {rt60_s, predelay_ms, seed}, sends: {lane: dB}}")
        ir_spec = room.get("ir", {"rt60_s": 0.8})
        if isinstance(ir_spec, str):
            if ir_spec not in inputs:
                raise SoundRefusal("mix.room.ir names one of the call's audio inputs, or is {rt60_s, predelay_ms}")
            ir = decode_at(Path(ir_spec), ffmpeg, rate)
            ir = np.repeat(ir, 2, axis=1) if ir.shape[1] == 1 else ir[:, :2]
            ir = ir / math.sqrt(float(np.sum(ir ** 2)) / 2 or 1.0)
            ir_name = ir_spec
        elif isinstance(ir_spec, Mapping):
            ir = synthetic_room(rate, _num(ir_spec, "rt60_s", 0.8, 0.05, 10.0, "mix.room.ir"),
                                _num(ir_spec, "predelay_ms", 12.0, 0.0, 300.0, "mix.room.ir"), ir_spec.get("seed", 0))
            ir_name = "synthetic"
        else:
            raise SoundRefusal("mix.room.ir names one of the call's audio inputs, or is {rt60_s, predelay_ms}")
        send = np.zeros((n, 2))
        for lane, db in room.get("sends", {"dialogue": -18.0}).items():
            if lane not in MIX_LANES or isinstance(db, bool) or not isinstance(db, (int, float)):
                raise SoundRefusal("mix.room.sends maps a lane to a send level in dB")
            if lane in stems:
                send += stems[lane] * 10 ** (db / 20)
        stems["room"] = _convolve(send, ir).astype(np.float32)
        room_report = {"ir": ir_name, "ir_s": round(len(ir) / rate, 3)}
    total = sum(s.astype(np.float64) for s in stems.values())
    before = integrated_lufs(total, rate)
    master = 0.0 if before is None else target - before
    g = limiter_curve(total, master, ceiling, rate)
    after = integrated_lufs(total * g[:, None], rate)
    if after is not None and before is not None:   # one more pass: the limiter's reduction costs some loudness
        master += target - after
        g = limiter_curve(total, master, ceiling, rate)
    tp = true_peak_dbfs(total * g[:, None])
    limited = tp > ceiling
    if limited:   # an intersample peak the sample-peak limiter missed: lower the whole mix the rest of the way
        g = g * 10 ** ((ceiling - tp - 0.05) / 20)
    reduction = round(float(20 * math.log10(max(float(np.min(g)), 1e-12)) - master), 2) if len(g) else 0.0
    g = g[:, None]
    out.mkdir(parents=True, exist_ok=True)
    for lane, s in stems.items():
        write_wav(out / "stems" / f"{lane}.wav", s.astype(np.float64) * g, rate, 32)
    mix = total * g
    write_wav(out / "mix.wav", mix, rate, bits)
    tool, checks, quality = "render-box sound v1", [], {}
    back, _ = read_wav(out / "mix.wav")
    lufs = integrated_lufs(back, rate)
    window = [round(target - tol, 2), round(target + tol, 2)]
    ok = lufs is not None and abs(lufs - target) <= tol
    checks.append(rr.check("loudness_integrated_lufs", "blocker", "pass" if ok else "fail", lufs, window, tool=tool,
                           reason=None if ok else ("the true-peak ceiling held the mix under its loudness target"
                                                   if lufs is not None else "the mix is silent")))
    if ok:
        quality["loudness_integrated_lufs"] = 1 - abs(lufs - target) / tol
    tp_out = true_peak_dbfs(back)
    checks.append(rr.check("true_peak_dbtp", "blocker", "pass" if tp_out <= ceiling else "fail", tp_out, ceiling,
                           tool=tool))
    clipped = np.abs(back).max(axis=1) >= 0.999
    checks.append(rr.check("clipping_samples", "blocker", "pass" if not clipped.any() else "fail",
                           int(clipped.sum()), 0, tool=tool, where=_spans(clipped, rate)))
    checks.append(rr.check("limiter_reduction_db", "warning", "pass" if -reduction <= LIMIT_WARN_DB else "fail",
                           -reduction, LIMIT_WARN_DB, tool=tool,
                           reason=None if -reduction <= LIMIT_WARN_DB else "the limiter pulls the loudest peaks down "
                           "hard: lower the hottest lane or clip"))
    summed = sum(read_wav(out / "stems" / f"{lane}.wav")[0] for lane in stems)
    diff = float(np.max(np.abs(summed - back))) if len(back) else 0.0
    null = round(20 * math.log10(max(diff, 1e-12)), 2)
    null_limit = -100.0 if bits == 24 else -120.0
    checks.append(rr.check("stems_null_dbfs", "blocker", "pass" if null <= null_limit else "fail", null, null_limit,
                           tool=tool, reason=None if null <= null_limit else "the stems do not sum to the mix"))
    rest = sum((stems[k].astype(np.float64) * g for k in ("music", "foley", "ambience") if k in stems),
               np.zeros((n, 2)))
    min_index = _num(doc.get("masking") or {}, "min_index", 0.7, 0.0, 1.0, "mix.masking")
    if "dialogue" in stems:
        index, per_band, where = masking_index(stems["dialogue"].astype(np.float64) * g, rest, rate, min_index)
    else:
        index, per_band, where = None, {}, []
    if index is None:
        checks.append(rr.check("dialogue_band_index", "blocker", "not_applicable", None, min_index, tool=tool,
                               reason="no dialogue speaks in this mix"))
    else:
        ok = index >= min_index
        checks.append(rr.check("dialogue_band_index", "blocker", "pass" if ok else "fail", index, [min_index, 1],
                               tool=tool, where=where,
                               reason=None if ok else "music, foley or ambience masks the dialogue in the speech bands"))
        quality["dialogue_band_index"] = index
    if reference is None:
        checks.append(rr.check("determinism_null_dbfs", "blocker", "not_applicable", None, None, tool=tool,
                               reason="no reference mix was sent"))
    else:
        y, r2 = decode(reference, ffmpeg)
        same = r2 == rate and y.shape == back.shape
        dn = round(20 * math.log10(max(float(np.max(np.abs(y - back))) if same and len(y) else 0.0, 1e-12)), 2) \
            if same else None
        ok = dn is not None and dn <= -120
        checks.append(rr.check("determinism_null_dbfs", "blocker", "pass" if ok else "fail", dn, -120.0, tool=tool,
                               reason=None if ok else ("the reference differs in rate or length" if dn is None
                                                       else "this render differs from the reference")))
    resolved = {"profile": profile, "target_lufs": target, "tolerance_lu": tol, "true_peak_dbtp": ceiling,
                "rate": rate, "duration_s": round(n / rate, 6), "lufs_before": before, "master_gain_db": round(master, 3),
                "limiter_max_reduction_db": -reduction, "stems": sorted(stems), "duck": duck_report, "room": room_report,
                "dialogue_band_snr_db": per_band}
    write_json(out / "mix.json", resolved)
    return {"checks": checks, "quality": quality, "extra": {"mix": resolved},
            "thresholds": {"loudness_integrated_lufs": window, "true_peak_dbtp": ceiling, "stems_null_dbfs": null_limit,
                           "dialogue_band_index": min_index}}


# -- spatial audio -----------------------------------------------------------------------------------------------

SPATIAL_SCHEMA = "studio.spatial.v1"
SPATIAL_FORMATS = ("binaural", "foa", "both")
SPATIAL_HRTFS = ("model", "sadie_kemar", "sofa")
#: The image's HRTF set for ``hrtf: sadie_kemar``: SADIE II's KEMAR (D2), 48 kHz, Apache-2.0 (University of York).
SADIE_KEMAR_FILE = "sadie_d2_48k.sofa"
SPEED_OF_SOUND = 343.0
HEAD_RADIUS_M = 0.0875
SPATIAL_SOURCES_MAX = 32
SPATIAL_SECONDS_MAX = 900.0
SPATIAL_HOP = 64
SPATIAL_HRIR_BLOCK = 512
SPATIAL_MIN_DISTANCE_M = 0.25
SPATIAL_HEADROOM_DBFS = -1.0


def _vec3(value: Any, where: str) -> list[float]:
    if not (isinstance(value, (list, tuple)) and len(value) == 3
            and all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) for v in value)):
        raise SoundRefusal(f"{where} is [x, y, z] in metres")
    return [float(v) for v in value]


def _keys(raw: Any, where: str, look: bool) -> list[dict[str, Any]]:
    if not isinstance(raw, list) or not raw:
        raise SoundRefusal(f"{where}.keys is a list of {{t, location{', look_at' if look else ''}}}")
    keys = []
    for i, k in enumerate(raw):
        if not isinstance(k, dict) or not isinstance(k.get("t"), (int, float)) or k["t"] < 0:
            raise SoundRefusal(f"{where}.keys[{i}] has t (seconds, 0 or more)")
        row = {"t": float(k["t"]), "location": _vec3(k.get("location"), f"{where}.keys[{i}].location")}
        if look:
            row["look_at"] = _vec3(k.get("look_at"), f"{where}.keys[{i}].look_at")
            if math.dist(row["location"], row["look_at"]) < 1e-3:
                raise SoundRefusal(f"{where}.keys[{i}] looks at a point away from the listener")
        keys.append(row)
    return sorted(keys, key=lambda r: r["t"])


def _listener_basis(location: Sequence[float], look_at: Sequence[float]) -> tuple[list[float], list[float], list[float]]:
    """Forward, left and up of a listener at ``location`` facing ``look_at``, the world's +Z kept up."""
    f = [b - a for a, b in zip(location, look_at)]
    n = math.sqrt(sum(v * v for v in f))
    f = [v / n for v in f]
    up = [0.0, 0.0, 1.0] if abs(f[2]) < 0.999 else [0.0, 1.0, 0.0]
    right = [f[1] * up[2] - f[2] * up[1], f[2] * up[0] - f[0] * up[2], f[0] * up[1] - f[1] * up[0]]
    n = math.sqrt(sum(v * v for v in right))
    right = [v / n for v in right]
    u = [right[1] * f[2] - right[2] * f[1], right[2] * f[0] - right[0] * f[2], right[0] * f[1] - right[1] * f[0]]
    return f, [-v for v in right], u


def dump_track(dump: Mapping[str, Any], shot: Any, fps: float) -> dict[str, Any]:
    """One previs shot's listener (its camera) and subjects' head positions over time, from ``render.previs_dump.v1``:
    ``{"listener": [(t, location, forward, left, up)], "subjects": {id: [(t, head)]}}``, t from the shot's first frame.
    The camera's ``matrix_world`` is Blender's, row-major: it looks down local -Z with +Y up."""
    if dump.get("schema") != "render.previs_dump.v1":
        raise SoundRefusal("params.dump is a previs.render out/dump.json (render.previs_dump.v1)")
    shots = dump.get("shots") or []
    pick = next((s for s in shots if shot is None or s.get("id") == shot), None)
    if pick is None:
        raise SoundRefusal(f"the dump has no shot {shot!r}: it has {', '.join(str(s.get('id')) for s in shots) or 'none'}")
    frames = sorted((fr for fr in pick.get("frames") or [] if fr.get("matrix_world")), key=lambda fr: fr["f"])
    if not frames:
        raise SoundRefusal(f"shot {pick.get('id')} in the dump has no camera frames")
    f0 = frames[0]["f"]
    listener, subjects = [], {}
    for fr in frames:
        m, t = fr["matrix_world"], (fr["f"] - f0) / fps
        forward = [-m[2], -m[6], -m[10]]
        left = [-m[0], -m[4], -m[8]]
        listener.append((t, [m[3], m[7], m[11]], forward, left, [m[1], m[5], m[9]]))
        for sid, sub in (fr.get("subjects") or {}).items():
            if sub.get("head_world"):
                subjects.setdefault(sid, []).append((t, [float(v) for v in sub["head_world"]]))
    return {"shot": pick.get("id"), "listener": listener, "subjects": subjects}


def _interp_track(times, points, at):
    """Points (``(k, 3)``) at times, linearly between keys and held past the ends, sampled ``at``."""
    import numpy as np  # noqa: PLC0415

    t, p = np.asarray(times, float), np.asarray(points, float)
    return np.stack([np.interp(at, t, p[:, i]) for i in range(p.shape[1])], axis=1)


def read_sofa(path: Path, rate: int):
    """A SOFA file's HRIRs (``(M, 2, N)`` at ``rate``) and their unit directions in listener axes (forward, left,
    up). SOFA's spherical source positions put azimuth counter-clockwise from the front, so +90 is the left."""
    import numpy as np  # noqa: PLC0415

    try:
        import h5py  # noqa: PLC0415
    except ImportError:
        raise SoundAbsent("this engine has no h5py to read a SOFA file") from None
    with h5py.File(path, "r") as f:
        ir = np.asarray(f["Data.IR"][:], float)
        pos = np.asarray(f["SourcePosition"][:], float)
        sr = float(np.asarray(f["Data.SamplingRate"][:]).reshape(-1)[0])
        units = f["SourcePosition"].attrs.get("Type", b"spherical")
    if ir.ndim != 3 or ir.shape[1] != 2:
        raise SoundRefusal(f"{path.name}: Data.IR is not (measurements, 2 ears, samples)")
    if (units.decode() if isinstance(units, bytes) else str(units)).lower().startswith("cartesian"):
        d = pos / np.maximum(np.linalg.norm(pos, axis=1, keepdims=True), 1e-9)
    else:
        az, el = np.radians(pos[:, 0]), np.radians(pos[:, 1])
        d = np.stack([np.cos(az) * np.cos(el), np.sin(az) * np.cos(el), np.sin(el)], axis=1)
    if int(round(sr)) != rate:
        n = int(round(ir.shape[2] * rate / sr))
        spec = np.fft.rfft(ir, axis=2)
        keep = min(spec.shape[2], n // 2 + 1)
        ir = np.fft.irfft(spec[:, :, :keep], n, axis=2) * (n / ir.shape[2])
    return ir, d


def _ear_filters(rate: int):
    """The spherical head's shadow (Brown and Duda 1998) as two fixed first-order filters: the head's response at an
    ear is ``low + alpha * high``, alpha 2 facing the source and 0.1 behind the head, so only a gain moves in time."""
    k = 2 * rate * HEAD_RADIUS_M / (2 * SPEED_OF_SOUND)
    a = (1.0, (1 - k) / (1 + k))
    return ((1 / (1 + k), 1 / (1 + k)), a), ((k / (1 + k), -k / (1 + k)), a)


def _alpha(cos_to_ear):
    import numpy as np  # noqa: PLC0415

    theta = np.degrees(np.arccos(np.clip(cos_to_ear, -1, 1)))
    return (1 + 0.1 / 2) + (1 - 0.1 / 2) * np.cos(np.radians(theta / 150.0 * 180.0))


def _read_at(x, pos):
    """``x`` read at fractional sample positions ``pos`` (silence outside), linearly between samples."""
    import numpy as np  # noqa: PLC0415

    i = np.floor(pos).astype(np.int64)
    frac = pos - i
    ok0, ok1 = (i >= 0) & (i < len(x)), (i + 1 >= 0) & (i + 1 < len(x))
    a = np.where(ok0, x[np.clip(i, 0, len(x) - 1)], 0.0)
    b = np.where(ok1, x[np.clip(i + 1, 0, len(x) - 1)], 0.0)
    return a + (b - a) * frac


def _geometry(rel_world, basis):
    """Source positions relative to the listener (world axes) in listener axes: forward, left, up and distance."""
    import numpy as np  # noqa: PLC0415

    fwd, left, up = basis
    local = np.stack([np.sum(rel_world * fwd, 1), np.sum(rel_world * left, 1), np.sum(rel_world * up, 1)], axis=1)
    dist = np.linalg.norm(local, axis=1)
    return local / np.maximum(dist, 1e-9)[:, None], dist


def spatial_source(x, rate: int, direction, dist, hrir=None):
    """One mono source to binaural (``(n, 2)``) and first-order ambisonics (AmbiX: ACN order W, Y, Z, X with SN3D),
    given its unit direction (forward, left, up) and distance at every output sample. Distance delays the sound
    (Doppler follows) and attenuates it by 1/d past 1 m. Binaural is the spherical head (Woodworth's interaural delay,
    Brown and Duda's shadow) or, with ``hrir`` (``(irs, directions)``), the nearest measured pair each block,
    crossfaded from the block before."""
    import numpy as np  # noqa: PLC0415

    n = len(dist)
    d = np.maximum(dist, SPATIAL_MIN_DISTANCE_M)
    gain = 1.0 / np.maximum(d, 1.0)
    t = np.arange(n, dtype=np.float64)
    delay = d / SPEED_OF_SOUND * rate
    lateral = np.clip(direction[:, 1], -1, 1)
    if hrir is None:
        lat = np.arcsin(lateral)
        itd = HEAD_RADIUS_M / SPEED_OF_SOUND * (lat + np.sin(lat)) * rate
        (lb, la), (hb, ha) = _ear_filters(rate)
        ears = []
        for side, shift in ((1.0, -itd / 2), (-1.0, itd / 2)):
            s = _read_at(x, t - delay - shift)
            ears.append((_lfilter(s, lb, la) + _alpha(side * lateral) * _lfilter(s, hb, ha)) * gain)
        binaural = np.stack(ears, axis=1)
    else:
        irs, dirs = hrir
        s = _read_at(x, t - delay) * gain
        taps, block = irs.shape[2], SPATIAL_HRIR_BLOCK
        binaural = np.zeros((n + taps, 2))
        fade = np.linspace(0.0, 1.0, block, endpoint=False)
        prev = None
        for b0 in range(0, n, block):
            seg = s[b0:b0 + block]
            mid = min(b0 + block // 2, n - 1)
            pick = int(np.argmax(dirs @ direction[mid]))
            for ear in range(2):
                now = np.convolve(seg, irs[pick, ear])
                if prev is not None and prev != pick:
                    w = fade[:len(seg)]
                    now = np.convolve(seg * w, irs[pick, ear]) + np.convolve(seg * (1 - w), irs[prev, ear])
                binaural[b0:b0 + len(now), ear] += now
            prev = pick
        binaural = binaural[:n]
    s = _read_at(x, t - delay) * gain
    foa = np.stack([s, s * direction[:, 1], s * direction[:, 2], s * direction[:, 0]], axis=1)
    return binaural, foa


def spatial_checks(stems: Sequence[Mapping[str, Any]], rate: int, fmt: str, trim_db: float, peak_dbfs: float,
                   ) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Each source's own render held to its path: where it is to one side (|left| >= 0.5) and sounding, the louder
    ear and the earlier ear are that side's (binaural), and the ambisonic intensity points where it is (FOA). Then
    the output's headroom and each path's speed (a jump between keys reads as an impossible speed and a Doppler
    sweep)."""
    import numpy as np  # noqa: PLC0415

    tool, checks, block = "render-box sound v1", [], 2048
    lev_ok = lev_n = lag_ok = lag_n = 0
    foa_err: list[float] = []
    where_ild: list[dict[str, Any]] = []
    for st in stems:
        lat = st["direction"][:, 1]
        energy_floor = None
        for b0 in range(0, len(lat) - block + 1, block):
            sl = slice(b0, b0 + block)
            side = float(np.mean(lat[sl]))
            if fmt in ("binaural", "both"):
                L, R = st["binaural"][sl, 0], st["binaural"][sl, 1]
                e = float(np.sum(L * L) + np.sum(R * R))
                if energy_floor is None:
                    total = st["binaural"]
                    energy_floor = float(np.max(np.convolve(np.sum(total * total, 1), np.ones(block), "valid"),
                                                initial=0.0)) * 1e-6
                if abs(side) >= 0.5 and e > energy_floor and e > 1e-12:
                    lev_n += 1
                    ild = 10 * math.log10((np.sum(L * L) + 1e-20) / (np.sum(R * R) + 1e-20))
                    if ild * side > 0:
                        lev_ok += 1
                    elif len(where_ild) < 20:
                        where_ild.append({"t0": round(b0 / rate, 3), "t1": round((b0 + block) / rate, 3),
                                          "source": st["id"]})
                    span = int(0.001 * rate)
                    cc = np.correlate(L, R[span:-span], "valid")
                    lag = span - int(np.argmax(cc))   # > 0: the left channel leads
                    lag_n += 1
                    lag_ok += (lag * side > 0) or (abs(lag) <= 1 and abs(side) < 0.6)
            if fmt in ("foa", "both"):
                W, Y, X = st["foa"][sl, 0], st["foa"][sl, 1], st["foa"][sl, 3]
                if float(np.sum(W * W)) > 1e-12 and np.hypot(np.mean(st["direction"][sl, 0]), side) > 0.3:
                    got = math.degrees(math.atan2(float(np.sum(W * Y)), float(np.sum(W * X))))
                    want = math.degrees(math.atan2(side, float(np.mean(st["direction"][sl, 0]))))
                    foa_err.append(abs((got - want + 180) % 360 - 180))
    if fmt in ("binaural", "both"):
        if lev_n:
            share = lev_ok / lev_n
            checks.append(rr.check("ild_direction", "blocker", "pass" if share >= 0.9 else "fail", round(share, 4),
                                   0.9, tool=tool, where=where_ild,
                                   reason=None if share >= 0.9 else "the louder ear is not the source's side"))
            lshare = lag_ok / max(lag_n, 1)
            checks.append(rr.check("itd_direction", "warning", "pass" if lshare >= 0.8 else "fail", round(lshare, 4),
                                   0.8, tool=tool, reason=None if lshare >= 0.8 else "the earlier ear is not the "
                                   "source's side in some lateral blocks"))
        else:
            for cid, kind in (("ild_direction", "blocker"), ("itd_direction", "warning")):
                checks.append(rr.check(cid, kind, "not_applicable", 0, 0.9, tool=tool,
                                       reason="no source sounds while to one side of the listener"))
    if fmt in ("foa", "both"):
        if foa_err:
            med = float(np.median(foa_err))
            checks.append(rr.check("foa_direction_deg", "blocker", "pass" if med <= 15 else "fail", round(med, 2), 15,
                                   tool=tool, reason=None if med <= 15 else "the ambisonic intensity points away "
                                   "from the source's path"))
        else:
            checks.append(rr.check("foa_direction_deg", "blocker", "not_applicable", 0, 15, tool=tool,
                                   reason="no source sounds away from straight up or down"))
    checks.append(rr.check("sample_peak_dbfs", "blocker", "pass" if peak_dbfs <= SPATIAL_HEADROOM_DBFS + 0.01 else "fail",
                           round(peak_dbfs, 2), SPATIAL_HEADROOM_DBFS, tool=tool))
    checks.append(rr.check("headroom_trim_db", "warning", "pass" if trim_db <= 6 else "fail", round(trim_db, 2), 6,
                           tool=tool, reason=None if trim_db <= 6 else "the sources sum far past full scale: lower "
                           "their gain_db"))
    fastest = max((st["max_speed_mps"] for st in stems), default=0.0)
    quick = [st["id"] for st in stems if st["max_speed_mps"] > 60]
    checks.append(rr.check("max_speed_mps", "warning", "pass" if not quick else "fail", round(fastest, 2), 60,
                           tool=tool, where=[{"source": q} for q in quick],
                           reason=None if not quick else "a path moves faster than 60 m/s relative to the listener "
                           "(a jump between keys, or a cut inside the shot): its pitch sweeps"))
    held = [st["id"] for st in stems if st["held_share"] > 0.05]
    checks.append(rr.check("positions_held_share", "warning", "pass" if not held else "fail",
                           round(max((st["held_share"] for st in stems), default=0.0), 4), 0.05, tool=tool,
                           where=[{"source": h} for h in held],
                           reason=None if not held else "a source sounds past its path's last key and is held there"))
    return checks, {"ild_blocks": lev_n, "foa_blocks": len(foa_err)}


def spatial_render(doc: Mapping[str, Any], inputs: Sequence[str], out: Path, ffmpeg: str | None,
                   dump: Mapping[str, Any] | None, fmt: str, hrtf: str, tools: Mapping[str, str],
                   rate: int = SAMPLE_RATE, sofa_input: Path | None = None) -> dict[str, Any]:
    """The ``studio.spatial.v1`` text rendered: each source's audio placed on its path around the listener, written
    as ``out/spatial/binaural.wav`` (stereo, for headphones) and/or ``out/spatial/foa.wav`` (four channels, AmbiX)."""
    import numpy as np  # noqa: PLC0415

    if doc.get("schema", SPATIAL_SCHEMA) != SPATIAL_SCHEMA:
        raise SoundRefusal(f"the spatial text's schema is {SPATIAL_SCHEMA}")
    track = dump_track(dump, doc.get("shot"), float(doc.get("fps", 24))) if dump is not None else None
    sources = doc.get("sources")
    if not isinstance(sources, list) or not 1 <= len(sources) <= SPATIAL_SOURCES_MAX:
        raise SoundRefusal(f"sources is a list of 1 to {SPATIAL_SOURCES_MAX} sounds")
    if doc.get("listener") is not None:
        lk = _keys((doc["listener"] or {}).get("keys"), "listener", True)
        lis_t = [k["t"] for k in lk]
        lis_loc = [k["location"] for k in lk]
        lis_basis = [_listener_basis(k["location"], k["look_at"]) for k in lk]
    elif track is not None:
        lis_t = [r[0] for r in track["listener"]]
        lis_loc = [r[1] for r in track["listener"]]
        lis_basis = [(r[2], r[3], r[4]) for r in track["listener"]]
    else:
        raise SoundRefusal("give listener.keys, or params.dump (a previs dump: its camera is the listener)")
    plan, ids, end = [], set(), 0.0
    for i, src in enumerate(sources):
        where = f"sources[{i}]"
        if not isinstance(src, dict) or not isinstance(src.get("id"), str) or not ID.match(src["id"]) or src["id"] in ids:
            raise SoundRefusal(f"{where} has a unique id (1 to 64 letters, digits, '.', '_' or '-')")
        ids.add(src["id"])
        audio = src.get("audio")
        if audio not in inputs:
            raise SoundRefusal(f"{where}.audio is one of the call's inputs")
        start = _num(src, "start_s", 0.0, 0.0, SPATIAL_SECONDS_MAX, where)
        gain_db = _num(src, "gain_db", 0.0, -60.0, 24.0, where)
        offset = _vec3(src.get("offset", [0, 0, 0]), f"{where}.offset")
        if src.get("subject") is not None:
            if track is None:
                raise SoundRefusal(f"{where}.subject needs params.dump (the previs dump that holds it)")
            path = track["subjects"].get(src["subject"])
            if not path:
                raise SoundRefusal(f"{where}.subject {src['subject']!r} is not in shot {track['shot']}: it has "
                                   f"{', '.join(sorted(track['subjects'])) or 'none'}")
            times, points = [p[0] for p in path], [[a + b for a, b in zip(p[1], offset)] for p in path]
        else:
            keys = _keys(src.get("keys"), where, False)
            times, points = [k["t"] for k in keys], [[a + b for a, b in zip(k["location"], offset)] for k in keys]
        x = decode_at(Path(audio), ffmpeg, rate)
        mono = x.mean(axis=1) * (10 ** (gain_db / 20.0))
        end = max(end, start + len(mono) / rate)
        plan.append({"id": src["id"], "x": mono, "start": start, "times": times, "points": points})
    duration = float(doc.get("duration_s", end + 0.05))
    if not 0 < duration <= SPATIAL_SECONDS_MAX:
        raise SoundRefusal(f"the render lasts up to {SPATIAL_SECONDS_MAX:g} s")
    n = int(round(duration * rate))
    hrir = None
    if hrtf == "sadie_kemar":
        folder = tools.get("hrtf")
        sofa = Path(folder) / SADIE_KEMAR_FILE if folder else None
        if sofa is None or not sofa.is_file():
            raise SoundAbsent(f"this engine has no {SADIE_KEMAR_FILE} (the image's HRTF set)")
        hrir = read_sofa(sofa, rate)
    elif hrtf == "sofa":
        if sofa_input is None or sofa_input.suffix.lower() != ".sofa":
            raise SoundRefusal("hrtf sofa reads params.sofa: one of the call's .sofa inputs (an open HRTF set)")
        hrir = read_sofa(sofa_input, rate)
    hop = np.arange(0, n + SPATIAL_HOP, SPATIAL_HOP)
    ht = hop / rate
    l_loc = _interp_track(lis_t, lis_loc, ht)
    bases = [_interp_track(lis_t, [b[j] for b in lis_basis], ht) for j in range(3)]
    bases = [b / np.maximum(np.linalg.norm(b, axis=1, keepdims=True), 1e-9) for b in bases]
    binaural, foa, stems = np.zeros((n, 2)), np.zeros((n, 4)), []
    t_all = np.arange(n) / rate
    for p in plan:
        rel = _interp_track(p["times"], p["points"], ht) - l_loc
        dir_h, dist_h = _geometry(rel, bases)
        direction = np.stack([np.interp(t_all, ht, dir_h[:, j]) for j in range(3)], axis=1)
        direction /= np.maximum(np.linalg.norm(direction, axis=1, keepdims=True), 1e-9)
        dist = np.interp(t_all, ht, dist_h)
        x = np.zeros(n)
        a = int(round(p["start"] * rate))
        if a < n:
            x[a:a + len(p["x"])] = p["x"][:n - a]
        b_out, f_out = spatial_source(x, rate, direction, dist, hrir)
        binaural += b_out
        foa += f_out
        speed = np.abs(np.diff(dist_h)) / (SPATIAL_HOP / rate) if len(dist_h) > 1 else np.zeros(1)
        sounding_end = p["start"] + len(p["x"]) / rate
        held = max(0.0, sounding_end - p["times"][-1])
        stems.append({"id": p["id"], "binaural": b_out, "foa": f_out, "direction": direction,
                      "max_speed_mps": float(np.max(speed, initial=0.0)),
                      "held_share": held / max(len(p["x"]) / rate, 1e-9) if len(p["times"]) > 1 else 0.0})
    outs = {"binaural": binaural, "foa": foa}
    keep = ("binaural", "foa") if fmt == "both" else (fmt,)
    peak = max(float(np.max(np.abs(outs[k]), initial=0.0)) for k in keep)
    peak_db = 20 * math.log10(max(peak, 1e-12))
    trim = max(0.0, peak_db - SPATIAL_HEADROOM_DBFS)
    scale = 10 ** (-trim / 20.0)
    files = {}
    for k in keep:
        write_wav(out / "spatial" / f"{k}.wav", outs[k] * scale, rate, 24)
        files[k] = f"spatial/{k}.wav"
    for st in stems:
        st["binaural"], st["foa"] = st["binaural"] * scale, st["foa"] * scale
    checks, readings = spatial_checks(stems, rate, fmt, trim, peak_db - trim)
    return {"checks": checks, "thresholds": {"ild_share": 0.9, "itd_share": 0.8, "foa_deg": 15,
                                             "peak_dbfs": SPATIAL_HEADROOM_DBFS, "max_speed_mps": 60},
            "extra": {"format": fmt, "hrtf": hrtf, "rate": rate, "seconds": round(n / rate, 4), "files": files,
                      "shot": track["shot"] if track else None, "sources": [s["id"] for s in stems],
                      "headroom_trim_db": round(trim, 2), **readings}}


# -- score.from_cuts: the tempo that puts the cut's hard hits on beats ----------------------------------------------

SCORE_SCHEMA = "studio.score_from_cuts.v1"
SCORE_HITS_MAX = 500
SCORE_GRIDS = {"1": Fraction(1), "1/2": Fraction(1, 2), "1/4": Fraction(1, 4)}
SCORE_BPM_STEP = 0.1


def cut_hash(fps: float, frames: Sequence[int]) -> str:
    """The cut's identity: its frame rate and its sorted hard-hit frames, hashed canonically."""
    return rr.digest({"fps": round(float(fps), 6), "hits": sorted(int(f) for f in frames)})


def lock_tempo(times: Sequence[float], base: float, grid: Fraction, tol_s: float) -> dict[str, Any]:
    """The tempo map that holds ``base`` bpm and lands every hit within ``tol_s`` of a beat on the ``grid``.

    Hits are walked in order. Each segment, from the last hit's beat (its time on the map, not on the cut) to this
    hit, gets a whole number of grid steps at ``base``; if the hit then sits within ``tol_s`` of that beat the tempo is
    left alone, otherwise the segment alone is set to the tempo that lands it exactly, and ``base`` resumes after it.
    So a segment the cut did not change keeps its tempo and its beats, and a re-cut changes only the segments it
    touched (and shifts what follows by whole seconds, never by tempo)."""
    entries: list[tuple[Fraction, float]] = [(Fraction(0), base)]
    beats, segments = [], []
    at_beat, at_time = Fraction(0), 0.0
    step_s = float(grid) * 60.0 / base
    for i, t in enumerate(times):
        gap = t - at_time
        steps = max(0 if (i == 0 and t <= tol_s) else 1, round(gap / step_s)) if gap > -tol_s else None
        if steps is None:
            raise SoundRefusal(f"hit {i + 1} at {t:.4f} s comes before the beat of the hit before it")
        landed = at_time + steps * step_s
        hit_beat = at_beat + steps * grid
        if abs(landed - t) <= tol_s:
            bpm, exact = base, False
        else:
            if gap <= 0 or steps == 0:
                raise SoundRefusal(f"hit {i + 1} at {t:.4f} s is too close to the hit before it for this grid")
            bpm, exact = float(steps * grid) * 60.0 / gap, True
            if not 10 <= bpm <= 400:
                raise SoundRefusal(f"hit {i + 1} at {t:.4f} s would need {bpm:.1f} bpm: use a finer grid or fewer hits")
            if entries[-1][0] == at_beat:
                entries[-1] = (at_beat, bpm)
            else:
                entries.append((at_beat, bpm))
            entries.append((hit_beat, base))
            landed = t
        segments.append({"hit": i + 1, "from_beat": str(at_beat), "beats": str(steps * grid),
                         "bpm": round(bpm, 6), "locked": exact})
        beats.append(hit_beat)
        at_beat, at_time = hit_beat, landed
    merged: list[tuple[Fraction, float]] = []
    for b, bpm in entries:
        if merged and merged[-1][0] == b:
            merged[-1] = (b, bpm)
        elif not merged or abs(merged[-1][1] - bpm) > 1e-9:
            merged.append((b, bpm))
    tempo = TempoMap({"schema": TEMPO_SCHEMA, "bpm": [[_beat_text(b), v] for b, v in merged]})
    errors = [tempo.seconds(b) - t for t, b in zip(times, beats)]
    worst = max((abs(bpm / base - 1.0) for _, bpm in merged), default=0.0)
    return {"entries": merged, "beats": beats, "errors": errors, "segments": segments, "tempo": tempo,
            "locked": sum(1 for s in segments if s["locked"]), "deviation": worst}


def _beat_text(b: Fraction) -> int | str:
    return int(b) if b.denominator == 1 else f"{b.numerator}/{b.denominator}"


def choose_base(times: Sequence[float], grid: Fraction, tol_s: float, lo: float, hi: float) -> float:
    """The base tempo from ``lo`` to ``hi`` bpm (in 0.1 bpm steps) that needs the fewest locked segments, then the
    smallest tempo change, then the hits nearest their beats (to a tenth of a millisecond), then the one nearest the
    middle of the range. Hits cut on a 120 bpm grid get 120, not the 119.1 that only just holds them in tolerance."""
    best: tuple[tuple[float, float, float, float], float] | None = None
    k, mid = 0, (lo + hi) / 2
    while lo + k * SCORE_BPM_STEP <= hi + 1e-9:
        base = round(lo + k * SCORE_BPM_STEP, 4)
        k += 1
        try:
            solved = lock_tempo(times, base, grid, tol_s)
        except SoundRefusal:
            continue
        off = round(max((abs(e) for e in solved["errors"]), default=0.0), 4)
        key = (solved["locked"], round(solved["deviation"], 6), off, abs(base - mid))
        if best is None or key < best[0]:
            best = (key, base)
    if best is None:
        raise SoundRefusal(f"no tempo from {lo} to {hi} bpm puts these hits on a grid of {grid} beat")
    return best[1]


def _tempo_pieces(tempo: TempoMap, start_s: float, end_s: float) -> list[list[float]]:
    """The tempo a cue's span plays under, as ``[seconds from the cue's start, bpm]`` pieces: what a music render
    depends on besides its own text."""
    changes = [(tempo.seconds(b), bpm) for b, bpm in tempo.bpm[1:]]
    current = tempo.bpm[0][1]
    for t, bpm in changes:
        if t <= start_s + 1e-9:
            current = bpm
    return [[0.0, round(current, 4)], *([round(t - start_s, 4), round(bpm, 4)]
                                         for t, bpm in changes if start_s + 1e-9 < t < end_s - 1e-9)]


def score_from_cuts(cues: Sequence[tuple[str, Mapping[str, Any]]], frames: Sequence[int], fps: float,
                    params: Mapping[str, Any], tempo_in: Mapping[str, Any] | None,
                    previous: Mapping[str, Any] | None, events: Mapping[str, float]) -> dict[str, Any]:
    """``score.from_cuts``: the tempo map that puts every hard hit (a frame of the cut) on a beat, the cue sheet placed
    on it, and, against a ``previous`` solution, which cues must render again (their tempo or their text changed),
    which only shift in time, and which stay. Hit k (1 first, in time order) is the event ``hit:k`` a cue can anchor
    to. Returns ``{"score": score.json, "tempo": tempo.json, "result": the report's checks}``."""
    if not isinstance(fps, (int, float)) or isinstance(fps, bool) or not 1 <= fps <= 240:
        raise SoundRefusal("params.fps is the cut's frame rate, 1 to 240")
    if any(isinstance(f, bool) or not isinstance(f, (int, float)) or f != int(f) for f in frames):
        raise SoundRefusal("params.hits lists whole frame numbers")
    hits = sorted({int(f) for f in frames})
    if not hits or len(hits) > SCORE_HITS_MAX or len(hits) != len(frames) or hits[0] < 0:
        raise SoundRefusal(f"params.hits lists 1 to {SCORE_HITS_MAX} distinct frames of hard hits, from 0")
    grid_text = str(params.get("grid", "1"))
    if grid_text not in SCORE_GRIDS:
        raise SoundRefusal("params.grid is 1, 1/2 or 1/4 of a beat")
    grid = SCORE_GRIDS[grid_text]
    tol_frames = float(params.get("tolerance_frames", 0.5))
    tol_s = tol_frames / fps
    times = [h / fps for h in hits]
    lo, hi = float(params.get("bpm_min", 80)), float(params.get("bpm_max", 140))
    if not 20 <= lo <= hi <= 300:
        raise SoundRefusal("params.bpm_min and bpm_max bound the base tempo: 20 <= bpm_min <= bpm_max <= 300")
    if previous is not None and previous.get("schema") != SCORE_SCHEMA:
        raise SoundRefusal(f"params.previous is an earlier score.json ({SCORE_SCHEMA})")
    if params.get("bpm") is not None:
        base, source = float(params["bpm"]), "bpm"
    elif previous is not None:
        base, source = float(previous["base_bpm"]), "previous"
    else:
        base, source = choose_base(times, grid, tol_s, lo, hi), "search"
    if not 20 <= base <= 300:
        raise SoundRefusal("the base tempo is 20 to 300 bpm")
    solved = lock_tempo(times, base, grid, tol_s)
    meta = dict(tempo_in or {})
    tempo_doc = {"schema": TEMPO_SCHEMA, "bpm": [[_beat_text(b), round(v, 6)] for b, v in solved["entries"]],
                 "meter": meta.get("meter") or [[0, "4/4"]], **({"key": meta["key"]} if meta.get("key") else {})}
    tempo = TempoMap(tempo_doc)
    hit_events = {f"hit:{i + 1}": t for i, t in enumerate(times)}
    sheet = resolve_cues(cues, tempo, {**events, **hit_events})
    texts = {cid: rr.digest(dict(cue)) for cid, cue in ((c.get("id"), c) for _, c in cues) if isinstance(cid, str)}
    old = {row["id"]: row for row in (previous or {}).get("cues", []) if isinstance(row, Mapping)}
    half = 0.5 / fps
    rows, rerender, shifted, kept = [], [], [], []
    for row in sheet["cues"]:
        pieces = _tempo_pieces(tempo, row["start_s"], row["end_s"]) if row["kind"] == "music" else []
        signature = rr.digest({"text": texts.get(row["id"]), "tempo": pieces})
        before = old.get(row["id"])
        if previous is None or before is None:
            change, why = "render", "new" if previous is not None else "first"
        elif before.get("signature") != signature:
            change = "render"
            why = "text" if before.get("text") != texts.get(row["id"]) else "tempo"
        elif abs(float(before.get("start_s", 0)) - row["start_s"]) > half:
            change, why = "shift", f"{row['start_s'] - float(before['start_s']):+.4f} s"
        else:
            change, why = "keep", "same"
        (rerender if change == "render" else shifted if change == "shift" else kept).append(row["id"])
        rows.append({"id": row["id"], "kind": row["kind"], "anchor": row["anchor"], "start_s": row["start_s"],
                     "end_s": row["end_s"], "text": texts.get(row["id"]), "tempo": pieces,
                     "signature": signature, "change": change, "why": why})
    gone = sorted(set(old) - {r["id"] for r in rows})
    errors_frames = [abs(e) * fps for e in solved["errors"]]
    worst = max(errors_frames)
    limit_pct = float(params.get("max_change_pct", 8.0))
    dev_pct = solved["deviation"] * 100.0
    checks = [
        rr.check("S01_hits_on_beats", "blocker", "pass" if worst <= tol_frames + 1e-6 else "fail", round(worst, 4),
                 tol_frames, tool="score.from_cuts",
                 where=[{"t0": round(times[i], 4), "t1": round(times[i], 4), "frame": hits[i],
                         "error_frames": round(errors_frames[i], 4)}
                        for i in range(len(hits)) if errors_frames[i] > tol_frames + 1e-6][:20]),
        rr.check("S02_cues_resolve", "blocker", "pass" if sheet["pass"] else "fail", len(sheet["problems"]), 0,
                 tool="score.from_cuts", where=[{"t0": 0, "t1": 0, **p} for p in sheet["problems"][:20]]),
        rr.check("S03_tempo_steady", "warning", "pass" if dev_pct <= limit_pct else "fail", round(dev_pct, 3),
                 limit_pct, tool="score.from_cuts"),
    ]
    quality = {"S03_tempo_steady": max(0.0, 1.0 - dev_pct / limit_pct) if limit_pct else 1.0}
    this_hash = cut_hash(fps, hits)
    score = {"schema": SCORE_SCHEMA, "cut_hash": this_hash,
             "previous_cut_hash": (previous or {}).get("cut_hash"), "fps": fps, "grid": grid_text,
             "tolerance_frames": tol_frames, "base_bpm": base, "base_from": source,
             "hits": [{"hit": i + 1, "frame": hits[i], "t_s": round(times[i], 6), "beat": _beat_text(solved["beats"][i]),
                       "error_frames": round(errors_frames[i], 4)} for i in range(len(hits))],
             "segments": solved["segments"], "tempo": tempo_doc, "cues": rows, "problems": sheet["problems"],
             "rerender": rerender, "shift": shifted, "keep": kept, "removed": gone}
    result = {"checks": checks, "quality": quality,
              "thresholds": {"tolerance_frames": tol_frames, "max_change_pct": limit_pct},
              "extra": {"cut_hash": this_hash, "previous_cut_hash": score["previous_cut_hash"], "base_bpm": base,
                        "locked_segments": solved["locked"], "rerender": rerender, "shift": shifted}}
    return {"score": score, "tempo": tempo_doc, "result": result}


def report_doc(op: str, inputs: Sequence[str], result: Mapping[str, Any]) -> dict[str, Any]:
    """``result``'s checks as the op's ``studio.report.v1`` (``run_record.metrics_doc``), refused if it breaks the
    record's rules."""
    doc = rr.metrics_doc(op, inputs={name: _sha256(Path(name)) for name in inputs}, thresholds=result.get("thresholds", {}),
                         checks=result["checks"], code_digest=code_digest(), quality=result.get("quality"),
                         extra=result.get("extra"))
    problems = rr.metrics_problems(doc)
    if problems:
        raise RuntimeError(f"the report breaks its rules: {problems[0]}")
    return doc


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=1, sort_keys=True, default=str) + "\n")


# -- the verbs ``tool_run.py`` calls -------------------------------------------------------------------------

#: Each verb's params, so a key a verb does not read is refused by name rather than ignored.
VERB_PARAMS = {
    "sound_cues": ("cues", "tempo", "events", "duration_s"),
    "music_midi": ("regions", "tempo"),
    "music_render": ("regions", "tempo", "rate", "tail_s", "gain_db"),
    "sound_patch": ("patch", "seconds", "rate", "score"),
    "sound_resample": ("audio", "start_s", "end_s", "rate", "semitones", "stretch", "reverse", "gain_db", "slice",
                       "sensitivity", "grid_beats", "bpm", "slices_max", "root_key"),
    "sound_measure": ("audio", "cues", "reference", "fps", "tolerance_frames", "target_lufs", "tolerance_lu",
                      "max_true_peak_dbtp", "silence_dbfs", "max_gap_s", "sensitivity", "null_dbfs", *MUSIC_PARAMS),
    "sound_design": ("design", "rate"),
    "foley_events": ("events", "map", "row", "rate", "duration_s", "fps", "tolerance_frames"),
    "mix_build": ("mix", "reference", "bits"),
    "sound_spatial": ("spatial", "dump", "format", "hrtf", "sofa", "rate"),
    "score_from_cuts": ("cues", "hits", "fps", "tempo", "previous", "events", "bpm", "bpm_min", "bpm_max", "grid",
                        "tolerance_frames", "max_change_pct"),
}
#: The suffix that names an input of each list param when the call lists none.
LIST_SUFFIX = {"cues": ".cue.json", "regions": ".region.json"}


def _listed(params: Mapping[str, Any], inputs: Sequence[str], key: str) -> list[Path]:
    named = params.get(key)
    if named is None:
        named = sorted(n for n in inputs if n.endswith(LIST_SUFFIX[key]))
    if not isinstance(named, list) or not all(isinstance(n, str) and n in inputs for n in named):
        raise SoundRefusal(f"params.{key} lists the call's inputs (default: every input ending {LIST_SUFFIX[key]})")
    return [Path(n) for n in named]


def _json_input(path: Path) -> dict[str, Any]:
    try:
        doc = json.loads(path.read_text())
    except (UnicodeDecodeError, json.JSONDecodeError) as bad:
        raise SoundRefusal(f"{path.name} is not JSON text: {bad}") from None
    if not isinstance(doc, dict):
        raise SoundRefusal(f"{path.name} is a JSON object")
    return doc


def _path(params: Mapping[str, Any], inputs: Sequence[str], key: str) -> Path | None:
    value = params.get(key)
    if value is None:
        return None
    if value not in inputs:
        raise SoundRefusal(f"params.{key} is one of the call's inputs")
    return Path(value)


def run_verb(verb: str, spec: Mapping[str, Any], tools: Mapping[str, str], out: Path = Path("out")) -> dict[str, Any]:
    """One verb in the call's folder (the inputs at their names, ``out/`` for the outputs); returns the report it
    wrote. Raises ``SoundRefusal`` for text or params it cannot use and ``SoundAbsent`` for a missing program."""
    params = {k: v for k, v in (spec.get("params") or {}).items() if k != "media"}
    inputs = list(spec.get("inputs") or [])
    unknown = sorted(set(params) - set(VERB_PARAMS[verb]))
    if unknown:
        raise SoundRefusal(f"params.{unknown[0]} is not read here: this op reads " + ", ".join(VERB_PARAMS[verb]))
    ffmpeg = tools.get("ffmpeg")
    if verb == "sound_cues":
        tempo = tempo_map(_path(params, inputs, "tempo"))
        cues = [(str(p), json.loads(p.read_text())) for p in _listed(params, inputs, "cues")]
        if not cues:
            raise SoundRefusal("name at least one cue (a .cue.json input)")
        report = resolve_cues(cues, tempo, _events(_path(params, inputs, "events")), params.get("duration_s"))
        write_json(out / "cues.json", report)
    elif verb == "music_midi":
        data, report = compile_regions(read_regions(_listed(params, inputs, "regions"), Path.cwd()),
                                       tempo_map(_path(params, inputs, "tempo")))
        out.mkdir(parents=True, exist_ok=True)
        (out / "score.mid").write_bytes(data)
        write_json(out / "regions.json", report)
    elif verb == "music_render":
        regions = read_regions(_listed(params, inputs, "regions"), Path.cwd())
        for r in regions:
            kind, ref = r["instrument"].split(":", 1)
            if kind in ("sf", "sfz", "surge") and ref not in inputs:
                raise SoundRefusal(f"region {r['id']}: instrument {r['instrument']} names a file that is not an input")
        if len({r["instrument"] for r in regions}) > 16:
            raise SoundRefusal("one render takes at most 16 instruments; render the rest as another call")
        report = render(regions, tempo_map(_path(params, inputs, "tempo")), tools, out,
                        rate=int(params.get("rate", SAMPLE_RATE)), tail_s=float(params.get("tail_s", 2.0)),
                        gain_db=float(params.get("gain_db", 0.0)))
        write_json(out / "report.json", report)
    elif verb == "sound_patch":
        pd = tools.get("pd")
        if not pd or not os.path.exists(pd):
            raise SoundAbsent("this engine has no Pure Data (pd)")
        patch_path = _path(params, inputs, "patch")
        if patch_path is None or patch_path.suffix.lower() != ".pd":
            raise SoundRefusal("params.patch is one of the call's .pd inputs")
        report = patch(pd, patch_path, out, seconds=float(params.get("seconds", 10.0)),
                       rate=int(params.get("rate", SAMPLE_RATE)), midi=_path(params, inputs, "score"))
        write_json(out / "report.json", report)
    elif verb == "sound_resample":
        src = _path(params, inputs, "audio")
        if src is None:
            raise SoundRefusal("params.audio is the bounce to resample: one of the call's inputs")
        report = resample_slice(src, out, params, ffmpeg)
        write_json(out / "slices.json", report)
    elif verb == "sound_measure":
        src = _path(params, inputs, "audio")
        if src is None:
            raise SoundRefusal("params.audio is the render to measure: one of the call's inputs")
        report = measure(src, params, ffmpeg, _path(params, inputs, "cues"), _path(params, inputs, "reference"))
        write_json(out / "metrics.json", report)
    elif verb == "sound_design":
        text = _path(params, inputs, "design")
        if text is None:
            raise SoundRefusal("params.design is the call's .design.json input")
        result = sound_design(_json_input(text), out, int(params.get("rate", SAMPLE_RATE)))
        report = report_doc("sound.design", inputs, result)
        write_json(out / "metrics.json", report)
    elif verb == "foley_events":
        events_path, map_path = _path(params, inputs, "events"), _path(params, inputs, "map")
        if events_path is None or map_path is None:
            raise SoundRefusal("params.events (contact events) and params.map (the .foley.json) are the call's inputs")
        events, dropped = read_contact_events(_json_input(events_path), params.get("row"))
        rate = int(params.get("rate", SAMPLE_RATE))
        track, hits, counts = foley_events(events, _json_input(map_path), inputs, rate, params.get("duration_s"), ffmpeg)
        write_wav(out / "foley.wav", track, rate, 24)
        write_json(out / "hits.json", {"hits": hits, "too_quiet": counts["too_quiet"], "merged": counts["merged"],
                                       "unmapped": len(counts["unmapped"]), "physics_dropped": dropped})
        result = foley_report(track, rate, hits, counts, dropped, float(params.get("fps", 24)),
                              float(params.get("tolerance_frames", 1)))
        report = report_doc("foley.events", inputs, result)
        write_json(out / "metrics.json", report)
    elif verb == "mix_build":
        text = _path(params, inputs, "mix")
        if text is None:
            raise SoundRefusal("params.mix is the call's .mix.json input")
        result = mix_build(_json_input(text), inputs, out, ffmpeg, _path(params, inputs, "reference"),
                           int(params.get("bits", 24)))
        report = report_doc("mix.build", inputs, result)
        write_json(out / "metrics.json", report)
    elif verb == "sound_spatial":
        text, dump_path = _path(params, inputs, "spatial"), _path(params, inputs, "dump")
        if text is None:
            raise SoundRefusal("params.spatial is the call's .spatial.json input")
        fmt, hrtf = params.get("format", "binaural"), str(params.get("hrtf", "model"))
        if fmt not in SPATIAL_FORMATS:
            raise SoundRefusal(f"params.format is one of {', '.join(SPATIAL_FORMATS)}")
        if hrtf not in SPATIAL_HRTFS:
            raise SoundRefusal(f"params.hrtf is one of {', '.join(SPATIAL_HRTFS)}")
        result = spatial_render(_json_input(text), inputs, out, ffmpeg,
                                _json_input(dump_path) if dump_path else None, fmt, hrtf, tools,
                                int(params.get("rate", SAMPLE_RATE)), _path(params, inputs, "sofa"))
        report = report_doc("sound.spatial", inputs, result)
        write_json(out / "metrics.json", report)
    elif verb == "score_from_cuts":
        cues = [(str(p), _json_input(p)) for p in _listed(params, inputs, "cues")]
        if not cues:
            raise SoundRefusal("name at least one cue (a .cue.json input)")
        tempo_path, previous_path = _path(params, inputs, "tempo"), _path(params, inputs, "previous")
        solved = score_from_cuts(cues, list(params.get("hits") or []), params.get("fps"), params,
                                 _json_input(tempo_path) if tempo_path else None,
                                 _json_input(previous_path) if previous_path else None,
                                 _events(_path(params, inputs, "events")))
        write_json(out / "tempo.json", solved["tempo"])
        write_json(out / "score.json", solved["score"])
        report = report_doc("score.from_cuts", inputs, solved["result"])
        write_json(out / "metrics.json", report)
    else:
        raise SoundRefusal(f"no verb {verb}")
    return report
