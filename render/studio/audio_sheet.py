"""The audio sheet: a film's sound drawn as pictures and written as numbers, so a model that cannot hear can judge it.

``audio-sheet spec.json`` reads the 48 kHz stereo stems with the cue sheet and the cut list and writes, under
``out/``:

- ``audio_sheet_NN.png``, one per window of ``window_s`` seconds, ``width_px`` wide and at most 1,000 px tall. Lanes
  from the top: a ruler (1 s ticks, ``MM:SS f<frame>`` every 5 s), cuts, words with their speaker, beats (downbeats
  taller), effect and silence cues as bars by id, then for each stem its short-term loudness (-60..0 LUFS, dashed
  at -23 and -16, the median of each 5 s of sound written in the lane, broken where there is no sound) and a
  log-frequency spectrogram (40 Hz to 20 kHz, viridis on a fixed -90..0 dBFS scale, guides at 100 Hz, 1 kHz and
  10 kHz) with the dialogue's pitch traced over it in magenta. A red line marks each cut through every lane and a
  grey line marks every second.
- ``audio_sheet.json`` (``studio.audio_sheet.v1``): what the pictures show as data, with where each lane sits and
  whether it was measured.
- ``per_second.json`` (``studio.per_second.v1``): one row per second per stem and for the mix.

The scale never moves between films or windows, so a quiet stem looks quiet and two sheets can be compared side by
side. A lane that cannot be drawn says why, in the lane and in ``lane_status``: ``not_applicable`` when its input
was not given, ``not_measured`` when a tool was missing.

Stems are named from ``timeline.STEMS``, the names cues use, and each stem's loudness is measured on the stereo
samples the sheet draws and sums into the mix (a mono stem is spread to both sides first).
"""
from __future__ import annotations

import json
import math
import sys
import tempfile
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw

from . import audio_measure as am
from . import draw, media, score, timeline
from .canon import sha256_bytes, sha256_file

IN_SCHEMA = "studio.audio_sheet_in.v1"
SHEET_SCHEMA = "studio.audio_sheet.v1"
PER_SECOND_SCHEMA = "studio.per_second.v1"
USAGE = "usage: studio_main.py audio-sheet <spec.json>   (writes out/audio_sheet.json, per_second.json, PNGs)"
#: ``sandbox.run`` returns at most 64 outputs; the two JSON files leave room for 60 pictures and a margin.
MAX_WINDOWS = 60
MAX_HEIGHT = 1000
GUTTER = 120
WINDOW_RANGE = (20.0, 30.0)
LUFS_RANGE = (-60.0, 0.0)
LUFS_GUIDES = (-23.0, -16.0)
DBFS_RANGE = (-90.0, 0.0)
#: Short-term loudness reads a 3 s window; ffmpeg prints a floor value until the first 3 s have passed.
SHORT_TERM_S = 3.0
FREQ_RANGE = (40.0, 20000.0)
FREQ_GUIDES = ((100.0, "100 Hz"), (1000.0, "1 kHz"), (10000.0, "10 kHz"))
SPECTROGRAM_FFT = 4096
PER_SECOND_COLUMNS = ["t", "stem", "S_lufs", "M_max_lufs", "peak_dbfs", "rms_dbfs", "centroid_hz", "rolloff85_hz",
                      "flatness", "onsets", "cues", "cut"]
#: Fixed lane heights in pixels; each stem's spectrogram takes what is left, up to ``SPECTROGRAM_MAX``.
RULER, CUTS, WORDS, BEATS, EVENT_ROW, LUFS, GAP = 30, 16, 34, 24, 14, 64, 6
SPECTROGRAM_MAX, SPECTROGRAM_MIN = 140, 48
MAX_EVENT_ROWS = 3
#: The pitch trace is magenta because viridis draws a loud fundamental near-white yellow.
EFFECT_FILL, SILENCE_FILL, F0_FILL, GUIDE = (214, 120, 40), (90, 110, 150), (255, 40, 200), (210, 210, 210)
LUFS_FILL = (28, 28, 34)
#: The loudness lane writes the median short-term loudness of each span this long.
LUFS_LABEL_S = 5
SPEAKER_FILLS = ((120, 200, 255), (255, 170, 120), (170, 255, 150), (230, 150, 255))
#: The fixed reasons a lane is not drawn.
NO_CUTS = "not_applicable: the edit has no cuts"
NO_WORDS = "not_applicable: no transcript given"
NO_BEATS = "not_applicable: no score or beats given"
NO_EFFECTS = "not_applicable: no effect cues"
NO_SILENCES = "not_applicable: no silence cues"
NO_DIALOGUE = "not_applicable: no dialogue cue on this stem"
NO_FFMPEG = "not_measured: ffmpeg is not installed"


