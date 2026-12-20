"""``measure.remake``: how close a remake is to the video it remakes, shot by shot. It judges form, never whether the
subject or the words match: those are meant to differ. The score ranks the shots of one remake, or two remakes of one
original, so the next fix goes to the worst shot. It is never a pass mark: no set of hand-ranked remakes has calibrated it.

Both videos are read at ``FPS_MAX`` frames a second or their own rate, in ``WIDTH`` pixel frames. Boundaries are the
caller's ``cuts`` and ``reference_cuts``, or the hard cuts of ``measure.detect_cuts`` plus the gradual ones of
``rea_video/transitions.py`` (Apache-2.0, modified; its LICENSE and NOTICE are beside it). Shots pair in order, or by
``map``. Five lanes, each 0 to 1 a pair, the pair's total their mean:

- ``rhythm``: the length difference. The start difference is reported beside it and not scored, since one long shot moves
  every later start. With ``length free`` both videos are first scaled to one length.
- ``transition``: the kind at the shot's head, its direction and its length.
- ``movement``: which way and how fast the moving part of the picture goes, at the same share of both shots. A shot too
  short, too plain or too unsteady (handheld) to read is ``not_applicable``, never a low score.
- ``framing``: place and size of the largest face when both shots have one, else of the moving area, else of the detail.
- ``colour``: the distance between the two shots' mean colour and contrast, in CIE Lab.

Writes ``out/metrics.json`` (``studio.report.v1``) and ``out/pairs.png`` (the five lowest pairs, original above, remake
below, both at the middle of the shot). NumPy and Pillow; OpenCV only for the face finder."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import os
import subprocess
import sys
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np


def _beside(name: str, path: Path) -> Any:
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


try:
    from . import measure as mm
    from .rea_video import transitions as tr
except ImportError:   # loaded by path from tool_run.py (``-I``)
    _HERE = Path(__file__).resolve().parent
    mm = _beside("render_measure", _HERE / "measure.py")
    tr = _beside("render_rea_transitions", _HERE / "rea_video" / "transitions.py")
rr = mm.rr

OP = "measure.remake"
TOOL = "render-box remake v1"
OUT = Path("out")
LANES = ("rhythm", "transition", "movement", "framing", "colour")
WIDTH = 128              # the longer side of the frames everything but faces is read on
FPS_MAX = 30.0
MAX_SECONDS = 180.0
MAX_SHOTS = 240
WORST = 5
LENGTH_TOLERANCE = 0.10  # of the original's length, unless ``length`` is ``free``
CUT_THRESHOLD = 0.25     # measure.cuts' default
MOVING_CUT_RATIO = 2.0   # a cut beside movement stands this many times above every change near it
RHYTHM_ZERO = 0.5        # a length off by this share of the original shot (never under RHYTHM_FLOOR_S) scores 0
RHYTHM_FLOOR_S = 0.5
STEPS_PER_S = 8.0        # movement is read this many times a second
MIN_STEPS = 4            # under this many steps a shot is too short to read movement in
BLOCK = 16               # pixels a side of one movement block
REACH = 6                # pixels a block may move in one step, beyond the whole picture's own shift
TEXTURE = 5.0            # grey levels of spread a block needs before its movement can be read
MOVED = 0.35             # pixels a step that count as movement
STILL = 0.03             # shares of the frame a second: slower than this is a still shot
UNSTEADY = 0.6           # a shot whose direction changes this much from step to step is handheld or shaking
CURVE = 12               # points a movement curve is compared at
PLACE_ZERO = 0.35        # shares of the frame: a subject this far off scores 0 for place
SIZE_ZERO = 4.0          # times larger or smaller: scores 0 for size
COLOUR_ZERO = 40.0       # CIE Lab distance that scores 0
FACE_MODEL = "opencv-zoo/face_detection_yunet/face_detection_yunet_2023mar.onnx"
FACE_WIDTH = 640
THRESHOLDS = {"length_tolerance": LENGTH_TOLERANCE, "rhythm_zero": RHYTHM_ZERO, "rhythm_floor_s": RHYTHM_FLOOR_S,
              "still": STILL, "unsteady": UNSTEADY, "place_zero": PLACE_ZERO, "size_zero": SIZE_ZERO,
              "colour_zero": COLOUR_ZERO, "cut_threshold": CUT_THRESHOLD, "moving_cut_ratio": MOVING_CUT_RATIO}
NOTE = "a ranking of shots, never a pass mark: no hand-ranked remakes have calibrated it"


class Absent(Exception):
    """The image lacks a part this op needs."""


class Refusal(Exception):
    """The call cannot be run as asked."""


class Failure(Exception):
    """An input that gave no answer worth using."""


# -- reading one video -------------------------------------------------------------------------------------------------

def _probe(path: str, ffprobe: str) -> tuple[int, int, float]:
    """The picture's shown size and the video's length in seconds."""
    try:
        done = subprocess.run([ffprobe, "-v", "error", "-select_streams", "v:0", "-show_entries",
                               "stream=width,height,duration:stream_side_data=rotation:format=duration", "-of", "json", path],
                              capture_output=True, check=True, timeout=120)
        doc = json.loads(done.stdout)
        stream = doc["streams"][0]
        w, h = int(stream["width"]), int(stream["height"])
        seconds = float(stream.get("duration") or doc["format"]["duration"])
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, IndexError) as error:
        raise Failure(f"BAD_INPUT {path} has no readable video stream: {str(error)[:200]}") from None
    turned = any(abs(int(side.get("rotation") or 0)) % 180 == 90 for side in stream.get("side_data_list") or [])
    return (h, w, seconds) if turned else (w, h, seconds)


def small_size(w: int, h: int, longest: int = WIDTH) -> tuple[int, int]:
    scale = longest / max(w, h)
    return max(32, 2 * round(w * scale / 2)), max(32, 2 * round(h * scale / 2))


def decode(path: str, tools: Mapping[str, str], max_seconds: float) -> tuple[np.ndarray, float]:
    """Every frame as small RGB (frames, down, across, 3), and the frame rate read."""
    for name in ("ffmpeg", "ffprobe"):
        if not tools.get(name):
            raise Absent(f"this engine has no {name}")
    w, h, seconds = _probe(path, tools["ffprobe"])
    if seconds > max_seconds + 0.5:
        raise Failure(f"BAD_INPUT {path} runs {seconds:.1f} s and max_seconds is {max_seconds:g}: cut it into parts first")
    try:
        fps = min(FPS_MAX, mm.video_fps(path, tools["ffprobe"]))
    except mm.MeasureFailure as failure:
        raise Failure(str(failure)) from None
    sw, sh = small_size(w, h)
    try:
        done = subprocess.run([tools["ffmpeg"], "-v", "error", "-nostdin", "-i", path, "-map", "0:v:0", "-vf",
                               f"fps={fps:.6f},scale={sw}:{sh}:flags=area,format=rgb24", "-f", "rawvideo", "-"],
                              capture_output=True, check=True, timeout=900)
    except (OSError, subprocess.SubprocessError) as error:
        raise Failure(f"BAD_INPUT {path} could not be decoded: {str(error)[:200]}") from None
    size = sw * sh * 3
    n = len(done.stdout) // size
    if not n:
        raise Failure(f"BAD_INPUT {path} decoded to no frame")
    return np.frombuffer(done.stdout[:n * size], np.uint8).reshape(n, sh, sw, 3), fps


def grey_of(rgb: np.ndarray) -> list[np.ndarray]:
    return [np.clip(f.astype(np.float32) @ np.array((0.299, 0.587, 0.114), np.float32) + 0.5, 0, 255).astype(np.uint8) for f in rgb]


def moving_cuts(grey: Sequence[np.ndarray], diffs: Sequence[float], known: set[int]) -> list[int]:
    """Cuts into or out of a moving shot, which ``detect_cuts`` leaves out because the movement around them is large: a
    peak of at least ``MOVING_CUT_RATIO`` times the change on both sides where most of the picture is new, and neither
    movement nor a change of light explains it."""
    out = []
    for i in range(1, len(diffs)):
        near = [diffs[k] for k in range(max(1, i - 3), min(len(diffs), i + 4)) if k != i]
        if diffs[i] < mm.SOFT_CUT_FLOOR or not near or diffs[i] < MOVING_CUT_RATIO * max(near) or any(abs(i - k) <= 3 for k in known):
            continue
        a, b = grey[i - 1], grey[i]
        if float((tr.block_diff(a, b) > 10).mean()) >= tr.MIN_CHANGED and not tr.same_structure(a, b) and not tr.motion_explains(a, b):
            out.append(i)
    return out


def boundaries(grey: Sequence[np.ndarray], fps: float, cuts: Sequence[float] | None) -> list[dict[str, Any]]:
    """Each change of shot: ``{frame, start, end, type, ...}``: the first frame of the new shot, and the last old and
    first new frame around it. ``cuts`` (seconds) names them; otherwise they are found."""
    n = len(grey)
    if cuts is None:
        small = [np.clip(tr.area(g, (64, 36)), 0, 255).astype(np.uint8).tobytes() for g in grey]
        hard, flashes, diffs = mm.detect_cuts(small, CUT_THRESHOLD)
        hard = sorted({f for f in hard if 0 < f < n} | set(moving_cuts(grey, diffs, {*hard, *flashes})))
        known = {f: None for f in hard}
    else:
        hard = sorted({round(float(c) * fps) for c in cuts})
        if any(not 0 < f < n for f in hard):
            raise Failure(f"a cut lies outside the video, which runs {n / fps:.2f} s")
        known = {f: None for f in hard}
    y0, y1, x0, x1 = tr.crop_box(list(grey), len(hard))
    T = [g[y0:y1, x0:x1] for g in grey]
    if cuts is None:
        known.update({mid: (a, z) for a, z, mid in tr.find_gradual(T, fps, hard) if mid not in known})
    order, found = sorted(known), []
    for i, b in enumerate(order):
        lo, hi = order[i - 1] if i else 0, (order[i + 1] if i + 1 < len(order) else n) - 1
        # a boundary the caller names may be a ramp, so its span is looked for; a cut the detector saw is one already
        gradual = known[b] or cuts is not None
        s, e = known[b] or tr.span(T, b, fps, lo, hi, "gradual" if gradual else "cut")
        s, e = max(lo, min(s, b - 1)), min(hi, max(e, b))
        kind = tr.classify(T, s, e, fps, "gradual" if gradual else "cut")
        if kind["type"] == "cut" or (kind["type"] == "effect" and not gradual):
            kind, s, e = {"type": "cut"}, b - 1, b      # a busy shot around a cut says nothing about the cut
        found.append({"frame": b, "start": s, "end": e, **kind})
    return found


def shots_of(n: int, fps: float, found: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """The shots between the boundaries. ``first`` and ``last`` are the frames that show this shot alone, so a dissolve
    is in neither neighbour's movement, framing or colour."""
    edges = [0, *(b["frame"] for b in found), n]
    out = []
    for i, (a, z) in enumerate(zip(edges, edges[1:])):
        head, tail = found[i - 1] if i else None, found[i] if i < len(found) else None
        first, last = head["end"] if head else 0, tail["start"] if tail else n - 1
        if last - first < 1:
            first, last = a, z - 1
        out.append({"shot": i + 1, "start_s": a / fps, "length_s": (z - a) / fps, "first": first, "last": max(first, last),
                    "head": None if head is None else {**{k: v for k, v in head.items() if k not in ("frame", "start", "end")},
                                                       "seconds": round((head["end"] - head["start"]) / fps, 3)}})
    return out


