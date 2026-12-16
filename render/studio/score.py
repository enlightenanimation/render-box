"""Standard MIDI files read in the standard library: every note in seconds, and the bars and beats they imply.

A film's score is often a MIDI file, so the music can be checked against what it should be: onsets against notes,
pitch against the written pitch, cuts against the beat. ``read_smf`` reads formats 0 and 1 with running status,
tempo changes and time signatures, and turns every tick into seconds through the tempo map.
"""
from __future__ import annotations

import struct
from bisect import bisect_right
from collections.abc import Iterator
from pathlib import Path
from typing import Any, NamedTuple

DEFAULT_US_PER_BEAT = 500000  # 120 BPM, the tempo a file has until it sets one
_TEMPO, _TIME_SIGNATURE, _END = 0x51, 0x58, 0x2F
#: Data bytes after each channel-message status (high nibble).
_DATA_BYTES = {0x8: 2, 0x9: 2, 0xA: 2, 0xB: 2, 0xC: 1, 0xD: 1, 0xE: 2}


class ScoreError(ValueError):
    """A MIDI file this reader refuses: not SMF, format 2, SMPTE time or cut short."""


class _Event(NamedTuple):
    """One event at an absolute tick; ``order`` keeps the file's order among events at the same tick."""

    tick: int
    order: int
    kind: str  # "on", "off", "program", "tempo", "meter", "end"
    channel: int
    a: int
    b: int


def _vlq(data: bytes, at: int) -> tuple[int, int]:
    """A variable-length quantity at ``at``: ``(value, next position)``."""
    value = 0
    for _ in range(4):
        if at >= len(data):
            raise ScoreError("a track ends inside a length")
        byte = data[at]
        at += 1
        value = (value << 7) | (byte & 0x7F)
        if not byte & 0x80:
            return value, at
    raise ScoreError("a variable-length number is longer than four bytes")


def _meta(kind: int, body: bytes) -> tuple[str, int, int] | None:
    """The events this reader keeps from a meta event: tempo, time signature and end of track."""
    if kind == _TEMPO and len(body) == 3:
        return "tempo", int.from_bytes(body, "big"), 0
    if kind == _TIME_SIGNATURE and len(body) >= 2:
        return "meter", body[0], 2 ** body[1]
    if kind == _END:
        return "end", 0, 0
    return None


def _track_events(data: bytes, order: int) -> Iterator[_Event]:
    """Every kept event of one track, with running status, and an ``end`` at the track's last tick."""
    at, tick, status = 0, 0, 0
    while at < len(data):
        delta, at = _vlq(data, at)
        tick += delta
        if at >= len(data):
            raise ScoreError("a track ends after a delta time")
        if data[at] & 0x80:
            status, at = data[at], at + 1
        elif not status:
            raise ScoreError("running status with no status before it")
        if status == 0xFF:
            kind = data[at]
            length, at = _vlq(data, at + 1)
            kept = _meta(kind, data[at:at + length])
            at += length
            if kept:
                yield _Event(tick, order, kept[0], 0, kept[1], kept[2])
            if kind == _END:
                return
            status = 0
        elif status in (0xF0, 0xF7):
            length, at = _vlq(data, at)
            at, status = at + length, 0
        else:
            width = _DATA_BYTES.get(status >> 4)
            if width is None or at + width > len(data):
                raise ScoreError(f"unknown or cut-short MIDI event {status:#x}")
            a, b = data[at], data[at + 1] if width == 2 else 0
            at += width
            high, channel = status >> 4, status & 0x0F
            if high == 0x9 and b > 0:
                yield _Event(tick, order, "on", channel, a, b)
            elif high in (0x8, 0x9):
                yield _Event(tick, order, "off", channel, a, 0)
            elif high == 0xC:
                yield _Event(tick, order, "program", channel, a, 0)
    yield _Event(tick, order, "end", 0, 0, 0)


def _chunks(data: bytes) -> Iterator[tuple[bytes, bytes]]:
    """``(id, body)`` of each chunk in the file."""
    at = 0
    while at + 8 <= len(data):
        cid, size = data[at:at + 4], struct.unpack(">I", data[at + 4:at + 8])[0]
        yield cid, data[at + 8:at + 8 + size]
        at += 8 + size


