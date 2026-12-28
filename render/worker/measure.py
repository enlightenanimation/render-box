"""The ``measure.*`` ops: ``measure.replay``, ``measure.motion``, ``measure.cuts``, ``measure.layout``,
``measure.visual``, ``measure.text_match``, ``measure.audio_match`` and ``measure.trace``.

Each reads its inputs in the call's scratch folder, writes ``out/metrics.json`` (``render/run_record.py``: a
``studio.report.v1`` envelope with ``op`` and a computed ``score`` from 0 to 1) and, when the worker gave it an
``op/`` folder (``RENDER_OP_RUN``), the same metrics and its own step events there for the call's run record. A lane is
measured (pass or fail with its value and limit), ``not_applicable`` with a reason, or ``not_measured`` (always a
fail). A failed blocker scores 0, and every op has a blocker that a no-op fails, so doing nothing never scores.

- ``measure.replay``: two records of one call, the first and a rerun (``render.run.v1`` run records or
  ``render.result.v2`` call records). Blockers: the same op, version, inputs (and params, where both are run records);
  two distinct calls that each ran (a cached answer is the same call, so never a rerun); outputs, at least one, equal
  by hash (``mode exact``) or, for ``mode tolerance``, each differing output paired by ``first`` and ``second`` and
  within ``tolerance`` (pictures and video by mean absolute difference per frame, 0 to 1, naming the first divergent
  frame; sound by the difference's level in dBFS against ``-tolerance_db``; JSON by the largest numeric difference;
  anything else byte-equal). A replay is a blocker, never a reward: its score is 1 or 0.
- ``measure.motion``: one ``render.motion.v1`` file, ``{fps, up, ground, joints: {name: [[x, y, z] per frame]}, feet,
  curves: {name: [value per frame]}, limits: {curve: [low, high]}}``. Lanes: motion present (path length plus curve
  range, at least ``min_motion``; a still pose fails), jerk (the 99th percentile of the third difference of joint
  positions, m/s^3), foot skate (horizontal speed of a foot while it touches the ground: within ``contact_height`` of it and rising or
  falling under 0.1 m/s, m/s), ground penetration (the
  deepest joint under the ground, m), limit violations (curve samples outside their limits) and, where the file holds
  ``soles`` (points under each shoe or bare foot, every frame), the deepest sole under the ground and the farthest a
  foot slides while it stands (``motion_core.sole_facts``).
- ``measure.cuts``: one video against its planned cut list ``cuts`` (seconds). The picture is decoded to small grey
  frames; a cut is a frame whose mean absolute difference from the one before reaches ``threshold`` and peaks there.
  A change that returns to the earlier picture within two frames is a flash, counted as a spurious cut. Lanes: the
  picture changes (a stuck one blocks, a nearly still one warns), every planned cut found within ``tolerance_frames``,
  no spurious cut, and the mean offset.
  Dissolves are not detected: a plan lists hard cuts.
- ``measure.layout``: an SVG frame, a ``render.layout.v1`` trace of text boxes per frame (what a page reports of
  its own elements), or a render's ``render.trace.v1`` object log (culled elements left out). Lanes: some text at all, the expected texts present, no text out of its box or the frame, no two
  texts overlapping, none outside the safe area, none smaller than ``min_font_px``, and WCAG contrast of each text's
  colour (with its opacity) over what lies under it. A finished picture (``.png``, ``.jpg``) is read by its pixels
  instead (``raster_checks``): every ``expect`` text read by Tesseract (``P01_read``; the reader may isolate a colour,
  follow shaded letters and turn the picture up to 40 degrees, which help a machine but not a person), then each read
  word measured on the picture for letter height (``P02_letter_px``, default 1.4 % of the height) and the WCAG
  contrast of its letter cores against the ground just past their edge (``P03_contrast``, default 3), so a word
  only the reader's help could find still fails when a person could not read it.
- ``measure.visual``: a candidate render against a reference (each one video or pictures in frame order), decoded at
  ``width`` x ``height``. A second render of the reference (``noise``) sets the noise floor: a pixel changed is one
  whose largest channel difference passes ``pixel_threshold`` and ``noise_margin`` times the floor. Blockers: equal
  frame counts; no candidate frame flat where the reference has a picture (a blank frame wins L2); for ``expect same``
  the null test (no frame changes more than ``max_changed`` of its pixels), for ``expect changed`` some frame changes
  (a no-op fails); with an object-ID pass of the reference (``ids``) and the ``edited`` objects' colours, no changed
  pixel on an object no edit names (``unexplained_px``). Lanes per frame: block SSIM on luma, PSNR, L2, CIE76 colour
  difference, and FLIP when NVIDIA's ``flip_evaluator`` (BSD-3-Clause) is in the image (else ``not_measured``); when
  asked, ``lpips`` (LPIPS v0.1 on AlexNet, BSD-2-Clause, lower is closer) and ``dino`` (the cosine of DINOv2 ViT-S/14's
  image embeddings, Apache-2.0, higher is closer), which the worker passes in as ``tools["perceptual"]``
  (``tool_run.PerceptualModels``, the ML interpreter's PyTorch); each is a warning against its declared limit or, with
  none, a reading. Writes ``out/heatmap.png`` of the worst frame
  (changed pixels red, unexplained magenta) and per-frame stats, the noise floor and changed pixels by object.
  ``expect match`` grades likeness instead, for inverse rendering: no null test, and the score is the mean over frames
  of SSIM (below 0 counts 0) times ``1 - colour difference / MATCH_DE_SCALE`` (check ``V05_match``), so the reference
  itself scores 1 and a flat frame still fails ``V01_not_blank``.
- ``measure.text_match``: how well pictures or a video's frames (``candidate``, at most ``max_frames`` sampled evenly)
  match a text ``prompt``, by an image-text embedding model the worker passes in (``tools["text_encoder"]``: PE-Core
  S16-384, Apache-2.0, run by ``tool_run.py`` in the ML interpreter). Each frame's similarities to the prompt, the
  caller's ``negatives`` and the fixed foils (``TEXT_MATCH_FOILS``) become a softmax at the model's own logit scale;
  the score is the prompt's mean share (check ``T03_match``), so a picture of something else, a blank or noise scores
  near 0. Blockers: frames present, no frame one flat colour, and the typographic probe (``T02_typography``): a frame
  closer to "the prompt's words written as text" than to the prompt itself is the known caption hack of CLIP-class
  models, and fails unless ``allow_text``. A learned similarity is a minor reward term, never the only one.
- ``measure.audio_match``: how well sounds (``candidate``: one to 32 sound or video files) match a text ``prompt``,
  sound like a ``reference`` set, or both, by an audio-text embedding model the worker passes in
  (``tools["audio_encoder"]``: LAION CLAP ``larger_clap_general``, Apache-2.0, stripped to fp16, run by
  ``tool_run.py`` in the ML interpreter). Each clip is decoded at the model's rate (48 kHz mono), cut into 10 s windows
  from its start, and its embedding is the normalised mean of its windows'. A prompt is scored as
  ``measure.text_match``'s is: a softmax at the model's logit scale over the prompt, the caller's ``negatives`` and fixed
  foils (``AUDIO_MATCH_FOILS``), and the prompt's mean share is ``A02_match``. A reference gives ``A03_similarity``,
  each clip's cosine to the reference set's normalised mean embedding, averaged, and ``A04_fad``, the Frechet audio
  distance between the two sides' window embeddings (a reading, comparable only between calls of one model and
  similar window counts). Blockers: some sound in every input (``A00_audio``) and no silent candidate
  (``A01_not_silent``, under ``silent_dbfs``, default -60). The score is the mean of the prompt's share and the
  similarity (below 0 counts 0). A learned similarity is a minor reward term, never the only one.

- ``measure.trace``: a run's object log against the golden program's, both ``render.trace.v1`` (``TRACE_SCHEMA``: what
  ``blender.render`` and ``manim.render`` write with ``trace: true``). Frames pair by time; elements pair greedily by
  likeness (box IoU, same text, same type; ``match_elements``). Lanes, each an F1 over all paired frames: text, layout
  (pairs at IoU ``min_iou``), type, colour (same type within CIE76 ``max_delta_e``) and spatial (the share of the
  reference's left-right and above-below orders kept). The score is their mean (the golden log scores 1), carried by
  every measured check as ``measure.visual``'s likeness is. Blockers: something drawn, frames paired, no teleport (a
  jump over ``max_jump`` of the frame where the partner does not jump), and the camera above the declared ground and
  inside the declared set. Warnings: frozen where the partner moves, wholly off frame. Culled elements never count;
  anything drawn by a path the log does not see escapes it, so it pairs with ``measure.visual``.

Standard library only; Pillow, when present, measures SVG text widths with the image's caption font (else 0.6 of the
font size a character). FFmpeg decodes video and sound.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

try:
    from .. import run_record as rr
except ImportError:   # loaded by path from tool_run.py (``-I``): the package's module beside the worker folder
    _spec = importlib.util.spec_from_file_location("render_run_record", Path(__file__).resolve().parent.parent / "run_record.py")
    rr = importlib.util.module_from_spec(_spec)
    sys.modules[_spec.name] = rr
    _spec.loader.exec_module(rr)

OPS = ("measure.replay", "measure.motion", "measure.cuts", "measure.layout", "measure.visual", "measure.text_match",
       "measure.audio_match", "measure.trace")
OUT = Path("out")
TOOL = "render-box measure v1"


class MeasureFailure(Exception):
    """An input that cannot be measured at all (unreadable, the wrong shape): the call fails with the reason."""


def code_digest() -> str:
    h = hashlib.sha256()
    for path in (Path(__file__), Path(rr.__file__)):
        h.update(path.read_bytes())
    return h.hexdigest()


def sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _json(path: str) -> Any:
    try:
        return json.loads(Path(path).read_text())
    except (OSError, ValueError) as error:
        raise MeasureFailure(f"BAD_INPUT {path} is not readable JSON: {error}") from None


def _q(value: float, limit: float) -> float:
    """A lane's margin, 0 to 1: how far under its limit a value sits (1 at 0, 0 at the limit)."""
    if limit <= 0:
        return 1.0 if value <= 0 else 0.0
    return max(0.0, min(1.0, 1.0 - value / limit))


