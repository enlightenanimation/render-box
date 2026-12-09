"""A character's face as layers of ARKit-52 curves, composited into one per-frame track and checked without a render.

``face-layers <spec.json>`` reads a ``studio.face_layers_in.v1`` spec and writes ``out/face_track.json`` (every
channel's value at every frame), ``out/mouth_track.json`` (the mouth's opening per frame, the track the ``lipsync``
command reads) and ``out/report.json`` (a ``face_layers`` report envelope).

A layer file is ``perf/<char>/face/<layer>.curves.jsonl``: one key a line, ``{"ch": <ARKit-52 name>, "f": <frame at
the shot's fps>, "v": <number>, "interp": "constant" | "linear" | "bezier"}``, sorted by ``(ch, f)`` with each
``(ch, f)`` once, and no header line, so a typed merge can treat every line as one row. ``interp`` is how the curve
leaves that key; a channel holds its first key's value before it and its last key's after it. ``bezier`` is a
monotone cubic (Fritsch-Carlson), which never overshoots its keys, like Blender's auto-clamped handles.

The spec lists the layers in compositing order (part 6 of the cinematics map: base, lip sync, eyes, micro, polish)::

    {"schema": "studio.face_layers_in.v1", "fps": 24, "frames": [1, 120],
     "layers": [{"layer": "base_emotion", "op": "set", "curves": "perf/ada/face/base_emotion.curves.jsonl"},
                {"layer": "lipsync", "op": "set", "curves": "perf/ada/face/lipsync.curves.jsonl",
                 "derived_from": {"path": "voice/ada/L07.wav", "sha256": "..."}},
                {"layer": "eyes", "op": "add", "curves": [...rows inline...]},
                {"layer": "polish", "op": "add", "weight": 1, "curves": "perf/ada/face/polish.curves.jsonl"}],
     "words": "takes/L07.words.json", "lead_s": 0.12, "line_start_frame": 18}

Or the spec names a shot's timeline (``studio.timeline.v1``, ``perf/<shot>/timeline.json``, which world merge and
``world_perf_check`` read too) and one character, and the layers are that character's ``face`` lanes in lane order::

    {"schema": "studio.face_layers_in.v1", "timeline": "perf/s07/timeline.json", "character": "ada",
     "words": "takes/L07.words.json", "lead_s": 0.12, "line_start_frame": 18}

There ``fps`` and the frames (0 to ``frames`` - 1) are the timeline's; a lane is ``{kind: "face", character, layer, op,
weight, clips: [{start, end, offset, src, derived_from?}]}``, and a clip's key at ``f`` plays at timeline frame
``start + f - offset``; keys outside ``[start, end)`` are left out (``world_perf_check`` names them).

``op: "set"`` replaces a channel over the span its own keys cover (first key to last key); ``op: "add"`` adds
``weight`` times its value over the same span. The result is held to 0 to 1. A channel no layer keys is 0.

Checks (blockers, under a second of CPU, so they can run in a merge queue):

- ``channels_known``: every channel is one of ARKit's 52 names, exactly as ``face.from_audio`` writes them;
- ``keys_in_range``: a ``set`` layer's keys lie in 0 to 1, an ``add`` layer's in -1 to 1;
- ``derived_current``: a layer with ``derived_from`` was made from the bytes now at that path (sha256), so a new take
  never plays an old mouth;
- with ``words`` (a transcript ``{words: [{word, start, end}]}`` in take seconds, moved to shot frames by ``lead_s``
  and ``line_start_frame``): ``no_blink_in_speech`` (neither ``eyeBlink`` channel at or above ``blink_level`` on a
  frame inside a word) and the ``lipsync`` command's ``mouth_opens`` and ``bilabials_close`` on the mouth's opening,
  ``jawOpen`` times ``1 - mouthClose``.

This module uses the standard library only.
"""
from __future__ import annotations

import json
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from .canon import check, make_report, sha256_file
from .lipsync import LIPSYNC_DEFAULTS, bilabials_close, mouth_opens