class AudioSheetError(ValueError):
    """A spec the audio sheet refuses; the message says what to change."""


# -- inputs ----------------------------------------------------------------------------------------------------------

def _resolve(base: Path, value: Any) -> Path:
    """A spec path, read relative to the folder the spec is in (the sandbox's scratch folder)."""
    if not isinstance(value, str) or not value:
        raise AudioSheetError(f"expected a file path, got {value!r}")
    path = base / value
    if not path.is_file():
        raise AudioSheetError(f"{value} is not a file")
    return path


def _document(base: Path, value: Any, sources: dict[str, str]) -> Any:
    """A JSON input given inline or as a path; a path's digest is recorded in ``sources``."""
    if isinstance(value, Mapping):
        return value
    path = _resolve(base, value)
    sources[value] = sha256_file(path)
    return json.loads(path.read_text())


def _is_number(value: Any) -> bool:
    """True for a finite int or float that is not a bool (JSON ``true`` is not a number of seconds)."""
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _validate_words(transcript: Any) -> None:
    """Refuse a transcript that is not ``{words: [{word, start, end}]}`` with times in seconds, start before end."""
    words = transcript.get("words") if isinstance(transcript, Mapping) else None
    if not isinstance(words, list):
        raise AudioSheetError("words is a transcript {words: [{word, start, end}]}")
    for i, w in enumerate(words):
        if not (isinstance(w, Mapping) and isinstance(w.get("word"), str) and _is_number(w.get("start"))
                and _is_number(w.get("end")) and w["start"] <= w["end"]):
            raise AudioSheetError(f"words[{i}] is {{word: text, start: s, end: s}} with start <= end")


def _validate_beats(doc: Any) -> None:
    """Refuse a beats document that is not ``{beats: [s], downbeats: [s]}`` (downbeats may be left out)."""
    if not isinstance(doc, Mapping):
        raise AudioSheetError("beats is {beats: [s], downbeats: [s]}")
    for key in ("beats", "downbeats"):
        times = doc.get(key, [])
        if not isinstance(times, list) or not all(_is_number(t) for t in times):
            raise AudioSheetError(f"beats.{key} is a list of times in seconds")


def _validate_spec(spec: Any) -> None:
    """Refuse a spec that is not a ``studio.audio_sheet_in.v1``."""
    if not isinstance(spec, Mapping) or spec.get("schema") != IN_SCHEMA:
        raise AudioSheetError(f"the spec is a {IN_SCHEMA} object")
    stems = spec.get("stems")
    if not isinstance(stems, Mapping) or not stems:
        raise AudioSheetError("stems maps each stem name to a WAV path")
    if not set(stems) <= set(timeline.STEMS):
        raise AudioSheetError(f"stem names are from {timeline.STEMS}, the names cues use")
    if not _is_number(spec.get("fps")) or spec["fps"] <= 0:
        raise AudioSheetError("fps is a number above 0")
    window = spec.get("window_s", 24)
    if not isinstance(window, (int, float)) or not WINDOW_RANGE[0] <= window <= WINDOW_RANGE[1]:
        raise AudioSheetError(f"window_s is {WINDOW_RANGE[0]:g} to {WINDOW_RANGE[1]:g} seconds")
    width = spec.get("width_px", 1600)
    if not isinstance(width, int) or width < 4 * GUTTER:
        raise AudioSheetError(f"width_px is a whole number of at least {4 * GUTTER}")
    if "cues" not in spec or "cuts" not in spec:
        raise AudioSheetError("cues and cuts are required (a path or an inline document)")


def _read_stems(base: Path, stems: Mapping[str, str], sources: dict[str, str]) -> tuple[int, dict[str, np.ndarray]]:
    """Each stem as float32 stereo samples at one shared rate. A mono stem is spread to both sides."""
    rates, read = set(), {}
    for name, value in stems.items():
        path = _resolve(base, value)
        sources[value] = sha256_file(path)
        wav = media.read_wav(path)
        samples = wav.samples if wav.samples.shape[1] >= 2 else np.repeat(wav.samples, 2, axis=1)
        read[name] = samples[:, :2].astype(np.float32)
        rates.add(wav.rate)
    if len(rates) != 1:
        raise AudioSheetError(f"every stem has one sample rate, found {sorted(rates)}")
    return rates.pop(), read


def _mix(stems: Mapping[str, np.ndarray]) -> np.ndarray:
    """The stems summed, shorter ones padded with silence: what the sheet's ``mix`` rows measure."""
    length = max(len(s) for s in stems.values())
    total = np.zeros((length, 2), dtype=np.float32)
    for samples in stems.values():
        total[:len(samples)] += samples
    return total


