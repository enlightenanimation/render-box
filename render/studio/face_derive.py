"""A derived face layer: ``face.from_audio``'s curves or Rhubarb's mouth cues as keys at the shot's frame rate.

``face-derive <spec.json>`` reads a ``studio.face_derive_in.v1`` spec and writes ``out/<layer>.curves.jsonl`` (the
layer file ``face-layers`` reads; see that module for its shape) and ``out/report.json`` (a ``face_derive`` report
whose ``derived_from`` names the source and its sha256: copy it into the shot's ``timeline.json``, so a new take
shows the layer as stale instead of playing an old mouth)::

    {"schema": "studio.face_derive_in.v1", "fps": 24, "layer": "lipsync",
     "source": {"face": "takes/L07.face.json"},                  # face.from_audio's out/face.json
     "lead_s": 0.12, "line_start_frame": 18}

    {"schema": "studio.face_derive_in.v1", "fps": 24, "layer": "lipsync",
     "source": {"rhubarb": "face/ada/mouth.json", "mouth_map": "mouth_map.json"},   # the CPU fallback
     "lead_s": 0.12, "line_start_frame": 18}

Take time ``t`` lands on shot frame ``(t - lead_s) * fps + line_start_frame``.

- From ``face.json``: each skin channel is read at every shot frame the line covers (linear between the model's
  frames) and keyed ``linear``; a channel that stays 0 through the line is left out (the eye-look shapes, which the
  model gives as rotations instead). ``channels`` may name a subset.
- From Rhubarb: each cue's weights from the mouth map (``render-studio-animation/mouth_map.json``; the built-in copy
  is the same), cues under ``merge_under_frames`` folded into the cue before, the mouth channels smoothed by the
  map's 3-tap filter, then every frame of an A cue (lips closed on P, B and M) put back to ``mouthClose`` 1 and
  ``jawOpen`` 0.

This module uses the standard library only.
"""
from __future__ import annotations

import json
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from .canon import check, make_report, sha256_file
from .face_layers import ARKIT52, LAYER_NAMES, FaceLayersError, write_rows

IN_SCHEMA = "studio.face_derive_in.v1"
FACE_SCHEMA = "render.face_curves.v1"
USAGE = "usage: studio_main.py face-derive <spec.json>   (writes out/<layer>.curves.jsonl and out/report.json)"
MOUTH_CHANNELS = ("jawOpen", "mouthClose", "mouthFunnel", "mouthPucker")
#: The mouth map's weights and rules (``skills/render-studio-animation/mouth_map.json``, a test keeps them equal).
MOUTH_MAP = {
    "X": (0.0, 0.0, 0.0, 0.0), "A": (0.0, 1.0, 0.0, 0.0), "B": (0.15, 0.0, 0.0, 0.0), "C": (0.5, 0.0, 0.0, 0.0),
    "D": (1.0, 0.0, 0.0, 0.0), "E": (0.4, 0.0, 0.6, 0.0), "F": (0.2, 0.0, 0.0, 1.0), "G": (0.1, 0.0, 0.0, 0.0),
    "H": (0.3, 0.0, 0.0, 0.0)}
MERGE_UNDER_FRAMES, NEVER_SKIP, SMOOTH = 2, ("A", "F", "G"), (0.25, 0.5, 0.25)
MOST_SECONDS = 600


def _number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _shot_frame(t: float, fps: float, lead_s: float, start: int) -> float:
    return (t - lead_s) * fps + start