def percentile(values: Sequence[float], p: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    k = (len(ordered) - 1) * p
    lo, hi = math.floor(k), math.ceil(k)
    return ordered[lo] if lo == hi else ordered[lo] + (ordered[hi] - ordered[lo]) * (k - lo)


# -- measure.replay ----------------------------------------------------------------------------------------------------

LOG_PATH = re.compile(r"run/calls/[^/]+\.log")


def replay_view(doc: Any, name: str) -> dict[str, Any]:
    """One record as replay reads it: ``{call_id, op, op_version, inputs, params_sha256, outputs, ran}``."""
    if not isinstance(doc, Mapping):
        raise MeasureFailure(f"BAD_INPUT {name} is not a record")
    schema = doc.get("schema")
    if schema == rr.RUN_SCHEMA:
        inputs = rr.digest(sorted([i.get("name"), i.get("sha256")] for i in doc.get("inputs") or []))
        times = doc.get("times") or {}
        ran = bool(times.get("op_started_at")) and doc.get("exit_code") == 0 and not doc.get("error")
        params = doc.get("params_sha256")
    elif schema == "render.result.v2":
        inputs, params = doc.get("inputs_sha256"), None
        ran = doc.get("state") == "succeeded" and bool(doc.get("started_at"))
    else:
        raise MeasureFailure(f"BAD_INPUT {name} is neither render.run.v1 nor render.result.v2")
    outputs = {o["path"]: o["sha256"] for o in doc.get("outputs") or []
               if isinstance(o, Mapping) and isinstance(o.get("path"), str) and not LOG_PATH.fullmatch(o["path"])
               and rr.is_sha256(o.get("sha256"))}
    sizes = {o["path"]: o.get("size_bytes", o.get("bytes")) for o in doc.get("outputs") or []
             if isinstance(o, Mapping) and o.get("path") in outputs}
    return {"call_id": doc.get("call_id"), "op": doc.get("op"), "op_version": doc.get("op_version"),
            "inputs": inputs, "params_sha256": params, "outputs": outputs, "sizes": sizes, "ran": ran}


def _media_kind(path: str) -> str:
    ext = Path(path).suffix.lower()
    if ext in (".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff", ".gif", ".exr"):
        return "picture"
    if ext in (".mp4", ".mov", ".webm", ".mkv", ".avi", ".m4v"):
        return "video"
    if ext in (".wav", ".flac", ".mp3", ".ogg", ".opus", ".m4a", ".aac"):
        return "sound"
    if ext in (".json",):
        return "json"
    return "bytes"


def decode_grey(path: str, ffmpeg: str, size: tuple[int, int] = (64, 36)) -> list[bytes]:
    """Every frame of a picture or video as grey bytes of ``size``, in order (FFmpeg)."""
    w, h = size
    try:
        done = subprocess.run([ffmpeg, "-v", "error", "-nostdin", "-i", path, "-vf", f"scale={w}:{h}:flags=area,format=gray",
                               "-f", "rawvideo", "-"], capture_output=True, check=True, timeout=600)
    except (OSError, subprocess.SubprocessError) as error:
        raise MeasureFailure(f"BAD_INPUT {path} could not be decoded: {str(error)[:200]}") from None
    n = w * h
    data = done.stdout
    return [data[i:i + n] for i in range(0, len(data) - n + 1, n)]


def decode_samples(path: str, ffmpeg: str) -> list[int]:
    try:
        done = subprocess.run([ffmpeg, "-v", "error", "-nostdin", "-i", path, "-ac", "1", "-ar", "48000", "-f", "s16le", "-"],
                              capture_output=True, check=True, timeout=600)
    except (OSError, subprocess.SubprocessError) as error:
        raise MeasureFailure(f"BAD_INPUT {path} could not be decoded: {str(error)[:200]}") from None
    data = done.stdout
    return [int.from_bytes(data[i:i + 2], "little", signed=True) for i in range(0, len(data) - 1, 2)]


def frame_diff(a: bytes, b: bytes) -> float:
    """Mean absolute difference of two grey frames, 0 to 1."""
    if len(a) != len(b) or not a:
        return 1.0
    return sum(abs(x - y) for x, y in zip(a, b)) / (255.0 * len(a))


def _numbers_diff(a: Any, b: Any) -> float:
    """The largest numeric difference between two JSON documents of one shape; inf where the shapes differ."""
    if isinstance(a, bool) or isinstance(b, bool):
        return 0.0 if a == b else math.inf
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(float(a) - float(b))
    if isinstance(a, Mapping) and isinstance(b, Mapping):
        if set(a) != set(b):
            return math.inf
        return max((_numbers_diff(a[k], b[k]) for k in a), default=0.0)
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return math.inf
        return max((_numbers_diff(x, y) for x, y in zip(a, b)), default=0.0)
    return 0.0 if a == b else math.inf


def compare_files(a: str, b: str, tolerance: float, tolerance_db: float, ffmpeg: str | None) -> dict[str, Any]:
    """Two output files compared within the tolerance: ``{kind, value, limit, ok, first_divergence}``."""
    if sha256_file(a) == sha256_file(b):
        return {"kind": "bytes", "value": 0.0, "limit": tolerance, "ok": True, "first_divergence": None}
    kind = _media_kind(a)
    if kind in ("picture", "video") and ffmpeg:
        fa, fb = decode_grey(a, ffmpeg), decode_grey(b, ffmpeg)
        if len(fa) != len(fb):
            return {"kind": kind, "value": 1.0, "limit": tolerance, "ok": False,
                    "first_divergence": {"frame": min(len(fa), len(fb)), "why": f"{len(fa)} frames against {len(fb)}"}}
        diffs = [frame_diff(x, y) for x, y in zip(fa, fb)]
        first = next((i for i, d in enumerate(diffs) if d > tolerance), None)
        worst = max(diffs, default=0.0)
        return {"kind": kind, "value": round(worst, 6), "limit": tolerance, "ok": first is None,
                "first_divergence": None if first is None else {"frame": first, "diff": round(diffs[first], 6)}}
    if kind == "sound" and ffmpeg:
        sa, sb = decode_samples(a, ffmpeg), decode_samples(b, ffmpeg)
        if len(sa) != len(sb):
            return {"kind": kind, "value": 0.0, "limit": -tolerance_db, "ok": False,
                    "first_divergence": {"sample": min(len(sa), len(sb)), "why": f"{len(sa)} samples against {len(sb)}"}}
        worst = max((abs(x - y) for x, y in zip(sa, sb)), default=0)
        level = -math.inf if worst == 0 else 20 * math.log10(worst / 32768.0)
        first = next((i for i, (x, y) in enumerate(zip(sa, sb)) if x != y), None)
        ok = level <= -tolerance_db
        return {"kind": kind, "value": None if level == -math.inf else round(level, 2), "limit": -tolerance_db, "ok": ok,
                "first_divergence": None if ok or first is None else {"sample": first, "t_s": round(first / 48000, 4)}}
    if kind == "json":
        diff = _numbers_diff(_json(a), _json(b))
        return {"kind": kind, "value": None if diff == math.inf else diff, "limit": tolerance,
                "ok": diff <= tolerance, "first_divergence": None if diff <= tolerance else {"why": "values differ"}}
    da, db = Path(a).read_bytes(), Path(b).read_bytes()
    first = next((i for i, (x, y) in enumerate(zip(da, db)) if x != y), min(len(da), len(db)))
    return {"kind": "bytes", "value": 1.0, "limit": 0.0, "ok": False, "first_divergence": {"byte": first}}


def measure_replay(p: Mapping[str, Any], tools: Mapping[str, str]) -> tuple[list, dict, dict, dict, list]:
    first, second = replay_view(_json(p["record"]), "record"), replay_view(_json(p["rerun"]), "rerun")
    mode = p.get("mode") or "exact"
    tolerance = float(p.get("tolerance") or 0.0)
    tolerance_db = float(p.get("tolerance_db") or 120.0)
    thresholds = {"mode": mode, "tolerance": tolerance, "tolerance_db": tolerance_db}
    checks, events = [], []
    same = [k for k in ("op", "op_version", "inputs") if first[k] != second[k] or first[k] is None]
    checks.append(rr.check("R01_same_call", "blocker", "fail" if same else "pass", same or "equal", "equal",
                           tool=TOOL, reason=f"the records differ in {', '.join(same)}" if same else None))
    if first["params_sha256"] is None or second["params_sha256"] is None:
        checks.append(rr.check("R02_same_params", "blocker", "not_applicable", None, "equal", tool=TOOL,
                               reason="a call record carries no params; pass two run records (run.json) to compare them"))
    else:
        equal = first["params_sha256"] == second["params_sha256"]
        checks.append(rr.check("R02_same_params", "blocker", "pass" if equal else "fail",
                               "equal" if equal else "differ", "equal", tool=TOOL))
    rerun = (first["call_id"] and second["call_id"] and first["call_id"] != second["call_id"]
             and first["ran"] and second["ran"])
    checks.append(rr.check("R03_two_runs", "blocker", "pass" if rerun else "fail", bool(rerun), True, tool=TOOL,
                           reason=None if rerun else "a rerun is a second call that ran; the same call id, or a call "
                                                     "that did not run, is a cached or failed answer"))
    outputs = sorted(set(first["outputs"]) | set(second["outputs"]))
    filed = [o for o in outputs if (first["sizes"].get(o) or 0) > 0 or (second["sizes"].get(o) or 0) > 0
             or first["sizes"].get(o) is None]
    checks.append(rr.check("R04_outputs", "blocker", "pass" if filed else "fail", len(filed), ">= 1", tool=TOOL,
                           reason=None if filed else "neither call filed an output: a no-op replays trivially"))
    differing = [o for o in outputs if first["outputs"].get(o) != second["outputs"].get(o)]
    missing = [o for o in differing if o not in first["outputs"] or o not in second["outputs"]]
    divergence = None
    if mode == "exact" or not differing:
        ok = not differing
        value: Any = len(differing)
        for o in differing:
            events.append(rr.event(0, "output.differs", o, {"first": first["outputs"].get(o), "rerun": second["outputs"].get(o)}))
        reason = f"{len(differing)} outputs differ by hash, first {differing[0]}" if differing else None
    else:
        pairs_a, pairs_b = list(p.get("first") or []), list(p.get("second") or [])
        if len(pairs_a) != len(pairs_b):
            raise MeasureFailure("BAD_INPUT first and second pair the outputs one to one")
        by_hash = {}
        for a, b in zip(pairs_a, pairs_b):
            by_hash[(sha256_file(a), sha256_file(b))] = (a, b)
        worst, ok, reason, value = 0.0, not missing, None, 0.0
        if missing:
            reason = f"{missing[0]} is filed by one call only"
        for o in differing:
            if o in missing:
                continue
            pair = by_hash.get((first["outputs"][o], second["outputs"][o]))
            if pair is None:
                ok, reason = False, f"{o} differs and no first/second pair holds its two versions"
                continue
            got = compare_files(pair[0], pair[1], tolerance, tolerance_db, tools.get("ffmpeg"))
            events.append(rr.event(0, "output.compared", o, got))
            if not got["ok"]:
                ok = False
                divergence = divergence or {"output": o, **(got["first_divergence"] or {})}
                reason = reason or f"{o} differs past the tolerance"
            if isinstance(got["value"], (int, float)) and got["kind"] != "sound":
                worst = max(worst, float(got["value"]))
        value = round(worst, 6)
    where = [{"t0": 0, "t1": 0, **divergence}] if divergence else []
    checks.append(rr.check("R05_outputs_match", "blocker", "pass" if ok else "fail", value,
                           0 if mode == "exact" else tolerance, tool=TOOL, where=where, reason=reason))
    extra = {"replay": {"mode": mode, "match": all(c["status"] != "fail" for c in checks),
                        "first_divergence": divergence, "first_call": first["call_id"], "rerun_call": second["call_id"]}}
    return checks, {}, thresholds, extra, events


# -- measure.motion ----------------------------------------------------------------------------------------------------

def _vec(row: Any) -> tuple[float, float, float]:
    if not isinstance(row, (list, tuple)) or len(row) != 3 or not all(isinstance(v, (int, float)) and math.isfinite(v)
                                                                      for v in row):
        raise MeasureFailure("BAD_INPUT a joint sample is [x, y, z] of finite numbers")
    return float(row[0]), float(row[1]), float(row[2])


def motion_input(doc: Any) -> dict[str, Any]:
    if not isinstance(doc, Mapping):
        raise MeasureFailure("BAD_INPUT the motion file is a render.motion.v1 object")
    fps = doc.get("fps")
    if not isinstance(fps, (int, float)) or not 1 <= fps <= 1000:
        raise MeasureFailure("BAD_INPUT fps is a number from 1 to 1000")
    up = doc.get("up", "z")
    if up not in ("y", "z"):
        raise MeasureFailure("BAD_INPUT up is y or z")
    joints = {str(k): [_vec(r) for r in v] for k, v in (doc.get("joints") or {}).items() if isinstance(v, list)}
    curves = {}
    for k, v in (doc.get("curves") or {}).items():
        if not isinstance(v, list) or not all(isinstance(x, (int, float)) and math.isfinite(x) for x in v):
            raise MeasureFailure(f"BAD_INPUT curve {k} is a list of finite numbers")
        curves[str(k)] = [float(x) for x in v]
    if not joints and not curves:
        raise MeasureFailure("BAD_INPUT the motion file holds no joints and no curves")
    lengths = {len(v) for v in (*joints.values(), *curves.values())}
    if len(lengths) != 1:
        raise MeasureFailure("BAD_INPUT every joint and curve has the same number of frames")
    limits = {}
    for k, v in (doc.get("limits") or {}).items():
        if not (isinstance(v, list) and len(v) == 2 and all(isinstance(x, (int, float)) for x in v) and v[0] <= v[1]):
            raise MeasureFailure(f"BAD_INPUT limits.{k} is [low, high]")
        limits[str(k)] = (float(v[0]), float(v[1]))
    feet = [str(f) for f in doc.get("feet") or []]
    unknown = [f for f in feet if f not in joints] + [k for k in limits if k not in curves]
    if unknown:
        raise MeasureFailure(f"BAD_INPUT {unknown[0]} is named but has no samples")
    frames = lengths.pop()
    soles = doc.get("soles") or {}
    if not isinstance(soles, Mapping):
        raise MeasureFailure("BAD_INPUT soles is {foot: [[[x, y, z] per point] per frame]}")
    for name, track in soles.items():
        points = len(track[0]) if isinstance(track, list) and track and isinstance(track[0], list) else 0
        if not points or len(track) != frames or any(not isinstance(row, list) or len(row) != points for row in track):
            raise MeasureFailure(f"BAD_INPUT soles.{name} has the same points in each of the motion's frames")
    return {"fps": float(fps), "up": 2 if up == "z" else 1, "ground": float(doc.get("ground", 0.0)), "joints": joints,
            "curves": curves, "limits": limits, "feet": feet, "frames": frames,
            "soles": {str(k): [[_vec(p) for p in row] for row in v] for k, v in soles.items()}}


def sole_facts(m: Mapping[str, Any]) -> dict[str, Any]:
    """``motion_core.sole_facts`` of the file's soles: the arithmetic ``motion.retarget`` reports with."""
    import numpy as np  # noqa: PLC0415 - python.gfx carries numpy

    if "motion_core" not in sys.modules:
        spec = importlib.util.spec_from_file_location("motion_core", Path(__file__).resolve().parent / "motion_core.py")
        module = importlib.util.module_from_spec(spec)
        sys.modules["motion_core"] = module
        spec.loader.exec_module(module)
    turned = [0, 1, 2] if m["up"] == 2 else [0, 2, 1]
    return sys.modules["motion_core"].sole_facts({k: np.array(v, float)[..., turned] for k, v in m["soles"].items()},
                                                 m["fps"], m["ground"])


def measure_motion(p: Mapping[str, Any], tools: Mapping[str, str]) -> tuple[list, dict, dict, dict, list]:
    m = motion_input(_json(p["motion"]))
    fps, up, ground, n = m["fps"], m["up"], m["ground"], m["frames"]
    th = {"min_motion": float(p.get("min_motion", 0.05)), "max_jerk": float(p.get("max_jerk", 1000.0)),
          "max_skate": float(p.get("max_skate", 0.15)), "max_penetration": float(p.get("max_penetration", 0.02)),
          "contact_height": float(p.get("contact_height", 0.05)), "contact_speed": 0.1, "max_limit_violations": 0,
          "max_sole_depth": float(p.get("max_sole_depth", 0.003)), "max_sole_slide": float(p.get("max_sole_slide", 0.01))}
    checks, quality, events = [], {}, []
    dt = 1.0 / fps
    path = sum(math.dist(a, b) for track in m["joints"].values() for a, b in zip(track, track[1:]))
    spread = sum(max(c) - min(c) for c in m["curves"].values() if c)
    amount = path + spread
    checks.append(rr.check("M00_motion_present", "blocker", "pass" if amount >= th["min_motion"] else "fail",
                           round(amount, 6), th["min_motion"], tool=TOOL,
                           reason=None if amount >= th["min_motion"] else "a still pose is not motion"))
    if n < 4 or not m["joints"]:
        checks.append(rr.check("M01_jerk", "blocker", "not_applicable", None, th["max_jerk"], tool=TOOL,
                               reason="jerk needs joint positions over at least 4 frames"))
    else:
        jerks, worst = [], (0.0, None, None)
        for name, track in m["joints"].items():
            for i in range(3, len(track)):
                j = [(track[i][k] - 3 * track[i - 1][k] + 3 * track[i - 2][k] - track[i - 3][k]) / dt ** 3 for k in range(3)]
                mag = math.sqrt(sum(v * v for v in j))
                jerks.append(mag)
                if mag > worst[0]:
                    worst = (mag, name, i)
        value = percentile(jerks, 0.99)
        ok = value <= th["max_jerk"]
        where = [{"t0": round((worst[2] - 3) * dt, 4), "t1": round(worst[2] * dt, 4), "frame": worst[2],
                  "joint": worst[1]}] if worst[1] else []
        checks.append(rr.check("M01_jerk", "blocker", "pass" if ok else "fail", round(value, 3), th["max_jerk"],
                               tool=TOOL, where=where))
        quality["M01_jerk"] = _q(value, th["max_jerk"])
    if not m["feet"]:
        checks.append(rr.check("M02_foot_skate", "blocker", "not_applicable", None, th["max_skate"], tool=TOOL,
                               reason="the file names no feet"))
    else:
        speeds, worst = [], (0.0, None, None)
        planar = [k for k in range(3) if k != up]
        for foot in m["feet"]:
            track = m["joints"][foot]
            for i in range(1, len(track)):
                low = track[i][up] - ground <= th["contact_height"] and track[i - 1][up] - ground <= th["contact_height"]
                if low and abs(track[i][up] - track[i - 1][up]) / dt <= th["contact_speed"]:
                    speed = math.hypot(*(track[i][k] - track[i - 1][k] for k in planar)) / dt
                    speeds.append(speed)
                    if speed > worst[0]:
                        worst = (speed, foot, i)
        value = sum(speeds) / len(speeds) if speeds else 0.0
        if not speeds:
            checks.append(rr.check("M02_foot_skate", "blocker", "not_applicable", None, th["max_skate"], tool=TOOL,
                                   reason="no foot touches the ground"))
        else:
            ok = value <= th["max_skate"]
            where = [{"t0": round((worst[2] - 1) * dt, 4), "t1": round(worst[2] * dt, 4), "frame": worst[2],
                      "joint": worst[1]}] if worst[1] else []
            checks.append(rr.check("M02_foot_skate", "blocker", "pass" if ok else "fail", round(value, 4),
                                   th["max_skate"], tool=TOOL, where=where))
            quality["M02_foot_skate"] = _q(value, th["max_skate"])
    if not m["joints"]:
        checks.append(rr.check("M03_ground_penetration", "blocker", "not_applicable", None, th["max_penetration"],
                               tool=TOOL, reason="the file holds no joint positions"))
    else:
        depth, at = 0.0, None
        for name, track in m["joints"].items():
            for i, pos in enumerate(track):
                if ground - pos[up] > depth:
                    depth, at = ground - pos[up], (name, i)
        ok = depth <= th["max_penetration"]
        where = [{"t0": round(at[1] * dt, 4), "t1": round(at[1] * dt, 4), "frame": at[1], "joint": at[0]}] if at else []
        checks.append(rr.check("M03_ground_penetration", "blocker", "pass" if ok else "fail", round(depth, 5),
                               th["max_penetration"], tool=TOOL, where=where))
        quality["M03_ground_penetration"] = _q(depth, th["max_penetration"])
    if not m["limits"]:
        checks.append(rr.check("M04_limits", "blocker", "not_applicable", None, 0, tool=TOOL,
                               reason="the file declares no limits"))
    else:
        bad, first = 0, None
        for name, (lo, hi) in m["limits"].items():
            for i, v in enumerate(m["curves"][name]):
                if not lo - 1e-9 <= v <= hi + 1e-9:
                    bad += 1
                    first = first or (name, i)
        where = [{"t0": round(first[1] * dt, 4), "t1": round(first[1] * dt, 4), "frame": first[1], "curve": first[0]}] \
            if first else []
        checks.append(rr.check("M04_limits", "blocker", "pass" if bad == 0 else "fail", bad, 0, tool=TOOL, where=where))
    extra = {"motion": {"frames": n, "fps": fps, "joints": len(m["joints"]), "curves": len(m["curves"]),
                        "path_m": round(path, 4)}}
    lanes = (("M05_sole_depth", "depth_mm_most", "depth_at", "max_sole_depth"),
             ("M06_sole_slide", "slide_mm_most", "slide_at", "max_sole_slide"))
    if not m["soles"]:
        checks += [rr.check(lane, "blocker", "not_applicable", None, th[limit], tool=TOOL,
                            reason="the file holds no soles (motion.retarget writes them for a figure with feet)")
                   for lane, _value, _at, limit in lanes]
        return checks, quality, th, extra, events
    facts = sole_facts(m)
    extra["soles"] = facts
    for lane, name, at, limit in lanes:
        value, where = facts[name] / 1000, []
        if facts[at]:
            foot, first, last = facts[at][0], facts[at][1], facts[at][-1]
            where = [{"t0": round(first * dt, 4), "t1": round(last * dt, 4), "frame": first, "joint": f"sole {foot}"}]
        checks.append(rr.check(lane, "blocker", "pass" if value <= th[limit] else "fail", round(value, 5), th[limit],
                               tool=TOOL, where=where))
        quality[lane] = _q(value, th[limit])
    return checks, quality, th, extra, events


# -- measure.cuts ------------------------------------------------------------------------------------------------------

#: A change under the threshold is a cut when it is at least this much (0 to 1), and this many times the median change
#: of the frames within SOFT_CUT_REACH of it.
SOFT_CUT_FLOOR, SOFT_CUT_RATIO, SOFT_CUT_REACH = 0.03, 5.0, 6


def detect_cuts(frames: Sequence[bytes], threshold: float, flash_frames: int = 2) -> tuple[list[int], list[int], list[float]]:
    """Hard cuts in a sequence of grey frames: ``(cuts, flashes, diffs)``. Frame i is a cut when its difference from
    frame i-1 is the largest of its neighbours and reaches ``threshold``, or reaches ``SOFT_CUT_FLOOR`` and stands
    ``SOFT_CUT_RATIO`` times above the change around it; it is a flash when a frame within
    ``flash_frames`` after it returns to frame i-1's picture (under half the threshold away)."""
    diffs = [0.0] + [frame_diff(frames[i - 1], frames[i]) for i in range(1, len(frames))]
    cuts, flashes = [], []
    for i in range(1, len(frames)):
        d = diffs[i]
        if d < diffs[i - 1] or (i + 1 < len(diffs) and d < diffs[i + 1]):
            continue
        if d < threshold:
            # two pictures of like brightness differ by far less than the threshold: such a step is still a cut when
            # it stands SOFT_CUT_RATIO times above the change around it (motion and grain change every frame alike)
            near = sorted(diffs[k] for k in range(max(1, i - SOFT_CUT_REACH), min(len(diffs), i + SOFT_CUT_REACH + 1)) if k != i)
            around = near[len(near) // 2] if near else 0.0
            if d < SOFT_CUT_FLOOR or d < SOFT_CUT_RATIO * max(around, SOFT_CUT_FLOOR / SOFT_CUT_RATIO):
                continue
        back = any(frame_diff(frames[i - 1], frames[k]) < min(threshold, d) / 2
                   for k in range(i + 1, min(len(frames), i + 1 + flash_frames)))
        (flashes if back else cuts).append(i)
    # the return from a flash is itself a change: drop the frames that only return
    returns = {k for f in flashes for k in range(f + 1, min(len(frames), f + 1 + flash_frames))}
    cuts = [c for c in cuts if c not in returns]
    return cuts, flashes, diffs


def match_cuts(planned: Sequence[int], found: Sequence[int], tolerance: int) -> tuple[list[tuple[int, int]], list[int], list[int]]:
    """Planned cut frames matched to found ones within ``tolerance`` frames, nearest first:
    ``(pairs, missed, spurious)``."""
    left, pairs = sorted(found), []
    missed = []
    for p in sorted(planned):
        best = min((f for f in left if abs(f - p) <= tolerance), key=lambda f: abs(f - p), default=None)
        if best is None:
            missed.append(p)
        else:
            pairs.append((p, best))
            left.remove(best)
    return pairs, missed, left


def video_fps(path: str, ffprobe: str | None) -> float:
    if not ffprobe:
        raise MeasureFailure("NOT_IN_IMAGE this engine has no ffprobe")
    try:
        out = subprocess.run([ffprobe, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=avg_frame_rate,r_frame_rate",
                              "-of", "json", path], capture_output=True, check=True, timeout=120).stdout
        stream = (json.loads(out).get("streams") or [{}])[0]
    except (OSError, subprocess.SubprocessError, ValueError) as error:
        raise MeasureFailure(f"BAD_INPUT {path} has no readable video stream: {str(error)[:200]}") from None
    for key in ("avg_frame_rate", "r_frame_rate"):
        num, _, den = str(stream.get(key) or "0/0").partition("/")
        try:
            rate = float(num) / float(den or 1)
        except (ValueError, ZeroDivisionError):
            continue
        if rate > 0:
            return rate
    raise MeasureFailure(f"BAD_INPUT {path} has no frame rate")


#: Below ``min_change``, the middle frame-to-frame change that tells a stuck render (a fault) from a locked shot that
#: hardly moves (often what was asked for). The largest change cannot: one still picture encoded again and again gave up
#: to 0.0007 at its keyframes, over the 0.0004 of a nearly still reel (20 Dec 2026). The middle one gave at most 0.000004
#: for three encodes of the still picture and 0.0003 for the reel.
STUCK_STEP = 0.00004


def cut_checks(frames: Sequence[bytes], fps: float, planned_s: Sequence[float], th: Mapping[str, Any]) -> tuple[list, dict, list]:
    threshold, tolerance = float(th["threshold"]), int(th["tolerance_frames"])
    cuts, flashes, diffs = detect_cuts(frames, threshold)
    planned = [int(round(t * fps)) for t in planned_s]
    checks, quality, events = [], {}, []
    change = max(diffs, default=0.0)
    alive = change >= float(th["min_change"])
    stuck = not alive and (not diffs or sorted(diffs)[len(diffs) // 2] < STUCK_STEP)
    checks.append(rr.check("C00_picture_changes", "blocker" if stuck else "warning", "pass" if alive else "fail",
                           round(change, 5), th["min_change"], tool=TOOL,
                           reason=None if alive else "the picture never changes" if stuck else
                           "nearly still: the picture keeps changing, but by less than the limit. Right for a "
                           "locked shot, or a remake of one; a fault if something was meant to move"))
    pairs, missed, spurious = match_cuts(planned, cuts, tolerance)
    spurious = sorted([*spurious, *flashes])
    for f in cuts:
        events.append(rr.event(f / fps, "cut.detected", None, {"diff": round(diffs[f], 4)}, frame=f))
    for f in flashes:
        events.append(rr.event(f / fps, "flash.detected", None, {"diff": round(diffs[f], 4)}, frame=f))
    if not planned:
        checks.append(rr.check("C01_planned_cuts_found", "blocker", "not_applicable", None, 0, tool=TOOL,
                               reason="the plan lists no cut: one continuous shot"))
    else:
        where = [{"t0": round(f / fps, 4), "t1": round(f / fps, 4), "frame": f} for f in missed[:20]]
        checks.append(rr.check("C01_planned_cuts_found", "blocker", "pass" if not missed else "fail", len(missed), 0,
                               tool=TOOL, where=where))
        quality["C01_planned_cuts_found"] = len(pairs) / len(planned)
    where = [{"t0": round(f / fps, 4), "t1": round(f / fps, 4), "frame": f, "flash": f in flashes} for f in spurious[:20]]
    checks.append(rr.check("C02_no_spurious_cuts", "blocker", "pass" if not spurious else "fail", len(spurious), 0,
                           tool=TOOL, where=where))
    if pairs:
        offset = sum(abs(a - b) for a, b in pairs) / len(pairs)
        checks.append(rr.check("C03_cut_offset_frames", "warning", "pass" if offset <= tolerance / 2 else "fail",
                               round(offset, 3), tolerance / 2, tool=TOOL))
        quality["C03_cut_offset_frames"] = _q(offset, tolerance + 1)
    else:
        checks.append(rr.check("C03_cut_offset_frames", "warning", "not_applicable", None, tolerance / 2, tool=TOOL,
                               reason="no planned cut was matched"))
    return checks, quality, events


def measure_cuts(p: Mapping[str, Any], tools: Mapping[str, str]) -> tuple[list, dict, dict, dict, list]:
    ffmpeg = tools.get("ffmpeg")
    if not ffmpeg:
        raise MeasureFailure("NOT_IN_IMAGE this engine has no ffmpeg")
    fps = video_fps(p["video"], tools.get("ffprobe"))
    frames = decode_grey(p["video"], ffmpeg)
    if len(frames) < 2:
        raise MeasureFailure("BAD_INPUT the video has fewer than 2 frames")
    th = {"threshold": float(p.get("threshold", 0.25)), "tolerance_frames": int(p.get("tolerance_frames", 2)),
          "min_change": 0.01}
    planned = [float(t) for t in p.get("cuts") or []]
    checks, quality, events = cut_checks(frames, fps, planned, th)
    return checks, quality, th, {"cuts": {"fps": fps, "frames": len(frames), "planned": planned}}, events


# -- measure.layout ----------------------------------------------------------------------------------------------------

NAMED = {"black": "#000000", "white": "#ffffff", "red": "#ff0000", "green": "#008000", "blue": "#0000ff",
         "yellow": "#ffff00", "gray": "#808080", "grey": "#808080", "orange": "#ffa500", "none": None,
         "transparent": None}


def colour(raw: Any) -> tuple[float, float, float, float] | None:
    """``#rgb``, ``#rrggbb``, ``#rrggbbaa``, ``rgb()``/``rgba()`` or a few names as (r, g, b, a), each 0 to 1."""
    if raw is None:
        return None
    text = str(raw).strip().lower()
    text = NAMED.get(text, text)
    if text is None:
        return (0.0, 0.0, 0.0, 0.0)
    match = re.fullmatch(r"#([0-9a-f]{3}|[0-9a-f]{6}|[0-9a-f]{8})", text)
    if match:
        h = match.group(1)
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        a = int(h[6:8], 16) / 255 if len(h) == 8 else 1.0
        return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)
    match = re.fullmatch(r"rgba?\(([^)]*)\)", text)
    if match:
        parts = [s.strip() for s in match.group(1).split(",")]
        try:
            rgb = [float(x[:-1]) * 2.55 if x.endswith("%") else float(x) for x in parts[:3]]
            a = float(parts[3]) if len(parts) > 3 else 1.0
        except ValueError:
            return None
        return (rgb[0] / 255, rgb[1] / 255, rgb[2] / 255, a)
    return None


def over(top: tuple[float, float, float, float], under: tuple[float, float, float]) -> tuple[float, float, float]:
    a = top[3]
    return tuple(top[i] * a + under[i] * (1 - a) for i in range(3))  # type: ignore[return-value]


def luminance(rgb: Sequence[float]) -> float:
    def lin(c: float) -> float:
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * lin(rgb[0]) + 0.7152 * lin(rgb[1]) + 0.0722 * lin(rgb[2])


def contrast(a: Sequence[float], b: Sequence[float]) -> float:
    la, lb = luminance(a), luminance(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def _num(raw: Any, default: float = 0.0) -> float:
    match = re.match(r"\s*(-?[0-9.]+(?:e-?[0-9]+)?)", str(raw)) if raw is not None else None
    return float(match.group(1)) if match else default


#: CSS absolute lengths in px. A length in em, rem, ex or % depends on what an SVG reader here does not hold.
CSS_PX = {"": 1.0, "px": 1.0, "pt": 96 / 72, "pc": 16.0, "in": 96.0, "cm": 96 / 2.54, "mm": 96 / 25.4, "q": 96 / 101.6}
_TRANSFORM = re.compile(r"(translate|scale|matrix|rotate)\(([^)]*)\)")


def css_px(raw: Any) -> float | None:
    """A CSS length in px; None for a relative unit or a keyword, whose size this reader cannot know."""
    match = re.fullmatch(r"\s*(-?[0-9.]+(?:e-?[0-9]+)?)\s*([a-zA-Z%]*)\s*", str(raw))
    unit = match.group(2).lower() if match else None
    return float(match.group(1)) * CSS_PX[unit] if unit in CSS_PX else None


Affine = tuple[float, float, float, float, float, float]
IDENTITY: Affine = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)


def _compose(m: Affine, n: Affine) -> Affine:
    """``m`` then ``n`` inside it (SVG order: the parent's matrix times the child's)."""
    a, b, c, d, e, f = m
    a2, b2, c2, d2, e2, f2 = n
    return (a * a2 + c * b2, b * a2 + d * b2, a * c2 + c * d2, b * c2 + d * d2, a * e2 + c * f2 + e, b * e2 + d * f2 + f)


def svg_affine(text: str) -> Affine | None:
    """An SVG transform as a matrix ``(a, b, c, d, e, f)``: translate, scale, rotate and matrix, in order. None for
    one that skews or mirrors, whose text extent this reader cannot know."""
    if _TRANSFORM.sub("", text).strip(" ,"):
        return None
    out = IDENTITY
    for name, args in _TRANSFORM.findall(text):
        try:
            v = [float(x) for x in re.split(r"[\s,]+", args.strip()) if x]
        except ValueError:
            return None
        if name == "translate" and len(v) in (1, 2):
            step = (1.0, 0.0, 0.0, 1.0, v[0], v[1] if len(v) == 2 else 0.0)
        elif name == "scale" and len(v) in (1, 2):
            step = (v[0], 0.0, 0.0, v[-1], 0.0, 0.0)
        elif name == "rotate" and len(v) in (1, 3):
            r = math.radians(v[0]); co, si = math.cos(r), math.sin(r)
            cx, cy = (v[1], v[2]) if len(v) == 3 else (0.0, 0.0)
            step = (co, si, -si, co, cx - co * cx + si * cy, cy - si * cx - co * cy)
        elif name == "matrix" and len(v) == 6:
            step = tuple(v)
        else:
            return None
        out = _compose(out, step)
    a, b, c, d = out[:4]
    det = a * d - b * c
    if det <= 0 or abs(a * c + b * d) > 1e-6 * max(1.0, abs(det)) or abs((a * a + b * b) - (c * c + d * d)) > 1e-6 * max(1.0, abs(det)):
        return None  # mirrored, skewed or stretched off its axes: a turned text's extent is unknown
    return out if not any(math.isnan(x) for x in out) else None


def _box(m: Affine, x: float, y: float, w: float, h: float) -> list[float]:
    """The upright box holding the rectangle (x, y, w, h) after ``m``."""
    a, b, c, d, e, f = m
    xs = [a * px + c * py + e for px, py in ((x, y), (x + w, y), (x, y + h), (x + w, y + h))]
    ys = [b * px + d * py + f for px, py in ((x, y), (x + w, y), (x, y + h), (x + w, y + h))]
    return [min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)]


def text_width(text: str, size: float, font: str | None) -> float:
    try:
        from PIL import ImageFont  # noqa: PLC0415 - optional: python.gfx carries Pillow
        if font and Path(font).is_file():
            return float(ImageFont.truetype(font, max(1, int(round(size)))).getlength(text))
    except Exception:  # noqa: BLE001 - no Pillow or no font: the plain estimate below
        pass
    return 0.6 * size * len(text)


def _style(el: ET.Element) -> dict[str, str]:
    found = {k: v for k, v in el.attrib.items()}
    for part in (el.get("style") or "").split(";"):
        key, _, value = part.partition(":")
        if key.strip():
            found[key.strip()] = value.strip()
    return found


def svg_trace(path: str, font: str | None, background: str) -> dict[str, Any]:
    """An SVG frame as a ``render.layout.v1`` trace: its ``rect`` boxes and its ``text`` with each run's extent.
    Groups' translate, scale, rotate and opacity are applied (a turned text is measured by the upright box holding
    it); a skewed or mirrored element is named in the trace's ``unread``."""
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as error:
        raise MeasureFailure(f"BAD_INPUT {path} is not readable SVG: {error}") from None
    view = [_num(v) for v in (root.get("viewBox") or "").replace(",", " ").split()]
    width = _num(root.get("width"), view[2] if len(view) == 4 else 0.0)
    height = _num(root.get("height"), view[3] if len(view) == 4 else 0.0)
    if width <= 0 or height <= 0:
        raise MeasureFailure("BAD_INPUT the SVG names no width and height (or viewBox)")
    elements, unread, blind_text = [], [], []

    def walk(el: ET.Element, at: tuple[float, float, float, float], opacity: float, fill: str | None,
             font_size: Any, blind: bool) -> None:
        tag = el.tag.rsplit("}", 1)[-1]
        st = _style(el)
        transform = st.get("transform", "")
        if transform:
            own = svg_affine(transform)
            if own is None:
                unread.append(f"{tag}#{el.get('id') or '?'}: transform {transform[:40]}")
                blind = True
            else:
                at = _compose(at, own)
        scale = math.sqrt(abs(at[0] * at[3] - at[1] * at[2]))
        opacity *= _num(st.get("opacity"), 1.0)
        fill = st.get("fill", fill)
        font_size = st.get("font-size", font_size)
        if st.get("display") == "none" or st.get("visibility") == "hidden":
            opacity = 0.0
        if tag == "rect":
            elements.append({"id": el.get("id"), "kind": "box",
                             "box": _box(at, _num(st.get("x")), _num(st.get("y")), _num(st.get("width")),
                                         _num(st.get("height"))),
                             "color": fill or "#000000", "opacity": opacity * _num(st.get("fill-opacity"), 1.0)})
        elif tag == "text":
            text = "".join(el.itertext()).strip()
            size = 16.0 if font_size is None else css_px(font_size)
            if size is None:
                unread.append(f"text#{el.get('id') or '?'}: font-size {str(font_size)[:20]}")
                size = 16.0
            if (blind or css_px(font_size if font_size is not None else 16) is None) and text and opacity > 0:
                blind_text.append(text[:40])
            x, y = _num(st.get("x")), _num(st.get("y"))
            w = text_width(text, size, font)
            anchor = st.get("text-anchor", "start")
            x0 = x - w / 2 if anchor == "middle" else x - w if anchor == "end" else x
            elements.append({"id": el.get("id"), "kind": "text", "text": text, "font_px": size * scale,
                             "ink": _box(at, x0, y - 0.8 * size, w, size), "color": fill or "#000000",
                             "opacity": opacity * _num(st.get("fill-opacity"), 1.0)})
            return
        for child in el:
            walk(child, at, opacity, fill, font_size, blind)

    walk(root, IDENTITY, 1.0, None, None, False)
    return {"schema": "render.layout.v1", "frames": [{"t": 0, "width": width, "height": height,
                                                      "background": background, "elements": elements}],
            "unread": unread, "unread_text": blind_text}


def _inter(a: Sequence[float], b: Sequence[float]) -> float:
    w = min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0])
    h = min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1])
    return w * h if w > 0 and h > 0 else 0.0