# -- movement ----------------------------------------------------------------------------------------------------------

def _whole_shift(a: np.ndarray, b: np.ndarray) -> tuple[int, int]:
    """The whole picture's shift from a to b in pixels (across, down), by phase correlation; (0, 0) when that shift does
    not bring the two frames closer."""
    h, w = a.shape
    window = np.outer(np.hanning(h), np.hanning(w))
    cross = np.fft.rfft2((b - b.mean()) * window) * np.conj(np.fft.rfft2((a - a.mean()) * window))
    peak = np.fft.irfft2(cross / (np.abs(cross) + 1e-6), s=(h, w))
    y, x = np.unravel_index(int(np.argmax(peak)), peak.shape)
    dy, dx = (int(y) - h if y > h // 2 else int(y)), (int(x) - w if x > w // 2 else int(x))
    if abs(dx) > w // 3 or abs(dy) > h // 3 or (dx == 0 and dy == 0):
        return 0, 0
    ya, yb = slice(max(0, -dy), h - max(0, dy)), slice(max(0, dy), h - max(0, -dy))
    xa, xb = slice(max(0, -dx), w - max(0, dx)), slice(max(0, dx), w - max(0, -dx))
    return (dx, dy) if float(np.abs(b[yb, xb] - a[ya, xa]).mean()) < 0.6 * float(np.abs(b - a).mean()) else (0, 0)


def step_movement(a: np.ndarray, b: np.ndarray) -> tuple[np.ndarray, np.ndarray] | None:
    """What moves from grey frame a to b: ``(vector, moving)``. ``vector`` is (across, down, zoom) of the moving blocks,
    shares of the frame's longer side; ``moving`` marks them on the block grid. None when no block has detail to follow."""
    a, b = a.astype(np.float32), b.astype(np.float32)
    h, w = a.shape
    gy, gx = max(2, h // BLOCK), max(2, w // BLOCK)
    bh, bw = h // gy, w // gx
    blocks = a[:gy * bh, :gx * bw].reshape(gy, bh, gx, bw)
    textured = blocks.std(axis=(1, 3)) >= TEXTURE
    if int(textured.sum()) < 2:
        return None
    shift = _whole_shift(a, b)
    best = np.full((gy, gx), np.inf, np.float32)
    flow = np.zeros((gy, gx, 2), np.float32)
    here = None
    for cx, cy in dict.fromkeys(((0, 0), shift)):
        pad = REACH + max(abs(cx), abs(cy)) + 1
        wide = np.pad(b, pad, mode="edge")
        span = range(-REACH - 1, REACH + 2)
        cost = np.empty((len(span), len(span), gy, gx), np.float32)
        for i, dy in enumerate(span):
            for j, dx in enumerate(span):
                moved = wide[pad + cy + dy:pad + cy + dy + gy * bh, pad + cx + dx:pad + cx + dx + gx * bw]
                cost[i, j] = np.abs(moved - a[:gy * bh, :gx * bw]).reshape(gy, bh, gx, bw).mean(axis=(1, 3))
        if here is None:
            here = cost[REACH + 1, REACH + 1].copy()
        for y in range(gy):
            for x in range(gx):
                inner = cost[1:-1, 1:-1, y, x]
                i, j = np.unravel_index(int(np.argmin(inner)), inner.shape)
                low = float(inner[i, j])
                if low >= best[y, x] - 1e-3:
                    continue
                best[y, x] = low
                i, j = i + 1, j + 1
                up, down, left, right = cost[i - 1, j, y, x], cost[i + 1, j, y, x], cost[i, j - 1, y, x], cost[i, j + 1, y, x]
                # the lowest point between whole pixels, for the V a difference cost makes
                fy = 0.5 * float(up - down) / max(1e-6, float(max(up, down)) - low)
                fx = 0.5 * float(left - right) / max(1e-6, float(max(left, right)) - low)
                flow[y, x] = (cx + j - REACH - 1 + fx, cy + i - REACH - 1 + fy)
    # a block moved when its picture is found elsewhere clearly better than where it was: grain alone does not move one
    moving = textured & (np.hypot(flow[..., 0], flow[..., 1]) >= MOVED) & (here > 1.0) & (best < 0.8 * here)
    count = int(moving.sum())
    if not count:
        return np.zeros(3), moving
    ys, xs = np.nonzero(moving)
    longer = max(h, w)
    v = flow[ys, xs] / longer
    px, py = ((xs + 0.5) * bw - w / 2) / longer, ((ys + 0.5) * bh - h / 2) / longer
    if count >= 6 and float(np.ptp(px)) > 0.3 and float(np.ptp(py)) > 0.15:   # enough of the picture moves to tell a zoom
        rows = np.concatenate([np.stack([np.ones(count), np.zeros(count), px], 1), np.stack([np.zeros(count), np.ones(count), py], 1)])
        fit = np.linalg.lstsq(rows, np.concatenate([v[:, 0], v[:, 1]]), rcond=None)[0]
        return fit, moving
    return np.array([float(np.median(v[:, 0])), float(np.median(v[:, 1])), 0.0]), moving


def movement_of(grey: Sequence[np.ndarray], fps: float, shot: Mapping[str, Any]) -> dict[str, Any]:
    """A shot's movement curve in shares of the frame a second, or ``{"unread": why}``."""
    stride = max(1, round(fps / STEPS_PER_S))
    picks = list(range(shot["first"], shot["last"] + 1, stride))
    if len(picks) < MIN_STEPS + 1:
        return {"unread": "the shot is too short to read movement in"}
    steps = [step_movement(grey[i], grey[j]) for i, j in zip(picks, picks[1:])]
    read = [s for s in steps if s is not None]
    if len(read) < 0.6 * len(steps):
        return {"unread": "the picture has too little detail to follow"}
    zero = np.zeros(3)
    v = np.array([zero if s is None else s[0] for s in steps]) * fps / stride
    speed = np.linalg.norm(v, axis=1)
    mean = float(speed.mean())
    if mean > STILL:
        smooth = np.array([v[max(0, i - 1):i + 2].mean(axis=0) for i in range(len(v))])
        if float(np.linalg.norm(v - smooth, axis=1).mean()) > UNSTEADY * mean:
            return {"unread": "the movement is too unsteady to read (handheld or shaking)"}
    where = sum((s[1].astype(np.float32) for s in read), np.zeros(read[0][1].shape, np.float32))
    return {"curve": v, "speed": speed, "where": where}


def movement_words(m: Mapping[str, Any], seconds: float) -> dict[str, Any]:
    """The curve as a person reads it: how much, which way the picture's moving part goes, when it starts and settles."""
    speed, net = m["speed"], m["curve"].mean(axis=0)
    if float(speed.mean()) <= STILL:
        return {"travel": round(float(speed.mean()) * seconds, 3), "way": "still", "starts": None, "settles": None, "easing": None}
    on = np.flatnonzero(speed >= 0.25 * speed.max())
    axis = int(np.argmax(np.abs(net)))
    way = (("right", "left"), ("down", "up"), ("closer", "away"))[axis][0 if net[axis] > 0 else 1]
    return {"travel": round(float(speed.mean()) * seconds, 3), "way": way, "starts": round(float(on[0]) / len(speed), 2),
            "settles": round(float(on[-1] + 1) / len(speed), 2), "easing": tr.easing(speed)}


def _resample(v: np.ndarray, points: int = CURVE) -> np.ndarray:
    at, old = (np.arange(points) + 0.5) / points, (np.arange(len(v)) + 0.5) / len(v)
    return np.stack([np.interp(at, old, v[:, k]) for k in range(v.shape[1])], axis=1)


# -- framing and colour ------------------------------------------------------------------------------------------------

def _spread_box(weight: np.ndarray) -> list[float] | None:
    """The box [centre across, centre down, width, height] (shares) that holds a map's weight."""
    total = float(weight.sum())
    if total <= 1e-6:
        return None
    out = []
    for axis in (0, 1):
        line = weight.sum(axis=axis) / total
        at = (np.arange(len(line)) + 0.5) / len(line)
        centre = float((line * at).sum())
        out.append((centre, min(1.0, max(0.05, math.sqrt(12.0 * float((line * (at - centre) ** 2).sum()) + 1.0 / len(line) ** 2)))))
    (cx, w), (cy, h) = out
    return [round(x, 4) for x in (cx, cy, w, h)]


def detail_box(frame: np.ndarray) -> list[float] | None:
    g = frame.astype(np.float32)
    edges = np.abs(np.diff(g, axis=1))[:-1] + np.abs(np.diff(g, axis=0))[:, :-1]
    return _spread_box(np.where(edges > 12, edges, 0))


def colour_of(rgb: np.ndarray, shot: Mapping[str, Any]) -> tuple[np.ndarray, float]:
    """The shot's mean colour in Lab and its contrast (the spread of lightness, in the same units)."""
    picks = np.unique(np.linspace(shot["first"], shot["last"], num=min(8, shot["last"] - shot["first"] + 1)).astype(int))
    pixels = rgb[picks].astype(np.float32)
    mean = [int(round(float(c))) for c in pixels.mean(axis=(0, 1, 2))]
    return np.array(mm._lab(*mean)), float((pixels @ np.array((0.2126, 0.7152, 0.0722), np.float32)).std()) * 100 / 255


class Faces:
    """The largest face of one frame, [centre across, centre down, width, height] in shares, by YuNet where the image
    carries it. ``ready`` is why not, when it cannot run: framing then reads the moving area."""

    def __init__(self, models: str | None) -> None:
        self.why, self._cv2, self._path = None, None, None
        path = Path(models) / FACE_MODEL if models else None
        if path is None or not path.exists():
            self.why = "no face finder here: framing is read from what moves or has detail"
            return
        try:
            import cv2  # noqa: PLC0415
        except ImportError:
            self.why = "no OpenCV here: framing is read from what moves or has detail"
            return
        self._cv2, self._path = cv2, path

    def largest(self, picture: np.ndarray | None) -> list[float] | None:
        if self._cv2 is None or picture is None:
            return None
        h, w = picture.shape[:2]
        _, faces = self._cv2.FaceDetectorYN.create(str(self._path), "", (w, h), 0.6, 0.3, 5000).detect(
            np.ascontiguousarray(picture[:, :, ::-1]))
        if faces is None or not len(faces):
            return None
        x, y, fw, fh = (float(v) for v in max(faces, key=lambda f: f[2] * f[3])[:4])
        return [round(v, 4) for v in ((x + fw / 2) / w, (y + fh / 2) / h, fw / w, fh / h)]


def still(path: str, seconds: float, tools: Mapping[str, str], longest: int = FACE_WIDTH) -> np.ndarray | None:
    """One frame at ``seconds`` as RGB, its longer side ``longest``; None when FFmpeg gives none there."""
    w, h, _ = _probe(path, tools["ffprobe"])
    sw, sh = small_size(w, h, longest)
    done = subprocess.run([tools["ffmpeg"], "-v", "error", "-nostdin", "-ss", f"{max(0.0, seconds):.4f}", "-i", path, "-map", "0:v:0",
                           "-frames:v", "1", "-vf", f"scale={sw}:{sh}:flags=area,format=rgb24", "-f", "rawvideo", "-"],
                          capture_output=True, timeout=120)
    if done.returncode or len(done.stdout) < sw * sh * 3:
        return None
    return np.frombuffer(done.stdout[:sw * sh * 3], np.uint8).reshape(sh, sw, 3)


class Video:
    """One side, read: its shots with everything the lanes compare."""

    def __init__(self, rgb: np.ndarray, fps: float, cuts: Sequence[float] | None = None,
                 face_at: Any = None) -> None:
        self.rgb, self.fps, self.grey = rgb, fps, grey_of(rgb)
        self.seconds = len(rgb) / fps
        self.shots = shots_of(len(rgb), fps, boundaries(self.grey, fps, cuts))
        if len(self.shots) > MAX_SHOTS:
            raise Failure(f"{len(self.shots)} shots were found and at most {MAX_SHOTS} are compared: cut the video into parts")
        for shot in self.shots:
            middle = (shot["first"] + shot["last"]) // 2
            shot["middle_s"] = middle / fps
            shot["movement"] = movement_of(self.grey, fps, shot)
            shot["boxes"] = {"face": face_at(shot["middle_s"]) if face_at else None, "detail": detail_box(self.grey[middle]),
                             "moving_area": _spread_box(shot["movement"]["where"]) if "where" in shot["movement"] else None}
            shot["colour"] = colour_of(rgb, shot)

    @property
    def blank(self) -> bool:
        return len(self.rgb) < 2 or max(float(g.std()) for g in self.grey[::max(1, len(self.grey) // 48)]) < 2.0


# -- the lanes ---------------------------------------------------------------------------------------------------------
# Each takes (remake's shot, original's shot) and returns (score or None, readings, reason).

def _clip(x: float) -> float:
    return round(min(1.0, max(0.0, x)), 4)


def rhythm(new: Mapping[str, Any], old: Mapping[str, Any], scale: float) -> tuple[float, dict, str]:
    start, length = new["start_s"] * scale - old["start_s"], new["length_s"] * scale - old["length_s"]
    score = _clip(1 - abs(length) / max(RHYTHM_FLOOR_S, RHYTHM_ZERO * old["length_s"]))
    return score, {"start_difference_s": round(start, 3), "length_difference_s": round(length, 3)}, (
        f"{abs(length):.2f} s {'longer' if length > 0 else 'shorter'} than the original's {old['length_s']:.2f} s")


def transition(new: Mapping[str, Any], old: Mapping[str, Any]) -> tuple[float | None, dict, str]:
    a, b = new["head"], old["head"]
    said = {"remake": a, "original": b}
    if a is None and b is None:
        return None, said, "both shots open their video"
    if a is None or b is None:
        return 0.0, said, "one shot opens its video and the other follows a change of shot"
    names = [" ".join(str(t[k]) for k in ("type", "direction", "via") if t.get(k)) for t in (a, b)]
    if a["type"] != b["type"]:
        score = 0.3 if a["type"] in tr.REPLACING and b["type"] in tr.REPLACING else 0.0
        return score, said, f"a {names[0]} where the original has a {names[1]}"
    if a["type"] == "cut":
        return 1.0, said, "the same cut"
    same_way = all(a.get(k) == b.get(k) for k in ("direction", "via"))
    longer = max(a["seconds"], b["seconds"])
    near = min(a["seconds"], b["seconds"]) / longer if longer > 0 else 1.0
    return _clip((0.6 if same_way else 0.3) + 0.4 * near), said, (
        f"a {names[0]} of {a['seconds']:.2f} s where the original has a {names[1]} of {b['seconds']:.2f} s")


def movement(new: Mapping[str, Any], old: Mapping[str, Any]) -> tuple[float | None, dict, str]:
    sides = (("remake", new), ("original", old))
    unread = [f"{name}: {shot['movement']['unread']}" for name, shot in sides if "unread" in shot["movement"]]
    if unread:
        return None, {}, "; ".join(unread)
    said = {name: movement_words(shot["movement"], shot["length_s"]) for name, shot in sides}
    a, b = (_resample(shot["movement"]["curve"]) for _, shot in sides)
    speeds = [float(np.linalg.norm(v, axis=1).mean()) for v in (a, b)]
    if max(speeds) <= STILL:
        return 1.0, said, "both shots are still"
    apart = float(np.linalg.norm(a - b, axis=1).mean())
    # noise around a still picture is not movement: what lies under STILL on both sides is taken off the difference
    score = _clip(1 - max(0.0, apart - min(STILL, 0.1 * max(speeds))) / max(speeds[0] + speeds[1], STILL))
    words = [f"{said[n]['way']}" + (f" {said[n]['travel']:.2f} of the frame" if said[n]["way"] != "still" else "") for n, _ in sides]
    return score, said, f"moves {words[0]} where the original moves {words[1]}"


def framing(new: Mapping[str, Any], old: Mapping[str, Any]) -> tuple[float | None, dict, str]:
    for kind in ("face", "moving_area", "detail"):
        a, b = new["boxes"][kind], old["boxes"][kind]
        if a and b:
            break
    else:
        return None, {}, "neither a face, a moving area nor detail in both shots"
    place = math.hypot(a[0] - b[0], a[1] - b[1])
    size = math.sqrt((a[2] * a[3]) / (b[2] * b[3]))
    score = _clip(1 - 0.5 * min(1.0, place / PLACE_ZERO) - 0.5 * min(1.0, abs(math.log(size)) / math.log(SIZE_ZERO)))
    return score, {"read_from": kind, "remake": a, "original": b}, (
        f"the {kind.replace('_', ' ')} sits {place:.2f} of the frame away and is {size:.2f} times the size")


def colour(new: Mapping[str, Any], old: Mapping[str, Any]) -> tuple[float, dict, str]:
    (a, ca), (b, cb) = new["colour"], old["colour"]
    apart = math.sqrt(float(((a - b) ** 2).sum()) + (ca - cb) ** 2)
    return _clip(1 - apart / COLOUR_ZERO), {"distance": round(apart, 2)}, f"mean colour and contrast are {apart:.1f} Lab units apart"


def pairing(new: int, old: int, given: Sequence[float] | None) -> tuple[list[tuple[int, int]], list[int], list[int]]:
    """(remake shot, original shot) pairs from 0, the originals named as dropped, and the originals nobody accounts for."""
    if given is None:
        both = min(new, old)
        return [(i, i) for i in range(both)], [], list(range(both, old))
    marks = [int(m) for m in given]
    if any(m != g for m, g in zip(marks, given)) or len(marks) != old or any(not 0 <= m <= new for m in marks):
        raise Failure(f"map has one whole number for each of the original's {old} shots: the remake's shot that remakes it "
                      f"(1 to {new}), or 0 for a shot left out")
    used = [m for m in marks if m]
    if len(set(used)) != len(used):
        raise Failure("map names one of the remake's shots twice")
    return [(m - 1, i) for i, m in enumerate(marks) if m], [i for i, m in enumerate(marks) if not m], []


def compare(new: Video, old: Video, *, shot_map: Sequence[float] | None = None, length: str = "match",
            notes: Sequence[str] = ()) -> tuple[list, dict, dict]:
    """``(checks, quality, remake)``: the report's checks, each lane's mean, and the pairs behind them."""
    scale = old.seconds / new.seconds if length == "free" else 1.0
    pairs, dropped, missing = pairing(len(new.shots), len(old.shots), shot_map)
    rows = []
    for a, b in pairs:
        x, y = new.shots[a], old.shots[b]
        lanes = {"rhythm": rhythm(x, y, scale), "transition": transition(x, y), "movement": movement(x, y),
                 "framing": framing(x, y), "colour": colour(x, y)}
        scores = {k: v[0] for k, v in lanes.items()}
        read = [s for s in scores.values() if s is not None]
        low = min((k for k in LANES if scores[k] is not None), key=lambda k: scores[k])
        rows.append({"remake_shot": a + 1, "original_shot": b + 1,
                     "remake": {"start_s": round(x["start_s"], 3), "length_s": round(x["length_s"], 3)},
                     "original": {"start_s": round(y["start_s"], 3), "length_s": round(y["length_s"], 3)},
                     "scores": scores, "total": round(sum(read) / len(read), 4),
                     "readings": {k: v[1] for k, v in lanes.items()},
                     "not_applicable": {k: v[2] for k, v in lanes.items() if v[0] is None},
                     "reason": "no difference measured" if scores[low] == 1 else f"{low}: {lanes[low][2]}",
                     "_middle": (x["middle_s"], y["middle_s"])})
    checks, quality = [], {}
    both = [len(new.rgb), len(old.rgb)]
    blank = [n for n, v in (("remake", new), ("original", old)) if v.blank]
    checks.append(rr.check("R01_both_have_a_picture", "blocker", "fail" if blank else "pass", both, 2, tool=TOOL,
                           reason=f"{' and '.join(blank)}: one flat colour or a single frame" if blank else None))
    checks.append(rr.check("R02_every_original_shot_placed", "blocker", "fail" if missing else "pass", len(missing), 0, tool=TOOL,
                           where=[{"t0": round(old.shots[i]["start_s"], 3),
                                   "t1": round(old.shots[i]["start_s"] + old.shots[i]["length_s"], 3)} for i in missing[:20]],
                           reason=(f"original shots {', '.join(str(i + 1) for i in missing[:20])} have no shot in the remake: name them in "
                                   "map (0 for one left out), or give cuts if a cut was misread") if missing else None))
    off = new.seconds / old.seconds - 1
    if length == "free":
        checks.append(rr.check("R03_total_length", "blocker", "not_applicable", round(off, 4), LENGTH_TOLERANCE, tool=TOOL,
                               reason="length is free: both videos are scaled to one length"))
    else:
        checks.append(rr.check("R03_total_length", "blocker", "pass" if abs(off) <= LENGTH_TOLERANCE else "fail", round(off, 4),
                               LENGTH_TOLERANCE, tool=TOOL))
    means = {}
    for lane in LANES:
        read = [(r["scores"][lane], r) for r in rows if r["scores"][lane] is not None]
        name = f"R1{LANES.index(lane)}_{lane}"
        if not read:
            checks.append(rr.check(name, "warning", "not_applicable", None, None, tool=TOOL,
                                   reason=(rows[0]["not_applicable"][lane] if rows else "no pair of shots")))
            continue
        means[lane] = round(sum(s for s, _ in read) / len(read), 4)
        worst = min(read, key=lambda sr: sr[0])[1]
        checks.append(rr.check(name, "warning", "pass", means[lane], None, tool=TOOL,
                               where=[{"t0": worst["remake"]["start_s"],
                                       "t1": round(worst["remake"]["start_s"] + worst["remake"]["length_s"], 3)}]))
        quality[name] = means[lane]
    total = round(sum(means.values()) / len(means), 4) if means else 0.0
    for c in checks:     # the blockers carry the lanes' own mean, so passing them never lifts the score
        if c["kind"] == "blocker":
            quality[c["id"]] = total
    ranked = sorted(rows, key=lambda r: (r["total"], r["original_shot"]))
    by_lane = {lane: [r["original_shot"] for r in sorted((r for r in rows if r["scores"][lane] is not None),
                                                         key=lambda r: (r["scores"][lane], r["original_shot"]))][:WORST] for lane in LANES}
    remake = {"meaning": NOTE, "length": length, "total": total, "lanes": means, "shots": {"remake": len(new.shots), "original": len(old.shots)},
              "pairs": rows, "worst": [{k: r[k] for k in ("remake_shot", "original_shot", "total", "reason")} for r in ranked[:WORST]],
              "worst_by_lane": by_lane, "dropped": [i + 1 for i in dropped], "unplaced": [i + 1 for i in missing],
              "added": [i + 1 for i in range(len(new.shots)) if i not in {a for a, _ in pairs}], "notes": list(notes)}
    return checks, quality, remake


# -- the sheet and the call --------------------------------------------------------------------------------------------

def sheet(cells: Sequence[tuple[str, np.ndarray | None, np.ndarray | None]], path: Path) -> None:
    """Each pair a column: its line of text, the original above, the remake below."""
    from PIL import Image, ImageDraw  # noqa: PLC0415
    wide, gap, line = 320, 12, 34
    pictures = [[None if p is None else Image.fromarray(p) for p in (old, new)] for _, old, new in cells]
    fitted = [[None if p is None else p.resize((wide, max(1, round(p.height * wide / p.width))), Image.Resampling.LANCZOS) for p in c]
              for c in pictures]
    rows = [max([c[r].height for c in fitted if c[r] is not None], default=180) for r in (0, 1)]
    out = Image.new("RGB", (gap + len(cells) * (wide + gap), line + rows[0] + gap + rows[1] + gap), (24, 24, 24))
    draw = ImageDraw.Draw(out)
    for i, ((text, _, _), column) in enumerate(zip(cells, fitted)):
        x = gap + i * (wide + gap)
        draw.text((x, 10), text, fill=(235, 235, 235))
        for picture, y in zip(column, (line, line + rows[0] + gap)):
            if picture is not None:
                out.paste(picture, (x, y))
    out.save(path, format="PNG")


def code_digest() -> str:
    h = hashlib.sha256()
    for path in (Path(__file__), Path(tr.__file__), Path(mm.__file__), Path(rr.__file__)):
        h.update(path.read_bytes())
    return h.hexdigest()


def rank(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """One call in the current folder: ``out/metrics.json`` and ``out/pairs.png``; returns the call's notes."""
    names = {"remake": str(params["candidate"]), "original": str(params["reference"])}
    longest = float(params.get("max_seconds") or MAX_SECONDS)
    faces = Faces(tools.get("models"))
    cuts = {"remake": params.get("cuts"), "original": params.get("reference_cuts")}
    sides = {}
    for side, path in names.items():
        rgb, fps = decode(path, tools, longest)
        sides[side] = Video(rgb, fps, cuts[side],
                            None if faces.why else lambda t, path=path: faces.largest(still(path, t, tools)))
    checks, quality, remake = compare(sides["remake"], sides["original"], shot_map=params.get("map"),
                                      length=params.get("length") or "match", notes=[faces.why] if faces.why else [])
    middles = {r["original_shot"]: r.pop("_middle") for r in remake["pairs"]}
    OUT.mkdir(exist_ok=True)
    cells = [(f"{w['total']:.2f}  original {w['original_shot']} / remake {w['remake_shot']}  {w['reason'].partition(':')[0]}",
              still(names["original"], middles[w["original_shot"]][1], tools), still(names["remake"], middles[w["original_shot"]][0], tools))
             for w in remake["worst"]]
    sheet(cells, OUT / "pairs.png")
    doc = rr.metrics_doc(OP, inputs={p: mm.sha256_file(p) for p in names.values()}, thresholds=THRESHOLDS, checks=checks,
                         code_digest=code_digest(), quality=quality, extra={"remake": remake})
    problems = rr.metrics_problems(doc)
    if problems:     # a measure that breaks its own record's rules is a bug, never a report
        raise Failure(f"the report breaks its rules: {problems[0]}")
    text = json.dumps(doc, sort_keys=True, indent=1) + "\n"
    (OUT / "metrics.json").write_text(text)
    folder = os.environ.get("RENDER_OP_RUN")
    if folder and Path(folder).is_dir():
        (Path(folder) / "metrics.json").write_text(text)
        (Path(folder) / "events.jsonl").write_text(rr.events_text(
            [rr.event(0, "measure.scored", OP, {"score": doc["score"], "verdict": doc["verdict"]})]))
    return {"score": doc["score"], "verdict": doc["verdict"], "worst": remake["worst"][:1], "meaning": NOTE}