IN_SCHEMA = "studio.face_layers_in.v1"
TIMELINE_SCHEMA = "studio.timeline.v1"
TRACK_SCHEMA = "perf.face_track.v1"
USAGE = "usage: studio_main.py face-layers <spec.json>   (writes out/face_track.json, out/mouth_track.json, out/report.json)"
#: Apple's 52 ARKit face blendshapes, exactly as ``face.from_audio`` names them (``worker/ml_media.ARKIT52``).
ARKIT52 = (
    "eyeBlinkLeft", "eyeLookDownLeft", "eyeLookInLeft", "eyeLookOutLeft", "eyeLookUpLeft", "eyeSquintLeft", "eyeWideLeft",
    "eyeBlinkRight", "eyeLookDownRight", "eyeLookInRight", "eyeLookOutRight", "eyeLookUpRight", "eyeSquintRight",
    "eyeWideRight", "jawForward", "jawLeft", "jawRight", "jawOpen", "mouthClose", "mouthFunnel", "mouthPucker",
    "mouthLeft", "mouthRight", "mouthSmileLeft", "mouthSmileRight", "mouthFrownLeft", "mouthFrownRight",
    "mouthDimpleLeft", "mouthDimpleRight", "mouthStretchLeft", "mouthStretchRight", "mouthRollLower", "mouthRollUpper",
    "mouthShrugLower", "mouthShrugUpper", "mouthPressLeft", "mouthPressRight", "mouthLowerDownLeft",
    "mouthLowerDownRight", "mouthUpperUpLeft", "mouthUpperUpRight", "browDownLeft", "browDownRight", "browInnerUp",
    "browOuterUpLeft", "browOuterUpRight", "cheekPuff", "cheekSquintLeft", "cheekSquintRight", "noseSneerLeft",
    "noseSneerRight", "tongueOut")
INTERPS = ("constant", "linear", "bezier")
OPS = ("set", "add")
LAYER_NAMES = ("base_emotion", "lipsync", "eyes", "micro", "polish")
FACE_DEFAULTS: dict[str, float] = {**LIPSYNC_DEFAULTS, "blink_level": 0.5}
#: The most frames one track covers (ten minutes at 60 fps) and the most keys a layer holds.
MOST_FRAMES, MOST_KEYS = 36_000, 500_000


class FaceLayersError(ValueError):
    """A spec, layer or key the command refuses; the message says what to change."""


def _number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


# -- layer files -------------------------------------------------------------------------------------------------------

def read_rows(text: str, where: str) -> list[dict[str, Any]]:
    """The keys of a ``.curves.jsonl`` text, each checked for its shape (not its channel or range: those are checks)."""
    rows = []
    for n, line in enumerate(text.splitlines(), start=1):
        if not line.strip():
            continue
        try:
            rows.append(json.loads(line))
        except ValueError as error:
            raise FaceLayersError(f"{where} line {n} is not JSON: {error}") from None
    return check_rows(rows, where)


def check_rows(rows: Any, where: str) -> list[dict[str, Any]]:
    if not isinstance(rows, list) or len(rows) > MOST_KEYS:
        raise FaceLayersError(f"{where} is a list of at most {MOST_KEYS} keys")
    seen: set[tuple[str, int]] = set()
    for n, row in enumerate(rows, start=1):
        if (not isinstance(row, Mapping) or set(row) - {"ch", "f", "v", "interp"} or not isinstance(row.get("ch"), str)
                or not isinstance(row.get("f"), int) or isinstance(row.get("f"), bool) or not _number(row.get("v"))
                or row.get("interp", "linear") not in INTERPS):
            raise FaceLayersError(f"{where} key {n} is {{ch, f: whole frame, v: number, interp: {'|'.join(INTERPS)}}}")
        key = (row["ch"], row["f"])
        if key in seen:
            raise FaceLayersError(f"{where} keys {row['ch']} at frame {row['f']} twice")
        seen.add(key)
    return sorted((dict(r) for r in rows), key=lambda r: (r["ch"], r["f"]))


def write_rows(rows: Sequence[Mapping[str, Any]]) -> str:
    """Keys as ``.curves.jsonl`` text: sorted by ``(ch, f)``, one compact object a line, keys in a fixed order."""
    out = []
    for r in sorted(rows, key=lambda r: (r["ch"], r["f"])):
        out.append(json.dumps({"ch": r["ch"], "f": int(r["f"]), "v": round(float(r["v"]), 4),
                               "interp": r.get("interp", "linear")}, separators=(",", ":")))
    return "\n".join(out) + ("\n" if out else "")


def channels(rows: Sequence[Mapping[str, Any]]) -> dict[str, list[Mapping[str, Any]]]:
    by: dict[str, list[Mapping[str, Any]]] = {}
    for r in rows:
        by.setdefault(r["ch"], []).append(r)
    return {ch: sorted(keys, key=lambda r: r["f"]) for ch, keys in by.items()}


# -- curves ------------------------------------------------------------------------------------------------------------