def _outside(inner: Sequence[float], outer: Sequence[float]) -> float:
    """How many pixels ``inner`` reaches past ``outer`` on its worst side."""
    return max(0.0, outer[0] - inner[0], outer[1] - inner[1], inner[0] + inner[2] - outer[0] - outer[2],
               inner[1] + inner[3] - outer[1] - outer[3])


# Fractions of a vertical frame a platform's own interface covers: (top, bottom, left, right), from the one table
# beside this file (safe_zones.json: each platform's source page, the day it was read and how), which video.reframe
# and a captions composition read too.
def _safe_zones() -> dict[str, tuple[float, float, float, float]]:
    table = json.loads((Path(__file__).resolve().parent / "safe_zones.json").read_text())["zones"]
    return {name: (z["top"], z["bottom"], z["left"], z["right"]) for name, z in table.items()}


SAFE_ZONES = _safe_zones()


def layout_checks(trace: Mapping[str, Any], th: Mapping[str, Any], expect: Sequence[str]) -> tuple[list, dict, list]:
    frames = trace.get("frames") if isinstance(trace, Mapping) else None
    if not isinstance(frames, list) or not frames:
        raise MeasureFailure("BAD_INPUT a layout trace lists frames")
    texts, problems = [], {"overflow": [], "overlap": [], "safe": [], "small": [], "contrast": []}
    hidden: dict[str, dict] = {}
    min_ratio, small_font, events = math.inf, math.inf, []
    for fi, frame in enumerate(frames):
        w, h = float(frame.get("width") or 0), float(frame.get("height") or 0)
        if w <= 0 or h <= 0:
            raise MeasureFailure(f"BAD_INPUT frame {fi} names no width and height")
        t = float(frame.get("t") or 0)
        bg = colour(frame.get("background") or th["background"]) or (1.0, 1.0, 1.0, 1.0)
        bg_rgb = over(bg, (1.0, 1.0, 1.0))
        margin = th["safe_margin"]
        zone = SAFE_ZONES.get(th.get("safe_zone") or "")
        if zone and not frame.get("safe"):
            top, bottom, left, right = zone
            safe = [w * left, h * top, w * (1 - left - right), h * (1 - top - bottom)]
        else:
            safe = frame.get("safe") or [w * margin, h * margin, w * (1 - 2 * margin), h * (1 - 2 * margin)]
        els = [e for e in frame.get("elements") or [] if isinstance(e, Mapping)]
        boxes = [e for e in els if e.get("kind") != "text" and isinstance(e.get("box"), list)]
        written = [e for e in els if e.get("kind") == "text" and isinstance(e.get("text"), str) and e["text"].strip()]
        shown = [e for e in written if float(e.get("opacity", 1.0)) > 0]   # opacity 0 is not drawn: a fly-in waits
        for e in written:                                                     # off frame; it counts once it shows
            if float(e.get("opacity", 1.0)) <= 0:
                hidden.setdefault(e["text"], {"t0": t, "t1": t, "frame": fi, "id": e.get("id"), "text": e["text"][:60]})
        for e in shown:
            ink = [float(v) for v in (e.get("ink") or e.get("box"))]
            texts.append(e["text"])
            where = {"t0": t, "t1": t, "frame": fi, "id": e.get("id"), "text": e["text"][:60]}
            container = e.get("box") if e.get("ink") and e.get("box") else None
            past = max(_outside(ink, [0, 0, w, h]), _outside(ink, container) if container else 0.0)
            if past > th["overflow_px"]:
                problems["overflow"].append({**where, "px": round(past, 1)})
            if _outside(ink, safe) > 0:
                problems["safe"].append(where)
            size = float(e.get("font_px") or ink[3])
            small_font = min(small_font, size)
            if size < th["min_font_px"]:
                problems["small"].append({**where, "font_px": size})
            under = bg_rgb
            cx, cy = ink[0] + ink[2] / 2, ink[1] + ink[3] / 2
            for b in boxes:   # in drawing order: the last box under the text's centre is what it sits on
                bx = [float(v) for v in b["box"]]
                if bx[0] <= cx <= bx[0] + bx[2] and bx[1] <= cy <= bx[1] + bx[3]:
                    c = colour(b.get("color"))
                    if c is not None:
                        under = over((c[0], c[1], c[2], c[3] * float(b.get("opacity", 1.0))), under)
            if e.get("background"):
                c = colour(e["background"])
                if c is not None:
                    under = over(c, under)
            fg = colour(e.get("color")) or (0.0, 0.0, 0.0, 1.0)
            seen = over((fg[0], fg[1], fg[2], fg[3] * float(e.get("opacity", 1.0))), under)
            ratio = contrast(seen, under)
            need = th["min_contrast_large"] if size >= th["large_px"] else th["min_contrast"]
            min_ratio = min(min_ratio, ratio)
            if ratio < need:
                problems["contrast"].append({**where, "ratio": round(ratio, 3), "need": need})
        for i, a in enumerate(shown):
            for b in shown[i + 1:]:
                area = _inter([float(v) for v in (a.get("ink") or a["box"])], [float(v) for v in (b.get("ink") or b["box"])])
                if area > th["max_overlap_px2"]:
                    problems["overlap"].append({"t0": t, "t1": t, "frame": fi, "a": a.get("id") or a["text"][:30],
                                                "b": b.get("id") or b["text"][:30], "px2": round(area, 1)})
    for text, where in hidden.items():   # a text that never shows in any frame is unreadable: contrast 1
        if text not in texts:
            texts.append(text)
            min_ratio = min(min_ratio, 1.0)
            problems["contrast"].append({**where, "ratio": 1.0, "need": th["min_contrast"]})
    checks, quality = [], {}
    checks.append(rr.check("L00_text_present", "blocker", "pass" if texts else "fail", len(texts), ">= 1", tool=TOOL,
                           reason=None if texts else "no text is drawn: an empty frame lays nothing out"))
    if expect:
        joined = " \n ".join(texts).casefold()
        missing = [x for x in expect if x.casefold() not in joined]
        checks.append(rr.check("L01_expected_text", "blocker", "pass" if not missing else "fail", missing or len(expect),
                               "all present", tool=TOOL, reason=f"missing: {missing[0]!r}" if missing else None))
    else:
        checks.append(rr.check("L01_expected_text", "blocker", "not_applicable", None, "all present", tool=TOOL,
                               reason="the call lists no expected text"))
    for cid, key, limit in (("L02_overflow", "overflow", 0), ("L03_overlap", "overlap", 0),
                            ("L04_safe_area", "safe", 0), ("L05_small_text", "small", 0)):
        rows = problems[key]
        checks.append(rr.check(cid, "blocker", "pass" if not rows else "fail", len(rows), limit, tool=TOOL,
                               where=rows[:20]))
    if texts:
        rows = problems["contrast"]
        checks.append(rr.check("L06_contrast", "blocker", "pass" if not rows else "fail", round(min_ratio, 3),
                               th["min_contrast"], tool=TOOL, where=rows[:20]))
        quality["L06_contrast"] = min(1.0, min_ratio / 7.0)
        quality["L05_small_text"] = min(1.0, small_font / (1.5 * th["min_font_px"]))
    else:
        checks.append(rr.check("L06_contrast", "blocker", "not_applicable", None, th["min_contrast"], tool=TOOL,
                               reason="no text to read"))
    for key, rows in problems.items():
        for row in rows[:50]:
            events.append(rr.event(row["t0"], f"layout.{key}", row.get("id") or row.get("a"), row, frame=row.get("frame")))
    return checks, quality, events