def _loudness(path: Path) -> tuple[dict[str, Any] | None, str]:
    """``ebur128`` of one file and the lane status it gives."""
    try:
        found = media.ebur128(path)
    except media.MediaError as failed:
        return None, f"not_measured: {failed}"
    return found, "measured" if found is not None else NO_FFMPEG


def _words(transcript: Mapping[str, Any] | None, cues: Sequence[Mapping[str, Any]], fps: float
           ) -> list[dict[str, Any]]:
    """Transcript words as ``{t, end, word, speaker}``, the speaker read from the dialogue cue covering each word."""
    if transcript is None:
        return []
    dialogue = [(*timeline.cue_span_s(c, fps), c.get("speaker")) for c in cues if c["type"] == "dialogue"]
    words = []
    for w in transcript["words"]:
        text = w["word"].strip()
        if not text:
            continue
        start, end = float(w["start"]), float(w["end"])
        middle = (start + end) / 2
        speaker = next((who for t0, t1, who in dialogue if t0 <= middle <= t1), None)
        words.append({"t": start, "end": end, "word": text, "speaker": speaker})
    return words


def _beats(base: Path, spec: Mapping[str, Any], sources: dict[str, str]) -> tuple[list[dict[str, Any]], str]:
    """Beats as ``{t, downbeat}``: from the score when there is one, else from a beats JSON
    ``{beats: [s], downbeats: [s]}`` (a beat tracker's output), else none."""
    if spec.get("score"):
        path = _resolve(base, spec["score"])
        sources[spec["score"]] = sha256_file(path)
        return [{"t": b["t"], "downbeat": b["beat"] == 1} for b in score.read_smf(path)["beats"]], "measured"
    if spec.get("beats"):
        doc = _document(base, spec["beats"], sources)
        _validate_beats(doc)
        downbeats = [float(t) for t in doc.get("downbeats", [])]
        return [{"t": float(t), "downbeat": any(abs(float(t) - d) < 0.001 for d in downbeats)}
                for t in doc.get("beats", [])], "measured"
    return [], NO_BEATS


def _cut_beat_offsets_ms(cuts_s: Sequence[float], beats: Sequence[Mapping[str, Any]]) -> list[float]:
    """For each cut, how far it falls after (+) or before (-) the nearest beat, in ms: a cut on the beat reads 0."""
    times = np.array([b["t"] for b in beats])
    if not len(times):
        return []
    return [round(1000.0 * float(c - times[np.argmin(np.abs(times - c))]), 1) for c in cuts_s]


def _cue_bars(cues: Sequence[Mapping[str, Any]], fps: float, kind: str) -> list[dict[str, Any]]:
    """The effect or silence cues as ``{id, stem, t0, t1}`` (with ``sync`` and ``picture_s`` when synced)."""
    bars = []
    for c in cues:
        if c["type"] != kind:
            continue
        t0, t1 = timeline.cue_span_s(c, fps)
        bar: dict[str, Any] = {"id": c["id"], "stem": c["stem"], "t0": t0, "t1": t1}
        if "sync" in c:
            bar["sync"] = c["sync"]
        if "picture_frame" in c:
            bar["picture_s"] = timeline.frames_to_s(c["picture_frame"], fps)
        bars.append(bar)
    return bars


def _event_rows(bars: Sequence[Mapping[str, Any]]) -> tuple[int, list[int]]:
    """How many rows the events lane needs, and the row of each bar (in the order given), so overlapping bars do not
    hide each other; rows wrap after ``MAX_EVENT_ROWS``."""
    ends: list[float] = []
    rows = [0] * len(bars)
    for i in sorted(range(len(bars)), key=lambda k: bars[k]["t0"]):
        row = next((r for r, end in enumerate(ends) if end <= bars[i]["t0"]), len(ends))
        if row == len(ends):
            ends.append(bars[i]["t1"])
        ends[row] = bars[i]["t1"]
        rows[i] = row % MAX_EVENT_ROWS
    return max(1, min(MAX_EVENT_ROWS, len(ends))), rows


# -- layout ----------------------------------------------------------------------------------------------------------

