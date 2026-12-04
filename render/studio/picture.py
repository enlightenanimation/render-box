"""Picture checks a gate can count on before any model votes: colour per shot, light following the score, matte
seams and generated acting.

``picture spec.json`` reads a ``studio.picture_in.v1`` spec and writes one report envelope (``kind: "picture"``) to
``out/report.json``. Each check runs when its input is given and is ``not_applicable`` with a fixed reason when not:

- ``colour_luma_p2:<shot>``, ``colour_luma_p98:<shot>`` and ``colour_hue:<shot>``: luma p2 and p98 and the circular
  hue median of each shot, sampled from the film, against the target its card names in ``colour_script.json``.
  Targets are per shot, never one limit for the film: a scene lit by a shifting amber light has no single right
  hue. The same check reads a lighting-only pass.
- ``hue_follow``: the hue of a score-driven light, frame by frame, against the hue the locked MIDI implies through
  the pitch-to-hue curve; the circular correlation must reach a calibrated floor.
- ``seam:<id>``: the step in luma across a declared matte seam against the gradient beside it.
- ``pose_*``: jitter, limb-length variation and hand count from the agent's MediaPipe pose JSON.

Check ids never depend on what could be measured: every shot gives its three colour ids and every declared seam its
``seam:<id>``, each ``not_applicable`` or not measured with its reason when it cannot be judged, so a gate's
criteria can name them.

Every threshold starts in ``PICTURE_DEFAULTS`` and is calibrated on the first 20 shots; a spec may override them.
"""
from __future__ import annotations

import json
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from . import media, score
from .canon import check, digest, make_report, not_measured, sha256_file
from .sheets import luma

IN_SCHEMA = "studio.picture_in.v1"
POSE_SCHEMA = "studio.pose.v1"
USAGE = "usage: studio_main.py picture <spec.json>   (writes out/report.json)"
PICTURE_DEFAULTS: dict[str, float] = {
    "colour_luma_tolerance": 12.0,  # luma levels of 255 that p2 and p98 may sit from the target
    "colour_hue_tolerance_deg": 20.0,
    "colour_min_saturation": 0.15,  # greyer pixels carry no hue and are left out of the hue median
    "colour_samples_per_shot": 5,
    "hue_follow_min_correlation": 0.6,
    "hue_follow_step_frames": 2,
    "seam_min_ratio": 3.0,  # step across the seam over the gradient beside it
    "seam_min_step": 6.0,  # luma levels, so noise on a flat matte is never a seam
    "seam_offset_px": 2,
    "pose_jitter_max": 0.02,  # 90th percentile landmark acceleration, in torso lengths per frame squared
    "pose_limb_cv_max": 0.08,
    "pose_min_visibility": 0.5,
}
NO_VIDEO = "no video given"
NO_SHOTS = "no shots given"
NO_TARGET = "the card names no colour target"
NO_HUE_TARGET = "the colour target has no hue (a neutral grade)"
NO_LIGHT = "no score-driven light given"
NO_NOTES = "no scored note sounds while the light is measured"
NO_SEAMS = "no matte seams declared"
NO_POSE = "no pose track given"
NO_HANDS = "the pose track has no hand counts"
#: MediaPipe pose landmark pairs whose length should hold still: upper arms, forearms, thighs, shins.
LIMBS = {"left_upper_arm": (11, 13), "right_upper_arm": (12, 14), "left_forearm": (13, 15),
         "right_forearm": (14, 16), "left_thigh": (23, 25), "right_thigh": (24, 26), "left_shin": (25, 27),
         "right_shin": (26, 28)}
SHOULDERS, HIPS = (11, 12), (23, 24)


class PictureError(ValueError):
    """A spec the picture checks refuse; the message says what to change."""


# -- colour ----------------------------------------------------------------------------------------------------------