class _TempoMap:
    """Ticks to seconds through every tempo change."""

    def __init__(self, ticks_per_beat: int, changes: list[tuple[int, int]]) -> None:
        self.ticks_per_beat = ticks_per_beat
        self.ticks, self.seconds, self.tempi = [0], [0.0], [DEFAULT_US_PER_BEAT]
        for tick, us in changes:
            if tick == self.ticks[-1]:
                self.tempi[-1] = us
                continue
            self.seconds.append(self.seconds[-1] + (tick - self.ticks[-1]) * self.tempi[-1] / 1e6 / ticks_per_beat)
            self.ticks.append(tick)
            self.tempi.append(us)

    def at(self, tick: int) -> float:
        """The time of ``tick`` in seconds."""
        i = bisect_right(self.ticks, tick) - 1
        return self.seconds[i] + (tick - self.ticks[i]) * self.tempi[i] / 1e6 / self.ticks_per_beat

    def rows(self) -> list[dict[str, Any]]:
        """The tempo map as ``[{tick, t_s, us_per_beat, bpm}]``."""
        return [{"tick": t, "t_s": s, "us_per_beat": us, "bpm": 6e7 / us}
                for t, s, us in zip(self.ticks, self.seconds, self.tempi)]


def _notes(events: list[_Event], tempo: _TempoMap, end_tick: int) -> list[dict[str, Any]]:
    """Notes from note-on and note-off pairs (first in, first out per channel and pitch); a note never released ends
    with the file. Each note keeps the program its channel had when it started."""
    program = [0] * 16
    sounding: dict[tuple[int, int], list[tuple[_Event, int]]] = {}
    notes = []

    def close(on: _Event, on_program: int, tick: int) -> None:
        start = tempo.at(on.tick)
        notes.append({"t_s": start, "dur_s": tempo.at(tick) - start, "pitch": on.a, "velocity": on.b,
                      "channel": on.channel, "program": on_program})

    for e in events:
        if e.kind == "program":
            program[e.channel] = e.a
        elif e.kind == "on":
            sounding.setdefault((e.channel, e.a), []).append((e, program[e.channel]))
        elif e.kind == "off" and sounding.get((e.channel, e.a)):
            close(*sounding[(e.channel, e.a)].pop(0), e.tick)
    for held in sounding.values():
        for on, on_program in held:
            close(on, on_program, end_tick)
    return sorted(notes, key=lambda n: (n["t_s"], n["channel"], n["pitch"]))


def _bars_and_beats(meters: list[tuple[int, int, int]], tempo: _TempoMap, end_tick: int
                    ) -> tuple[list[float], list[dict[str, Any]]]:
    """Bar starts and beats up to the end of the file. A beat is one denominator note (a quarter in 4/4, an eighth
    in 6/8); a time signature change starts a new bar. A file without one is in 4/4."""
    by_tick = {0: (4, 4)} | {tick: (numerator, denominator) for tick, numerator, denominator in meters}
    changes = sorted(by_tick.items())
    bars: list[float] = []
    beats: list[dict[str, Any]] = []
    for i, (start, (numerator, denominator)) in enumerate(changes):
        stop = changes[i + 1][0] if i + 1 < len(changes) else end_tick
        beat_ticks = tempo.ticks_per_beat * 4 / denominator
        n = 0
        while start + n * beat_ticks < stop:
            t = tempo.at(round(start + n * beat_ticks))
            if n % numerator == 0:
                bars.append(t)
            beats.append({"t": t, "bar": len(bars), "beat": n % numerator + 1})
            n += 1
    return bars, beats


def read_smf(path: str | Path) -> dict[str, Any]:
    """Read a Standard MIDI File (format 0 or 1, ticks per beat).

    Returns ``{ticks_per_beat, tempo_map: [{tick, t_s, us_per_beat, bpm}], meters: [{t_s, numerator, denominator}],
    notes: [{t_s, dur_s, pitch, velocity, channel, program}], bars: [t_s], beats: [{t, bar, beat}], duration_s}``.
    ``beat`` counts from 1, so beat 1 is a downbeat."""
    chunks = list(_chunks(Path(path).read_bytes()))
    if not chunks or chunks[0][0] != b"MThd" or len(chunks[0][1]) < 6:
        raise ScoreError("not a Standard MIDI File")
    fmt, _, division = struct.unpack(">HHH", chunks[0][1][:6])
    if fmt not in (0, 1):
        raise ScoreError(f"MIDI format {fmt} is not read (formats 0 and 1 are)")
    if division & 0x8000:
        raise ScoreError("SMPTE time division is not read (ticks per beat is)")
    events = sorted((e for order, (cid, body) in enumerate(c for c in chunks if c[0] == b"MTrk")
                     for e in _track_events(body, order)), key=lambda e: (e.tick, e.order))
    tempo = _TempoMap(division, [(e.tick, e.a) for e in events if e.kind == "tempo"])
    end_tick = max((e.tick for e in events), default=0)
    meters = [(e.tick, e.a, e.b) for e in events if e.kind == "meter"]
    bars, beats = _bars_and_beats(meters, tempo, end_tick)
    return {"ticks_per_beat": division, "tempo_map": tempo.rows(),
            "meters": [{"t_s": tempo.at(t), "numerator": n, "denominator": d} for t, n, d in meters],
            "notes": _notes(events, tempo, end_tick), "bars": bars, "beats": beats, "duration_s": tempo.at(end_tick)}