def measure_layout(p: Mapping[str, Any], tools: Mapping[str, str]) -> tuple[list, dict, dict, dict, list]:
    name = p["layout"]
    background = str(p.get("background") or "ffffff")
    if re.fullmatch(r"[0-9a-fA-F]{3}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8}", background):
        background = "#" + background
    if name.lower().endswith(RASTER_SUFFIXES):   # a finished picture: its pixels are read, not its layout
        from PIL import Image  # noqa: PLC0415
        with Image.open(name) as picture:
            height = float(picture.size[1])
        th = {"min_letter_px": float(p.get("min_letter_px") or max(10.0, round(0.014 * height, 2))),
              "min_contrast_large": float(p.get("min_contrast") or 3.0)}
        expect = [str(x) for x in p.get("expect") or []]
        checks, quality, extra = raster_checks(name, expect, th, tools.get("tesseract") or shutil.which("tesseract"))
        return checks, quality, th, extra, []
    if name.lower().endswith(MOVING_SUFFIXES):   # a credits roll or card sequence: names read back from its frames
        expect = [str(x) for x in p.get("expect") or []]
        return credits_checks(name, expect, p, tools)
    if name.lower().endswith(".svg"):
        trace = svg_trace(name, tools.get("caption-font"), background)
    else:
        trace = _json(name)
        if not isinstance(trace, Mapping) or trace.get("schema") not in ("render.layout.v1", TRACE_SCHEMA):
            raise MeasureFailure(f"BAD_INPUT layout is an .svg frame, a render.layout.v1 trace or a {TRACE_SCHEMA} trace")
        if trace.get("schema") == TRACE_SCHEMA:   # a render's object log: its frames carry their size from the top
            trace = {**trace, "frames": [{"width": trace.get("width"), "height": trace.get("height"), **f,
                                          "elements": [e for e in f.get("elements") or [] if not e.get("culled")]}
                                         for f in trace["frames"] if isinstance(f, Mapping)]}
    first = (trace.get("frames") or [{}])[0] if isinstance(trace.get("frames"), list) else {}
    height = float(first.get("height") or 1080) if isinstance(first, Mapping) else 1080.0
    th = {"min_font_px": float(p.get("min_font_px") or max(12.0, round(0.02 * height, 2))),
          "min_contrast": float(p.get("min_contrast") or 4.5), "min_contrast_large": 3.0, "large_px": 24.0,
          "safe_margin": float(p.get("safe_margin") if p.get("safe_margin") is not None else 0.05),
          "max_overlap_px2": float(p.get("max_overlap_px2") or 0.0), "overflow_px": 0.5, "background": background}
    if p.get("safe_zone"):
        if p["safe_zone"] not in SAFE_ZONES:
            raise MeasureFailure(f"BAD_INPUT safe_zone is one of {', '.join(sorted(SAFE_ZONES))}")
        th["safe_zone"] = str(p["safe_zone"])
    checks, quality, events = layout_checks(trace, th, [str(x) for x in p.get("expect") or []])
    unread = list(trace.get("unread") or [])
    if unread:   # what was not read was not judged: text there fails the frame, a box there is a warning
        hidden = list(trace.get("unread_text") or [])
        checks.append(rr.check("L07_unread", "blocker" if hidden else "warning", "fail", len(unread), 0, tool=TOOL,
                               reason=(f"text {hidden[0]!r} was not measured: " if hidden else "not measured: ") + unread[0]))
    return checks, quality, th, {"layout": {"frames": len(trace["frames"]), "unread": trace.get("unread", [])}}, events



# -- measure.layout on a finished picture -------------------------------------------------------------------------------

#: How a finished picture is read, and the honest limits of that reading. The reader may remove what defeats Tesseract
#: but not a person (letters over stripes, rings or a rainbow; letters turned up to 40 degrees; shaded 3D letters; one
#: colour among many), never what defeats a person: every word it finds is then measured on the picture itself, for
#: letter height and for contrast between the letters and the pixels just around them. A word read only by the reader's
#: help still fails P02 or P03 when it is too small or too faint for a person.
RASTER_SUFFIXES = (".png", ".jpg", ".jpeg")
RASTER_MATCH = 0.75          # the share of an expected text's letters Tesseract must give back, in order
RASTER_TURNS = (-40, -30, -20, -10, 10, 20, 30, 40)
RASTER_TOOL = "tesseract+numpy"


def _luminance(rgb):
    import numpy as np  # noqa: PLC0415 - python.gfx carries numpy
    c = np.asarray(rgb, np.float32) / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return c[..., 0] * 0.2126 + c[..., 1] * 0.7152 + c[..., 2] * 0.0722


def _letters(text: str) -> str:
    return "".join(ch for ch in text.upper() if ch.isalnum())


def _match(got: str, want: str) -> float:
    import difflib  # noqa: PLC0415
    g, w = _letters(got), _letters(want)
    if not w:
        return 0.0
    if w in g:
        return 1.0
    return max((difflib.SequenceMatcher(None, g[i:i + len(w)], w).ratio()
                for i in range(max(1, len(g) - len(w) + 1))), default=0.0)


def _tesseract_words(gray, program: str, psm: str) -> list[dict[str, Any]]:
    """Tesseract's words on one grey picture (a numpy uint8 array): text, box and confidence."""
    import tempfile  # noqa: PLC0415
    from PIL import Image  # noqa: PLC0415
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / "v.png"
        Image.fromarray(gray).save(f)
        done = subprocess.run([program, str(f), "stdout", "--psm", psm, "tsv"], stdin=subprocess.DEVNULL,
                              capture_output=True, text=True, check=False, timeout=120)
    rows = []
    for line in done.stdout.splitlines()[1:]:
        cells = line.split("\t")
        if len(cells) == 12 and cells[11].strip():
            rows.append({"text": cells[11].strip(), "conf": float(cells[10]),
                         "box": [int(cells[6]), int(cells[7]), int(cells[8]), int(cells[9])]})
    return rows


