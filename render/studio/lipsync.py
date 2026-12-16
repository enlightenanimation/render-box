"""Lip sync measured from timings alone: does the mouth open as each word starts, and close on P, B and M?

``lipsync spec.json`` reads word times (a transcript ``{words: [{word, start, end}]}``) and one mouth track, and
writes a report envelope (``kind: "lipsync"``) to ``out/report.json``. The mouth track is either:

- Rhubarb's JSON (``{mouthCues: [{start, end, value}]}``, shapes A to H and X), read through ``SHAPE_OPENNESS``; or
- a per-frame track ``{fps, frames: [{frame, open?: 0..1, shape?: "A".."X"}]}``: rig mouth shapes, or the mouth
  opening an agent measured with the Face Landmarker. Its ``fps`` must be the spec's, since word onsets are turned
  into frames at the spec's rate.

Mouth cues are rounded to frames and any cue under ``min_cue_frames`` is merged into its neighbour first, since an
animator never holds a shape for one frame. Two checks follow:

- ``mouth_opens``: the mouth opens within ``open_within_frames`` of each word's first frame. A word that follows the
  last within ``follow_on_frames`` may carry on an open mouth.
- ``bilabials_close``: a word that begins with P, B or M (not "ph") shows a closed mouth within
  ``closed_within_frames`` of its first frame. Only word-initial bilabials are known from word times.

This module uses the standard library only.
"""
from __future__ import annotations

import json
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from .canon import check, digest, make_report, sha256_file

IN_SCHEMA = "studio.lipsync_in.v1"
USAGE = "usage: studio_main.py lipsync <spec.json>   (writes out/report.json)"
LIPSYNC_DEFAULTS: dict[str, float] = {
    "open_within_frames": 2,
    "closed_within_frames": 1,
    "min_cue_frames": 2,
    "open_level": 0.25,  # openness from which a mouth counts as open
    "follow_on_frames": 3,
}
#: How open each Rhubarb mouth shape is: A (M, B, P) and X (rest) are closed, D (AA) is widest.
SHAPE_OPENNESS = {"X": 0.0, "A": 0.0, "B": 0.3, "G": 0.3, "F": 0.4, "H": 0.5, "E": 0.6, "C": 0.7, "D": 1.0}
NO_WORDS = "no transcript given"
NO_MOUTH = "no mouth track given"
#: A mouth cue rounded to frames: first frame, end frame (exclusive) and openness.
Span = tuple[int, int, float]


class LipsyncError(ValueError):
    """A spec or track the lip-sync check refuses; the message says what to change."""


# -- mouth tracks ----------------------------------------------------------------------------------------------------

def merge_short(spans: Sequence[Span], min_frames: int) -> list[Span]:
    """Spans with every one shorter than ``min_frames`` folded into the span before it (the first into the one
    after), so a one-frame flicker of shape never counts as an opening or a closure."""
    merged: list[list[Any]] = [list(s) for s in spans if s[1] > s[0]]
    k = 0
    while k < len(merged) and len(merged) > 1:
        f0, f1, _ = merged[k]
        if f1 - f0 >= min_frames:
            k += 1
        elif k == 0:
            merged[1][0] = f0
            del merged[0]
        else:
            merged[k - 1][1] = f1
            del merged[k]
    return [(int(a), int(b), float(v)) for a, b, v in merged]


def _openness(shape: Any) -> float:
    """The openness of a Rhubarb shape letter (an extended shape like ``"G"`` included)."""
    if shape not in SHAPE_OPENNESS:
        raise LipsyncError(f"mouth shape {shape!r} is not one of {sorted(SHAPE_OPENNESS)}")
    return SHAPE_OPENNESS[shape]


def rhubarb_openness(doc: Mapping[str, Any], fps: float, min_frames: int) -> list[float]:
    """Openness per frame from Rhubarb's ``mouthCues``, cues rounded to frames and short ones merged."""
    cues = doc.get("mouthCues")
    if not isinstance(cues, list) or not cues:
        raise LipsyncError("a Rhubarb track is {mouthCues: [{start, end, value}]}")
    spans = [(round(float(c["start"]) * fps), round(float(c["end"]) * fps), _openness(c["value"])) for c in cues]
    return _expand(merge_short(spans, min_frames))