def _slopes(fs: Sequence[float], vs: Sequence[float]) -> list[float]:
    """Fritsch-Carlson tangents: a monotone cubic through the keys, flat at a turning point."""
    n = len(fs)
    d = [(vs[k + 1] - vs[k]) / (fs[k + 1] - fs[k]) for k in range(n - 1)]
    m = [0.0] * n
    for k in range(1, n - 1):
        if d[k - 1] * d[k] > 0:
            w1, w2 = 2 * (fs[k + 1] - fs[k]) + (fs[k] - fs[k - 1]), (fs[k + 1] - fs[k]) + 2 * (fs[k] - fs[k - 1])
            m[k] = (w1 + w2) / (w1 / d[k - 1] + w2 / d[k])
    if n > 1:
        m[0], m[-1] = d[0], d[-1]
    return m


def sample(keys: Sequence[Mapping[str, Any]], first: int, last: int) -> list[float]:
    """A channel's value at every frame from ``first`` to ``last``, inclusive: its first key's value before it, its
    last key's after it, and between two keys by the left key's ``interp``."""
    fs, vs = [r["f"] for r in keys], [float(r["v"]) for r in keys]
    m = _slopes(fs, vs) if len(keys) > 1 else [0.0]
    out, k = [], 0
    for frame in range(first, last + 1):
        if frame <= fs[0] or frame >= fs[-1]:
            out.append(vs[0] if frame <= fs[0] else vs[-1])
            continue
        while fs[k + 1] <= frame:
            k += 1
        span, interp = fs[k + 1] - fs[k], keys[k].get("interp", "linear")
        t = (frame - fs[k]) / span
        if interp == "constant":
            out.append(vs[k])
        elif interp == "linear":
            out.append(vs[k] + t * (vs[k + 1] - vs[k]))
        else:
            h00, h10, h01, h11 = 2 * t ** 3 - 3 * t ** 2 + 1, t ** 3 - 2 * t ** 2 + t, -2 * t ** 3 + 3 * t ** 2, t ** 3 - t ** 2
            out.append(h00 * vs[k] + h10 * span * m[k] + h01 * vs[k + 1] + h11 * span * m[k + 1])
    return out


def composite(layers: Sequence[Mapping[str, Any]], first: int, last: int) -> tuple[dict[str, list[float]], int]:
    """Every ARKit channel at every frame, the layers applied in order; and how many values were held to 0..1."""
    track = {ch: [0.0] * (last - first + 1) for ch in ARKIT52}
    for layer in layers:
        op, weight = layer["op"], float(layer.get("weight", 1.0))
        for ch, keys in channels(layer["rows"]).items():
            if ch not in track:
                continue
            values = sample(keys, first, last)
            lo, hi = keys[0]["f"], keys[-1]["f"]
            for i, frame in enumerate(range(first, last + 1)):
                if lo <= frame <= hi:
                    track[ch][i] = values[i] if op == "set" else track[ch][i] + weight * values[i]
    held = 0
    for ch, values in track.items():
        for i, v in enumerate(values):
            if v < 0 or v > 1:
                held += 1
                values[i] = min(1.0, max(0.0, v))
            values[i] = round(values[i], 4)
    return track, held


def mouth_opening(track: Mapping[str, Sequence[float]]) -> list[float]:
    """The mouth's opening per frame: ``jawOpen`` times ``1 - mouthClose``."""
    return [round(j * (1 - c), 4) for j, c in zip(track["jawOpen"], track["mouthClose"])]


# -- the command -------------------------------------------------------------------------------------------------------

def _layers(spec: Mapping[str, Any], base: Path, inputs: dict[str, str]) -> list[dict[str, Any]]:
    layers = spec.get("layers")
    if not isinstance(layers, list) or not 1 <= len(layers) <= 32:
        raise FaceLayersError("layers is a list of 1 to 32 layers in compositing order")
    out = []
    for n, layer in enumerate(layers, start=1):
        if not isinstance(layer, Mapping) or not isinstance(layer.get("layer"), str) or layer.get("op", "set") not in OPS:
            raise FaceLayersError(f"layer {n} is {{layer: name, op: set|add, weight?, curves, derived_from?}}")
        name = layer["layer"]
        if name.partition("@")[0] not in LAYER_NAMES:
            raise FaceLayersError(f"layer {n} is named one of {', '.join(LAYER_NAMES)} (a sibling as polish@<branch>)")
        if "weight" in layer and not _number(layer["weight"]):
            raise FaceLayersError(f"layer {name}'s weight is a number")
        curves = layer.get("curves")
        if isinstance(curves, str):
            path = base / curves
            if not path.is_file():
                raise FaceLayersError(f"layer {name}'s curves {curves!r} is not a file next to the spec")
            inputs[curves] = sha256_file(path)
            rows = read_rows(path.read_text(), curves)
        else:
            rows = check_rows(curves, f"layer {name}'s curves")
        made = layer.get("derived_from")
        out.append({"layer": name, "op": layer.get("op", "set"), "weight": layer.get("weight", 1.0), "rows": rows,
                    "derived": [made] if made is not None else []})
    return out