def layout(stem_names: Sequence[str], event_rows: int = 1) -> list[dict[str, Any]]:
    """Where each lane sits: ``[{lane, y0, y1}]`` top to bottom (``y1`` exclusive), the same for every window.

    Stems share what is left of ``MAX_HEIGHT`` after the fixed lanes; too many stems for a readable spectrogram is
    refused rather than drawn unreadably small."""
    fixed = [("ruler", RULER), ("cuts", CUTS), ("words", WORDS), ("beats", BEATS), ("events", EVENT_ROW * event_rows)]
    base = sum(h for _, h in fixed) + GAP * (len(fixed) + 1)  # a gap above every lane and below the last
    used = base + 2 * GAP * len(stem_names)
    spare = (MAX_HEIGHT - used - LUFS * len(stem_names)) // max(1, len(stem_names))
    if spare < SPECTROGRAM_MIN:
        most = (MAX_HEIGHT - base) // (LUFS + SPECTROGRAM_MIN + 2 * GAP)
        raise AudioSheetError(f"{len(stem_names)} stems do not fit one sheet; at most {most}")
    lanes, y = [], GAP
    for name, height in fixed + [(f"{s}.{part}", LUFS if part == "lufs" else min(SPECTROGRAM_MAX, spare))
                                 for s in stem_names for part in ("lufs", "spectrogram")]:
        lanes.append({"lane": name, "y0": y, "y1": y + height})
        y += height + GAP
    return lanes


def freq_row(f_hz: float, y0: int, y1: int) -> int:
    """The pixel row of frequency ``f_hz`` in a spectrogram lane from ``y0`` to ``y1`` (high frequencies on top)."""
    lo, hi = math.log(FREQ_RANGE[0]), math.log(FREQ_RANGE[1])
    position = (math.log(min(max(f_hz, FREQ_RANGE[0]), FREQ_RANGE[1])) - lo) / (hi - lo)
    return y1 - 1 - int(round(position * (y1 - y0 - 1)))


# -- one window ------------------------------------------------------------------------------------------------------

class _Window:
    """One sheet picture: its time span, pixel scale and drawing surface."""

    def __init__(self, start: float, end: float, window_s: float, width: int, height: int) -> None:
        self.start, self.end = start, end
        self.px_per_s = (width - GUTTER) / window_s
        self.width = width
        self.image = Image.new("RGB", (width, height), draw.PAPER)
        self.pen = ImageDraw.Draw(self.image)

    def x(self, t: float) -> int:
        """The column of time ``t``."""
        return draw.time_x(t, self.start, self.px_per_s, GUTTER)

    @property
    def right(self) -> int:
        """The last column with sound under it (the last window of a film stops short of the edge)."""
        return min(self.width - 1, self.x(self.end))

    def dashed(self, y: int, fill: tuple[int, int, int], dash: int = 5, period: int = 12) -> None:
        """A dashed guide across the window's sound at row ``y``."""
        for x in range(GUTTER, self.right, period):
            self.pen.line([(x, y), (min(x + dash, self.right), y)], fill=fill)

    def visible(self, t0: float, t1: float) -> bool:
        """True when the span ``t0..t1`` overlaps this window."""
        return t1 >= self.start and t0 < self.end


def _column_power(signal: np.ndarray, rate: int, win: _Window, n_fft: int) -> tuple[np.ndarray, np.ndarray]:
    """Power spectra centred on each pixel column of the window (silence beyond the stem's ends)."""
    columns = int(round((win.end - win.start) * win.px_per_s))
    centres = np.round((win.start + (np.arange(columns) + 0.5) / win.px_per_s) * rate).astype(np.int64)
    index = centres[:, None] + np.arange(n_fft)[None, :] - n_fft // 2
    inside = (index >= 0) & (index < len(signal))
    frames = np.where(inside, signal[np.clip(index, 0, len(signal) - 1)], 0.0)
    hann = np.hanning(n_fft)
    power = np.abs(np.fft.rfft(frames * hann, axis=1)) ** 2 * (4.0 / hann.sum() ** 2)
    return power, np.fft.rfftfreq(n_fft, 1.0 / rate)


def _draw_spectrogram(win: _Window, signal: np.ndarray, rate: int, lane: Mapping[str, int]) -> None:
    """The log-frequency spectrogram of one stem on the fixed -90..0 dBFS viridis scale, with frequency guides."""
    y0, y1 = lane["y0"], lane["y1"]
    power, freqs = _column_power(signal, rate, win, SPECTROGRAM_FFT)
    if len(power):
        rows = am.log_freq_rows(power, freqs, y1 - y0, *FREQ_RANGE)
        level = (am.to_db(rows) - DBFS_RANGE[0]) / (DBFS_RANGE[1] - DBFS_RANGE[0])
        win.image.paste(Image.fromarray(draw.colormap(level.T[::-1])), (GUTTER, y0))
    for f, name in FREQ_GUIDES:
        y = freq_row(f, y0, y1)
        win.dashed(y, GUIDE)
        draw.label_box(win.pen, (GUTTER - 52, y - 6), name, size=10, background=None)