def hue_saturation(rgb: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """HSV hue in degrees (0..360) and saturation (0..1) of RGB pixels."""
    x = np.asarray(rgb, dtype=np.float64)[..., :3] / 255.0
    high, low = x.max(axis=-1), x.min(axis=-1)
    span = high - low
    safe = np.where(span > 0, span, 1.0)
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    hue = np.where(high == r, (g - b) / safe % 6, np.where(high == g, (b - r) / safe + 2, (r - g) / safe + 4))
    return np.where(span > 0, hue * 60.0, 0.0), np.where(high > 0, span / np.where(high > 0, high, 1.0), 0.0)


def circular_distance_deg(a: np.ndarray | float, b: np.ndarray | float) -> np.ndarray:
    """The shorter way round the hue circle from ``a`` to ``b``, in degrees (0..180)."""
    d = np.abs((np.asarray(a, dtype=np.float64) - b) % 360.0)
    return np.minimum(d, 360.0 - d)


def circular_median_deg(hues: np.ndarray) -> float | None:
    """The hue that is the least total distance round the circle from all others, to the degree; ``None`` for none.

    Hue wraps, so the median of 350 and 10 is 0, not 180."""
    if np.size(hues) == 0:
        return None
    counts = np.bincount(np.round(np.ravel(hues)).astype(int) % 360, minlength=360)
    centres = np.arange(360)
    cost = (circular_distance_deg(centres[:, None], centres[None, :]) * counts[None, :]).sum(axis=1)
    return float(centres[np.argmin(cost)])


def measure_colour(frames: Sequence[np.ndarray], min_saturation: float) -> dict[str, float | None]:
    """Luma p2 and p98 and the circular hue median of saturated pixels over all ``frames``."""
    levels = np.concatenate([luma(f).ravel() for f in frames])
    hue_sat = [hue_saturation(f) for f in frames]
    hues = np.concatenate([h[s >= min_saturation] for h, s in hue_sat])
    return {"luma_p2": float(np.percentile(levels, 2)), "luma_p98": float(np.percentile(levels, 98)),
            "hue_deg": circular_median_deg(hues)}


def colour_targets(shot: str, frames: Sequence[np.ndarray], target: Mapping[str, Any], span_s: tuple[float, float],
                   thresholds: Mapping[str, float]) -> list[dict[str, Any]]:
    """The three colour checks of one shot against its target ``{luma_p2, luma_p98, hue_deg|null}``."""
    found = measure_colour(frames, thresholds["colour_min_saturation"])
    where = [{"t0": span_s[0], "t1": span_s[1], "cue": shot}]
    tol = thresholds["colour_luma_tolerance"]
    rows = []
    for key in ("luma_p2", "luma_p98"):
        off = abs(found[key] - float(target[key]))
        rows.append(check(f"colour_{key}:{shot}", "blocker", "pass" if off <= tol else "fail", round(found[key], 2),
                          [float(target[key]) - tol, float(target[key]) + tol], tool="numpy", where=where))
    hue_id, hue_tol = f"colour_hue:{shot}", thresholds["colour_hue_tolerance_deg"]
    if target.get("hue_deg") is None:
        rows.append(check(hue_id, "blocker", "not_applicable", found["hue_deg"], None, tool="numpy", where=where,
                          reason=NO_HUE_TARGET))
    elif found["hue_deg"] is None:
        rows.append(check(hue_id, "blocker", "fail", None, hue_tol, tool="numpy", where=where,
                          reason="no pixel is saturated enough to carry a hue"))
    else:
        off = float(circular_distance_deg(found["hue_deg"], float(target["hue_deg"])))
        rows.append(check(hue_id, "blocker", "pass" if off <= hue_tol else "fail", found["hue_deg"],
                          {"hue_deg": float(target["hue_deg"]), "tolerance_deg": hue_tol}, tool="numpy", where=where))
    return rows


# -- the light follows the score -------------------------------------------------------------------------------------

def region_hue(rgb: np.ndarray, box: Sequence[float], min_saturation: float) -> float | None:
    """The circular hue median inside ``box`` (``[x0, y0, x1, y1]`` in 0..1 of the frame), saturated pixels only."""
    h, w = rgb.shape[:2]
    x0, y0, x1, y1 = (int(round(v * size)) for v, size in zip(box, (w, h, w, h)))
    hue, sat = hue_saturation(rgb[y0:max(y1, y0 + 1), x0:max(x1, x0 + 1)])
    return circular_median_deg(hue[sat >= min_saturation])


def expected_hues(notes: Sequence[Mapping[str, Any]], curve: Sequence[Sequence[float]], times_s: Sequence[float]
                  ) -> list[float | None]:
    """The hue the score implies at each time: the highest sounding pitch through the pitch-to-hue ``curve``
    (``[[pitch, hue_deg], ...]``, linear between points, hues unwrapped so a curve may run past 360); ``None``
    where no note sounds."""
    pitches, hues = zip(*sorted((float(p), float(h)) for p, h in curve))
    found: list[float | None] = []
    for t in times_s:
        sounding = [n["pitch"] for n in notes if n["t_s"] <= t < n["t_s"] + n["dur_s"]]
        found.append(float(np.interp(max(sounding), pitches, hues)) % 360.0 if sounding else None)
    return found


def circular_correlation(a_deg: Sequence[float], b_deg: Sequence[float]) -> float | None:
    """The circular correlation of two angle series (Jammalamadaka and SenGupta): 1 when they turn together, -1
    when one turns against the other; ``None`` when either holds still, so it cannot be read."""
    a, b = np.radians(np.asarray(a_deg, dtype=np.float64)), np.radians(np.asarray(b_deg, dtype=np.float64))
    sa = np.sin(a - np.angle(np.exp(1j * a).mean()))
    sb = np.sin(b - np.angle(np.exp(1j * b).mean()))
    scale = np.sqrt((sa ** 2).sum() * (sb ** 2).sum())
    return float((sa * sb).sum() / scale) if scale > 1e-9 else None


def hue_follow(measured: Sequence[float | None], expected: Sequence[float | None], span_s: tuple[float, float],
               thresholds: Mapping[str, float]) -> dict[str, Any]:
    """The check that the light's hue moves with the score: circular correlation over the frames that have both a
    measured hue and a sounding note. When the score holds one pitch there is nothing to correlate, and the light
    must instead sit within the colour hue tolerance of the hue it implies. A light that holds still while the
    score moves fails."""
    pairs = [(m, e) for m, e in zip(measured, expected) if m is not None and e is not None]
    where = [{"t0": span_s[0], "t1": span_s[1]}]
    floor = thresholds["hue_follow_min_correlation"]
    if not any(e is not None for e in expected):
        return check("hue_follow", "blocker", "not_applicable", None, floor, tool="numpy", where=where,
                     reason=NO_NOTES)
    if len(pairs) < 3:
        return check("hue_follow", "blocker", "fail", None, floor, tool="numpy", where=where,
                     reason="fewer than 3 frames show a hue while a note sounds")
    m, e = zip(*pairs)
    r = circular_correlation(m, e)
    if r is None and np.ptp(circular_distance_deg(e, e[0])) >= 1e-6:
        return check("hue_follow", "blocker", "fail", 0.0, floor, tool="numpy", where=where,
                     reason="the light holds still while the score moves")
    if r is None:
        off = float(np.mean(circular_distance_deg(m, e)))
        tol = thresholds["colour_hue_tolerance_deg"]
        return check("hue_follow", "blocker", "pass" if off <= tol else "fail", round(off, 2),
                     {"mean_hue_error_deg": tol}, tool="numpy", where=where)
    return check("hue_follow", "blocker", "pass" if r >= floor else "fail", round(r, 4), floor, tool="numpy",
                 where=where)


# -- matte seams -----------------------------------------------------------------------------------------------------

def seam_ratio(level: np.ndarray, a: Sequence[float], b: Sequence[float], offset_px: int) -> tuple[float, float]:
    """``(step, ratio)`` along the seam from ``a`` to ``b`` (0..1 of the picture) on a luma image: the median step
    across it (``offset_px`` either side) and that step over the median step just beside it. A soft gradient
    gives a ratio near 1; a hard join between two plates gives a large one."""
    h, w = level.shape
    start, end = np.array([a[0] * (w - 1), a[1] * (h - 1)]), np.array([b[0] * (w - 1), b[1] * (h - 1)])
    length = float(np.hypot(*(end - start)))
    if length < 1:
        raise PictureError("a seam is a line at least one pixel long")
    normal = np.array([-(end - start)[1], (end - start)[0]]) / length
    points = start + np.outer(np.linspace(0.0, 1.0, max(2, int(length))), end - start)

    def at(k: float) -> np.ndarray:
        p = np.round(points + k * offset_px * normal).astype(int)
        inside = (p[:, 0] >= 0) & (p[:, 0] < w) & (p[:, 1] >= 0) & (p[:, 1] < h)
        values = np.full(len(p), np.nan)
        values[inside] = level[p[inside, 1], p[inside, 0]]
        return values

    across = np.abs(at(1) - at(-1))
    beside = (np.abs(at(3) - at(1)) + np.abs(at(-1) - at(-3))) / 2
    keep = np.isfinite(across) & np.isfinite(beside)
    if not keep.any():
        raise PictureError("the seam lies outside the picture")
    step = float(np.median(across[keep]))
    return step, step / (float(np.median(beside[keep])) + 1.0)


def seam_hits(rgb: np.ndarray, seams: Sequence[Mapping[str, Any]], thresholds: Mapping[str, float]
              ) -> list[dict[str, Any]]:
    """One check per declared seam ``{id, a: [x, y], b: [x, y]}``: it fails when the step across is both large and
    much larger than the gradient beside it."""
    level = luma(rgb)
    rows = []
    for seam in seams:
        step, ratio = seam_ratio(level, seam["a"], seam["b"], int(thresholds["seam_offset_px"]))
        hit = ratio >= thresholds["seam_min_ratio"] and step >= thresholds["seam_min_step"]
        rows.append(check(f"seam:{seam['id']}", "blocker", "fail" if hit else "pass",
                          {"step": round(step, 2), "ratio": round(ratio, 3)},
                          {"ratio_below": thresholds["seam_min_ratio"], "or_step_below": thresholds["seam_min_step"]},
                          tool="numpy"))
    return rows


# -- pose ------------------------------------------------------------------------------------------------------------

def _landmarks(pose: Mapping[str, Any], min_visibility: float) -> dict[int, np.ndarray]:
    """Per frame number, the first person's landmarks as (33, 2) with unseen points as NaN, in units of the frame's
    height. MediaPipe gives x in widths and y in heights, so x is stretched by width over height: otherwise a bone
    of fixed length on a 16:9 frame would shrink by 1.78 as it swings from upright to level."""
    aspect = float(pose["width"]) / float(pose["height"])
    found = {}
    for entry in pose["frames"]:
        people = entry.get("people") or []
        if not people:
            continue
        marks = np.asarray(people[0]["landmarks"], dtype=np.float64)
        xy = marks[:, :2] * (aspect, 1.0)
        xy[marks[:, 2] < min_visibility] = np.nan
        found[int(entry["frame"])] = xy
    return found


def _torso(xy: np.ndarray) -> float:
    """The distance from the shoulders' midpoint to the hips' midpoint: the length every pose number is scaled by."""
    return float(np.hypot(*(xy[list(SHOULDERS)].mean(axis=0) - xy[list(HIPS)].mean(axis=0))))


def pose_jitter(marks: Mapping[int, np.ndarray]) -> float | None:
    """The 90th percentile of landmark acceleration over consecutive frames, in torso lengths: smooth acting
    stays near zero, trembling or melting limbs do not."""
    accel = []
    for f, xy in marks.items():
        before, after = marks.get(f - 1), marks.get(f + 1)
        torso = _torso(xy)
        if before is None or after is None or not np.isfinite(torso) or torso <= 0:
            continue
        a = np.hypot(*(after - 2 * xy + before).T) / torso
        accel.extend(a[np.isfinite(a)])
    return float(np.percentile(accel, 90)) if accel else None


def limb_variation(marks: Mapping[int, np.ndarray]) -> dict[str, float]:
    """Each limb's coefficient of variation of length over the shot (scaled by the torso), for limbs seen in at
    least five frames: a bone that stretches and shrinks is a generation fault."""
    seen = [(xy, _torso(xy)) for xy in marks.values()]
    seen = [(xy, torso) for xy, torso in seen if np.isfinite(torso) and torso > 0]
    found = {}
    for name, (i, j) in LIMBS.items():
        lengths = [float(np.hypot(*(xy[i] - xy[j]))) / torso for xy, torso in seen]
        lengths = [v for v in lengths if np.isfinite(v)]
        if len(lengths) >= 5 and np.mean(lengths) > 0:
            found[name] = float(np.std(lengths) / np.mean(lengths))
    return found


def pose_metrics(pose: Mapping[str, Any] | None, thresholds: Mapping[str, float]) -> list[dict[str, Any]]:
    """The three pose checks from a ``studio.pose.v1`` track ``{schema, fps, width, height, frames: [{frame,
    people: [{landmarks: [[x, y, visibility] x 33]}], hands?}]}`` (MediaPipe order and normalised coordinates, the
    first person tracked; ``width`` and ``height`` are the analysed frame's pixels)."""
    ids = ("pose_jitter", "pose_limbs", "pose_hands")
    if pose is None:
        return [check(i, "blocker", "not_applicable", None, None, tool="pose json", reason=NO_POSE) for i in ids]
    if pose.get("schema") != POSE_SCHEMA or not isinstance(pose.get("frames"), list):
        raise PictureError(f"the pose track is a {POSE_SCHEMA} object with frames")
    if not all(_positive(pose.get(k)) for k in ("width", "height")):
        raise PictureError("the pose track gives the analysed frame's width and height in pixels")
    fps = float(pose.get("fps", 24))
    marks = _landmarks(pose, thresholds["pose_min_visibility"])
    jitter, limbs = pose_jitter(marks), limb_variation(marks)
    jitter_max, limb_max = thresholds["pose_jitter_max"], thresholds["pose_limb_cv_max"]
    if jitter is None:
        rows = [check("pose_jitter", "blocker", "fail", None, jitter_max, tool="pose json",
                      reason="fewer than three consecutive frames show the body")]
    else:
        rows = [check("pose_jitter", "blocker", "pass" if jitter <= jitter_max else "fail", round(jitter, 5),
                      jitter_max, tool="pose json")]
    if not limbs:
        rows.append(check("pose_limbs", "blocker", "fail", None, limb_max, tool="pose json",
                          reason="no limb is seen in five frames"))
    else:
        rows.append(check("pose_limbs", "blocker", "pass" if max(limbs.values()) <= limb_max else "fail",
                          {k: round(v, 4) for k, v in limbs.items()}, limb_max, tool="pose json"))
    counted = [e for e in pose["frames"] if "hands" in e]
    if not counted:
        rows.append(check("pose_hands", "blocker", "not_applicable", None, None, tool="pose json", reason=NO_HANDS))
    else:
        bad = [e for e in counted if int(e["hands"]) > 2 * len(e.get("people") or [])]
        rows.append(check("pose_hands", "blocker", "fail" if bad else "pass", len(bad), 0, tool="pose json",
                          where=[{"t0": e["frame"] / fps, "t1": (e["frame"] + 1) / fps} for e in bad]))
    return rows


# -- the command -----------------------------------------------------------------------------------------------------

def _positive(value: Any) -> bool:
    """Whether ``value`` is a number above 0 (not a bool)."""
    return isinstance(value, (int, float)) and not isinstance(value, bool) and value > 0


def _document(base: Path, value: Any, inputs: dict[str, str], name: str) -> Any:
    """A JSON input given inline or as a path next to the spec; its digest is recorded under ``name``."""
    if isinstance(value, Mapping):
        inputs[name] = digest(value)
        return value
    path = _file(base, value, inputs)
    return json.loads(path.read_text())


def _file(base: Path, value: Any, inputs: dict[str, str]) -> Path:
    """A file next to the spec, its sha256 recorded in ``inputs``."""
    if not isinstance(value, str) or not (base / value).is_file():
        raise PictureError(f"{value!r} is not a file next to the spec")
    inputs[value] = sha256_file(base / value)
    return base / value


def _frames(video: Path, numbers: Sequence[int], fps: float, width: int = 320) -> list[np.ndarray] | None:
    """Frames by number, or ``None`` when ffmpeg is missing."""
    return media.read_frames(video, [n / fps for n in numbers], width)


def _colour_skipped(shot: str, reason: str, *, measured: bool = True) -> list[dict[str, Any]]:
    """A shot's three colour rows when they cannot be judged: ``not_applicable``, or not measured when the tool is
    missing."""
    ids = (f"colour_luma_p2:{shot}", f"colour_luma_p98:{shot}", f"colour_hue:{shot}")
    if measured:
        return [check(i, "blocker", "not_applicable", None, None, tool="numpy", reason=reason) for i in ids]
    return [not_measured(i, "blocker", None, tool="ffmpeg", reason=reason) for i in ids]


def _colour_rows(base: Path, spec: Mapping[str, Any], video: Path | None, fps: float, inputs: dict[str, str],
                 th: Mapping[str, float]) -> list[dict[str, Any]]:
    """The colour checks of every shot in the spec, three per shot."""
    shots = spec.get("shots") or []
    if not shots:
        return [check("colour", "blocker", "not_applicable", None, None, tool="numpy", reason=NO_SHOTS)]
    targets = _document(base, spec["colour_script"], inputs, "colour_script")["targets"]
    rows = []
    for k, shot in enumerate(shots):
        card = _document(base, shot["card"], inputs, f"shots[{k}].card")
        first, length = int(shot["first_frame"]), int(card["duration_frames"])
        span = (first / fps, (first + length) / fps)
        if not card.get("colour_target") or video is None:
            rows += _colour_skipped(card["id"], NO_TARGET if not card.get("colour_target") else NO_VIDEO)
            continue
        count = int(th["colour_samples_per_shot"])
        numbers = sorted({first + int((i + 0.5) * length / count) for i in range(count)})
        frames = _frames(video, numbers, fps)
        if frames is None:
            rows += _colour_skipped(card["id"], "ffmpeg is not installed", measured=False)
            continue
        rows += colour_targets(card["id"], frames, targets[card["colour_target"]], span, th)
    return rows


def _hue_follow_row(base: Path, spec: Mapping[str, Any], video: Path | None, fps: float, inputs: dict[str, str],
                    th: Mapping[str, float]) -> dict[str, Any]:
    """The hue-follow check of the spec's ``light``."""
    light = spec.get("light")
    if not light:
        return check("hue_follow", "blocker", "not_applicable", None, None, tool="numpy", reason=NO_LIGHT)
    first, end = int(light["from_frame"]), int(light["to_frame"])
    if end <= first:
        raise PictureError(f"the light's to_frame ({end}) must come after its from_frame ({first})")
    if video is None:
        return check("hue_follow", "blocker", "not_applicable", None, None, tool="numpy", reason=NO_VIDEO)
    numbers = list(range(first, end, int(th["hue_follow_step_frames"])))
    frames = _frames(video, numbers, fps)
    if frames is None:
        return not_measured("hue_follow", "blocker", th["hue_follow_min_correlation"], tool="ffmpeg",
                            reason="ffmpeg is not installed")
    notes = score.read_smf(_file(base, light["score"], inputs))["notes"]
    measured = [region_hue(f, light["box"], th["colour_min_saturation"]) for f in frames]
    expected = expected_hues(notes, light["curve"], [n / fps for n in numbers])
    return hue_follow(measured, expected, (numbers[0] / fps, numbers[-1] / fps), th)


def _seam_rows(base: Path, spec: Mapping[str, Any], video: Path | None, fps: float, inputs: dict[str, str],
               th: Mapping[str, float]) -> list[dict[str, Any]]:
    """The seam checks of the spec's ``seams`` over its matte (``image``) or a frame of the film: one ``seam:<id>``
    per declared line, measured or not."""
    seams = spec.get("seams")
    if not seams or not seams.get("lines"):
        return [check("seam", "blocker", "not_applicable", None, None, tool="numpy", reason=NO_SEAMS)]
    ids = [f"seam:{line['id']}" for line in seams["lines"]]
    if "image" in seams:
        rgb = np.asarray(Image.open(_file(base, seams["image"], inputs)).convert("RGB"))
    elif video is None:
        return [check(i, "blocker", "not_applicable", None, None, tool="numpy", reason=NO_VIDEO) for i in ids]
    else:
        found = media.read_frames(video, [int(seams["frame"]) / fps], int(seams.get("width", 1280)))
        if found is None:
            return [not_measured(i, "blocker", None, tool="ffmpeg", reason="ffmpeg is not installed") for i in ids]
        rgb = found[0]
    return seam_hits(rgb, seams["lines"], th)


def measure(spec: Mapping[str, Any], base: Path) -> dict[str, Any]:
    """The ``picture`` report for a ``studio.picture_in.v1`` spec, its paths read from ``base``."""
    if not isinstance(spec, Mapping) or spec.get("schema") != IN_SCHEMA:
        raise PictureError(f"the spec is a {IN_SCHEMA} object")
    unknown = set(spec.get("thresholds") or {}) - set(PICTURE_DEFAULTS)
    if unknown:
        raise PictureError(f"unknown thresholds {sorted(unknown)}; they are {sorted(PICTURE_DEFAULTS)}")
    th = {**PICTURE_DEFAULTS, **(spec.get("thresholds") or {})}
    if not _positive(spec.get("fps", 24)):
        raise PictureError("fps is a number above 0")
    fps = float(spec.get("fps", 24))
    inputs: dict[str, str] = {}
    video = _file(base, spec["video"], inputs) if spec.get("video") else None
    pose = _document(base, spec["pose"], inputs, "pose") if spec.get("pose") else None
    rows = [*_colour_rows(base, spec, video, fps, inputs, th), _hue_follow_row(base, spec, video, fps, inputs, th),
            *_seam_rows(base, spec, video, fps, inputs, th), *pose_metrics(pose, th)]
    return make_report("picture", inputs=inputs, thresholds=th, checks=rows)


def main(argv: Sequence[str]) -> int:
    """``picture <spec.json>``: write ``out/report.json``. Returns 0 when written (whatever the verdict), 1 when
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
        print(f"picture: the spec needs {missing}", file=sys.stderr)
        return 1
    except (OSError, ValueError, media.MediaError) as refused:
        print(f"picture: {refused}", file=sys.stderr)
        return 1
    out = Path("out")
    out.mkdir(exist_ok=True)
    (out / "report.json").write_text(json.dumps(report, indent=1))
    print(f"picture: {report['verdict']}, blockers failed: {', '.join(report['blockers_failed']) or 'none'}")
    return 0