def track_openness(doc: Mapping[str, Any], fps: float, min_frames: int) -> list[float]:
    """Openness per frame from a per-frame track at ``fps`` (the spec's); a frame left out holds the one before it.
    A track at another rate is refused rather than read out of step with the words."""
    frames = doc.get("frames")
    if not isinstance(frames, list) or not frames:
        raise LipsyncError("a mouth track is {fps, frames: [{frame, open?, shape?}]}")
    if not _number(doc.get("fps")) or float(doc["fps"]) != fps:
        raise LipsyncError(f"the mouth track's fps ({doc.get('fps')}) is not the spec's fps ({fps:g})")
    by_frame = {int(f["frame"]): float(f["open"]) if "open" in f else _openness(f.get("shape")) for f in frames}
    values, last = [], 0.0
    for n in range(max(by_frame) + 1):
        last = by_frame.get(n, last)
        values.append(last)
    return _expand(merge_short(_runs(values), min_frames))


def _number(value: Any) -> bool:
    """Whether ``value`` is a number (not a bool)."""
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _runs(values: Sequence[float]) -> list[Span]:
    """Runs of equal openness as spans."""
    spans: list[Span] = []
    for n, v in enumerate(values):
        if spans and spans[-1][2] == v:
            spans[-1] = (spans[-1][0], n + 1, v)
        else:
            spans.append((n, n + 1, v))
    return spans


def _expand(spans: Sequence[Span]) -> list[float]:
    """Spans as openness per frame from frame 0 (closed before the first span)."""
    values = [0.0] * (max((s[1] for s in spans), default=0))
    for f0, f1, v in spans:
        values[max(0, f0):f1] = [v] * (f1 - max(0, f0))
    return values


def openings(openness: Sequence[float], level: float) -> list[int]:
    """The frames where the mouth goes from closed to open (frame 0 counts when it starts open)."""
    return [n for n, v in enumerate(openness) if v >= level and (n == 0 or openness[n - 1] < level)]


# -- the checks ------------------------------------------------------------------------------------------------------

def _onset(word: Mapping[str, Any], fps: float) -> int:
    """A word's first frame."""
    return round(float(word["start"]) * fps)


def _is_open(openness: Sequence[float], frame: int, level: float) -> bool:
    """Whether the mouth is open on ``frame`` (closed past the end of the track)."""
    return 0 <= frame < len(openness) and openness[frame] >= level


def _span(word: Mapping[str, Any]) -> dict[str, Any]:
    """A report ``where`` entry for a word."""
    return {"t0": float(word["start"]), "t1": float(word["end"]), "word": word["word"]}


def mouth_opens(words: Sequence[Mapping[str, Any]], openness: Sequence[float], fps: float,
                thresholds: Mapping[str, float]) -> dict[str, Any]:
    """The check that the mouth opens within ``open_within_frames`` of every word's first frame; the value is how
    many words it missed, and ``where`` names them."""
    level, within = thresholds["open_level"], int(thresholds["open_within_frames"])
    opened = openings(openness, level)
    late = []
    for k, word in enumerate(words):
        onset = _onset(word, fps)
        follows = k > 0 and onset - round(float(words[k - 1]["end"]) * fps) <= thresholds["follow_on_frames"]
        if follows and _is_open(openness, onset, level):
            continue
        if not any(abs(f - onset) <= within for f in opened):
            late.append(_span(word))
    return check("mouth_opens", "blocker", "fail" if late else "pass", len(late), 0, tool="lipsync", where=late)


def is_bilabial(word: str) -> bool:
    """True when a word begins with a P, B or M sound as spelled (``ph`` is an F)."""
    letters = word.strip().lower().lstrip("\"'([¿¡-")
    return letters[:1] in ("p", "b", "m") and not letters.startswith("ph")


def bilabials_close(words: Sequence[Mapping[str, Any]], openness: Sequence[float], fps: float,
                    thresholds: Mapping[str, float]) -> dict[str, Any]:
    """The check that each word starting with P, B or M shows a closed mouth within ``closed_within_frames`` of its
    first frame."""
    level, within = thresholds["open_level"], int(thresholds["closed_within_frames"])
    open_through = []
    for word in words:
        onset = _onset(word, fps)
        if is_bilabial(word["word"]) and all(_is_open(openness, f, level) for f in range(onset - within,
                                                                                         onset + within + 1)):
            open_through.append(_span(word))
    return check("bilabials_close", "blocker", "fail" if open_through else "pass", len(open_through), 0,
                 tool="lipsync", where=open_through)


