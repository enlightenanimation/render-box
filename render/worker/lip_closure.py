"""The lip closure check ``face.readback`` adds to its report: a sync measure that does not lean on loudness. The lips
must close where the words say so (p, b and m), and the mouth must start to open when the sound starts. Pure Python
over the series the read-back already has (the mouth's opening and the sound's loudness, one value a frame) and
``audio.transcribe``'s word times; no weights. The sounds are found by English spelling, so a line in another
language is not judged here, and every threshold is a first setting, not yet measured on filmed faces."""
from __future__ import annotations

import json
import re
import statistics
from pathlib import Path
from typing import Any, Sequence

#: The letters whose sound closes the lips.
CLOSING = "pbm"
#: Frames either side of a sound's expected frame in which the closure may fall.
WINDOW = 2
#: How far (frames) a mouth onset may sit from the sound onset it answers.
ONSET_REACH = 6


def words_of(path: str) -> list[dict[str, Any]]:
    """The timed words of a transcript file: ``{words: [{word, start, end}]}`` or the list itself."""
    doc = json.loads(Path(path).read_text())
    rows = doc.get("words") if isinstance(doc, dict) else doc
    words = [w for w in rows or [] if isinstance(w, dict) and isinstance(w.get("word"), str)
             and all(isinstance(w.get(k), (int, float)) for k in ("start", "end"))]
    if not words:
        raise ValueError("no timed words")
    return words


def events(words: Sequence[dict[str, Any]]) -> list[float]:
    """The seconds at which the lips must be closed: each p, b or m, placed inside its word by its place among the
    letters. ``ph`` is not a closure, a doubled letter is one, and the b of a final ``mb`` is silent."""
    times = []
    for word in words:
        text = re.sub(r"[^a-z]", "", word["word"].lower())
        start, length = float(word["start"]), float(word["end"]) - float(word["start"])
        for i, letter in enumerate(text):
            if letter not in CLOSING or (i and text[i - 1] == letter) or (letter == "p" and text[i + 1:i + 2] == "h") \
                    or (letter == "b" and i == len(text) - 1 and text[i - 1:i] == "m"):
                continue
            times.append(start + (i + 0.5) / len(text) * length)
    return times


def closure(opening: Sequence[float | None], fps: float, words: Sequence[dict[str, Any]],
            window: int = WINDOW) -> dict[str, Any]:
    """How many of the words' closures the mouth made: a hit is the opening falling to the clip's closed level within
    ``window`` frames of the sound. The closed level is a quarter of the way from the clip's 2nd to its 90th
    percentile of opening: a closure lasts a frame or two, so the low end is taken near the least opening seen."""
    known = sorted(v for v in opening if v is not None)
    if len(known) < 8:
        return {"events": 0, "hits": 0, "hit_rate": None, "median_offset_frames": None}
    low, high = known[len(known) // 50], known[len(known) * 9 // 10]
    # a mouth that barely moves is not following any words: nothing it does counts as a closure
    closed = low + 0.25 * (high - low) if high - low > 0.2 * high else float("-inf")
    counted, offsets = 0, []
    for second in events(words):
        frame = round(second * fps)
        near = [(opening[k], abs(k - frame), k) for k in range(max(0, frame - window), min(len(opening), frame + window + 1))
                if opening[k] is not None]
        if not 0 <= frame < len(opening) or not near:
            continue
        counted += 1
        value, _, at = min(near)
        if value <= closed:
            offsets.append(at - frame)
    return {"events": counted, "hits": len(offsets), "hit_rate": round(len(offsets) / counted, 3) if counted else None,
            "median_offset_frames": statistics.median(offsets) if offsets else None,
            "closed_at_or_under": round(closed, 5) if closed > 0 else None,
            "window_frames": window, "sounds": "p, b and m by English spelling"}


def onsets(series: Sequence[float]) -> list[int]:
    """The frames at which a series rises through the middle of its range."""
    if not series or max(series) - min(series) < 1e-9:
        return []
    middle = (max(series) + min(series)) / 2
    return [i for i in range(1, len(series)) if series[i - 1] < middle <= series[i]]


def onset_offset(opening: Sequence[float], loudness: Sequence[float], reach: int = ONSET_REACH) -> float | None:
    """The median frames from a sound's onset to the mouth onset nearest it (positive: the mouth is late)."""
    mouth, gaps = onsets(opening), []
    for sound in onsets(loudness):
        near = [m - sound for m in mouth if abs(m - sound) <= reach]
        if near:
            gaps.append(min(near, key=abs))
    return statistics.median(gaps) if gaps else None