def _draw_f0(win: _Window, signal: np.ndarray, rate: int, lane: Mapping[str, int],
             spans: Sequence[tuple[float, float]]) -> None:
    """The YIN pitch of the dialogue, as magenta dots over its spectrogram inside each dialogue cue."""
    for t0, t1 in spans:
        a, b = max(t0, win.start), min(t1, win.end)
        if a >= b:
            continue
        lo = int(a * rate)
        times, f0 = am.yin(signal[lo:int(b * rate)].astype(np.float64), rate)
        for t, f in zip(times, f0):
            if np.isfinite(f):
                x, y = win.x(lo / rate + t), freq_row(float(f), lane["y0"], lane["y1"])
                win.pen.rectangle([x - 1, y - 1, x, y], fill=F0_FILL)


def _draw_lufs(win: _Window, frames: Sequence[Mapping[str, float]] | None, lane: Mapping[str, int],
               status: str) -> None:
    """Short-term loudness as a line on -60..0 LUFS, with dashed guides at -23 and -16 and the median of each 5 s of
    sound written as a number, since a pixel row cannot show the 1 LU a mix gate allows. The line breaks where there
    is no sound, so silence is not drawn as a -60 LUFS sound."""
    y0, y1 = lane["y0"], lane["y1"]
    win.pen.rectangle([GUTTER, y0, win.right, y1 - 1], fill=LUFS_FILL)

    def y_of(lufs: float) -> int:
        share = (min(max(lufs, LUFS_RANGE[0]), LUFS_RANGE[1]) - LUFS_RANGE[0]) / (LUFS_RANGE[1] - LUFS_RANGE[0])
        return y1 - 1 - int(round(share * (y1 - y0 - 1)))

    louder = max(LUFS_GUIDES)  # its label sits above its line, the other's below, so they never overlap
    for guide in LUFS_GUIDES:
        win.dashed(y_of(guide), draw.GRID, dash=4, period=10)
        above = y_of(guide) - 11 if guide == louder else y_of(guide) + 1
        draw.label_box(win.pen, (GUTTER - 26, above), f"{guide:g}", size=10, background=None)
    if frames is None:
        draw.label_box(win.pen, (GUTTER + 8, y0 + 4), status, size=12)
        return
    shown = [f for f in _short_term(frames) if win.start <= f["t"] <= win.end]
    for run in _sounding_runs(shown):
        points = [(win.x(f["t"]), y_of(f["S"])) for f in run]
        win.pen.line(points if len(points) > 1 else points * 2, fill=draw.INK, width=2)  # one block is a dot
    for k in range(int(math.floor(win.start / LUFS_LABEL_S)) * LUFS_LABEL_S, int(math.ceil(win.end)), LUFS_LABEL_S):
        span = [f for f in shown if k < f["t"] <= k + LUFS_LABEL_S]
        if span:
            sounding = [f["S"] for f in span if f["S"] > media.LUFS_FLOOR]
            text = f"{float(np.median(sounding)):.1f} LUFS" if sounding else "silent"
            draw.label_box(win.pen, (max(GUTTER, win.x(k)) + 3, y1 - 13), text, size=10, background=LUFS_FILL)


def _sounding_runs(frames: Sequence[Mapping[str, float]]) -> list[list[Mapping[str, float]]]:
    """The frames split into runs of sound, dropping every block at the ``media.LUFS_FLOOR`` ffmpeg gives silence."""
    runs: list[list[Mapping[str, float]]] = [[]]
    for f in frames:
        if f["S"] > media.LUFS_FLOOR:
            runs[-1].append(f)
        elif runs[-1]:
            runs.append([])
    return [run for run in runs if run]


def _short_term(frames: Sequence[Mapping[str, float]]) -> list[Mapping[str, float]]:
    """The framelog blocks whose short-term value is defined: from 3 s on, when a whole window has been heard."""
    return [f for f in frames if f["t"] >= SHORT_TERM_S - 0.05]


def _draw_ruler(win: _Window, lane: Mapping[str, int], fps: float) -> None:
    """Ticks every second, labelled ``MM:SS f<frame>`` every five."""
    y1 = lane["y1"]
    for k in range(int(math.ceil(win.start)), int(math.floor(win.end)) + 1):
        x = win.x(k)
        long = k % 5 == 0
        win.pen.line([(x, y1 - (12 if long else 5)), (x, y1 - 1)], fill=draw.INK)
        if long:
            draw.label_box(win.pen, (x + 3, lane["y0"] + 1), draw.timecode(k, fps), size=12, background=None)