def from_face(doc: Mapping[str, Any], fps: float, lead_s: float, start: int,
              wanted: Sequence[str] | None) -> list[dict[str, Any]]:
    """Keys from ``face.from_audio``'s ``face.json``: every shot frame the line covers, linear."""
    if not isinstance(doc, Mapping) or doc.get("schema") != FACE_SCHEMA:
        raise FaceLayersError(f"source.face is face.from_audio's out/face.json ({FACE_SCHEMA})")
    rate, skin = doc.get("fps"), doc.get("skin")
    if not _number(rate) or rate <= 0 or not isinstance(skin, Mapping) or not skin:
        raise FaceLayersError("face.json has no fps or no skin curves")
    names = list(wanted) if wanted else [ch for ch in ARKIT52 if ch in skin]
    if missing := [ch for ch in names if ch not in skin]:
        raise FaceLayersError(f"face.json has no channel {missing[0]}")
    count = min(len(skin[ch]) for ch in names)
    if count < 1 or count / rate > MOST_SECONDS:
        raise FaceLayersError(f"face.json holds 1 frame to {MOST_SECONDS} s")
    f0 = int(-(-_shot_frame(0.0, fps, lead_s, start) // 1))       # the first whole shot frame inside the line
    f1 = int(_shot_frame((count - 1) / rate, fps, lead_s, start) // 1)
    rows = []
    for ch in names:
        values = [float(v) for v in skin[ch][:count]]
        if not any(values):
            continue
        for frame in range(f0, f1 + 1):
            at = ((frame - start) / fps + lead_s) * rate      # the model's frame, fractional
            i = min(int(at), count - 1)
            w = at - i if i + 1 < count else 0.0
            v = values[i] * (1 - w) + (values[i + 1] * w if w else 0.0)
            rows.append({"ch": ch, "f": frame, "v": round(v, 4), "interp": "linear"})
    return rows


def _map(doc: Any) -> dict[str, tuple[float, ...]]:
    """A mouth map file's weights by cue letter, or the built-in map."""
    if doc is None:
        return dict(MOUTH_MAP)
    cues = doc.get("cues") if isinstance(doc, Mapping) else None
    if not isinstance(cues, Mapping) or set(cues) != set(MOUTH_MAP):
        raise FaceLayersError(f"a mouth map is anim.mouth_map.v1 with cues {', '.join(sorted(MOUTH_MAP))}")
    return {cue: tuple(float(cues[cue].get(ch, 0.0)) for ch in MOUTH_CHANNELS) for cue in cues}


def from_rhubarb(doc: Mapping[str, Any], mapping: Mapping[str, Sequence[float]], fps: float, lead_s: float,
                 start: int) -> list[dict[str, Any]]:
    """Keys from Rhubarb's ``{mouthCues: [{start, end, value}]}``, by the mouth map's rules."""
    cues = doc.get("mouthCues") if isinstance(doc, Mapping) else None
    if not isinstance(cues, list) or not cues:
        raise FaceLayersError("source.rhubarb is Rhubarb's JSON, {mouthCues: [{start, end, value}]}")
    spans = []
    for n, cue in enumerate(cues, start=1):
        if not isinstance(cue, Mapping) or cue.get("value") not in mapping or not _number(cue.get("start")) \
                or not _number(cue.get("end")) or cue["end"] < cue["start"]:
            raise FaceLayersError(f"mouth cue {n} is {{start, end, value: one of {''.join(sorted(mapping))}}}")
        if cue["end"] > MOST_SECONDS:
            raise FaceLayersError(f"mouth cue {n} ends past {MOST_SECONDS} s")
        spans.append([round(_shot_frame(float(cue["start"]), fps, lead_s, start)),
                      round(_shot_frame(float(cue["end"]), fps, lead_s, start)), cue["value"]])
    spans = [s for s in spans if s[1] > s[0]]
    merged: list[list[Any]] = []
    for span in spans:                    # a cue too short to hold folds into the one before, unless it must show
        if merged and span[1] - span[0] < MERGE_UNDER_FRAMES and span[2] not in NEVER_SKIP:
            merged[-1][1] = span[1]
        else:
            merged.append(span)
    if not merged:
        raise FaceLayersError("every mouth cue is shorter than a frame")
    f0, f1 = merged[0][0], merged[-1][1] - 1
    letters = {}
    for a, b, value in merged:
        for frame in range(a, b):
            letters[frame] = value
    frames = list(range(f0, f1 + 1))
    raw = {ch: [mapping[letters.get(f, "X")][k] for f in frames] for k, ch in enumerate(MOUTH_CHANNELS)}
    smooth = {}
    for ch, values in raw.items():
        smooth[ch] = [sum(w * values[min(max(i + d, 0), len(values) - 1)] for d, w in zip((-1, 0, 1), SMOOTH))
                      for i in range(len(values))]
    for i, frame in enumerate(frames):
        if letters.get(frame) == "A":
            smooth["jawOpen"][i], smooth["mouthClose"][i] = 0.0, 1.0
    return [{"ch": ch, "f": frame, "v": round(smooth[ch][i], 4), "interp": "linear"}
            for ch in MOUTH_CHANNELS for i, frame in enumerate(frames)]


def derive(spec: Mapping[str, Any], base: Path) -> tuple[str, list[dict[str, Any]], dict[str, Any]]:
    """``(layer, keys, report)`` for a ``studio.face_derive_in.v1`` spec, its paths read from ``base``."""
    if not isinstance(spec, Mapping) or spec.get("schema") != IN_SCHEMA:
        raise FaceLayersError(f"the spec is a {IN_SCHEMA} object")
    fps, layer = spec.get("fps", 24), spec.get("layer", "lipsync")
    if not _number(fps) or fps <= 0:
        raise FaceLayersError("fps is a number above 0")
    if not isinstance(layer, str) or layer.partition("@")[0] not in LAYER_NAMES:
        raise FaceLayersError(f"layer is one of {', '.join(LAYER_NAMES)}")
    lead_s, start = spec.get("lead_s", 0.0), spec.get("line_start_frame", 0)
    if not _number(lead_s) or not isinstance(start, int) or isinstance(start, bool):
        raise FaceLayersError("lead_s is seconds and line_start_frame a whole frame")
    source = spec.get("source")
    if not isinstance(source, Mapping) or len({"face", "rhubarb"} & set(source)) != 1:
        raise FaceLayersError("source is {face: <face.json>} or {rhubarb: <mouth.json>, mouth_map?}")
    kind = "face" if "face" in source else "rhubarb"
    path = base / str(source[kind])
    if not path.is_file():
        raise FaceLayersError(f"source.{kind} {source[kind]!r} is not a file next to the spec")
    made = {"path": str(source[kind]), "sha256": sha256_file(path)}
    inputs = {made["path"]: made["sha256"]}
    doc = json.loads(path.read_text())
    if kind == "face":
        wanted = spec.get("channels")
        if wanted is not None and (not isinstance(wanted, list) or set(wanted) - set(ARKIT52)):
            raise FaceLayersError("channels lists ARKit-52 names")
        rows = from_face(doc, float(fps), float(lead_s), start, wanted)
    else:
        mapping = None
        if source.get("mouth_map"):
            map_path = base / str(source["mouth_map"])
            if not map_path.is_file():
                raise FaceLayersError(f"source.mouth_map {source['mouth_map']!r} is not a file next to the spec")
            inputs[str(source["mouth_map"])] = sha256_file(map_path)
            mapping = json.loads(map_path.read_text())
        rows = from_rhubarb(doc, _map(mapping), float(fps), float(lead_s), start)
    frames = sorted({r["f"] for r in rows})
    report = make_report("face_derive", inputs=inputs, thresholds={"fps": fps, "lead_s": lead_s,
                                                                   "line_start_frame": start},
                         checks=[check("keys_written", "blocker", "pass" if rows else "fail", len(rows), 1,
                                       tool="face-derive")])
    report.update({"layer": layer, "source": kind, "derived_from": made,
                   "frames": [frames[0], frames[-1]] if frames else None,
                   "channels": sorted({r["ch"] for r in rows})})
    return layer, rows, report


def main(argv: Sequence[str]) -> int:
    """``face-derive <spec.json>``: write the layer file and ``out/report.json``. Returns 0 when written, 1 when the
    spec or an input is refused (the reason on stderr), 2 for a wrong command line."""
    if len(argv) != 1:
        print(USAGE, file=sys.stderr)
        return 2
    path = Path(argv[0])
    try:
        layer, rows, report = derive(json.loads(path.read_text()), path.parent)
    except (OSError, ValueError) as error:
        print(f"face-derive: {error}", file=sys.stderr)
        return 1
    out = Path("out")
    out.mkdir(exist_ok=True)
    (out / f"{layer}.curves.jsonl").write_text(write_rows(rows))
    (out / "report.json").write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
    return 0