def _raster_views(rgb):
    """The ways a picture is shown to Tesseract, each a grey picture with dark letters on light, plus a mask of the
    pixels it calls ink: the picture's own luma both ways, a local-contrast threshold (shaded or extruded letters) both
    ways, and each of the picture's main colours alone (letters over a busy ground)."""
    import numpy as np  # noqa: PLC0415
    from PIL import Image, ImageFilter  # noqa: PLC0415
    a = np.asarray(rgb, np.float32)
    luma = a @ np.array([0.299, 0.587, 0.114], np.float32)
    lo, hi = np.percentile(luma, (1, 99))
    stretched = np.clip((luma - lo) / max(hi - lo, 1.0) * 255, 0, 255).astype(np.uint8)
    views = [("luma", stretched), ("luma inverted", 255 - stretched)]
    local = np.asarray(Image.fromarray(stretched).filter(ImageFilter.BoxBlur(15)), np.float32)
    lift = stretched.astype(np.float32) - local
    views += [("local light", np.where(lift > 18, 0, 255).astype(np.uint8)),
              ("local dark", np.where(lift < -18, 0, 255).astype(np.uint8))]
    small = np.asarray(rgb.resize((128, 128), Image.BOX), np.float32).reshape(-1, 3)
    bins = (small // 43).astype(int) @ np.array([36, 6, 1])   # 6 levels a channel: 216 colour bins
    share = np.bincount(bins, minlength=216) / len(bins)
    for b in np.argsort(-share)[:12]:   # each bin of 0.2 % to 45 % of the picture: a colour letters may be set in
        if not 0.002 < share[b] < 0.45:
            continue
        c = small[bins == b].mean(0)
        m = np.sqrt(((a - c) ** 2).sum(-1)) < 60
        if 0.002 < m.mean() < 0.45:
            views.append(("colour #%02x%02x%02x" % tuple(int(x) for x in c), np.where(m, 0, 255).astype(np.uint8)))
    return views


def _otsu(values) -> float:
    import numpy as np  # noqa: PLC0415
    v = np.asarray(values, np.float64).ravel()
    hist, edges = np.histogram(v, 64)
    p = hist / max(hist.sum(), 1); mids = (edges[:-1] + edges[1:]) / 2
    w = np.cumsum(p); mu = np.cumsum(p * mids); total = mu[-1]
    between = (total * w - mu) ** 2 / np.maximum(w * (1 - w), 1e-12)
    return float(mids[int(between[:-1].argmax())])


def _ink_contrast(lum, ink, box) -> float | None:
    """WCAG contrast between a word's letter cores and the ground 3 to 6 px outside its strokes, inside the word's
    box: the median over those ground pixels of each one's ratio to the letters, so a two-tone ground (rings,
    stripes) counts both tones, an outlined or haloed letter counts its outline, and the anti-aliased edge between
    letter and ground counts for neither. Tesseract reads light letters on a dark ground from the plain view, where
    ``ink`` is then the ground and nothing lies past its edge: the box's own two tones say which are the letters."""
    if ink is not None:
        seen = _tone_contrast(lum, ink, box)
        if seen is not None:
            return seen
    return _tone_contrast(lum, None, box)


def _tone_contrast(lum, ink, box) -> float | None:
    """``_ink_contrast`` for one reading of which pixels are letters: the view's ``ink``, or with None the darker or
    lighter part of the box, whichever is smaller. None when the letters or the ground past them are too few to read."""
    import numpy as np  # noqa: PLC0415
    from PIL import Image, ImageFilter  # noqa: PLC0415
    x, y, w, h = box
    pad = max(6, h // 4)
    sl = (slice(max(0, y - pad), y + h + pad), slice(max(0, x - pad), x + w + pad))
    if ink is None:   # also an edge view, which marks letter outlines, not letters
        part = lum[sl]
        cut = _otsu(part)
        k = part < cut
        k = k if k.mean() <= 0.5 else ~k
    else:
        k = ink[sl]
    mask = Image.fromarray(k.astype(np.uint8) * 255)
    core = np.asarray(mask.filter(ImageFilter.MinFilter(3))) > 0
    core = core if core.sum() >= 8 else k
    ring = (np.asarray(mask.filter(ImageFilter.MaxFilter(13))) > 0) & ~(np.asarray(mask.filter(ImageFilter.MaxFilter(7))) > 0)
    if core.sum() < 8 or ring.sum() < 8:
        return None
    a, g = float(np.median(lum[sl][core])), lum[sl][ring]
    return round(float(np.median((np.maximum(a, g) + 0.05) / (np.minimum(a, g) + 0.05))), 2)


def read_raster(path: str, expect: Sequence[str], program: str | None) -> dict[str, Any]:
    """Each expected text looked for in a finished picture: where it was read (``via``), its letter height in px on the
    picture's own scale and the contrast of its ink against its edge. Views run plainest first, then turned."""
    from PIL import Image  # noqa: PLC0415
    rgb = Image.open(path).convert("RGB")
    width, height = rgb.size
    scale = 1.0
    if height < 1000:   # Tesseract wants letters over about 20 px; a small picture is read at twice its size
        scale = 2.0
        rgb = rgb.resize((width * 2, height * 2), Image.LANCZOS)
    found: dict[str, dict[str, Any]] = {}
    best = {t: 0.0 for t in expect}
    views = _raster_views(rgb)
    lum = _luminance(rgb)

    def look(name, gray, turn, base_lum):
        open_ = [t for t in expect if t not in found]
        for psm in ("11", "6"):
            if not open_:
                return
            words = _tesseract_words(gray, program, psm)
            text = " ".join(w["text"] for w in words)
            for t in open_:
                score = _match(text, t)
                best[t] = max(best[t], score)
                if score < RASTER_MATCH:
                    continue
                parts = {_letters(p) for p in t.split() if _letters(p)}
                hit = [w for w in words if len(_letters(w["text"])) >= 3 and any(
                    _match(w["text"], p) >= RASTER_MATCH or _letters(w["text"]) in p for p in parts)]
                hit = hit or [max(words, key=lambda w: w["box"][3])]
                ink = gray < 128 if not name.startswith("local") else None
                tall = max(w["box"][3] for w in hit)
                cons = [c for c in (_ink_contrast(base_lum, ink, w["box"]) for w in hit) if c is not None]
                found[t] = {"via": name + ("" if not turn else f", turned {turn}"), "match": round(score, 2),
                            "letter_px": round(tall / scale, 1), "contrast": min(cons) if cons else None}
            open_ = [t for t in expect if t not in found]

    for name, gray in views:
        look(name, gray, 0, lum)
        if len(found) == len(expect):
            break
    for turn in RASTER_TURNS:
        if len(found) == len(expect):
            break
        turned = rgb.rotate(turn, expand=True, fillcolor=(255, 255, 255))
        tl = _luminance(turned)
        for name, gray in _raster_views(turned)[:4]:
            look(name, gray, turn, tl)
            if len(found) == len(expect):
                break
    return {"width": width, "height": height, "found": found,
            "missing": {t: round(best[t], 2) for t in expect if t not in found}}


def contrast_check(found: Mapping[str, Mapping[str, Any]], limit: float) -> dict[str, Any]:
    """``P03_contrast`` over the texts that were read. A text whose contrast could not be read is named as not
    measured, never given a number: it still does not pass, and a person judges it on the picture."""
    if not found:
        return rr.check("P03_contrast", "blocker", "not_applicable", None, limit, tool=RASTER_TOOL,
                        reason="no expected text was read")
    unread = [t for t, f in found.items() if f["contrast"] is None]
    read = {t: f["contrast"] for t, f in found.items() if f["contrast"] is not None}
    faint = {t: v for t, v in read.items() if v < limit}
    unmeasured = ("contrast not measured, judge by eye: " + ", ".join(repr(t) for t in unread)) if unread else ""
    if unread and not faint:
        return rr.not_measured("P03_contrast", "blocker", limit, tool=RASTER_TOOL, reason=unmeasured
                               + (f"; the others pass, the lowest at {min(read.values())}" if read else ""))
    reason = "ink too close to its edge: " + ", ".join(f"{t!r} {v}" for t, v in faint.items()) if faint else None
    return rr.check("P03_contrast", "blocker", "fail" if faint else "pass", min(read.values()), limit, tool=RASTER_TOOL,
                    reason=f"{reason}; {unmeasured}" if reason and unmeasured else reason)


def raster_checks(path: str, expect: Sequence[str], th: Mapping[str, Any], program: str | None) -> tuple[list, dict, dict]:
    """``measure.layout`` on a finished picture: P01 every expected text read, P02 its letters tall enough, P03 its
    ink against its edge at the contrast a person needs. Without Tesseract every lane is ``not_measured``."""
    if not expect:
        raise MeasureFailure("BAD_INPUT a picture is measured for the texts it promises: params.expect names them")
    if program is None:
        why = "tesseract is not in this image"
        return [rr.not_measured(i, "blocker", None, tool=RASTER_TOOL, reason=why) for i in ("P01_read", "P02_letter_px", "P03_contrast")], {}, {}
    seen = read_raster(path, expect, program)
    found, missing = seen["found"], seen["missing"]
    small = {t: f["letter_px"] for t, f in found.items() if f["letter_px"] < th["min_letter_px"]}
    checks = [
        rr.check("P01_read", "blocker", "fail" if missing else "pass", len(found), len(expect), tool=RASTER_TOOL,
                 reason=("not read: " + ", ".join(f"{t!r} (best {s})" for t, s in missing.items())) if missing else None),
        rr.check("P02_letter_px", "blocker", "fail" if small else "pass",
                 min((f["letter_px"] for f in found.values()), default=None), th["min_letter_px"], tool=RASTER_TOOL,
                 reason=("letters too small: " + ", ".join(f"{t!r} {v} px" for t, v in small.items())) if small else None),
        contrast_check(found, th["min_contrast_large"]),
    ]
    quality = {"read": round(len(found) / len(expect), 3)}
    return checks, quality, {"raster": seen}


# -- measure.layout on a moving picture: names read back from frames ----------------------------------------------------

#: A credits roll, a title sequence or any card sequence is read frame by frame with the same reader as a finished
#: picture, and every name the list promises must come back exactly: the same words, in the same order, letter for
#: letter (case and punctuation aside). A near miss ("Jon Smith" for "John Smith") is a misspelt card, not a pass.
MOVING_SUFFIXES = (".mp4", ".mov", ".webm", ".mkv")
CREDITS_MAX_FRAMES = 600     # frames read at most; a longer piece is sampled more sparsely, and the rate is reported
CREDITS_SAME_FRAME = 1.5     # mean grey difference under which a sampled frame repeats the last one read
CREDITS_NEAR = 0.6           # a read line this close to a listed name (but not equal) is reported as a near miss


def _tokens(text: str) -> list[str]:
    return [t for t in (_letters(w) for w in text.split()) if t]


def _seq_at(hay: list[str], needle: list[str]) -> int:
    """Where ``needle`` stands as consecutive whole words in ``hay``, or -1: "ANN" is not found inside "ANNA"."""
    n = len(needle)
    for i in range(len(hay) - n + 1):
        if hay[i:i + n] == needle:
            return i
    return -1


def _sample_frames(path: str, ffmpeg: str, ffprobe: str | None, fps: float, tmp: Path) -> tuple[list[tuple[float, Path]], float]:
    """Frames of a video as PNG files at ``fps`` (lowered so no more than CREDITS_MAX_FRAMES are read), with times."""
    seconds = None
    if ffprobe:
        got = subprocess.run([ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", path],
                             capture_output=True, text=True, check=False, timeout=60, stdin=subprocess.DEVNULL)
        try:
            seconds = float(got.stdout.strip())
        except ValueError:
            seconds = None
    if seconds and seconds * fps > CREDITS_MAX_FRAMES:
        fps = CREDITS_MAX_FRAMES / seconds
    done = subprocess.run([ffmpeg, "-v", "error", "-nostdin", "-i", path, "-vf", f"fps={fps:.6f}",
                           "-frames:v", str(CREDITS_MAX_FRAMES), str(tmp / "f%05d.png")],
                          capture_output=True, text=True, check=False, timeout=540)
    files = sorted(tmp.glob("f*.png"))
    if done.returncode != 0 or not files:
        raise MeasureFailure(f"BAD_INPUT ffmpeg could not read frames from {path}: {done.stderr.strip()[-200:]}")
    return [((i + 0.5) / fps, f) for i, f in enumerate(files)], fps


def read_credits(path: str, names: Sequence[str], program: str, ffmpeg: str, ffprobe: str | None,
                 fps: float) -> dict[str, Any]:
    """Each listed name looked for, as whole words, in a video's sampled frames: when it was first read, the best
    sighting's letter height (px on the video's own scale) and its ink contrast, plus near misses and unlisted lines."""
    import tempfile  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415
    from PIL import Image  # noqa: PLC0415
    want = {n: _tokens(n) for n in names}
    found: dict[str, dict[str, Any]] = {}
    near: dict[str, dict[str, Any]] = {}
    lines_seen: set[str] = set()
    read_frames = 0
    with tempfile.TemporaryDirectory() as tmpdir:
        frames, used_fps = _sample_frames(path, ffmpeg, ffprobe, fps, Path(tmpdir))
        last = None
        width = height = 0
        for t, f in frames:
            rgb = Image.open(f).convert("RGB")
            width, height = rgb.size
            grey = np.asarray(rgb.convert("L").resize((160, 90)), np.float32)
            if last is not None and float(np.abs(grey - last).mean()) < CREDITS_SAME_FRAME:
                continue
            last = grey
            read_frames += 1
            scale = 2.0 if height < 1000 else 1.0
            big = rgb.resize((width * 2, height * 2), Image.LANCZOS) if scale == 2.0 else rgb
            lum = _luminance(big)
            for view, gray in _raster_views(big)[:4]:   # luma both ways, local light and dark: card type, not decor
                open_ = [n for n in names if n not in found]
                if not open_:
                    break
                words = _tesseract_words(gray, program, "11")
                toks = [_letters(w["text"]) for w in words]
                keep = [(w, k) for w, k in zip(words, toks) if k]
                hay = [k for _, k in keep]
                lines_seen.add(" ".join(hay))
                for n in open_:
                    at = _seq_at(hay, want[n]) if want[n] else -1
                    if at < 0:
                        score = _match(" ".join(hay), n)
                        if CREDITS_NEAR <= score and score > near.get(n, {}).get("match", 0):
                            near[n] = {"match": round(score, 2), "t": round(t, 2)}
                        continue
                    hit = [w for w, _ in keep[at:at + len(want[n])]]
                    ink = gray < 128 if not view.startswith("local") else None
                    cons = [c for c in (_ink_contrast(lum, ink, w["box"]) for w in hit) if c is not None]
                    found[n] = {"t": round(t, 2), "via": view, "letter_px": round(max(w["box"][3] for w in hit) / scale, 1),
                                "contrast": min(cons) if cons else None}
            if len(found) == len(names):
                break
    listed = {" ".join(v) for v in want.values()}
    unlisted = sorted(x for x in lines_seen if x and not any(l in x for l in listed))[:40]
    order = [n for n in sorted(found, key=lambda n: (found[n]["t"], names.index(n)))]
    return {"width": width, "height": height, "sample_fps": round(used_fps, 4), "frames_sampled": len(frames),
            "frames_read": read_frames, "found": found, "order": order,
            "missing": {n: near.get(n) for n in names if n not in found}, "unlisted_lines": unlisted}


def credits_checks(path: str, names: Sequence[str], p: Mapping[str, Any],
                   tools: Mapping[str, str]) -> tuple[list, dict, dict, dict, list]:
    """``measure.layout`` on a video: P01 every listed name read back exactly from some frame, P02 its letters tall
    enough, P03 its ink against its edge, P04 (warning) names first appear in the list's order."""
    if not names:
        raise MeasureFailure("BAD_INPUT a credits video is measured for the names it promises: params.expect names them")
    ffmpeg = tools.get("ffmpeg") or shutil.which("ffmpeg")
    if not ffmpeg:
        raise MeasureFailure("NOT_IN_IMAGE this engine has no ffmpeg")
    program = tools.get("tesseract") or shutil.which("tesseract")
    fps = float(p.get("sample_fps") or 2.0)
    if program is None:
        why = "tesseract is not in this image"
        return ([rr.not_measured(i, "blocker", None, tool=RASTER_TOOL, reason=why)
                 for i in ("P01_read", "P02_letter_px", "P03_contrast")], {}, {}, {}, [])
    seen = read_credits(path, names, program, ffmpeg, tools.get("ffprobe") or shutil.which("ffprobe"), fps)
    found, missing = seen["found"], seen["missing"]
    th = {"min_letter_px": float(p.get("min_letter_px") or max(10.0, round(0.014 * seen["height"], 2))),
          "min_contrast_large": float(p.get("min_contrast") or 3.0), "sample_fps": seen["sample_fps"]}
    small = {n: f["letter_px"] for n, f in found.items() if f["letter_px"] < th["min_letter_px"]}
    listed_order = [n for n in names if n in found]
    out_of_order = seen["order"] != listed_order
    def miss(n, m):
        return f"{n!r} (nearest read {m['match']} at {m['t']} s)" if m else f"{n!r} (nothing close)"
    checks = [
        rr.check("P01_read", "blocker", "fail" if missing else "pass", len(found), len(names), tool=RASTER_TOOL,
                 where=[{"t0": f["t"], "t1": f["t"]} for f in found.values()][:50],
                 reason=("not read back exactly: " + ", ".join(miss(n, m) for n, m in missing.items())) if missing else None),
        rr.check("P02_letter_px", "blocker", "fail" if small else "pass",
                 min((f["letter_px"] for f in found.values()), default=None), th["min_letter_px"], tool=RASTER_TOOL,
                 reason=("letters too small: " + ", ".join(f"{n!r} {v} px" for n, v in small.items())) if small else None),
        contrast_check(found, th["min_contrast_large"]),
        rr.check("P04_order", "warning", "fail" if out_of_order else "pass", len(listed_order), len(names), tool=RASTER_TOOL,
                 reason=("first seen in this order: " + " > ".join(seen["order"])) if out_of_order else None),
    ]
    quality = {"read": round(len(found) / len(names), 3)}
    return checks, quality, th, {"credits": seen}, []

# -- the runner --------------------------------------------------------------------------------------------------------

# -- measure.visual ----------------------------------------------------------------------------------------------------

#: The lanes ``measure.visual`` reads when ``lanes`` names none; ``flip`` runs only when asked and its package is in
#: the image (``flip_evaluator``, NVIDIA's FLIP, BSD-3-Clause), else it is ``not_measured``. ``lpips`` and ``dino`` run
#: only when asked, on learned models (``LEARNED``) the worker loads only then.
VISUAL_LANES = ("ssim", "psnr", "l2", "delta_e")
#: The learned lanes, read by ``tools["perceptual"]`` for every frame pair at once: LPIPS v0.1 (AlexNet, a distance)
#: and DINOv2 ViT-S/14 (a cosine similarity).
LEARNED = ("lpips", "dino")
VISUAL_ALL = (*VISUAL_LANES, "flip", *LEARNED)


def decode_rgb(path: str, ffmpeg: str, size: tuple[int, int], *, exact: bool = False) -> list[bytes]:
    """Every frame of a picture or video as RGB24 bytes of ``size``, in order (FFmpeg). ``exact`` scales by nearest
    neighbour, so an ID pass keeps its colours."""
    w, h = size
    flags = "neighbor" if exact else "area"
    try:
        done = subprocess.run([ffmpeg, "-v", "error", "-nostdin", "-i", path, "-vf", f"scale={w}:{h}:flags={flags},format=rgb24",
                               "-f", "rawvideo", "-"], capture_output=True, check=True, timeout=600)
    except (OSError, subprocess.SubprocessError) as error:
        raise MeasureFailure(f"BAD_INPUT {path} could not be decoded: {str(error)[:200]}") from None
    n = w * h * 3
    data = done.stdout
    return [data[i:i + n] for i in range(0, len(data) - n + 1, n)]


def frames_of(names: Sequence[str], ffmpeg: str, size: tuple[int, int], *, exact: bool = False) -> list[bytes]:
    """One video, or pictures in frame order, as RGB frames."""
    frames: list[bytes] = []
    for name in names:
        if not Path(name).is_file():
            raise MeasureFailure(f"BAD_INPUT {name} is not one of the call's inputs")
        frames.extend(decode_rgb(name, ffmpeg, size, exact=exact))
    return frames


def _luma(frame: bytes) -> list[float]:
    return [0.299 * frame[i] + 0.587 * frame[i + 1] + 0.114 * frame[i + 2] for i in range(0, len(frame), 3)]


def ssim(a: Sequence[float], b: Sequence[float], w: int, h: int, block: int = 8) -> float:
    """Mean SSIM of two luma planes (0 to 255) over non-overlapping ``block`` x ``block`` windows (Wang et al. 2004,
    C1 = (0.01 L)^2, C2 = (0.03 L)^2)."""
    c1, c2 = (0.01 * 255) ** 2, (0.03 * 255) ** 2
    values = []
    for y0 in range(0, h - block + 1, block):
        for x0 in range(0, w - block + 1, block):
            xs = [a[(y0 + y) * w + x0 + x] for y in range(block) for x in range(block)]
            ys = [b[(y0 + y) * w + x0 + x] for y in range(block) for x in range(block)]
            n = len(xs)
            mx, my = sum(xs) / n, sum(ys) / n
            vx = sum((v - mx) ** 2 for v in xs) / (n - 1)
            vy = sum((v - my) ** 2 for v in ys) / (n - 1)
            cov = sum((p - mx) * (q - my) for p, q in zip(xs, ys)) / (n - 1)
            values.append(((2 * mx * my + c1) * (2 * cov + c2)) / ((mx * mx + my * my + c1) * (vx + vy + c2)))
    return sum(values) / len(values) if values else 1.0


def _lab(r: int, g: int, b: int) -> tuple[float, float, float]:
    """sRGB (D65) to CIELAB."""
    def lin(c: float) -> float:
        c /= 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    rl, gl, bl = lin(r), lin(g), lin(b)
    x = (0.4124 * rl + 0.3576 * gl + 0.1805 * bl) / 0.95047
    y = 0.2126 * rl + 0.7152 * gl + 0.0722 * bl
    z = (0.0193 * rl + 0.1192 * gl + 0.9505 * bl) / 1.08883

    def f(t: float) -> float:
        return t ** (1 / 3) if t > 216 / 24389 else (24389 / 27 * t + 16) / 116
    fx, fy, fz = f(x), f(y), f(z)
    return 116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)


def delta_e(a: bytes, b: bytes) -> float:
    """Mean CIE76 colour difference of two RGB frames."""
    cache: dict[tuple[int, int, int], tuple[float, float, float]] = {}

    def lab(t: tuple[int, int, int]) -> tuple[float, float, float]:
        if t not in cache:
            cache[t] = _lab(*t)
        return cache[t]
    total, n = 0.0, 0
    for i in range(0, len(a), 3):
        p, q = (a[i], a[i + 1], a[i + 2]), (b[i], b[i + 1], b[i + 2])
        if p != q:
            l1, l2 = lab(p), lab(q)
            total += math.sqrt((l1[0] - l2[0]) ** 2 + (l1[1] - l2[1]) ** 2 + (l1[2] - l2[2]) ** 2)
        n += 1
    return total / n if n else 0.0


def pixel_diffs(a: bytes, b: bytes) -> list[int]:
    """Each pixel's largest channel difference, 0 to 255."""
    return [max(abs(a[i] - b[i]), abs(a[i + 1] - b[i + 1]), abs(a[i + 2] - b[i + 2])) for i in range(0, len(a), 3)]


def _id_of(frame: bytes, k: int) -> tuple[int, int, int]:
    return frame[3 * k], frame[3 * k + 1], frame[3 * k + 2]


def _near(c: tuple[int, int, int], targets: Sequence[tuple[int, int, int]], tol: int = 8) -> bool:
    return any(max(abs(c[0] - t[0]), abs(c[1] - t[1]), abs(c[2] - t[2])) <= tol for t in targets)


def _hex_rgb(raw: str) -> tuple[int, int, int]:
    text = raw.lstrip("#")
    if not re.fullmatch(r"[0-9a-fA-F]{6}", text):
        raise MeasureFailure(f"BAD_INPUT {raw!r} is not an RGB hex colour")
    return int(text[0:2], 16), int(text[2:4], 16), int(text[4:6], 16)


def flip_mean(a: bytes, b: bytes, w: int, h: int) -> float | None:
    """Mean FLIP of two LDR frames through ``flip_evaluator`` (NVIDIA FLIP, BSD-3-Clause); None when it is not in the
    image."""
    try:
        import flip_evaluator  # type: ignore
        import numpy  # type: ignore
    except ImportError:
        return None
    ref = numpy.frombuffer(a, dtype=numpy.uint8).reshape(h, w, 3).astype(numpy.float32) / 255.0
    test = numpy.frombuffer(b, dtype=numpy.uint8).reshape(h, w, 3).astype(numpy.float32) / 255.0
    _, mean, _ = flip_evaluator.evaluate(ref, test, "LDR")
    return float(mean)


def png_bytes(rgb: bytes, w: int, h: int) -> bytes:
    """An 8-bit RGB PNG (zlib), so a heatmap needs no imaging library."""
    import struct
    import zlib
    raw = b"".join(b"\x00" + rgb[y * w * 3:(y + 1) * w * 3] for y in range(h))

    def chunk(kind: bytes, body: bytes) -> bytes:
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body) & 0xFFFFFFFF)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