def _timeline(spec: Mapping[str, Any], base: Path, inputs: dict[str, str]) -> tuple[float, int, int, list[dict[str, Any]]]:
    """``(fps, first, last, layers)`` from a ``studio.timeline.v1`` file: the named character's face lanes in order."""
    path = base / str(spec["timeline"])
    if not path.is_file():
        raise FaceLayersError(f"timeline {spec['timeline']!r} is not a file next to the spec")
    inputs[str(spec["timeline"])] = sha256_file(path)
    doc = json.loads(path.read_text())
    if not isinstance(doc, Mapping) or doc.get("kind") != TIMELINE_SCHEMA:
        raise FaceLayersError(f"timeline is a {TIMELINE_SCHEMA} file")
    fps, count = doc.get("fps"), doc.get("frames")
    if not _number(fps) or fps <= 0 or not isinstance(count, int) or isinstance(count, bool) or not 0 < count <= MOST_FRAMES:
        raise FaceLayersError(f"the timeline has fps above 0 and frames from 1 to {MOST_FRAMES}")
    who = spec.get("character")
    lanes = [lane for lane in doc.get("lanes") or [] if isinstance(lane, Mapping) and lane.get("kind") == "face"
             and lane.get("character") == who]
    if not lanes:
        raise FaceLayersError(f"the timeline has no face lane for character {who!r}")
    layers = []
    for lane in lanes:
        clips = lane.get("clips")
        if not isinstance(clips, list):
            raise FaceLayersError(f"lane {lane.get('id')!r}'s clips is a list")
        rows, derived = [], []
        for clip in clips:
            if not isinstance(clip, Mapping) or not all(isinstance(clip.get(k), int) for k in ("start", "end")):
                raise FaceLayersError(f"a clip of lane {lane.get('id')!r} is {{start, end, offset, src}}")
            src = base / str(clip.get("src", ""))
            if not src.is_file():
                raise FaceLayersError(f"lane {lane.get('id')!r}'s clip src {clip.get('src')!r} is not a file")
            inputs[str(clip["src"])] = sha256_file(src)
            shift = clip["start"] - int(clip.get("offset", 0))
            rows += [{**r, "f": r["f"] + shift} for r in read_rows(src.read_text(), str(clip["src"]))
                     if clip["start"] <= r["f"] + shift < clip["end"]]
            if clip.get("derived_from") is not None:
                derived.append(clip["derived_from"])
        layers.append({**_layers({"layers": [{"layer": lane.get("layer"), "op": lane.get("op", "set"),
                                               "weight": lane.get("weight", 1.0), "curves": rows}]}, base, inputs)[0],
                       "derived": derived})
    return fps, 0, count - 1, layers


def _derived(layers: Sequence[Mapping[str, Any]], base: Path) -> dict[str, Any]:
    stale = []
    for layer, made in ((layer, made) for layer in layers for made in layer.get("derived", ())):
        path = base / str(made.get("path", "")) if isinstance(made, Mapping) else None
        now = sha256_file(path) if path is not None and path.is_file() else None
        if now is None or now != made.get("sha256"):
            stale.append({"t0": 0, "t1": 0, "cue": f"{layer['layer']}: "
                          + ("its source is missing" if now is None else f"{made.get('path')} changed since it was derived")})
    return check("derived_current", "blocker", "fail" if stale else "pass", len(stale), 0, tool="face-layers", where=stale)


def _blinks(words: Sequence[Mapping[str, Any]], track: Mapping[str, Sequence[float]], first: int, fps: float,
            lead_s: float, start: int, level: float) -> dict[str, Any]:
    hits = []
    for w in words:
        f0 = round((float(w["start"]) - lead_s) * fps) + start
        f1 = round((float(w["end"]) - lead_s) * fps) + start
        for frame in range(f0, f1 + 1):
            i = frame - first
            if 0 <= i < len(track["eyeBlinkLeft"]) and max(track["eyeBlinkLeft"][i], track["eyeBlinkRight"][i]) >= level:
                hits.append({"t0": float(w["start"]), "t1": float(w["end"]), "word": w["word"], "frame": frame})
                break
    return check("no_blink_in_speech", "blocker", "fail" if hits else "pass", len(hits), 0, tool="face-layers", where=hits)