def _draw_words(win: _Window, words: Sequence[Mapping[str, Any]], lane: Mapping[str, int]) -> None:
    """A tick at each word's start and the word beside it on two alternating rows, coloured by speaker; the
    speaker's name leads the first word of each turn."""
    speakers = sorted({str(w["speaker"]) for w in words if w["speaker"]})
    last = None
    for i, w in enumerate(words):
        if not win.visible(w["t"], w["end"]):
            continue
        fill = SPEAKER_FILLS[speakers.index(w["speaker"]) % len(SPEAKER_FILLS)] if w["speaker"] else draw.INK
        x = win.x(w["t"])
        win.pen.line([(x, lane["y0"]), (x, lane["y1"] - 1)], fill=fill)
        text = f"{w['speaker']}: {w['word']}" if w["speaker"] and w["speaker"] != last else w["word"]
        draw.label_box(win.pen, (x + 2, lane["y0"] + 2 + 15 * (i % 2)), text, size=11, fill=fill, background=None)
        last = w["speaker"]


def _draw_beats(win: _Window, beats: Sequence[Mapping[str, Any]], lane: Mapping[str, int]) -> None:
    """A short tick per beat and a full-height one per downbeat."""
    for b in beats:
        if win.start <= b["t"] <= win.end:
            x = win.x(b["t"])
            top = lane["y0"] if b["downbeat"] else lane["y1"] - 9
            win.pen.line([(x, top), (x, lane["y1"] - 1)], fill=draw.INK, width=2 if b["downbeat"] else 1)


def _draw_events(win: _Window, bars: Sequence[Mapping[str, Any]], lane: Mapping[str, int]) -> None:
    """Each effect and silence cue as a bar over its span, its id written inside, overlapping bars on separate rows."""
    for bar, row in zip(bars, _event_rows(bars)[1]):
        if not win.visible(bar["t0"], bar["t1"]):
            continue
        top = lane["y0"] + EVENT_ROW * row
        x0, x1 = max(GUTTER, win.x(bar["t0"])), min(win.width - 1, max(win.x(bar["t1"]), win.x(bar["t0"]) + 2))
        fill = SILENCE_FILL if bar["kind"] == "silence" else EFFECT_FILL
        win.pen.rectangle([x0, top + 1, x1, top + EVENT_ROW - 2], fill=fill)
        draw.label_box(win.pen, (x0 + 2, top + 1), bar["id"], size=10, fill=(0, 0, 0), background=None)


def _draw_labels(win: _Window, lanes: Sequence[Mapping[str, Any]]) -> None:
    """The lane names in the left gutter."""
    for lane in lanes:
        name = lane["lane"].replace(".spectrogram", "").replace(".lufs", " LUFS")
        draw.label_box(win.pen, (4, lane["y0"] + 2), name, size=11, background=None)


def _draw_window(win: _Window, sheet: Mapping[str, Any], audio: Mapping[str, np.ndarray], rate: int,
                 loudness: Mapping[str, Any], dialogue: Mapping[str, list[tuple[float, float]]]) -> None:
    """Every lane of one window, then the second grid and the red cut lines over them all."""
    lanes = {lane["lane"]: lane for lane in sheet["layout"]["lanes"]}
    _draw_labels(win, sheet["layout"]["lanes"])
    _draw_ruler(win, lanes["ruler"], sheet["fps"])
    _draw_words(win, sheet["words"], lanes["words"])
    _draw_beats(win, sheet["beats"], lanes["beats"])
    _draw_events(win, [{**b, "kind": "effect"} for b in sheet["effects"]]
                 + [{**b, "kind": "silence"} for b in sheet["silences"]], lanes["events"])
    for name, samples in audio.items():
        signal = am.mono(samples)
        frames = loudness[name]["frames"] if loudness[name] else None
        _draw_lufs(win, frames, lanes[f"{name}.lufs"], sheet["lane_status"][f"{name}.lufs"])
        _draw_spectrogram(win, signal, rate, lanes[f"{name}.spectrogram"])
        _draw_f0(win, signal, rate, lanes[f"{name}.spectrogram"], dialogue.get(name, []))
    top = lanes["cuts"]["y0"]
    draw.grid_seconds(win.pen, (GUTTER, top, win.width - 1, win.image.height - 1), win.start, win.end, win.px_per_s)
    for t in sheet["cuts_s"]:
        if win.start <= t <= win.end:
            x = win.x(t)
            win.pen.line([(x, top), (x, win.image.height - 1)], fill=draw.CUT, width=2)
            draw.label_box(win.pen, (x + 4, top + 1), f"cut f{round(t * sheet['fps'])}", size=11, fill=draw.CUT,
                           background=None)
    _draw_statuses(win, lanes, sheet["lane_status"])