def heatmap(reference: bytes, diffs: Sequence[int], threshold: int, unexplained: Sequence[bool], w: int, h: int) -> bytes:
    """The reference in grey, changed pixels red, changed pixels no edited object explains magenta."""
    out = bytearray()
    for k, d in enumerate(diffs):
        grey = int(0.299 * reference[3 * k] + 0.587 * reference[3 * k + 1] + 0.114 * reference[3 * k + 2]) // 2
        if d > threshold:
            out += bytes((255, 0, 255)) if unexplained and unexplained[k] else bytes((255, 0, 0))
        else:
            out += bytes((grey, grey, grey))
    return png_bytes(bytes(out), w, h)


def visual_checks(candidate: Sequence[bytes], reference: Sequence[bytes], noise: Sequence[bytes] | None,
                  ids: Sequence[bytes] | None, edited: Sequence[tuple[int, int, int]], size: tuple[int, int],
                  th: Mapping[str, Any], lanes: Sequence[str], fps: float,
                  learned: Mapping[str, Sequence[float]] | None = None) -> tuple[list, dict, list, dict, bytes]:
    """The checks of ``measure.visual`` over decoded frames: ``(checks, quality, events, per_frame, heatmap png)``.
    ``learned`` holds the ``LEARNED`` lanes' per-frame readings, made beforehand by the models."""
    w, h = size
    tool = TOOL
    checks: list[dict] = []
    quality: dict[str, float] = {}
    events: list[dict] = []
    n = len(reference)
    counts = {"candidate": len(candidate), "reference": n, **({"noise": len(noise)} if noise is not None else {}),
              **({"ids": len(ids)} if ids is not None else {})}
    same_count = n > 0 and len(set(counts.values())) == 1
    checks.append(rr.check("V00_frames", "blocker", "pass" if same_count else "fail", counts, "equal", tool=tool,
                           reason=None if same_count else "every frame set has the reference's frame count"))
    if not same_count:
        return checks, quality, events, {}, png_bytes(bytes(3 * w * h), w, h)

    def blank(frame: bytes) -> bool:
        luma = _luma(frame)
        mean = sum(luma) / len(luma)
        return math.sqrt(sum((v - mean) ** 2 for v in luma) / len(luma)) < 2.0
    blanks = [k for k in range(n) if blank(candidate[k]) and not blank(reference[k])]
    checks.append(rr.check("V01_not_blank", "blocker", "fail" if blanks else "pass", len(blanks), 0, tool=tool,
                           where=[{"t0": k / fps, "t1": (k + 1) / fps, "frame": k} for k in blanks[:20]],
                           reason="a candidate frame is one flat colour where the reference has a picture" if blanks else None))
    # The noise floor: the same version rendered twice differs by this much; a change is a pixel above it.
    floor = 0
    if noise is not None:
        noisy = sorted(d for k in range(n) for d in pixel_diffs(reference[k], noise[k]))
        floor = noisy[min(len(noisy) - 1, int(0.999 * len(noisy)))] if noisy else 0
    threshold = max(int(th["pixel_threshold"]), int(math.ceil(floor * th["noise_margin"])))
    per_frame: dict[str, list] = {"changed_px": [], "unexplained_px": [], **{lane: [] for lane in lanes}}
    objects: dict[str, int] = {}
    worst, worst_k, worst_diffs, worst_unexplained = -1, 0, [], []
    for k in range(n):
        diffs = pixel_diffs(reference[k], candidate[k])
        changed = sum(1 for d in diffs if d > threshold)
        unexplained_flags: list[bool] = []
        if ids is not None:
            for j, d in enumerate(diffs):
                if d > threshold:
                    c = _id_of(ids[k], j)
                    key = "#%02x%02x%02x" % c
                    objects[key] = objects.get(key, 0) + 1
                    unexplained_flags.append(not _near(c, edited))
                else:
                    unexplained_flags.append(False)
        unexplained = sum(unexplained_flags)
        per_frame["changed_px"].append(changed)
        per_frame["unexplained_px"].append(unexplained if ids is not None else None)
        a_l, b_l = _luma(reference[k]), _luma(candidate[k])
        mse = sum((p - q) ** 2 for p, q in zip(reference[k], candidate[k])) / len(reference[k])
        for lane in lanes:
            if lane == "ssim":
                per_frame[lane].append(round(ssim(a_l, b_l, w, h), 5))
            elif lane == "psnr":
                per_frame[lane].append(99.0 if mse == 0 else round(10 * math.log10(255 ** 2 / mse), 3))
            elif lane == "l2":
                per_frame[lane].append(round(math.sqrt(mse) / 255, 6))
            elif lane == "delta_e":
                per_frame[lane].append(round(delta_e(reference[k], candidate[k]), 4))
            elif lane == "flip":
                value = flip_mean(reference[k], candidate[k], w, h)
                per_frame[lane].append(None if value is None else round(value, 5))
            elif lane in LEARNED:
                per_frame[lane].append(round(float((learned or {})[lane][k]), 5))
        score = unexplained if ids is not None else changed
        if score > worst:
            worst, worst_k, worst_diffs, worst_unexplained = score, k, diffs, unexplained_flags
        if changed:
            events.append(rr.event(k / fps, "visual.changed", None, {"changed_px": changed, "unexplained_px":
                                                                       unexplained if ids is not None else None}, frame=k))
    where_of = lambda ks: [{"t0": k / fps, "t1": (k + 1) / fps, "frame": k} for k in ks[:20]]   # noqa: E731
    total_px = w * h
    if th["expect"] == "same":
        # the null test: two renders that should be one picture differ nowhere above the noise floor
        bad = [k for k in range(n) if per_frame["changed_px"][k] / total_px > th["max_changed"]]
        top = max(per_frame["changed_px"]) / total_px
        checks.append(rr.check("V02_null_test", "blocker", "fail" if bad else "pass", round(top, 6), th["max_changed"],
                               tool=tool, where=where_of(bad),
                               reason="pixels changed above the noise floor where nothing was meant to" if bad else None))
    elif th["expect"] == "changed":
        top = max(per_frame["changed_px"]) / total_px
        moved = top > th["min_changed"]
        checks.append(rr.check("V03_changed", "blocker", "pass" if moved else "fail", round(top, 6), th["min_changed"],
                               tool=tool, reason=None if moved else "the candidate is the reference: nothing changed"))
    if ids is not None:
        bad = [k for k in range(n) if (per_frame["unexplained_px"][k] or 0) > th["max_unexplained_px"]]
        total = sum(per_frame["unexplained_px"])
        checks.append(rr.check("V04_unexplained_px", "blocker", "fail" if bad else "pass", total, th["max_unexplained_px"],
                               tool=tool, where=where_of(bad),
                               reason="pixels changed on objects no edit names" if bad else None))
    limits = {"ssim": ("min_ssim", "min"), "psnr": ("min_psnr", "min"), "l2": ("max_l2", "max"),
              "delta_e": ("max_delta_e", "max"), "flip": ("max_flip", "max"), "lpips": ("max_lpips", "max"),
              "dino": ("min_dino", "min")}
    for lane in lanes:
        values = per_frame[lane]
        key, side = limits[lane]
        if lane == "flip" and any(v is None for v in values):
            checks.append(rr.not_measured(f"V1_{lane}", "warning", th.get(key), tool="flip_evaluator",
                                          reason="NVIDIA FLIP (flip_evaluator, BSD-3-Clause) is not in this image"))
            continue
        worst_value = min(values) if side == "min" else max(values)
        limit = th.get(key)
        if limit is None:
            checks.append(rr.check(f"V1_{lane}", "warning", "not_applicable", worst_value, None, tool=tool,
                                   reason=f"a reading: no {key} was declared"))
            continue
        bad = [k for k, v in enumerate(values) if (v < limit if side == "min" else v > limit)]
        checks.append(rr.check(f"V1_{lane}", "warning", "fail" if bad else "pass", worst_value, limit, tool=tool,
                               where=where_of(bad)))
    if th["expect"] == "match":
        # likeness, for inverse rendering: structure (SSIM) times colour (CIE76), one 0..1 figure a frame
        ssims = per_frame.get("ssim") or [ssim(_luma(reference[k]), _luma(candidate[k]), w, h) for k in range(n)]
        des = per_frame.get("delta_e") or [delta_e(reference[k], candidate[k]) for k in range(n)]
        per_frame["match"] = [round(max(0.0, s) * max(0.0, 1.0 - d / MATCH_DE_SCALE), 5) for s, d in zip(ssims, des)]
        likeness = round(sum(per_frame["match"]) / n, 4)
        checks.append(rr.check("V05_match", "warning", "pass", likeness, None, tool=tool,
                               reason="likeness: mean over frames of SSIM times (1 - colour difference / "
                                      f"{MATCH_DE_SCALE:g})"))
        # The score is the likeness: the blockers pass or the score is 0, and every measured check carries it.
        quality.update({c["id"]: likeness for c in checks
                        if c.get("status") in ("pass", "fail") and c.get("value") != rr.NOT_MEASURED})
    picture = heatmap(reference[worst_k], worst_diffs, threshold, worst_unexplained, w, h)
    extra = {"frames": n, "size": [w, h], "noise_floor": floor, "pixel_threshold": threshold, "worst_frame": worst_k,
             "objects": dict(sorted(objects.items(), key=lambda kv: -kv[1])[:32]),
             "per_frame": {k: v for k, v in per_frame.items() if any(x is not None for x in v)}}
    return checks, quality, events, extra, picture


#: The defaults ``measure.visual`` reads its limits from; ``expect`` same holds two renders to one picture, ``changed``
#: wants an edit to show.
VISUAL_DEFAULTS = {"same": {"min_ssim": 0.99, "min_psnr": 35.0, "max_delta_e": 2.0}, "changed": {}, "match": {}}
#: ``expect match``: a mean CIE76 colour difference this large takes the likeness to 0.
MATCH_DE_SCALE = 30.0


def measure_visual(p: Mapping[str, Any], tools: Mapping[str, str]) -> tuple[list, dict, dict, dict, list]:
    ffmpeg = tools.get("ffmpeg")
    if not ffmpeg:
        raise MeasureFailure("NOT_IN_IMAGE this engine has no ffmpeg")
    size = (int(p.get("width") or 256), int(p.get("height") or 144))
    expect = p.get("expect") or "same"
    if expect not in VISUAL_DEFAULTS:
        raise MeasureFailure(f"BAD_INPUT expect is one of {', '.join(VISUAL_DEFAULTS)}")
    lanes = list(p.get("lanes") or VISUAL_LANES)
    if any(lane not in VISUAL_ALL for lane in lanes):
        raise MeasureFailure(f"BAD_INPUT lanes are some of {', '.join(VISUAL_ALL)}")
    th = {"expect": expect, "pixel_threshold": int(p.get("pixel_threshold", 10)),
          "noise_margin": float(p.get("noise_margin", 1.5)), "max_changed": float(p.get("max_changed", 0.0)),
          "min_changed": float(p.get("min_changed", 0.001)), "max_unexplained_px": int(p.get("max_unexplained_px", 0)),
          **VISUAL_DEFAULTS[expect]}
    for key in ("min_ssim", "min_psnr", "max_l2", "max_delta_e", "max_flip", "max_lpips", "min_dino"):
        if p.get(key) is not None:
            th[key] = float(p[key])
    models = tools.get("perceptual")
    if any(lane in LEARNED for lane in lanes) and models is None:
        raise MeasureFailure("NOT_IN_IMAGE this engine has no LPIPS or DINOv2 weights for measure.visual's lpips and dino lanes")
    candidate = frames_of(p["candidate"], ffmpeg, size)
    reference = frames_of(p["reference"], ffmpeg, size)
    noise = frames_of(p["noise"], ffmpeg, size) if p.get("noise") else None
    ids = frames_of(p["ids"], ffmpeg, size, exact=True) if p.get("ids") else None
    edited = [_hex_rgb(c) for c in p.get("edited") or []]
    fps = float(p.get("fps") or 24.0)
    learned = {}
    if len(candidate) == len(reference) and reference:
        learned = {lane: getattr(models, lane)(reference, candidate, size) for lane in LEARNED if lane in lanes}
    checks, quality, events, extra, picture = visual_checks(candidate, reference, noise, ids, edited, size, th, lanes, fps,
                                                            learned)
    OUT.mkdir(exist_ok=True)
    (OUT / "heatmap.png").write_bytes(picture)
    return checks, quality, {k: v for k, v in th.items()}, {"visual": extra}, events


#: The texts every frame is also compared with: a picture of nothing in particular is closer to one of these than
#: to the prompt. The last is the typographic probe, filled with the prompt.
TEXT_MATCH_FOILS = ("a blank image", "random noise", "an unrelated photograph", "a plain coloured background")
TEXT_MATCH_TYPO = 'the words "{prompt}" written as text'
TEXT_MATCH_MAX_FRAMES = 64
TEXT_MATCH_MAX_TEXTS = 16
TEXT_MATCH_MAX_CHARS = 300


def _flat(frame: bytes) -> bool:
    luma = _luma(frame)
    mean = sum(luma) / len(luma)
    return math.sqrt(sum((v - mean) ** 2 for v in luma) / len(luma)) < 2.0


def _softmax(xs: Sequence[float]) -> list[float]:
    top = max(xs)
    ex = [math.exp(x - top) for x in xs]
    total = sum(ex)
    return [e / total for e in ex]


def sample_evenly(frames: Sequence[bytes], count: int) -> list[int]:
    """At most ``count`` frame indexes, evenly spread, first and last included."""
    n = len(frames)
    if n <= count:
        return list(range(n))
    return sorted({round(k * (n - 1) / (count - 1)) for k in range(count)}) if count > 1 else [0]


def text_match_checks(frames: Sequence[bytes], prompt: str, negatives: Sequence[str], encoder: Any,
                      th: Mapping[str, Any], fps: float, picked: Sequence[int]) -> tuple[list, dict, list, dict]:
    """The checks of ``measure.text_match`` over decoded frames (already sampled; ``picked`` are their indexes in the
    candidate): ``(checks, quality, events, extra)``."""
    tool = f"{TOOL}; {encoder.model}"
    checks: list[dict] = []
    events: list[dict] = []
    n = len(frames)
    checks.append(rr.check("T00_frames", "blocker", "pass" if n else "fail", n, ">=1", tool=tool,
                           reason=None if n else "the candidate decoded to no frame"))
    if not n:
        return checks, {}, events, {}
    flats = [k for k in range(n) if _flat(frames[k])]
    checks.append(rr.check("T01_not_blank", "blocker", "fail" if flats else "pass", len(flats), 0, tool=tool,
                           where=[{"t0": picked[k] / fps, "t1": (picked[k] + 1) / fps, "frame": picked[k]}
                                  for k in flats[:20]],
                           reason="a frame is one flat colour" if flats else None))
    if flats:
        return checks, {}, events, {}
    texts = [prompt, *negatives, *TEXT_MATCH_FOILS, TEXT_MATCH_TYPO.format(prompt=prompt)]
    images = encoder.images(list(frames), th["size"])
    vectors = encoder.texts(texts)
    scale = float(encoder.scale)
    cosine, share, typo, best = [], [], [], []
    for image in images:
        sims = [sum(a * b for a, b in zip(image, v)) for v in vectors]
        probs = _softmax([scale * s for s in sims])
        cosine.append(round(sims[0], 4))
        share.append(round(probs[0], 4))
        typo.append(round(probs[-1], 4))
        best.append(texts[max(range(len(texts)), key=lambda j: probs[j])])
    typed = [k for k in range(n) if typo[k] > share[k]]
    caption = 2 * len(typed) > n and not th["allow_text"]
    checks.append(rr.check("T02_typography", "blocker", "fail" if caption else "pass", len(typed), f"<= {n // 2}",
                           tool=tool, where=[{"t0": picked[k] / fps, "t1": (picked[k] + 1) / fps, "frame": picked[k]}
                                             for k in typed[:20]],
                           reason=("most frames read as the prompt's words written out, not as what it describes"
                                   if caption else None)))
    match = round(sum(share) / n, 4)
    below = th["min_match"] is not None and match < th["min_match"]
    checks.append(rr.check("T03_match", "warning", "fail" if below else "pass", match, th["min_match"], tool=tool,
                           reason=f"the prompt's mean share {match} is under min_match" if below else None))
    events.append(rr.event(0, "measure.text_match", "T03_match", {"match": match, "frames": n}))
    quality = {c["id"]: match for c in checks}
    extra = {"model": encoder.model, "logit_scale": round(scale, 4), "texts": texts, "frames": list(picked),
             "per_frame": {"cosine": cosine, "share": share, "typography": typo, "nearest": best}, "match": match}
    return checks, quality, events, extra


