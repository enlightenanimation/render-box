"""face.visemes: mouth shapes from a transcript's timed words, with no audio model.

Each word's letters are read as a short run of mouth shapes (nine, named as the Preston Blair set that lip-sync tools
share: A closed for M B P, B teeth together, C open, D wide open, E rounded, F puckered, G teeth on lip for F V,
H tongue up for L, X rest), spread evenly over the word's time. It is spelling, not sound: good for English at
cartoon accuracy, wrong for silent letters it has no rule for, and blind to anything the transcript missed.
"""
from __future__ import annotations

from typing import Any, Iterable, Mapping

SCHEMA = "render.viseme_cues.v1"
FACE_SCHEMA = "render.face_curves.v1"
SHAPES = ("A", "B", "C", "D", "E", "F", "G", "H", "X")
#: With six shapes a rig has no G, H or X: the nearest of the six stands in.
SIX = {"G": "B", "H": "C", "X": "A"}
#: Letter pairs read before single letters.
PAIRS = {"oo": "F", "ou": "F", "ow": "F", "ew": "F", "ee": "B", "ea": "B", "ie": "B", "ai": "C", "ay": "C", "ei": "C",
         "th": "B", "sh": "B", "ch": "B", "ph": "G", "wh": "F", "qu": "F", "ck": "B", "ng": "B", "au": "E", "aw": "E",
         "oa": "E", "oi": "E", "oy": "E"}
LETTERS = {"a": "D", "e": "C", "i": "B", "o": "E", "u": "F", "y": "B", "m": "A", "b": "A", "p": "A", "f": "G", "v": "G",
           "l": "H", "w": "F", "r": "E"}
#: A pause longer than this between words closes the mouth to rest.
REST_GAP_S = 0.12
#: What each shape asks of a face that carries the ARKit names face.from_audio writes.
CHANNELS = ("jawOpen", "mouthClose", "mouthFunnel", "mouthPucker", "mouthStretchLeft", "mouthStretchRight",
            "mouthRollLower")
POSES: dict[str, dict[str, float]] = {
    "A": {"mouthClose": 0.1}, "B": {"jawOpen": 0.12, "mouthStretchLeft": 0.3, "mouthStretchRight": 0.3},
    "C": {"jawOpen": 0.35}, "D": {"jawOpen": 0.7}, "E": {"jawOpen": 0.35, "mouthFunnel": 0.5},
    "F": {"jawOpen": 0.12, "mouthPucker": 0.7}, "G": {"jawOpen": 0.08, "mouthRollLower": 0.6},
    "H": {"jawOpen": 0.3}, "X": {}}


class VisemeError(ValueError):
    """The transcript cannot give cues; the text says why."""


def word_shapes(word: str) -> list[str]:
    """The run of shapes one written word asks for, repeats merged."""
    text = "".join(c for c in word.lower() if c.isalpha())
    if len(text) > 2 and text.endswith("e") and text[-2] not in "aeiou":
        text = text[:-1]                                    # the silent e of "make"
    shapes: list[str] = []
    index = 0
    while index < len(text):
        pair = text[index:index + 2]
        if pair in PAIRS:
            shape, index = PAIRS[pair], index + 2
        else:
            shape, index = LETTERS.get(text[index], "B"), index + 1
        if not shapes or shapes[-1] != shape:
            shapes.append(shape)
    return shapes


def cues(words: Iterable[Mapping[str, Any]], *, fps: int = 30, min_hold: int = 2, shapes: int = 9) -> list[dict]:
    """``[{start, end, shape}]`` covering the first word's start to the last word's end, no cue shorter than
    ``min_hold`` frames."""
    raw: list[list] = []
    clock = None
    for word in words:
        try:
            start, end = float(word["start"]), float(word["end"])
        except (KeyError, TypeError, ValueError):
            continue
        run = word_shapes(str(word.get("word") or ""))
        if not run or end <= start:
            continue
        if clock is not None and start - clock > REST_GAP_S:
            raw.append([clock, start, "X"])
        elif clock is not None:
            start = min(start, clock) if start < clock else clock      # words touch: no gap, no overlap
        if end <= start:
            continue
        step = (end - start) / len(run)
        for place, shape in enumerate(run):
            raw.append([start + place * step, start + (place + 1) * step, shape])
        clock = end
    if not raw:
        raise VisemeError("the transcript has no timed word with letters")
    if shapes == 6:
        for cue in raw:
            cue[2] = SIX.get(cue[2], cue[2])
    hold = min_hold / fps
    merged: list[list] = []
    for cue in raw:
        last = merged[-1] if merged else None
        if last and (last[2] == cue[2] or (cue[1] - cue[0] < hold and last[2] != "X")
                     or (last[2] != "X" and last[1] - last[0] < hold)):
            last[1] = cue[1]           # the same shape again, too short to see, or the shape before is not yet seen
        else:
            merged.append(list(cue))   # a short shape after a rest opens the word: folded into the rest, a quick
                                       # word ("every", "watch") would show a closed mouth while it is spoken
    if len(merged) > 1 and merged[-1][1] - merged[-1][0] < hold and merged[-2][2] == "X":
        cut = max(merged[-2][0], merged[-1][1] - hold)       # a last word too quick to see borrows from the rest
        merged[-2][1] = merged[-1][0] = cut
        if merged[-2][1] - merged[-2][0] < 1e-9:
            merged.pop(-2)
    return [{"start": round(a, 4), "end": round(b, 4), "shape": shape} for a, b, shape in merged]


def frames(found: list[dict], fps: int) -> list[str]:
    """The shape at each frame from time 0 to the last cue's end; rest where no cue lies."""
    count = max(1, int(round(found[-1]["end"] * fps)))
    table, place = [], 0
    for frame in range(count):
        t = (frame + 0.5) / fps
        while place < len(found) - 1 and found[place]["end"] <= t:
            place += 1
        cue = found[place]
        table.append(cue["shape"] if cue["start"] <= t < cue["end"] else "X")
    return table


def face(table: list[str], fps: int) -> dict:
    """The frame table as ``render.face_curves.v1`` skin channels, each value eased over its two neighbours."""
    hard = {name: [POSES[shape].get(name, 0.0) for shape in table] for name in CHANNELS}
    skin = {}
    for name, values in hard.items():
        last = len(values) - 1
        skin[name] = [round((values[max(i - 1, 0)] + 2 * values[i] + values[min(i + 1, last)]) / 4, 4)
                      for i in range(len(values))]
    return {"schema": FACE_SCHEMA, "model": "face.visemes from spelling", "fps": fps, "frames": len(table),
            "frame_time": "frame i is at i / fps seconds of the line", "skin": skin}


def report(found: list[dict], table: list[str], words: int, fps: int) -> dict:
    total = sum(c["end"] - c["start"] for c in found) or 1.0
    share = {shape: round(sum(c["end"] - c["start"] for c in found if c["shape"] == shape) / total, 4)
             for shape in SHAPES if any(c["shape"] == shape for c in found)}
    busiest = 0
    for second in range(int(found[-1]["end"]) + 1):
        busiest = max(busiest, sum(1 for c in found if second <= c["start"] < second + 1))
    return {"schema": SCHEMA, "words": words, "cues": len(found), "frames": len(table), "fps": fps,
            "seconds": found[-1]["end"], "share_of_time": share, "most_changes_in_a_second": busiest,
            "method": "spelling rules over the transcript's word times; no audio was heard"}