def _draw_statuses(win: _Window, lanes: Mapping[str, Mapping[str, int]], status: Mapping[str, str]) -> None:
    """The reason in each unmeasured cuts, words, beats or events lane, so an empty lane never reads as silence."""
    reasons = {name: status[name] for name in ("cuts", "words", "beats")}
    if "measured" not in (status["effects"], status["silences"]):
        reasons["events"] = f"{status['effects']}; {status['silences']}"
    for name, reason in reasons.items():
        if reason != "measured":
            draw.label_box(win.pen, (GUTTER + 8, lanes[name]["y0"] + 2), reason, size=10)


# -- per second ------------------------------------------------------------------------------------------------------

def _second_row(samples: np.ndarray, rate: int, s: int, frames: Sequence[Mapping[str, float]] | None
                ) -> list[Any]:
    """The measured columns of one second of one stem, ``S_lufs`` through ``onsets``."""
    clip = samples[s * rate:(s + 1) * rate].astype(np.float64)
    loud = [f for f in frames or [] if s < f["t"] <= s + 1]
    short = [f["S"] for f in _short_term(loud)]
    s_lufs = round(float(np.mean(short)), 2) if short else None
    m_max = round(max(f["M"] for f in loud), 2) if loud else None
    peak = float(np.abs(clip).max()) if len(clip) else 0.0
    rms = float(am.rms_db_blocks(clip, len(clip))[0]) if len(clip) else am.DB_FLOOR
    power, freqs, _ = am.stft_power(clip, rate)
    active = power.sum(axis=1) > 1e-10
    spectral: list[Any] = [None, None, None]
    if active.any():
        p = power[active]
        spectral = [round(float(np.median(am.centroid(p, freqs))), 1),
                    round(float(np.median(am.rolloff(p, freqs))), 1), round(float(np.median(am.flatness(p))), 5)]
    context = samples[max(0, s * rate - rate // 4):(s + 1) * rate + rate // 4].astype(np.float64)
    offset = max(0, s * rate - rate // 4) / rate
    count = int(sum(1 for t in am.onsets(context, rate) + offset if s <= t < s + 1))
    return [s_lufs, m_max, round(float(am.to_db(peak ** 2)), 2), round(rms, 2), *spectral, count]


def per_second(audio: Mapping[str, np.ndarray], rate: int, cues: Sequence[Mapping[str, Any]], fps: float,
               cuts_s: Sequence[float], loudness: Mapping[str, dict[str, Any] | None]) -> dict[str, Any]:
    """The ``studio.per_second.v1`` table: for each whole second, a row per stem and one for ``mix`` (the stems
    summed), with loudness, peak and RMS, spectral shape, onset count, the cues sounding and whether a cut falls in
    it. ``audio`` holds the stems and ``mix``; ``loudness`` maps each to its ``ebur128`` result or ``None``."""
    seconds = int(math.ceil(max(len(a) for a in audio.values()) / rate))
    spans = [(c["stem"], c["id"], *timeline.cue_span_s(c, fps)) for c in cues]
    rows = []
    for s in range(seconds):
        cut = any(s <= t < s + 1 for t in cuts_s)
        for name, samples in audio.items():
            sounding = [cid for stem, cid, t0, t1 in spans if (name == "mix" or stem == name) and t0 < s + 1 and t1 > s]
            frames = loudness[name]["frames"] if loudness.get(name) else None
            rows.append([s, name, *_second_row(samples, rate, s, frames), sounding, cut])
    return {"schema": PER_SECOND_SCHEMA, "columns": list(PER_SECOND_COLUMNS), "rows": rows}


# -- the command -----------------------------------------------------------------------------------------------------

def _lane_status(stems: Sequence[str], cuts_s: Sequence[float], words: Sequence[Any], beats_status: str,
                 effects: Sequence[Any], silences: Sequence[Any], loud_status: Mapping[str, str],
                 dialogue: Mapping[str, Any]) -> dict[str, str]:
    """Whether each lane was drawn from measurements, and if not, the fixed reason why."""
    status = {"cuts": "measured" if cuts_s else NO_CUTS, "words": "measured" if words else NO_WORDS,
              "beats": beats_status, "effects": "measured" if effects else NO_EFFECTS,
              "silences": "measured" if silences else NO_SILENCES}
    for name in stems:
        status[f"{name}.lufs"] = loud_status[name]
        status[f"{name}.spectrogram"] = "measured"
        status[f"{name}.f0"] = "measured" if dialogue.get(name) else NO_DIALOGUE
    return status


def build(spec: Mapping[str, Any], base: Path, out: Path) -> dict[str, Any]:
    """Make the audio sheet for ``spec`` (paths in it read from ``base``) and write it under ``out``; returns the
    ``studio.audio_sheet.v1`` document."""
    _validate_spec(spec)
    sources: dict[str, str] = {}
    fps = float(spec["fps"])
    cues_doc = timeline.load_cues(_document(base, spec["cues"], sources))
    cuts_doc = timeline.load_cuts(_document(base, spec["cuts"], sources))
    if not cues_doc["fps"] == cuts_doc["fps"] == fps:
        raise AudioSheetError(f"the spec, cue sheet and cut list share one fps (found {fps:g}, "
                              f"{cues_doc['fps']:g}, {cuts_doc['fps']:g})")
    rate, stems = _read_stems(base, spec["stems"], sources)
    duration = max(len(s) for s in stems.values()) / rate
    window_s, width = float(spec.get("window_s", 24)), int(spec.get("width_px", 1600))
    count = max(1, math.ceil(duration / window_s - 1e-9))
    if count > MAX_WINDOWS:
        raise AudioSheetError(f"{duration:.1f} s makes {count} windows of {window_s:g} s; at most {MAX_WINDOWS} fit "
                              "one sandbox.run (split the film or widen window_s)")
    cues = cues_doc["cues"]
    transcript = _document(base, spec["words"], sources) if spec.get("words") else None
    if transcript is not None:
        _validate_words(transcript)
    beats, beats_status = _beats(base, spec, sources)
    cuts_s = [timeline.frames_to_s(c["frame"], fps) for c in cuts_doc["cuts"]]
    effects, silences = _cue_bars(cues, fps, "effect"), _cue_bars(cues, fps, "silence")
    lanes = layout(list(stems), _event_rows([*effects, *silences])[0])
    out.mkdir(parents=True, exist_ok=True)
    audio = {**stems, "mix": _mix(stems)}
    with tempfile.TemporaryDirectory() as scratch:  # measure the stereo samples drawn, not the files as given
        measured = {name: _loudness(media.write_wav(Path(scratch) / f"{name}.wav", samples, rate))
                    for name, samples in audio.items()}
    loudness = {name: found for name, (found, _) in measured.items()}
    dialogue = {name: [timeline.cue_span_s(c, fps) for c in cues if c["type"] == "dialogue" and c["stem"] == name]
                for name in stems}
    sheet: dict[str, Any] = {
        "schema": SHEET_SCHEMA, "fps": fps, "duration_s": duration, "sources": sources, "windows": [],
        "cuts_s": cuts_s, "words": _words(transcript, cues, fps), "beats": beats,
        "cut_beat_offsets_ms": _cut_beat_offsets_ms(cuts_s, beats), "effects": effects, "silences": silences,
        "layout": {"width_px": width, "gutter_px": GUTTER, "px_per_s": (width - GUTTER) / window_s, "lanes": lanes},
    }
    sheet["lane_status"] = _lane_status(list(stems), cuts_s, sheet["words"], beats_status, effects, silences,
                                        {n: status for n, (_, status) in measured.items()}, dialogue)
    height = lanes[-1]["y1"] + GAP
    for index in range(count):
        start = index * window_s
        win = _Window(start, min(duration, start + window_s), window_s, width, height)
        _draw_window(win, sheet, stems, rate, loudness, dialogue)
        name = f"audio_sheet_{index:02d}.png"
        win.image.save(out / name, optimize=True)
        sheet["windows"].append({"index": index, "start_s": start, "end_s": win.end, "png": name,
                                 "png_sha256": sha256_bytes((out / name).read_bytes())})
    (out / "audio_sheet.json").write_text(json.dumps(sheet, indent=1))
    table = per_second(audio, rate, cues, fps, cuts_s, loudness)
    (out / "per_second.json").write_text(json.dumps(table, separators=(",", ":")))
    return sheet


def main(argv: Sequence[str]) -> int:
    """``audio-sheet <spec.json>``: write the sheet under ``out/``. Returns 0 when written, 1 when the spec or an
    input is refused (the reason on stderr), 2 for a wrong command line."""
    if list(argv[:1]) in (["-h"], ["--help"]):
        print(USAGE)
        return 0
    if len(argv) != 1:
        print(USAGE, file=sys.stderr)
        return 2
    spec_path = Path(argv[0])
    try:
        sheet = build(json.loads(spec_path.read_text()), spec_path.parent, Path("out"))
    except (OSError, ValueError, media.MediaError) as refused:
        print(f"audio-sheet: {refused}", file=sys.stderr)
        return 1
    print(f"audio-sheet: {len(sheet['windows'])} window(s), {sheet['duration_s']:.2f} s, lanes "
          + ", ".join(f"{k}={v.split(':')[0]}" for k, v in sheet["lane_status"].items()))
    return 0