def measure_text_match(p: Mapping[str, Any], tools: Mapping[str, Any]) -> tuple[list, dict, dict, dict, list]:
    encoder = tools.get("text_encoder")
    if encoder is None:
        raise MeasureFailure("NOT_IN_IMAGE this engine has no image-text model for measure.text_match")
    ffmpeg = tools.get("ffmpeg")
    if not ffmpeg:
        raise MeasureFailure("NOT_IN_IMAGE this engine has no ffmpeg")
    raw = p.get("prompt")
    prompt = str((raw[0] if len(raw) == 1 else "") if isinstance(raw, list) else raw or "").strip()
    negatives = [str(x).strip() for x in p.get("negatives") or []]
    if not prompt or len(prompt) > TEXT_MATCH_MAX_CHARS:
        raise MeasureFailure(f"BAD_INPUT prompt is the text to match, at most {TEXT_MATCH_MAX_CHARS} characters")
    if len(negatives) > TEXT_MATCH_MAX_TEXTS or any(not x or len(x) > TEXT_MATCH_MAX_CHARS for x in negatives):
        raise MeasureFailure(f"BAD_INPUT negatives lists at most {TEXT_MATCH_MAX_TEXTS} texts of at most "
                             f"{TEXT_MATCH_MAX_CHARS} characters")
    count = int(p.get("max_frames") or 8)
    if not 1 <= count <= TEXT_MATCH_MAX_FRAMES:
        raise MeasureFailure(f"BAD_INPUT max_frames is 1 to {TEXT_MATCH_MAX_FRAMES}")
    size = int(encoder.size)
    th = {"size": (size, size), "max_frames": count, "allow_text": bool(p.get("allow_text")),
          "min_match": None if p.get("min_match") is None else float(p["min_match"]), "model": encoder.model,
          "foils": list(TEXT_MATCH_FOILS), "typography": TEXT_MATCH_TYPO}
    frames = frames_of(p["candidate"], ffmpeg, (size, size))
    picked = sample_evenly(frames, count)
    fps = float(p.get("fps") or 24.0)
    checks, quality, events, extra = text_match_checks([frames[k] for k in picked], prompt, negatives, encoder,
                                                       th, fps, picked)
    thresholds = {**th, "size": size, "prompt": prompt, "negatives": negatives}
    return checks, quality, thresholds, {"text_match": extra}, events


# -- measure.audio_match -----------------------------------------------------------------------------------------------

AUDIO_MATCH_FOILS = ("silence", "white noise", "a pure sine tone", "an unrelated sound")
AUDIO_MATCH_MAX_CLIPS = 32
AUDIO_MATCH_MAX_SIDE_S = 600.0   # seconds of sound a side (candidate or reference), 60 windows of 10 s
AUDIO_MATCH_SILENT_DBFS = -60.0
AUDIO_MATCH_MIN_S = 0.1


def decode_float(path: str, ffmpeg: str, rate: int) -> bytes:
    """A sound's first audio stream (or a video's) as mono 32-bit float samples at ``rate``, little-endian (FFmpeg)."""
    try:
        done = subprocess.run([ffmpeg, "-v", "error", "-nostdin", "-i", path, "-vn", "-ac", "1", "-ar", str(rate),
                               "-f", "f32le", "-"], capture_output=True, check=True, timeout=600)
    except (OSError, subprocess.SubprocessError) as error:
        raise MeasureFailure(f"BAD_INPUT {path} could not be decoded: {str(error)[:200]}") from None
    data = done.stdout
    return data[: len(data) - len(data) % 4]


def rms_dbfs(samples: bytes) -> float:
    """The level of mono float samples, dBFS (-inf for none or digital silence)."""
    from array import array  # noqa: PLC0415
    values = array("f")
    values.frombytes(samples)
    values = values[::4]   # every fourth sample: enough for a level, four times faster in pure Python
    if not values:
        return -math.inf
    power = math.fsum(v * v for v in values) / len(values)
    return 10 * math.log10(power) if power > 0 else -math.inf


def sound_windows(samples: bytes, rate: int, window_s: float) -> list[bytes]:
    """A clip cut into the model's windows from its start. A clip shorter than one window is one window (the encoder
    pads it); a longer clip's last window is its last full window, so no window is a short tail padded out."""
    step = int(rate * window_s) * 4
    cut = [samples[i:i + step] for i in range(0, len(samples), step)] or [b""]
    if len(cut) > 1 and len(cut[-1]) < step:   # a short tail: the clip's last full window instead, overlapping
        cut[-1] = samples[-step:]
    return cut


def _unit(v: Sequence[float]) -> list[float]:
    n = math.sqrt(sum(x * x for x in v)) or 1.0
    return [x / n for x in v]


def _mean_unit(rows: Sequence[Sequence[float]]) -> list[float]:
    return _unit([sum(col) / len(rows) for col in zip(*rows)])


def _centred(rows: Sequence[Sequence[float]]) -> tuple[list[float], list[list[float]]]:
    n = len(rows)
    mean = [sum(col) / n for col in zip(*rows)]
    return mean, [[x - m for x, m in zip(row, mean)] for row in rows]


def _symmetric_eigenvalues(a: list[list[float]]) -> list[float]:
    """The eigenvalues of a small symmetric matrix by cyclic Jacobi rotations (pure Python; at most 60 x 60 here)."""
    n = len(a)
    a = [list(row) for row in a]
    scale = sum(v * v for row in a for v in row) or 1.0
    for _ in range(100):
        off = sum(a[i][j] ** 2 for i in range(n) for j in range(n) if i != j)
        if off <= 1e-22 * scale:
            break
        for p in range(n - 1):
            for q in range(p + 1, n):
                if abs(a[p][q]) <= 1e-300:
                    continue
                theta = (a[q][q] - a[p][p]) / (2 * a[p][q])
                t = (1.0 if theta >= 0 else -1.0) / (abs(theta) + math.sqrt(theta * theta + 1))
                c = 1 / math.sqrt(t * t + 1)
                sn = t * c
                for k in range(n):
                    akp, akq = a[k][p], a[k][q]
                    a[k][p], a[k][q] = c * akp - sn * akq, sn * akp + c * akq
                for k in range(n):
                    apk, aqk = a[p][k], a[q][k]
                    a[p][k], a[q][k] = c * apk - sn * aqk, sn * apk + c * aqk
    return [a[i][i] for i in range(n)]


def frechet_distance(a: Sequence[Sequence[float]], b: Sequence[Sequence[float]]) -> float:
    """The Frechet distance between Gaussians fitted to two sets of embeddings (FAD over audio embeddings):
    |mu_a - mu_b|^2 + Tr(S_a) + Tr(S_b) - 2 Tr((S_a S_b)^1/2). With the sets centred (X_a, X_b, rows the samples) and
    S = X^T X / (n - 1), the last trace is the sum of the singular values of X_a X_b^T / sqrt((n_a - 1)(n_b - 1)): a
    matrix of the two window counts (at most 60 x 60), never of the 512 dimensions, so it is exact in pure Python."""
    if len(a) < 2 or len(b) < 2:
        raise MeasureFailure("BAD_INPUT the Frechet distance needs two or more windows a side")
    mean_a, xa = _centred(a)
    mean_b, xb = _centred(b)
    na, nb = len(xa) - 1, len(xb) - 1
    trace_a = sum(v * v for row in xa for v in row) / na
    trace_b = sum(v * v for row in xb for v in row) / nb
    cross = [[sum(u * v for u, v in zip(ra, rb)) for rb in xb] for ra in xa]   # X_a X_b^T
    gram = [[sum(u * v for u, v in zip(r1, r2)) / (na * nb) for r2 in cross] for r1 in cross]
    trace_root = sum(math.sqrt(max(0.0, ev)) for ev in _symmetric_eigenvalues(gram))
    shift = sum((x - y) ** 2 for x, y in zip(mean_a, mean_b))
    return max(0.0, shift + trace_a + trace_b - 2 * trace_root)


def audio_match_checks(clips: Mapping[str, bytes], refs: Mapping[str, bytes], prompt: str | None,
                       negatives: Sequence[str], encoder: Any, th: Mapping[str, Any]) -> tuple[list, dict, list, dict]:
    """The checks of ``measure.audio_match`` over decoded clips (and reference clips): ``(checks, quality, events,
    extra)``. A clip's embedding is the normalised mean of its 10 s windows'; FAD compares the windows themselves."""
    tool = f"{TOOL}; {encoder.model}"
    rate, window_s = int(encoder.rate), float(encoder.window_s)
    checks: list[dict] = []
    events: list[dict] = []
    seconds = {name: len(s) / 4 / rate for name, s in {**clips, **refs}.items()}
    short = [name for name, s in seconds.items() if s < AUDIO_MATCH_MIN_S]
    checks.append(rr.check("A00_audio", "blocker", "fail" if short else "pass", len(short), 0, tool=tool,
                           where=[{"t0": 0, "t1": round(seconds[n], 3), "input": n} for n in short[:20]],
                           reason=f"an input has under {AUDIO_MATCH_MIN_S} s of sound" if short else None))
    if short:
        return checks, {}, events, {}
    levels = {name: rms_dbfs(s) for name, s in clips.items()}
    silent = [name for name, db in levels.items() if db < th["silent_dbfs"]]
    checks.append(rr.check("A01_not_silent", "blocker", "fail" if silent else "pass", len(silent), 0, tool=tool,
                           where=[{"t0": 0, "t1": round(seconds[n], 3), "input": n} for n in silent[:20]],
                           reason=f"a candidate is quieter than {th['silent_dbfs']} dBFS" if silent else None))
    if silent:
        return checks, {}, events, {}
    names = list(clips)
    owner, windows = [], []
    for k, name in enumerate(names):
        for w in sound_windows(clips[name], rate, window_s):
            owner.append(k)
            windows.append(w)
    window_vectors = encoder.audio(windows)
    per_clip = [_mean_unit([v for o, v in zip(owner, window_vectors) if o == k]) for k in range(len(names))]
    extra: dict[str, Any] = {"model": encoder.model, "window_s": window_s, "rate": rate,
                             "clips": {n: {"seconds": round(seconds[n], 3), "windows": owner.count(k),
                                           "rms_dbfs": round(levels[n], 2)} for k, n in enumerate(names)}}
    parts: list[float] = []
    if prompt is not None:
        texts = [prompt, *negatives, *AUDIO_MATCH_FOILS]
        vectors = encoder.texts(texts)
        scale = float(encoder.scale)
        cosine, share, best = [], [], []
        for clip in per_clip:
            sims = [sum(a * b for a, b in zip(clip, v)) for v in vectors]
            probs = _softmax([scale * s for s in sims])
            cosine.append(round(sims[0], 4))
            share.append(round(probs[0], 4))
            best.append(texts[max(range(len(texts)), key=lambda j: probs[j])])
        match = round(sum(share) / len(share), 4)
        below = th["min_match"] is not None and match < th["min_match"]
        checks.append(rr.check("A02_match", "warning", "fail" if below else "pass", match, th["min_match"], tool=tool,
                               reason=f"the prompt's mean share {match} is under min_match" if below else None))
        events.append(rr.event(0, "measure.audio_match", "A02_match", {"match": match, "clips": len(names)}))
        extra["text"] = {"texts": texts, "logit_scale": round(scale, 4), "match": match,
                         "per_clip": {"cosine": cosine, "share": share, "nearest": best}}
        parts.append(match)
    if refs:
        ref_owner, ref_windows = [], []
        for k, name in enumerate(refs):
            for w in sound_windows(refs[name], rate, window_s):
                ref_owner.append(k)
                ref_windows.append(w)
        ref_vectors = encoder.audio(ref_windows)
        ref_clips = [_mean_unit([v for o, v in zip(ref_owner, ref_vectors) if o == k]) for k in range(len(refs))]
        centre = _mean_unit(ref_clips)
        cos = [round(sum(a * b for a, b in zip(clip, centre)), 4) for clip in per_clip]
        similarity = round(sum(cos) / len(cos), 4)
        below = th["min_similarity"] is not None and similarity < th["min_similarity"]
        checks.append(rr.check("A03_similarity", "warning", "fail" if below else "pass", similarity, th["min_similarity"],
                               tool=tool, reason=f"the mean cosine {similarity} to the reference is under min_similarity"
                               if below else None))
        events.append(rr.event(0, "measure.audio_match", "A03_similarity", {"similarity": similarity}))
        extra["reference"] = {"clips": {n: {"seconds": round(seconds[n], 3), "windows": ref_owner.count(k)}
                                        for k, n in enumerate(refs)},
                              "similarity": similarity, "per_clip_cosine": cos,
                              "pairwise": [[round(sum(a * b for a, b in zip(c, r)), 4) for r in ref_clips] for c in per_clip]}
        parts.append(max(0.0, similarity))
        if len(windows) >= 2 and len(ref_windows) >= 2:
            fad = round(frechet_distance(window_vectors, ref_vectors), 5)
            over = th["max_fad"] is not None and fad > th["max_fad"]
            checks.append(rr.check("A04_fad", "warning", "fail" if over else "pass", fad, th["max_fad"], tool=tool,
                                   reason=f"FAD {fad} is over max_fad" if over else None))
            extra["fad"] = {"value": fad, "windows": [len(windows), len(ref_windows)], "dimensions": len(window_vectors[0]),
                            "note": "comparable only between calls with the same model and similar window counts; "
                                    "under a few hundred windows a side the covariances are rank-deficient"}
        else:
            checks.append(rr.check("A04_fad", "warning", "not_applicable", None, th["max_fad"], tool=tool,
                                   reason="FAD needs two or more 10 s windows on each side"))
    score = round(sum(parts) / len(parts), 4)
    extra["match"] = score
    quality = {c["id"]: score for c in checks}
    return checks, quality, events, extra


def measure_audio_match(p: Mapping[str, Any], tools: Mapping[str, Any]) -> tuple[list, dict, dict, dict, list]:
    encoder = tools.get("audio_encoder")
    if encoder is None:
        raise MeasureFailure("NOT_IN_IMAGE this engine has no audio-text model for measure.audio_match")
    ffmpeg = tools.get("ffmpeg")
    if not ffmpeg:
        raise MeasureFailure("NOT_IN_IMAGE this engine has no ffmpeg")
    raw = p.get("prompt")
    prompt = str((raw[0] if len(raw) == 1 else "") if isinstance(raw, list) else raw or "").strip() if raw else None
    negatives = [str(x).strip() for x in p.get("negatives") or []]
    candidate, reference = list(p.get("candidate") or []), list(p.get("reference") or [])
    if prompt is None and not reference:
        raise MeasureFailure("BAD_INPUT give a prompt, a reference or both")
    if prompt is not None and (not prompt or len(prompt) > TEXT_MATCH_MAX_CHARS):
        raise MeasureFailure(f"BAD_INPUT prompt is one text, at most {TEXT_MATCH_MAX_CHARS} characters")
    if negatives and prompt is None:
        raise MeasureFailure("BAD_INPUT negatives go with a prompt")
    if len(negatives) > TEXT_MATCH_MAX_TEXTS or any(not x or len(x) > TEXT_MATCH_MAX_CHARS for x in negatives):
        raise MeasureFailure(f"BAD_INPUT negatives lists at most {TEXT_MATCH_MAX_TEXTS} texts of at most "
                             f"{TEXT_MATCH_MAX_CHARS} characters")
    if not candidate or len(candidate) > AUDIO_MATCH_MAX_CLIPS or len(reference) > AUDIO_MATCH_MAX_CLIPS:
        raise MeasureFailure(f"BAD_INPUT candidate lists 1 to {AUDIO_MATCH_MAX_CLIPS} sounds, reference at most "
                             f"{AUDIO_MATCH_MAX_CLIPS}")
    rate = int(encoder.rate)
    clips = {name: decode_float(name, ffmpeg, rate) for name in dict.fromkeys(candidate)}
    refs = {name: decode_float(name, ffmpeg, rate) for name in dict.fromkeys(reference)}
    for side, got in (("candidate", clips), ("reference", refs)):
        total = sum(len(s) for s in got.values()) / 4 / rate
        if total > AUDIO_MATCH_MAX_SIDE_S:
            raise MeasureFailure(f"BAD_INPUT the {side} holds {total:.0f} s of sound; at most {AUDIO_MATCH_MAX_SIDE_S:.0f} s a side")
    th = {"model": encoder.model, "window_s": float(encoder.window_s), "rate": rate,
          "silent_dbfs": float(p["silent_dbfs"]) if p.get("silent_dbfs") is not None else AUDIO_MATCH_SILENT_DBFS,
          "min_match": None if p.get("min_match") is None else float(p["min_match"]),
          "min_similarity": None if p.get("min_similarity") is None else float(p["min_similarity"]),
          "max_fad": None if p.get("max_fad") is None else float(p["max_fad"]),
          "foils": list(AUDIO_MATCH_FOILS), "prompt": prompt, "negatives": negatives}
    checks, quality, events, extra = audio_match_checks(clips, refs, prompt, negatives, encoder, th)
    return checks, quality, th, {"audio_match": extra}, events


# -- measure.trace -----------------------------------------------------------------------------------------------------

#: The object log a render writes with ``trace`` on (``blender.render``, ``manim.render``, ``web.capture``) and the
#: golden program's run writes the same way: what the program drew, frame by frame, never its pixels.
TRACE_SCHEMA = "render.trace.v1"
TRACE_LANES = ("text", "layout", "type", "colour", "spatial")
TRACE_PAIRS_MAX = 40   # elements a frame whose pairwise relations are compared (the first in drawing order)


def _norm_text(raw: Any) -> str:
    return " ".join(str(raw).split()).casefold() if isinstance(raw, str) else ""