# -- the command -----------------------------------------------------------------------------------------------------

def _document(base: Path, value: Any, inputs: dict[str, str], name: str) -> Any:
    """A JSON input given inline or as a path next to the spec; its digest is recorded in ``inputs``."""
    if isinstance(value, Mapping):
        inputs[name] = digest(value)
        return value
    if not isinstance(value, str) or not (base / value).is_file():
        raise LipsyncError(f"{value!r} is not a file next to the spec")
    inputs[value] = sha256_file(base / value)
    return json.loads((base / value).read_text())


def _words(transcript: Any) -> list[Mapping[str, Any]]:
    """The transcript's words in time order, refused unless each is ``{word, start, end}``."""
    words = transcript.get("words") if isinstance(transcript, Mapping) else None
    if not isinstance(words, list) or not all(isinstance(w, Mapping) and isinstance(w.get("word"), str)
                                              and "start" in w and "end" in w for w in words):
        raise LipsyncError("words is a transcript {words: [{word, start, end}]}")
    return sorted((w for w in words if w["word"].strip()), key=lambda w: float(w["start"]))


def measure(spec: Mapping[str, Any], base: Path) -> dict[str, Any]:
    """The ``lipsync`` report for a ``studio.lipsync_in.v1`` spec ``{schema, fps, words, mouth: {rhubarb} |
    {track}, thresholds?}``, its paths read from ``base``."""
    if not isinstance(spec, Mapping) or spec.get("schema") != IN_SCHEMA:
        raise LipsyncError(f"the spec is a {IN_SCHEMA} object")
    unknown = set(spec.get("thresholds") or {}) - set(LIPSYNC_DEFAULTS)
    if unknown:
        raise LipsyncError(f"unknown thresholds {sorted(unknown)}; they are {sorted(LIPSYNC_DEFAULTS)}")
    th = {**LIPSYNC_DEFAULTS, **(spec.get("thresholds") or {})}
    if not _number(spec.get("fps", 24)) or spec.get("fps", 24) <= 0:
        raise LipsyncError("fps is a number above 0")
    fps, inputs = float(spec.get("fps", 24)), {}
    mouth = spec.get("mouth") or {}
    missing = NO_WORDS if not spec.get("words") else NO_MOUTH if not ({"rhubarb", "track"} & set(mouth)) else None
    if missing:
        rows = [check(i, "blocker", "not_applicable", None, 0, tool="lipsync", reason=missing)
                for i in ("mouth_opens", "bilabials_close")]
        return make_report("lipsync", inputs=inputs, thresholds=th, checks=rows)
    words = _words(_document(base, spec["words"], inputs, "words"))
    min_frames = int(th["min_cue_frames"])
    if "rhubarb" in mouth:
        openness = rhubarb_openness(_document(base, mouth["rhubarb"], inputs, "mouth"), fps, min_frames)
    else:
        openness = track_openness(_document(base, mouth["track"], inputs, "mouth"), fps, min_frames)
    rows = [mouth_opens(words, openness, fps, th), bilabials_close(words, openness, fps, th)]
    return make_report("lipsync", inputs=inputs, thresholds=th, checks=rows)


def main(argv: Sequence[str]) -> int:
    """``lipsync <spec.json>``: write ``out/report.json``. Returns 0 when written (whatever the verdict), 1 when
    the spec or an input is refused (the reason on stderr), 2 for a wrong command line."""
    if list(argv[:1]) in (["-h"], ["--help"]):
        print(USAGE)
        return 0
    if len(argv) != 1:
        print(USAGE, file=sys.stderr)
        return 2
    spec_path = Path(argv[0])
    try:
        report = measure(json.loads(spec_path.read_text()), spec_path.parent)
    except KeyError as missing:
        print(f"lipsync: an input needs {missing}", file=sys.stderr)
        return 1
    except (OSError, ValueError) as refused:
        print(f"lipsync: {refused}", file=sys.stderr)
        return 1
    out = Path("out")
    out.mkdir(exist_ok=True)
    (out / "report.json").write_text(json.dumps(report, indent=1))
    print(f"lipsync: {report['verdict']}, blockers failed: {', '.join(report['blockers_failed']) or 'none'}")
    return 0