def build(spec: Mapping[str, Any], base: Path) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    """``(face_track, mouth_track, report)`` for a ``studio.face_layers_in.v1`` spec, its paths read from ``base``."""
    if not isinstance(spec, Mapping) or spec.get("schema") != IN_SCHEMA:
        raise FaceLayersError(f"the spec is a {IN_SCHEMA} object")
    unknown = set(spec.get("thresholds") or {}) - set(FACE_DEFAULTS)
    if unknown:
        raise FaceLayersError(f"unknown thresholds {sorted(unknown)}; they are {sorted(FACE_DEFAULTS)}")
    th = {**FACE_DEFAULTS, **(spec.get("thresholds") or {})}
    inputs: dict[str, str] = {}
    if "timeline" in spec:
        fps, first, last, layers = _timeline(spec, base, inputs)
    else:
        fps = spec.get("fps", 24)
        span = spec.get("frames")
        if not _number(fps) or fps <= 0:
            raise FaceLayersError("fps is a number above 0")
        if (not isinstance(span, list) or len(span) != 2
                or not all(isinstance(f, int) and not isinstance(f, bool) for f in span)
                or not 0 <= span[1] - span[0] < MOST_FRAMES):
            raise FaceLayersError(f"frames is [first, last], whole frames, at most {MOST_FRAMES} of them")
        first, last = span
        layers = _layers(spec, base, inputs)
    strangers = sorted({r["ch"] for layer in layers for r in layer["rows"]} - set(ARKIT52))
    out_of_range = [{"t0": 0, "t1": 0, "cue": f"{layer['layer']}: {r['ch']} at frame {r['f']} is {r['v']}"}
                    for layer in layers for r in layer["rows"]
                    if not ((0 <= r["v"] <= 1) if layer["op"] == "set" else (-1 <= r["v"] <= 1))]
    rows = [check("channels_known", "blocker", "fail" if strangers else "pass", len(strangers), 0, tool="face-layers",
                  where=[{"t0": 0, "t1": 0, "cue": ch} for ch in strangers]),
            check("keys_in_range", "blocker", "fail" if out_of_range else "pass", len(out_of_range), 0,
                  tool="face-layers", where=out_of_range[:50]),
            _derived(layers, base)]
    track, held = composite(layers, first, last)
    opening = mouth_opening(track)
    if spec.get("words"):
        from .lipsync import _document, _words  # noqa: PLC0415 - the transcript reader the lipsync command uses
        words = _words(_document(base, spec["words"], inputs, "words"))
        lead_s, start = float(spec.get("lead_s", 0.0)), int(spec.get("line_start_frame", first))
        shot_words = [{**w, "start": (float(w["start"]) - lead_s) + (start - first) / fps,
                       "end": (float(w["end"]) - lead_s) + (start - first) / fps} for w in words]
        rows += [_blinks(words, track, first, fps, lead_s, start, th["blink_level"]),
                 mouth_opens(shot_words, opening, fps, th), bilabials_close(shot_words, opening, fps, th)]
    face = {"schema": TRACK_SCHEMA, "fps": fps, "first_frame": first, "frames": last - first + 1,
            "layers": [layer["layer"] for layer in layers], "channels": track}
    mouth = {"fps": fps, "first_frame": first, "frames": [{"frame": i, "open": v} for i, v in enumerate(opening)]}
    warnings = [{"id": "held_to_range", "value": held, "note": "values the layers pushed past 0 or 1 were held to it"}] if held else []
    return face, mouth, make_report("face_layers", inputs=inputs, thresholds=th, checks=rows, warnings_raised=warnings)


def main(argv: Sequence[str]) -> int:
    """``face-layers <spec.json>``: write the tracks and ``out/report.json``. Returns 0 when written (whatever the
    verdict), 1 when the spec or an input is refused (the reason on stderr), 2 for a wrong command line."""
    if len(argv) != 1:
        print(USAGE, file=sys.stderr)
        return 2
    path = Path(argv[0])
    try:
        face, mouth, report = build(json.loads(path.read_text()), path.parent)
    except (OSError, ValueError) as error:
        print(f"face-layers: {error}", file=sys.stderr)
        return 1
    out = Path("out")
    out.mkdir(exist_ok=True)
    (out / "face_track.json").write_text(json.dumps(face, separators=(",", ":")) + "\n")
    (out / "mouth_track.json").write_text(json.dumps(mouth, separators=(",", ":")) + "\n")
    (out / "report.json").write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
    return 0