def trace_frames(doc: Any, name: str) -> list[dict[str, Any]]:
    """A ``render.trace.v1`` trace's frames, each ``{t, w, h, camera, elements}`` with every element's box normalised
    to the frame (0..1) and culled elements (behind the camera or outside its frustum) left out."""
    if not isinstance(doc, Mapping) or doc.get("schema") != TRACE_SCHEMA or not isinstance(doc.get("frames"), list):
        raise MeasureFailure(f"BAD_INPUT {name} is a {TRACE_SCHEMA} trace with frames")
    found = []
    for fi, frame in enumerate(doc["frames"]):
        if not isinstance(frame, Mapping):
            raise MeasureFailure(f"BAD_INPUT {name} frame {fi} is an object")
        w = float(frame.get("width") or doc.get("width") or 0)
        h = float(frame.get("height") or doc.get("height") or 0)
        if w <= 0 or h <= 0:
            raise MeasureFailure(f"BAD_INPUT {name} frame {fi} names no width and height")
        els = []
        for k, e in enumerate(frame.get("elements") or []):
            if not isinstance(e, Mapping) or e.get("culled") or not isinstance(e.get("box"), list) or len(e["box"]) != 4:
                continue
            x, y, bw, bh = (float(v) for v in e["box"])
            els.append({"id": str(e.get("id") if e.get("id") is not None else k), "type": str(e.get("type") or e.get("kind") or ""),
                        "text": _norm_text(e.get("text")), "box": (x / w, y / h, bw / w, bh / h),
                        "colour": colour(e.get("color")), "world": e.get("world")})
        found.append({"t": float(frame.get("t") or 0.0), "frame": int(frame.get("frame", fi)), "w": w, "h": h,
                      "camera": frame.get("camera") if isinstance(frame.get("camera"), Mapping) else None,
                      "elements": els})
    return found


def _iou(a: Sequence[float], b: Sequence[float]) -> float:
    inter = _inter(a, b)
    union = a[2] * a[3] + b[2] * b[3] - inter
    return inter / union if union > 0 else (1.0 if tuple(a) == tuple(b) else 0.0)


def _centre(box: Sequence[float]) -> tuple[float, float]:
    return box[0] + box[2] / 2, box[1] + box[3] / 2


def _de76(a: Sequence[float] | None, b: Sequence[float] | None) -> float:
    if a is None or b is None:
        return math.inf
    la = _lab(*(round(255 * v) for v in a[:3]))
    lb = _lab(*(round(255 * v) for v in b[:3]))
    return math.dist(la, lb)


def match_elements(gold: Sequence[Mapping], cand: Sequence[Mapping]) -> list[tuple[int, int]]:
    """Gold and candidate elements paired greedily by likeness: half the boxes' IoU, three tenths the same text, a
    fifth the same type. A pair needs some overlap or the same non-empty text, and likeness of at least 0.2."""
    scored = []
    for i, g in enumerate(gold):
        for j, c in enumerate(cand):
            iou = _iou(g["box"], c["box"])
            same_text = bool(g["text"]) and g["text"] == c["text"]
            if iou <= 0 and not same_text:
                continue
            like = 0.5 * iou + 0.3 * same_text + 0.2 * (g["type"] == c["type"])
            if like >= 0.2:
                scored.append((-like, i, j))
    scored.sort()
    used_g, used_c, pairs = set(), set(), []
    for _, i, j in scored:
        if i not in used_g and j not in used_c:
            used_g.add(i)
            used_c.add(j)
            pairs.append((i, j))
    return pairs


def _f1(tp: float, n_cand: int, n_gold: int) -> tuple[float, float, float]:
    p = tp / n_cand if n_cand else (1.0 if not n_gold else 0.0)
    r = tp / n_gold if n_gold else (1.0 if not n_cand else 0.0)
    return round(p, 4), round(r, 4), round(2 * p * r / (p + r), 4) if p + r else 0.0


def _multiset_tp(a: Sequence[str], b: Sequence[str]) -> int:
    pool: dict[str, int] = {}
    for x in a:
        pool[x] = pool.get(x, 0) + 1
    tp = 0
    for x in b:
        if pool.get(x):
            pool[x] -= 1
            tp += 1
    return tp


def _relations(boxes: Sequence[Sequence[float]], gap: float) -> dict[tuple[int, int], tuple[int, int]]:
    """Each pair's left-right and above-below order (-1, 0 or 1), 0 when their centres are within ``gap``."""
    found = {}
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            (ax, ay), (bx, by) = _centre(boxes[i]), _centre(boxes[j])
            found[(i, j)] = (0 if abs(bx - ax) <= gap else (1 if bx > ax else -1),
                             0 if abs(by - ay) <= gap else (1 if by > ay else -1))
    return found


def _camera_problems(frames: Sequence[Mapping], doc: Mapping[str, Any]) -> tuple[list, list, bool, bool]:
    """Frames whose camera is under the ground or outside the set, by the trace's own ``ground`` (with ``up``, z by
    default) and ``set`` bounds ``{min, max}``; whether either was declared."""
    up = 1 if doc.get("up") == "y" else 2
    ground = doc.get("ground")
    bounds = doc.get("set") if isinstance(doc.get("set"), Mapping) else None
    below, outside = [], []
    for f in frames:
        cam = f["camera"]
        pos = cam.get("pos") if cam else None
        if not isinstance(pos, list) or len(pos) != 3:
            continue
        where = {"t0": f["t"], "t1": f["t"], "frame": f["frame"], "pos": [round(float(v), 4) for v in pos]}
        if isinstance(ground, (int, float)) and float(pos[up]) < float(ground):
            below.append(where)
        if bounds and not all(float(bounds["min"][k]) <= float(pos[k]) <= float(bounds["max"][k]) for k in range(3)):
            outside.append(where)
    return below, outside, isinstance(ground, (int, float)), bounds is not None


def trace_checks(gold_doc: Mapping[str, Any], cand_doc: Mapping[str, Any], th: Mapping[str, Any]) -> tuple[list, dict, list, dict]:
    gold, cand = trace_frames(gold_doc, "reference"), trace_frames(cand_doc, "trace")
    checks, events = [], []
    drawn = sum(len(f["elements"]) for f in cand)
    checks.append(rr.check("T00_drawn", "blocker", "pass" if drawn else "fail", drawn, ">= 1", tool=TOOL,
                           reason=None if drawn else "the trace logs nothing drawn: a no-op draws nothing"))
    # frames are paired by time: each gold frame with the candidate frame nearest it, within half a frame step
    step = min((b["t"] - a["t"] for a, b in zip(gold, gold[1:]) if b["t"] > a["t"]), default=1.0)
    pairs, unpaired = [], []
    for g in gold:
        near = min(cand, key=lambda c: abs(c["t"] - g["t"]), default=None)
        if near is not None and abs(near["t"] - g["t"]) <= step / 2 + 1e-6:
            pairs.append((g, near))
        else:
            unpaired.append({"t0": g["t"], "t1": g["t"], "frame": g["frame"]})
    share = len(pairs) / len(gold) if gold else 0.0
    checks.append(rr.check("T01_frames", "blocker", "pass" if gold and share >= th["min_frames"] else "fail",
                           round(share, 4), th["min_frames"], tool=TOOL, where=unpaired[:20]))
    tp = {lane: 0.0 for lane in TRACE_LANES}
    n_c = {lane: 0 for lane in TRACE_LANES}
    n_g = {lane: 0 for lane in TRACE_LANES}
    links: dict[str, dict[str, int]] = {}   # gold id -> candidate id -> frames matched
    worst: dict[str, tuple[float, int]] = {}
    for g, c in pairs:
        ge, ce = g["elements"], c["elements"]
        gt, ct = [e["text"] for e in ge if e["text"]], [e["text"] for e in ce if e["text"]]
        tp["text"] += _multiset_tp(gt, ct)
        n_g["text"] += len(gt)
        n_c["text"] += len(ct)
        tp["type"] += _multiset_tp([e["type"] for e in ge], [e["type"] for e in ce])
        for lane in ("type", "layout", "colour"):
            n_g[lane] += len(ge)
            n_c[lane] += len(ce)
        matched = match_elements(ge, ce)
        good_layout = [(i, j) for i, j in matched if _iou(ge[i]["box"], ce[j]["box"]) >= th["min_iou"]]
        tp["layout"] += len(good_layout)
        tp["colour"] += sum(1 for i, j in matched
                            if ge[i]["type"] == ce[j]["type"] and _de76(ge[i]["colour"], ce[j]["colour"]) <= th["max_delta_e"])
        for i, j in matched:
            links.setdefault(ge[i]["id"], {}).setdefault(ce[j]["id"], 0)
            links[ge[i]["id"]][ce[j]["id"]] += 1
        # spatial: the order of each pair of gold elements, kept by their candidates (unmatched ones break theirs)
        first = list(range(min(len(ge), TRACE_PAIRS_MAX)))
        rel_g = _relations([ge[i]["box"] for i in first], th["order_gap"])
        to_c = dict(matched)
        for (a, b), (gx, gy) in rel_g.items():
            if gx == 0 and gy == 0:
                continue
            n_g["spatial"] += 1
            n_c["spatial"] += 1
            if a in to_c and b in to_c:
                (ax, ay), (bx, by) = _centre(ce[to_c[a]]["box"]), _centre(ce[to_c[b]]["box"])
                cx = 0 if abs(bx - ax) <= th["order_gap"] else (1 if bx > ax else -1)
                cy = 0 if abs(by - ay) <= th["order_gap"] else (1 if by > ay else -1)
                tp["spatial"] += (gx == 0 or cx == gx) and (gy == 0 or cy == gy)
        lost = len(ge) - len(good_layout)
        if lost > worst.get("layout", (-1, 0))[0]:
            worst["layout"] = (lost, g["frame"])
    quality, lanes = {}, {}
    for lane in TRACE_LANES:
        cid = {"text": "T02_text_f1", "layout": "T03_layout_f1", "type": "T04_type_f1", "colour": "T05_colour_f1",
               "spatial": "T06_spatial"}[lane]
        if not n_g[lane] and not n_c[lane]:
            checks.append(rr.check(cid, "warning", "not_applicable", None, th["min_f1"], tool=TOOL,
                                   reason=f"neither trace has any {lane} to compare"))
            continue
        p, r, f1 = _f1(tp[lane], n_c[lane], n_g[lane])
        if lane == "spatial":
            p = r = f1 = round(tp[lane] / n_g[lane], 4) if n_g[lane] else 1.0
        lanes[lane] = {"precision": p, "recall": r, "f1": f1}
        limit = th["min_f1"]
        status = "not_applicable" if limit is None else "pass" if f1 >= limit else "fail"
        checks.append(rr.check(cid, "warning", status, f1, limit, tool=TOOL,
                               reason="no min_f1 was asked: the number is given, not judged" if limit is None else None))
    # per entity, along the candidate's own frames: the gold entity it stands for is the one it matched most
    stands = {}
    for gid, seen in links.items():
        cid_best = max(seen.items(), key=lambda kv: (kv[1], kv[0]))[0]
        stands[cid_best] = gid
    def tracks(frames: Sequence[Mapping]) -> dict[str, list[tuple[float, int, tuple[float, float]]]]:
        out: dict[str, list] = {}
        for f in frames:
            for e in f["elements"]:
                out.setdefault(e["id"], []).append((f["t"], f["frame"], _centre(e["box"])))
        return out
    g_tracks, c_tracks = tracks(gold), tracks(cand)
    teleports, frozen, offscreen = [], [], []
    for cid_, path in c_tracks.items():
        gpath = {round(t, 4): xy for t, _, xy in g_tracks.get(stands.get(cid_, ""), [])}
        for (t0, f0, a), (t1, f1_, b) in zip(path, path[1:]):
            jump = math.dist(a, b)
            if jump > th["max_jump"]:
                ga, gb = gpath.get(round(t0, 4)), gpath.get(round(t1, 4))
                if ga is None or gb is None or math.dist(ga, gb) <= th["max_jump"]:
                    teleports.append({"t0": t0, "t1": t1, "frame": f1_, "id": cid_, "jump": round(jump, 4)})
        gid = stands.get(cid_)
        if gid is not None and g_tracks.get(gid):
            g_len = sum(math.dist(a, b) for (_, _, a), (_, _, b) in zip(g_tracks[gid], g_tracks[gid][1:]))
            c_len = sum(math.dist(a, b) for (_, _, a), (_, _, b) in zip(path, path[1:]))
            if g_len >= th["min_motion"] and c_len < 0.25 * g_len:
                frozen.append({"t0": path[0][0], "t1": path[-1][0], "id": cid_, "gold": gid,
                               "moved": round(c_len, 4), "gold_moved": round(g_len, 4)})
    for f in cand:
        for e in f["elements"]:
            x, y, w, h = e["box"]
            if x + w <= 0 or y + h <= 0 or x >= 1 or y >= 1:
                offscreen.append({"t0": f["t"], "t1": f["t"], "frame": f["frame"], "id": e["id"]})
    checks.append(rr.check("T07_teleport", "blocker", "fail" if teleports else "pass", len(teleports), 0, tool=TOOL,
                           where=teleports[:20]))
    checks.append(rr.check("T08_frozen", "warning", "fail" if frozen else "pass", len(frozen), 0, tool=TOOL,
                           where=frozen[:20]))
    checks.append(rr.check("T09_offscreen", "warning", "fail" if offscreen else "pass", len(offscreen), 0, tool=TOOL,
                           where=offscreen[:20]))
    below, outside, has_ground, has_set = _camera_problems(cand, {**gold_doc, **{k: v for k, v in cand_doc.items()
                                                                               if k in ("up",)}})
    if has_ground:
        checks.append(rr.check("T10_camera_above_ground", "blocker", "fail" if below else "pass", len(below), 0,
                               tool=TOOL, where=below[:20]))
    else:
        checks.append(rr.check("T10_camera_above_ground", "blocker", "not_applicable", None, 0, tool=TOOL,
                               reason="the reference trace declares no ground"))
    if has_set:
        checks.append(rr.check("T11_camera_inside_set", "blocker", "fail" if outside else "pass", len(outside), 0,
                               tool=TOOL, where=outside[:20]))
    else:
        checks.append(rr.check("T11_camera_inside_set", "blocker", "not_applicable", None, 0, tool=TOOL,
                               reason="the reference trace declares no set bounds"))
    f1s = [v["f1"] for v in lanes.values()]
    match = round(sum(f1s) / len(f1s), 4) if f1s else 0.0
    # The score is the match: the blockers pass or it is 0, and every measured check carries it (as measure.visual's).
    quality.update({c["id"]: match for c in checks if c.get("status") in ("pass", "fail") and c.get("value") != rr.NOT_MEASURED})
    for row in (*teleports[:20], *frozen[:20]):
        events.append(rr.event(row["t0"], "trace.teleport" if "jump" in row else "trace.frozen", row["id"], row,
                               frame=row.get("frame")))
    extra = {"match": match, "lanes": lanes, "frames": {"reference": len(gold), "trace": len(cand), "paired": len(pairs)},
             "worst_frame": worst.get("layout", (0, None))[1]}
    return checks, quality, events, extra


def measure_trace(p: Mapping[str, Any], tools: Mapping[str, str]) -> tuple[list, dict, dict, dict, list]:
    th = {"min_iou": float(p.get("min_iou") or 0.5), "max_delta_e": float(p.get("max_delta_e") or 10.0),
          "min_f1": float(p["min_f1"]) if p.get("min_f1") is not None else None,
          "max_jump": float(p.get("max_jump") or 0.25), "min_motion": float(p.get("min_motion") or 0.02),
          "min_frames": float(p.get("min_frames") or 0.9), "order_gap": 0.02}
    checks, quality, events, extra = trace_checks(_json(p["reference"]), _json(p["trace"]), th)
    return checks, quality, th, {"trace": extra}, events


MEASURES: dict[str, Callable[[Mapping[str, Any], Mapping[str, Any]], tuple[list, dict, dict, dict, list]]] = {
    "measure.replay": measure_replay, "measure.motion": measure_motion, "measure.cuts": measure_cuts,
    "measure.layout": measure_layout, "measure.visual": measure_visual, "measure.text_match": measure_text_match,
    "measure.audio_match": measure_audio_match, "measure.trace": measure_trace,
}
#: Each op's input params, read and hashed into the report's ``inputs``.
INPUT_PARAMS = {"measure.replay": ("record", "rerun", "first", "second"), "measure.motion": ("motion",),
                "measure.cuts": ("video",), "measure.layout": ("layout",),
                "measure.visual": ("candidate", "reference", "noise", "ids"), "measure.text_match": ("candidate",),
                "measure.audio_match": ("candidate", "reference"), "measure.trace": ("trace", "reference")}


def run(op: str, spec: Mapping[str, Any], tools: Mapping[str, str], op_folder: str | None = None) -> dict[str, Any]:
    """One measure in the current folder: ``out/metrics.json`` written (and its copy and events in ``op_folder``);
    returns the metrics. Raises ``MeasureFailure`` for an input it cannot read."""
    params = {k: v for k, v in (spec.get("params") or {}).items() if k != "media"}
    checks, quality, thresholds, extra, events = MEASURES[op](params, tools)
    inputs = {}
    for key in INPUT_PARAMS[op]:
        names = params.get(key)
        for name in names if isinstance(names, list) else [names] if names else []:
            inputs[name] = sha256_file(name)
    doc = rr.metrics_doc(op, inputs=inputs, thresholds=thresholds, checks=checks, code_digest=code_digest(),
                         quality=quality, extra=extra)
    problems = rr.metrics_problems(doc)
    if problems:   # a measure that breaks its own record's rules is a bug, never a report
        raise MeasureFailure(f"the report breaks its rules: {problems[0]}")
    OUT.mkdir(exist_ok=True)
    text = json.dumps(doc, sort_keys=True, indent=1) + "\n"
    (OUT / "metrics.json").write_text(text)
    if op_folder and Path(op_folder).is_dir():
        (Path(op_folder) / "metrics.json").write_text(text)
        rows = [*events, rr.event(0, "measure.scored", op, {"score": doc["score"], "verdict": doc["verdict"]})]
        (Path(op_folder) / "events.jsonl").write_text(rr.events_text(rows[: rr.EVENTS_MAX]))
    return doc


if __name__ == "__main__":   # measure.py <op> <spec json>: the same run outside the worker
    result = run(sys.argv[1], json.loads(sys.argv[2]), {"ffmpeg": "ffmpeg", "ffprobe": "ffprobe"},
                 os.environ.get("RENDER_OP_RUN"))
    print(json.dumps({"score": result["score"], "verdict": result["verdict"]}))
