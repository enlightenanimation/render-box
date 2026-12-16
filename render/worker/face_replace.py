"""Plate-based face replacement on CPU: track faces, warp an approved donor plate onto one track, composite.

The ``video.face_replace`` op's method. ``tool_run.py face_replace`` calls ``run(spec, workdir)`` with the image's
FFmpeg and ffprobe (``spec["tools"]``), its Face Landmarker model (``spec["model"]``) and the video codec of the matte
and the composite (``spec["codec"]``: ``h264``, libx264 in MP4, the default, or ``vp9``, libvpx in WebM, on an image
without libx264); it also runs as a script, ``python face_replace.py <spec.json> [workdir]``. It needs numpy, MediaPipe
(Face Landmarker, ``face_landmarker.task``) and FFmpeg/ffprobe. MediaPipe is imported only inside ``FaceTracker``, and
numpy only where it is installed, so the params, the track association and the codec choice load and test with the
standard library alone; the mattes, warp, colour and composite need numpy. Every FFmpeg and ffprobe input is opened
with ``-protocol_whitelist file,pipe``: a playlist among the inputs reaches no network.

Stages, each written as its own editable output under ``out/``:

1. track    ``out/track.json``: every face on every frame (478 landmarks in pixels, box, yaw) with a track id that stays
            the same for one person across frames, a missed detection or a head turn (``Tracker``). The landmarker
            looks at a crop around each live track, at the whole frame, and at a sweep of tiles (``tile_grid``): its
            detector misses faces under about a tenth of the frame height, which is every face in a wide two-shot.
            Identity never crosses a shot cut: a person who comes back after more than ``max_gap_s`` gets a new id.
2. matte    ``out/matte.mp4`` (``.webm`` with ``vp9``; white keeps) and ``out/matte.json`` (the feather and erosion that made it): the chosen
            track's face oval, eroded, feathered, less an optional occlusion matte (``video.segment``'s mask, white =
            the object that must stay in front). An ``edited_matte`` input replaces the computed matte.
3. replace  ``out/replacement.webm`` (VP9 with alpha): the donor plate warped onto the target landmarks (piecewise
            affine over a Delaunay mesh of the donor's landmarks) and colour matched in CIE Lab inside the face.
4. composite ``out/composite.mp4`` (``.webm`` with ``vp9``; and ``out/composite.mkv``, FFV1, with ``lossless``) and
            ``out/report.json``.

With both ``edited_matte`` and ``replacement`` inputs, stages 1 to 3 are skipped: a local matte correction re-renders
only the composite. An edited matte never reaches past the plate: the final alpha is the smaller of the edited matte
and the plate's own alpha (``within_plate``), and the report's ``matte.edited_pixels_beyond_plate`` counts what that cut.

Scratch disk: every input is decoded to raw frames under ``.face/``; a call whose frames would need more than
``RAW_BUDGET_BYTES`` there (``raw_frame_bytes``) is refused before it decodes anything.

The invariant this module proves on every run: a pixel whose final 8-bit alpha is 0 is copied from the decoded source
frame unchanged (``composite`` uses integer blending, so alpha 0 is an exact copy), and the report states the largest
difference found outside the matte, which must be 0. Mattes are floored to 8 bits (a feather's far tail becomes 0,
never 1/255), and a decoded edited matte's compression noise below ``matte_floor`` is cut to 0, so "outside" is a
hard, checkable set. That exact copy holds for the RGB frames and for ``composite.mkv`` (FFV1, RGB). The delivered
``composite.mp4``/``.webm`` is lossy YUV: it is converted with the source's own colour matrix and range and tagged with
the source's colour tags (``colour_args``), so outside the matte it matches the source within codec tolerance, and its
audio is the source's over exactly the frames written (``composite_audio_args``), checked after the encode
(``check_composite``).
"""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

try:  # the image's; without it the params, association and codec parts below still load and test
    import numpy as np
except ImportError:  # a contract runner with the standard library only
    np = None

OUT = "out"
#: FFmpeg's input rule here, as ``tool_run.PROTOCOL_WHITELIST``: local files and pipes only.
PROTOCOL_WHITELIST = ("-protocol_whitelist", "file,pipe")
#: The matte's and the composite's encoder and container by ``spec["codec"]``: libx264 in MP4 where the image has it,
#: else VP9 in WebM (the open image carries no H.264 encoder). The replacement is always VP9 with alpha in WebM.
CODECS = {"h264": ("mp4", "libx264", "aac"), "vp9": ("webm", "libvpx-vp9", "libopus")}
#: Where the worker image keeps the Face Landmarker model (images/render_cpu.sh).
DEFAULT_MODEL = "/opt/tools/models/face_landmarker.task"

#: MediaPipe's face-oval silhouette, as one closed loop of landmark indices (forehead, right side, chin, left side).
FACE_OVAL = (10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176,
             149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109)
#: Landmarks used for the yaw proxy: nose tip and the two outer cheek points.
NOSE_TIP, CHEEK_RIGHT, CHEEK_LEFT = 1, 234, 454
#: The mesh landmarks (the last ten of 478 are the irises, which the warp does not need).
MESH_POINTS = 468

#: Each param: (default, minimum, maximum). Inputs are named separately (``INPUT_PARAMS``).
PARAMS: dict[str, tuple[Any, Any, Any]] = {
    "track": (None, 1, 64),                 # which track to replace; default the one seen on most frames
    "start": (0.0, 0.0, 86_400.0),          # seconds into the video
    "max_frames": (300, 1, 1800),
    "max_faces": (4, 1, 8),
    "max_side": (1920, 256, 3840),          # longer side of the working frames; larger sources are scaled down
    "feather": (0.04, 0.0, 0.25),           # Gaussian sigma, as a fraction of the face width
    "erode": (0.06, 0.0, 0.25),             # erosion of the oval before feathering, as a fraction of the face width
    "colour_strength": (1.0, 0.0, 1.0),     # 0 keeps the donor's colour, 1 takes the target's mean and spread
    "smooth": (0.5, 0.0, 0.95),             # landmark smoothing for the warp (exponential, per track)
    "max_gap_s": (1.0, 0.0, 5.0),           # a track survives this long without a detection
    "tile_px": (480, 0, 2048),              # side of the sweep tiles for small faces; 0 turns the sweep off, else
                                            # at least MIN_TILE_PX
    "occlusion_grow_px": (3, 0, 32),
    "occlusion_feather_px": (1.5, 0.0, 16.0),
    "matte_floor": (8, 0, 64),              # a decoded edited matte below this is 0, above 255 - this is 255
    "crf": (16, 0, 40),
    "lossless": (False, None, None),        # also write out/composite.mkv (FFV1) and check it decodes bit-exact
}
INPUT_PARAMS = ("video", "donor", "occlusion", "edited_matte", "replacement", "consent")
#: The smallest sweep tile: ``crop_around``'s least crop. Smaller tiles find nothing a 160 px tile misses, and each
#: one is a landmarker call (16 px tiles at 1080p would be 14,400 calls a sweep).
MIN_TILE_PX = 160
#: The most raw frame bytes one call may decode to its scratch folder, summed over every plane it keeps there (the
#: source, an occlusion and an edited matte, a replacement plate, the lossless check's alpha and decoded copy). Two
#: calls share a machine's disk (``SEATS_HEAVY``), so a call over this is refused before it decodes anything: lower
#: max_frames or max_side, or cut the shot. 1800 frames of 1080p with every plane is about 45 GiB.
RAW_BUDGET_BYTES = 64 * 2 ** 30
#: Keys of the report that change from run to run (clock, memory): the verb hands them to the call's notes, and they
#: are never written into ``out/report.json``, so the declared outputs stay a function of the inputs and params.
VOLATILE = ("seconds_per_input_second", "peak_rss_mib", "timings_s")


class FaceReplaceError(Exception):
    """A call that cannot finish, with a reason a caller can act on."""


class FaceReplaceRefusal(FaceReplaceError):
    """The image's FFmpeg lacks an encoder or decoder this call needs, found before anything is decoded: the verb
    refuses the call ``NOT_IN_IMAGE`` with this message, which names the component."""


#: What a probed FFmpeg lists (``-encoders``, ``-decoders``), by path: one probe a process.
COMPONENTS: dict[str, dict[str, frozenset[str]] | None] = {}


def parse_components(listing: str) -> frozenset[str]:
    """The names in ``ffmpeg -encoders`` or ``-decoders`` output: the second word of each row whose first word is its
    flags column (the legend rows, ``V..... = Video``, are skipped)."""
    names = set()
    for line in listing.splitlines():
        words = line.split()
        if len(words) >= 2 and words[1] != "=" and re.fullmatch(r"[A-Z.|]{2,8}", words[0]):
            names.add(words[1])
    return frozenset(names)


def ffmpeg_components(ffmpeg: str) -> dict[str, frozenset[str]] | None:
    """``{"encoders", "decoders"}`` the FFmpeg at ``ffmpeg`` lists, probed once a process; None when it cannot be."""
    if ffmpeg not in COMPONENTS:
        found: dict[str, frozenset[str]] | None = {}
        for kind in ("encoders", "decoders"):
            try:
                done = subprocess.run([ffmpeg, "-nostdin", "-hide_banner", f"-{kind}"], capture_output=True, text=True,
                                      timeout=60)
            except (OSError, subprocess.SubprocessError):
                found = None
                break
            names = parse_components(done.stdout)
            if done.returncode != 0 or not names:
                found = None
                break
            found[kind] = names
        COMPONENTS[ffmpeg] = found
    return COMPONENTS[ffmpeg]


def needed_components(codec: str, *, audio: bool, composite_only: bool, lossless: bool) -> list[tuple[str, str]]:
    """``(kind, name)`` of every FFmpeg encoder and decoder a call writes or reads with (pure): the matte's and the
    composite's encoder, the audio encoder when the shot has sound, libvpx-vp9 to write the replacement (or to read
    its alpha in a composite-only call) and FFV1 for ``lossless``."""
    _, video, sound = CODECS[codec]
    need = [("encoders", video)]
    if audio:
        need.append(("encoders", sound))
    need.append(("decoders", "libvpx-vp9") if composite_only else ("encoders", "libvpx-vp9"))
    if lossless:
        need.append(("encoders", "ffv1"))
    return need


def check_components(ffmpeg: str, need: Sequence[tuple[str, str]]) -> None:
    """Refuse (``FaceReplaceRefusal``) a call whose components the image's FFmpeg does not list."""
    listed = ffmpeg_components(ffmpeg)
    if listed is None:
        return
    missing = [f"{kind[:-1]} {name}" for kind, name in need if name not in listed[kind]]
    if missing:
        raise FaceReplaceRefusal(f"this image's FFmpeg has no {' and no '.join(missing)}, which this call needs")


# ---------------------------------------------------------------------------------------------------------------------
# Params


def options(params: Mapping[str, Any]) -> dict[str, Any]:
    """The call's options: every ``PARAMS`` entry, defaulted and range-checked; unknown keys are refused."""
    unknown = set(params) - set(PARAMS) - set(INPUT_PARAMS)
    if unknown:
        raise FaceReplaceError(f"unknown params: {sorted(unknown)}")
    chosen: dict[str, Any] = {}
    for key, (default, low, high) in PARAMS.items():
        value = params.get(key, default)
        if value is None or isinstance(default, bool):
            chosen[key] = bool(value) if isinstance(default, bool) else value
            continue
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise FaceReplaceError(f"params.{key} is a number")
        if not low <= value <= high:
            raise FaceReplaceError(f"params.{key} is from {low} to {high}")
        chosen[key] = type(default)(value) if default is not None else int(value)
    if 0 < chosen["tile_px"] < MIN_TILE_PX:
        raise FaceReplaceError(f"params.tile_px is 0 (no sweep) or from {MIN_TILE_PX} to {PARAMS['tile_px'][2]}")
    if not params.get("video") or not params.get("donor") and not params.get("replacement"):
        raise FaceReplaceError("params.video and params.donor name the call's inputs")
    if params.get("replacement") and not params.get("edited_matte"):
        raise FaceReplaceError("params.replacement re-renders only the composite, so it needs params.edited_matte")
    return chosen


# ---------------------------------------------------------------------------------------------------------------------
# Track association (pure)


def box_of(points: np.ndarray) -> list[float]:
    """The axis-aligned box ``[x0, y0, x1, y1]`` of an (N, 2) array of points."""
    return [float(points[:, 0].min()), float(points[:, 1].min()), float(points[:, 0].max()), float(points[:, 1].max())]


def iou(a: Sequence[float], b: Sequence[float]) -> float:
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / union if union > 0 else 0.0


def _centre(box: Sequence[float]) -> tuple[float, float]:
    return (box[0] + box[2]) / 2, (box[1] + box[3]) / 2


def _size(box: Sequence[float]) -> float:
    return max(1.0, math.sqrt(max(0.0, box[2] - box[0]) * max(0.0, box[3] - box[1])))


def match_cost(predicted: Sequence[float], box: Sequence[float]) -> float:
    """How unlike a track's predicted box and a detection are: 1 - IoU plus the centre distance in face sizes. A
    head turn narrows the box and shifts its centre a little; another person is at least a face width away."""
    (px, py), (bx, by) = _centre(predicted), _centre(box)
    distance = math.hypot(px - bx, py - by) / _size(predicted)
    return (1.0 - iou(predicted, box)) + distance


#: A detection farther than this from every track starts a new one (about 0.9 face widths with no overlap).
MAX_COST = 1.9


def _best_assignment(cost: list[list[float]]) -> list[tuple[int, int]]:
    """The (track, detection) pairs of least total cost, each row and column used at most once; a pair costing more
    than ``MAX_COST`` is never made, and a row left unmatched costs ``MAX_COST``.

    The Hungarian method (Kuhn-Munkres), so the time grows with the cube of the face count, not its factorial: a
    wide shot can hold more faces than ``max_faces`` (each look returns up to that many, and a crowd fills many
    tiles), and an exhaustive search over a dozen tracks and a dozen faces would take hours a frame. Each row gets
    its own "unmatched" column at a hair over ``MAX_COST``, so a pair costing exactly ``MAX_COST`` is still made
    (more pairs first), and a gated pair is priced out of reach."""
    rows, cols = len(cost), len(cost[0]) if cost else 0
    if not rows or not cols:
        return []
    if rows > cols:
        flipped = _best_assignment([list(col) for col in zip(*cost)])
        return sorted((r, c) for c, r in flipped)
    unmatched, gated = MAX_COST * (1 + 1e-9), 1e9
    width = cols + rows
    table = [[(cost[r][c] if cost[r][c] <= MAX_COST else gated) for c in range(cols)]
             + [unmatched if k == r else gated for k in range(rows)] for r in range(rows)]
    # Potentials u (rows) and v (columns); owner[j] is the row (1-based) holding column j; column 0 is a sentinel.
    u, v = [0.0] * (rows + 1), [0.0] * (width + 1)
    owner, way = [0] * (width + 1), [0] * (width + 1)
    for i in range(1, rows + 1):
        owner[0], j0 = i, 0
        least, used = [math.inf] * (width + 1), [False] * (width + 1)
        while True:
            used[j0] = True
            i0, delta, j1 = owner[j0], math.inf, 0
            for j in range(1, width + 1):
                if not used[j]:
                    here = table[i0 - 1][j - 1] - u[i0] - v[j]
                    if here < least[j]:
                        least[j], way[j] = here, j0
                    if least[j] < delta:
                        delta, j1 = least[j], j
            for j in range(width + 1):
                if used[j]:
                    u[owner[j]] += delta
                    v[j] -= delta
                else:
                    least[j] -= delta
            j0 = j1
            if owner[j0] == 0:
                break
        while j0:
            j1 = way[j0]
            owner[j0] = owner[j1]
            j0 = j1
    return sorted((owner[j] - 1, j - 1) for j in range(1, cols + 1)
                  if owner[j] and cost[owner[j] - 1][j - 1] <= MAX_COST)


class Tracker:
    """Gives each face a stable id across frames. A track predicts its next box from its last velocity; detections
    are matched to predictions with ``_best_assignment``; a track not seen for ``max_gap`` frames is retired, so a
    face lost in a profile turn for a few frames comes back under its old id."""

    def __init__(self, max_gap: int):
        self.max_gap = max_gap
        self.tracks: dict[int, dict[str, Any]] = {}
        self.next_id = 1
        self.created_after_start = 0
        self.bridged_gaps = 0

    def _predict(self, track: Mapping[str, Any], frame: int) -> list[float]:
        steps = frame - track["last"]
        vx, vy = track["velocity"]
        b = track["box"]
        return [b[0] + vx * steps, b[1] + vy * steps, b[2] + vx * steps, b[3] + vy * steps]

    def predicted(self, frame: int) -> dict[int, list[float]]:
        """Where each live track is expected on ``frame``: the face finder looks there first."""
        return {tid: self._predict(tr, frame) for tid, tr in self.tracks.items() if frame - tr["last"] <= self.max_gap}

    def update(self, frame: int, boxes: Sequence[Sequence[float]]) -> list[int]:
        """The track id of each box on ``frame``, in the order given."""
        for tid in [t for t, tr in self.tracks.items() if frame - tr["last"] > self.max_gap]:
            del self.tracks[tid]
        ids = list(self.tracks)
        cost = [[match_cost(self._predict(self.tracks[t], frame), box) for box in boxes] for t in ids]
        pairs = _best_assignment(cost) if ids and boxes else []
        result: list[int] = [0] * len(boxes)
        for r, c in pairs:
            track, box = self.tracks[ids[r]], list(map(float, boxes[c]))
            steps = max(1, frame - track["last"])
            if steps > 1:
                self.bridged_gaps += 1
            (ox, oy), (nx, ny) = _centre(track["box"]), _centre(box)
            # Velocity is smoothed so one jittery box does not throw the prediction.
            track["velocity"] = (0.5 * track["velocity"][0] + 0.5 * (nx - ox) / steps,
                                 0.5 * track["velocity"][1] + 0.5 * (ny - oy) / steps)
            track["box"], track["last"] = box, frame
            result[c] = ids[r]
        for c, box in enumerate(boxes):
            if not result[c]:
                tid = self.next_id
                self.next_id += 1
                if frame > 0:
                    self.created_after_start += 1
                self.tracks[tid] = {"box": list(map(float, box)), "velocity": (0.0, 0.0), "last": frame}
                result[c] = tid
        return result


def merge_detections(found: Sequence[Mapping[str, Any]], overlap: float = 0.4) -> list[Mapping[str, Any]]:
    """One detection per face from several overlapping looks (a crop around each track, the whole frame, tiles):
    greedy, earlier looks first, a later box overlapping a kept one by ``overlap`` IoU or more, or whose centre lies
    inside a kept box, is the same face and is dropped."""
    kept: list[Mapping[str, Any]] = []
    for face in found:
        cx, cy = _centre(face["box"])
        if all(iou(face["box"], k["box"]) < overlap and
               not (k["box"][0] <= cx <= k["box"][2] and k["box"][1] <= cy <= k["box"][3]) for k in kept):
            kept.append(face)
    return kept


def tile_grid(height: int, width: int, size: int, overlap: float = 0.25) -> list[tuple[int, int, int, int]]:
    """Square tiles ``(x0, y0, x1, y1)`` of side ``size`` covering the frame with ``overlap``, the last row and
    column flush with the edges. A face too small for the detector on the whole frame is large in its tile."""
    size = min(size, height, width)
    step = max(1, int(size * (1 - overlap)))

    def starts(total: int) -> list[int]:
        values = list(range(0, max(1, total - size + 1), step))
        if values[-1] + size < total:
            values.append(total - size)
        return values

    return [(x, y, x + size, y + size) for y in starts(height) for x in starts(width)]


def crop_around(box: Sequence[float], height: int, width: int, scale: float = 2.4,
                least: int = 160) -> tuple[int, int, int, int]:
    """A square crop ``scale`` times a face's size around its centre, at least ``least`` pixels, kept in frame."""
    side = int(min(max(least, scale * max(box[2] - box[0], box[3] - box[1])), height, width))
    cx, cy = _centre(box)
    x0 = int(min(max(0, cx - side / 2), width - side))
    y0 = int(min(max(0, cy - side / 2), height - side))
    return x0, y0, x0 + side, y0 + side


def order_swaps(frames: Iterable[Mapping[int, float]]) -> int:
    """How often two tracks seen together change their left-to-right order: ``frames`` gives each frame's
    ``{track: centre x}``. People sitting side by side do not cross, so on such a clip every swap is a suspected
    identity switch."""
    last: dict[tuple[int, int], bool] = {}
    swaps = 0
    for xs in frames:
        for a, b in itertools.combinations(sorted(xs), 2):
            left = xs[a] < xs[b]
            if (a, b) in last and last[(a, b)] != left:
                swaps += 1
            last[(a, b)] = left
    return swaps


def yaw_proxy(points: np.ndarray) -> float:
    """Where the nose tip sits between the cheeks, -0.5 (turned fully one way) to 0.5 (the other), 0 facing the
    camera: a model-free head-turn measure from the landmarks alone."""
    left, right, nose = points[CHEEK_RIGHT, 0], points[CHEEK_LEFT, 0], points[NOSE_TIP, 0]
    span = right - left
    return float((nose - left) / span - 0.5) if abs(span) > 1e-6 else 0.0


# ---------------------------------------------------------------------------------------------------------------------
# Mattes (pure)


def polygon_mask(points: np.ndarray, height: int, width: int) -> np.ndarray:
    """A bool mask of the pixels whose centres lie inside a closed polygon (even-odd rule), vectorised per edge."""
    mask = np.zeros((height, width), bool)
    if len(points) < 3:
        return mask
    x0, y0 = max(0, int(math.floor(points[:, 0].min()))), max(0, int(math.floor(points[:, 1].min())))
    x1, y1 = min(width, int(math.ceil(points[:, 0].max())) + 1), min(height, int(math.ceil(points[:, 1].max())) + 1)
    if x1 <= x0 or y1 <= y0:
        return mask
    ys, xs = np.mgrid[y0:y1, x0:x1].astype(np.float64)
    inside = np.zeros(ys.shape, bool)
    px, py = points[:, 0].astype(np.float64), points[:, 1].astype(np.float64)
    qx, qy = np.roll(px, -1), np.roll(py, -1)
    for ax, ay, bx, by in zip(px, py, qx, qy):
        crosses = (ay > ys) != (by > ys)
        with np.errstate(divide="ignore", invalid="ignore"):
            at = ax + (ys - ay) * (bx - ax) / (by - ay)
        inside ^= crosses & (xs < at)
    mask[y0:y1, x0:x1] = inside
    return mask


def box_sum(plane: np.ndarray, radius: int) -> np.ndarray:
    """The sum over each pixel's (2r+1) x (2r+1) square, zero beyond the edges, by running sums: the cost does not
    grow with the radius. Integer planes stay exact (int64)."""
    out = plane.astype(np.int64 if plane.dtype.kind in "biu" else np.float64)
    for axis in (0, 1):
        pad = [(radius + 1, radius) if a == axis else (0, 0) for a in (0, 1)]
        run = np.cumsum(np.pad(out, pad), axis=axis)
        n = out.shape[axis]
        out = np.take(run, range(2 * radius + 1, 2 * radius + 1 + n), axis=axis) - np.take(run, range(0, n), axis=axis)
    return out


def erode(mask: np.ndarray, radius: int) -> np.ndarray:
    """Binary erosion by a square of side ``2 * radius + 1``; outside the frame counts as empty."""
    if radius <= 0:
        return mask.astype(bool)
    return box_sum(mask.astype(np.uint8), int(radius)) == (2 * int(radius) + 1) ** 2


def dilate(mask: np.ndarray, radius: int) -> np.ndarray:
    if radius <= 0:
        return mask.astype(bool)
    return box_sum(mask.astype(np.uint8), int(radius)) > 0


def _box_radius(sigma: float) -> int:
    """The radius of one of three box passes whose combined spread is ``sigma`` (variance of a box of width w is
    (w^2 - 1) / 12; three passes add up)."""
    return max(1, int(round((math.sqrt(4 * sigma * sigma + 1) - 1) / 2)))


def feather_support(sigma: float) -> int:
    """How far, in pixels, ``blur`` spreads a value: beyond this the blur of an edge is exactly 0. Eroding a hull by at
    least this much keeps the whole feather inside the hull."""
    return 3 * _box_radius(sigma) if sigma > 0 else 0


def blur(plane: np.ndarray, sigma: float) -> np.ndarray:
    """A near-Gaussian blur of spread ``sigma``: three box passes, zero beyond the edges, with a hard support of
    ``feather_support(sigma)`` pixels. Running sums make it cost the same for any sigma."""
    out = plane.astype(np.float64)
    if sigma <= 0:
        return out
    r = _box_radius(sigma)
    for _ in range(3):
        out = box_sum(out, r) / float((2 * r + 1) ** 2)
    return out


def to_u8(alpha: np.ndarray) -> np.ndarray:
    """A 0..1 matte as 8 bits, rounded down: the faint tail of a feather becomes 0, so it never touches a pixel."""
    return np.floor(np.clip(alpha, 0.0, 1.0) * 255.0 + 1e-9).astype(np.uint8)


def face_matte(hull: np.ndarray, erode_px: int, feather_px: float) -> np.ndarray:
    """The 8-bit matte of one face: its hull eroded, then feathered with spread ``feather_px``. The erosion is at
    least the feather's reach (``feather_support``), so no part of the feather ever falls outside the face hull."""
    return to_u8(blur(erode(hull, max(int(erode_px), feather_support(feather_px))).astype(np.float64), feather_px))


def subtract_occlusion(alpha: np.ndarray, occlusion: np.ndarray, grow_px: int, feather_px: float) -> np.ndarray:
    """``alpha`` (u8) less an occlusion matte (u8, white = the object in front): the object is thresholded at half,
    grown by ``grow_px`` so its edge stays clear of the donor, softened by ``feather_px``, and multiplied out.
    Wherever the grown object is solid the result is exactly 0, so the source shows through untouched. Only the box
    around the face matte (grown by what the object's growth and softening can reach) is computed: elsewhere alpha
    is already 0."""
    out = np.zeros_like(alpha, dtype=np.uint8)
    rows, cols = np.flatnonzero(alpha.any(1)), np.flatnonzero(alpha.any(0))
    if not rows.size:
        return out
    reach = int(grow_px) + feather_support(feather_px) + 1
    h, w = alpha.shape
    y0, y1 = max(0, rows[0] - reach), min(h, rows[-1] + 1 + reach)
    x0, x1 = max(0, cols[0] - reach), min(w, cols[-1] + 1 + reach)
    solid = dilate(occlusion[y0:y1, x0:x1] > 127, grow_px)
    soft = np.clip(blur(solid.astype(np.float64), feather_px), 0.0, 1.0) if feather_px > 0 else solid.astype(float)
    soft[solid] = 1.0   # a blur lowers the inside edge of the object; inside it stays fully occluded
    out[y0:y1, x0:x1] = to_u8(alpha[y0:y1, x0:x1].astype(np.float64) / 255.0 * (1.0 - soft))
    return out


def within_plate(alpha: np.ndarray, plate_alpha: np.ndarray, floor: int) -> tuple[np.ndarray, int]:
    """``alpha`` (u8) limited to where the replacement plate has pixels: ``min(alpha, plate alpha)``, the plate's
    alpha first cleaned of compression noise like an edited matte (``clean_edited`` with ``floor``). An edited matte
    grown past the warped plate, or kept on a frame where the face was not found, would otherwise blend in the
    plate's empty (black) pixels. Returns the limited matte and how many pixels it cut to 0."""
    plate = clean_edited(np.asarray(plate_alpha), floor)
    limited = np.minimum(alpha, plate)
    return limited, int(np.count_nonzero((alpha > 0) & (limited == 0)))


def clean_edited(matte: np.ndarray, floor: int) -> np.ndarray:
    """A decoded (lossy) edited matte as the final alpha: values at or below ``floor`` are 0 and at or above
    ``255 - floor`` are 255, so compression noise neither leaks donor into the background nor shows the source
    through the face."""
    out = matte.astype(np.uint8).copy()
    if floor:
        out[out <= floor] = 0
        out[out >= 255 - floor] = 255
    return out


# ---------------------------------------------------------------------------------------------------------------------
# Composite (pure)


def blend(source: int, replacement: int, alpha: int) -> int:
    """One 8-bit channel of ``composite``: ``source + floor(((replacement - source) * alpha + 127) / 255)``. For alpha
    0 it is ``source`` and for 255 ``replacement``, exactly, for every pair of bytes; ``composite`` is this rule over
    whole frames."""
    return source + ((replacement - source) * alpha + 127) // 255


def composite(source: np.ndarray, replacement: np.ndarray, alpha: np.ndarray) -> np.ndarray:
    """``source`` over which ``replacement`` is laid by ``alpha`` (all u8; alpha H x W). Integer arithmetic: where
    alpha is 0 the result is the source byte for byte; where it is 255 it is the replacement byte for byte."""
    a = alpha.astype(np.int32)[..., None]
    s = source.astype(np.int32)
    d = replacement.astype(np.int32) - s
    # floor((d * a + 127) / 255) is 0 for a == 0 and d for a == 255, for every d in -255..255.
    return (s + (d * a + 127) // 255).astype(np.uint8)


def composite_region(source: np.ndarray, replacement: np.ndarray, alpha: np.ndarray) -> np.ndarray:
    """``composite`` blended only inside the box where alpha is above 0 (the rest is a copy of the source): the same
    bytes as ``composite`` over the whole frame, at a fraction of the cost."""
    result = np.array(source, copy=True)
    rows, cols = np.flatnonzero(alpha.any(1)), np.flatnonzero(alpha.any(0))
    if rows.size:
        y0, y1, x0, x1 = rows[0], rows[-1] + 1, cols[0], cols[-1] + 1
        result[y0:y1, x0:x1] = composite(source[y0:y1, x0:x1], replacement[y0:y1, x0:x1], alpha[y0:y1, x0:x1])
    return result


class StepMeter:
    """Brightness change between neighbouring frames, source against composite, over blocks about 64 across: how much
    the composite adds flicker that the source does not have. ``steady`` holds when the composite's mean step is at
    most 1.5 times the source's plus one level; the limits match the people tools' shared clip helper."""

    MAX, LEVELS = 1.5, 1.0

    def __init__(self) -> None:
        self.before: tuple[np.ndarray, np.ndarray] | None = None
        self.sums, self.worst, self.pairs = [0.0, 0.0], 0.0, 0

    @staticmethod
    def small(frame: np.ndarray) -> np.ndarray:
        grey = np.asarray(frame, np.float32)[..., :3] @ np.array([0.299, 0.587, 0.114], np.float32)
        side = max(1, grey.shape[1] // 64)
        h, w = grey.shape[0] // side * side, grey.shape[1] // side * side
        return grey[:h, :w].reshape(h // side, side, w // side, side).mean(axis=(1, 3))

    def add(self, source: np.ndarray, result: np.ndarray) -> None:
        s, o = self.small(source), self.small(result)
        if self.before is not None:
            ps, po = self.before
            ds, do = float(np.abs(s - ps).mean()), float(np.abs(o - po).mean())
            self.sums[0] += ds
            self.sums[1] += do
            self.worst = max(self.worst, do - ds)
            self.pairs += 1
        self.before = (s, o)

    def report(self) -> dict[str, Any]:
        if not self.pairs:
            return {"pairs": 0, "steady": None}
        source, made = self.sums[0] / self.pairs, self.sums[1] / self.pairs
        return {"pairs": self.pairs, "source_step_mean": round(source, 4), "output_step_mean": round(made, 4),
                "worst_added_step": round(self.worst, 4), "steady": made <= source * self.MAX + self.LEVELS}


def outside_difference(source: np.ndarray, result: np.ndarray, alpha: np.ndarray) -> int:
    """The largest absolute byte difference between ``source`` and ``result`` where ``alpha`` is 0 (0 if none)."""
    changed = (source != result).any(-1) if source.ndim == 3 else source != result
    leak = changed & (alpha == 0)
    if not leak.any():   # the common case, settled by byte comparison alone
        return 0
    return int(np.abs(source.astype(np.int16) - result.astype(np.int16))[leak].max())


# ---------------------------------------------------------------------------------------------------------------------
# Colour (pure): sRGB <-> CIE Lab (D65), mean and spread transfer


if np is not None:
    _M_RGB_XYZ = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750],
                           [0.0193339, 0.1191920, 0.9503041]])
    _M_XYZ_RGB = np.linalg.inv(_M_RGB_XYZ)
    _WHITE = np.array([0.95047, 1.0, 1.08883])


def rgb_to_lab(rgb: np.ndarray) -> np.ndarray:
    """sRGB (0..255, any shape ending in 3) to CIE L*a*b* (D65)."""
    c = np.asarray(rgb, np.float64) / 255.0
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    xyz = lin @ _M_RGB_XYZ.T / _WHITE
    f = np.where(xyz > (6 / 29) ** 3, np.cbrt(xyz), xyz / (3 * (6 / 29) ** 2) + 4 / 29)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def lab_to_rgb(lab: np.ndarray) -> np.ndarray:
    """CIE L*a*b* (D65) to sRGB 0..255 floats, clipped to the gamut."""
    lab = np.asarray(lab, np.float64)
    fy = (lab[..., 0] + 16) / 116
    f = np.stack([fy + lab[..., 1] / 500, fy, fy - lab[..., 2] / 200], -1)
    xyz = np.where(f > 6 / 29, f ** 3, 3 * (6 / 29) ** 2 * (f - 4 / 29)) * _WHITE
    lin = np.clip(xyz @ _M_XYZ_RGB.T, 0.0, 1.0)
    c = np.where(lin <= 0.0031308, 12.92 * lin, 1.055 * np.power(lin, 1 / 2.4) - 0.055)
    return np.clip(c * 255.0, 0.0, 255.0)


def weighted_stats(lab: np.ndarray, weight: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Per-channel mean and standard deviation of ``lab`` (H x W x 3) under ``weight`` (H x W, >= 0)."""
    w = weight.astype(np.float64)
    total = w.sum()
    if total <= 0:
        return np.zeros(3), np.ones(3)
    mean = (lab * w[..., None]).sum((0, 1)) / total
    var = (((lab - mean) ** 2) * w[..., None]).sum((0, 1)) / total
    return mean, np.sqrt(np.maximum(var, 0.0))


def match_colour(donor_rgb: np.ndarray, target_rgb: np.ndarray, weight: np.ndarray, strength: float,
                 donor_weight: np.ndarray | None = None) -> tuple[np.ndarray, dict[str, list[float]]]:
    """The donor (u8 or float RGB) moved toward the target's colour inside the face: in Lab, each channel's mean and
    spread under ``weight`` become the target's, blended by ``strength``. Returns float RGB and the statistics."""
    d_lab, t_lab = rgb_to_lab(donor_rgb), rgb_to_lab(target_rgb)
    d_mean, d_std = weighted_stats(d_lab, weight if donor_weight is None else donor_weight)
    t_mean, t_std = weighted_stats(t_lab, weight)
    scale = np.where(d_std > 1e-6, t_std / np.maximum(d_std, 1e-6), 1.0)
    moved = (d_lab - d_mean) * scale + t_mean
    out = lab_to_rgb(d_lab + strength * (moved - d_lab))
    stats = {"donor_mean": d_mean.round(3).tolist(), "donor_std": d_std.round(3).tolist(),
             "target_mean": t_mean.round(3).tolist(), "target_std": t_std.round(3).tolist()}
    return out, stats


# ---------------------------------------------------------------------------------------------------------------------
# Warp (pure): Delaunay mesh on the donor, piecewise affine onto the target


def delaunay(points: np.ndarray) -> list[tuple[int, int, int]]:
    """Delaunay triangles of 2-D points by Bowyer-Watson, as index triples. Plain Python: run once per donor."""
    pts = [tuple(map(float, p)) for p in points]
    n = len(pts)
    if n < 3:
        return []
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    span = max(max(xs) - min(xs), max(ys) - min(ys), 1.0)
    mx, my = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    pts += [(mx - 20 * span, my - span), (mx, my + 20 * span), (mx + 20 * span, my - span)]

    def circle(t: tuple[int, int, int]) -> tuple[float, float, float]:
        (ax, ay), (bx, by), (cx, cy) = pts[t[0]], pts[t[1]], pts[t[2]]
        d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
        if abs(d) < 1e-12:
            return (0.0, 0.0, math.inf)
        ux = ((ax * ax + ay * ay) * (by - cy) + (bx * bx + by * by) * (cy - ay) + (cx * cx + cy * cy) * (ay - by)) / d
        uy = ((ax * ax + ay * ay) * (cx - bx) + (bx * bx + by * by) * (ax - cx) + (cx * cx + cy * cy) * (bx - ax)) / d
        return (ux, uy, (ax - ux) ** 2 + (ay - uy) ** 2)

    tris = {(n, n + 1, n + 2): circle((n, n + 1, n + 2))}
    seen: set[tuple[float, float]] = set()
    for i in range(n):
        px, py = pts[i]
        if (round(px, 6), round(py, 6)) in seen:   # a duplicate point would make a degenerate fan
            continue
        seen.add((round(px, 6), round(py, 6)))
        bad = [t for t, (ux, uy, r2) in tris.items() if (px - ux) ** 2 + (py - uy) ** 2 < r2]
        edges: dict[tuple[int, int], int] = {}
        for t in bad:
            for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                key = tuple(sorted(e))
                edges[key] = edges.get(key, 0) + 1
            del tris[t]
        for (a, b), count in edges.items():
            if count == 1:
                t = (a, b, i)
                tris[t] = circle(t)
    return sorted(tuple(sorted(t)) for t in tris if max(t) < n)


def bilinear(image: np.ndarray, sx: np.ndarray, sy: np.ndarray) -> np.ndarray:
    """``image`` (H x W x C) sampled at float coordinates with bilinear weights, edges clamped."""
    h, w = image.shape[:2]
    sx, sy = np.clip(sx, 0, w - 1), np.clip(sy, 0, h - 1)
    x0, y0 = np.floor(sx).astype(np.int64), np.floor(sy).astype(np.int64)
    x1, y1 = np.minimum(x0 + 1, w - 1), np.minimum(y0 + 1, h - 1)
    fx, fy = (sx - x0)[..., None], (sy - y0)[..., None]
    at = lambda yy, xx: image[yy, xx].astype(np.float64)  # noqa: E731 - gather first, convert only what is read
    top = at(y0, x0) * (1 - fx) + at(y0, x1) * fx
    bottom = at(y1, x0) * (1 - fx) + at(y1, x1) * fx
    return top * (1 - fy) + bottom * fy


def piecewise_affine(donor: np.ndarray, src: np.ndarray, dst: np.ndarray, triangles: Sequence[Sequence[int]],
                     shape: tuple[int, int], origin: tuple[int, int] = (0, 0)) -> tuple[np.ndarray, np.ndarray]:
    """The donor warped so its landmarks ``src`` land on ``dst`` (both N x 2, pixels), drawn into a region of
    ``shape`` (H, W) whose top-left is ``origin`` (x, y) in the target frame. Each target pixel finds its triangle,
    its barycentric coordinates, and the matching donor point; one bilinear sample then reads them all, so the mesh
    has no seams. Returns float RGB (H x W x 3) and a bool coverage mask."""
    h, w = shape
    map_x = np.zeros((h, w))
    map_y = np.zeros((h, w))
    covered = np.zeros((h, w), bool)
    d = dst - np.array(origin, np.float64)
    for tri in triangles:
        a, b, c = d[list(tri)]
        m = np.array([[b[0] - a[0], c[0] - a[0]], [b[1] - a[1], c[1] - a[1]]])
        det = m[0, 0] * m[1, 1] - m[0, 1] * m[1, 0]
        if abs(det) < 1e-9:
            continue   # a folded or collapsed triangle (profile view) draws nothing; its neighbours cover it
        inv = np.array([[m[1, 1], -m[0, 1]], [-m[1, 0], m[0, 0]]]) / det
        x0, x1 = max(0, int(math.floor(min(a[0], b[0], c[0])))), min(w, int(math.ceil(max(a[0], b[0], c[0]))) + 1)
        y0, y1 = max(0, int(math.floor(min(a[1], b[1], c[1])))), min(h, int(math.ceil(max(a[1], b[1], c[1]))) + 1)
        if x1 <= x0 or y1 <= y0:
            continue
        gy, gx = np.mgrid[y0:y1, x0:x1].astype(np.float64)
        u = inv[0, 0] * (gx - a[0]) + inv[0, 1] * (gy - a[1])
        v = inv[1, 0] * (gx - a[0]) + inv[1, 1] * (gy - a[1])
        eps = 1e-6
        inside = (u >= -eps) & (v >= -eps) & (u + v <= 1 + eps)
        if not inside.any():
            continue
        sa, sb, sc = src[list(tri)]
        sub_x, sub_y = map_x[y0:y1, x0:x1], map_y[y0:y1, x0:x1]
        sub_x[inside] = (sa[0] + u * (sb[0] - sa[0]) + v * (sc[0] - sa[0]))[inside]
        sub_y[inside] = (sa[1] + u * (sb[1] - sa[1]) + v * (sc[1] - sa[1]))[inside]
        covered[y0:y1, x0:x1] |= inside
    rgb = bilinear(donor[..., :3], map_x, map_y)
    rgb[~covered] = 0
    return rgb, covered


def roi_of(points: np.ndarray, height: int, width: int, margin: float = 0.15) -> tuple[int, int, int, int]:
    """A face's working region ``(x0, y0, x1, y1)``: its landmarks' box grown by ``margin`` of its size, in frame."""
    x0, y0, x1, y1 = box_of(points)
    pad = margin * max(x1 - x0, y1 - y0) + 4
    return (max(0, int(x0 - pad)), max(0, int(y0 - pad)), min(width, int(math.ceil(x1 + pad))),
            min(height, int(math.ceil(y1 + pad))))


# ---------------------------------------------------------------------------------------------------------------------
# Media I/O (FFmpeg)


def _tool(name: str, tools: Mapping[str, str]) -> str:
    path = tools.get(name) or shutil.which(name)
    if not path:
        raise FaceReplaceError(f"{name} is not on this machine")
    return path


def _call(argv: Sequence[str], what: str) -> str:
    """Run FFmpeg or ffprobe to the end and return its stdout; a failure is a ``FaceReplaceError`` that names the
    file and ends with the tool's own last words, not a traceback."""
    try:
        done = subprocess.run(list(argv), check=True, capture_output=True)
    except FileNotFoundError:
        raise FaceReplaceError(f"{Path(argv[0]).name} is not on this machine") from None
    except subprocess.CalledProcessError as exc:
        tail = (exc.stderr or b"").decode("utf-8", "replace").strip()[-400:] or "(it printed nothing)"
        how = f"exited {exc.returncode}" if exc.returncode >= 0 else f"was killed by signal {-exc.returncode}"
        raise FaceReplaceError(f"{what}: {Path(argv[0]).name} {how}: {tail}") from None
    return done.stdout.decode("utf-8", "replace")


def raw_frame_bytes(width: int, height: int, frames: int, *, occlusion: bool = False, edited: bool = False,
                    replacement: bool = False, lossless: bool = False, donor: bool = False) -> int:
    """The scratch bytes a call decodes, at most: the source (3 bytes a pixel), an occlusion and an edited matte
    (1 each), a replacement plate (4), the lossless check's alpha log and decoded copy (1 + 3), and a donor clip
    (at most 300 frames of 1280 x 1280 x 3). ``run`` refuses a call over ``RAW_BUDGET_BYTES`` before decoding."""
    planes = 3 + int(occlusion) + int(edited) + 4 * int(replacement) + 4 * int(lossless)
    return width * height * frames * planes + (300 * 1280 * 1280 * 3 if donor else 0)


def probe(path: Path, tools: Mapping[str, str]) -> dict[str, Any]:
    """Width, height, frame rate, duration (None when unknown) and whether the file has audio."""
    text = _call([_tool("ffprobe", tools), *PROTOCOL_WHITELIST, "-v", "error", "-show_entries",
                  "stream=codec_type,width,height,avg_frame_rate,r_frame_rate,duration,start_time,color_space,color_range,"
                  "color_primaries,color_transfer:format=duration", "-of", "json",
                  str(path)], f"{path.name} could not be read as media")
    try:
        doc = json.loads(text)
    except ValueError:
        raise FaceReplaceError(f"{path.name} could not be read as media") from None
    streams = doc.get("streams") or []
    video = next((s for s in streams if s.get("codec_type") == "video" and s.get("width") and s.get("height")), None)
    if not video:
        raise FaceReplaceError(f"{path.name} has no video stream")
    try:
        duration: float | None = float((doc.get("format") or {}).get("duration"))
    except (TypeError, ValueError):
        duration = None
    rate = video.get("avg_frame_rate") or video.get("r_frame_rate") or "0/0"
    num, _, den = rate.partition("/")
    fps = float(num) / float(den) if den not in ("", "0") and float(num or 0) > 0 else 0.0
    if fps <= 0:
        rate = video.get("r_frame_rate") or "25/1"
        num, _, den = rate.partition("/")
        try:
            fps = float(num) / float(den or 1)
        except (ValueError, ZeroDivisionError):
            fps = 0.0
        if fps <= 0:
            rate, fps = "25/1", 25.0
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    audio_end: float | None = None
    if audio is not None:
        try:
            audio_end = float(audio.get("duration")) + float(audio.get("start_time") or 0.0)
        except (TypeError, ValueError):
            audio_end = None
        if audio_end is None or not math.isfinite(audio_end) or audio_end <= 0:
            audio_end = duration if duration and math.isfinite(duration) and duration > 0 else None
    return {"width": int(video["width"]), "height": int(video["height"]), "fps": fps, "rate": rate,
            "duration": duration if duration and math.isfinite(duration) and duration > 0 else None,
            "audio": audio is not None, "audio_end": audio_end,
            "colour": {key: video.get(key) for key in COLOUR_KEYS if video.get(key) not in (None, "", "unknown")}}


#: The video stream's colour tags as ffprobe names them; each is passed on to the composite only when the source has it.
COLOUR_KEYS = ("color_space", "color_range", "color_primaries", "color_transfer")
#: ffprobe's ``color_space`` to swscale's ``out_color_matrix``; anything else (or untagged) is swscale's default, BT.601,
#: which is also the matrix the decode used for an untagged source.
SWS_MATRIX = {"bt709": "bt709", "smpte170m": "smpte170m", "bt470bg": "bt470", "bt2020nc": "bt2020",
              "bt2020c": "bt2020", "fcc": "fcc", "smpte240m": "smpte240m"}


#: Colour-space tags of an RGB source, as ffprobe prints them.
RGB_SPACES = ("gbr", "rgb")
#: Values that say a field carries no tag; passing one on as a tag would be refused or would mislabel the composite.
NO_TAG = (None, "", "unknown", "unspecified", "reserved")


def colour_args(info: Mapping[str, Any]) -> list[str]:
    """The composite's RGB-to-YUV step and tags: converted with the matrix and range the decode read the source with
    (its own tags, or BT.601 limited range when untagged), and tagged with whichever of the source's colour tags it
    has, so a player shows the composite as it shows the source. Untagged fields stay untagged."""
    colour = {key: value for key, value in (info.get("colour") or {}).items() if value not in NO_TAG}
    if colour.get("color_space") in RGB_SPACES:
        # An RGB source (a PNG or FFV1 plate) has no YUV matrix or range to keep, and ``gbr`` is not a value a YUV
        # encoder accepts: its composite is converted with BT.709 at limited range and says so in its tags.
        colour.update(color_space="bt709", color_range="tv")
    matrix = SWS_MATRIX.get(colour.get("color_space", ""), "bt601")
    full = colour.get("color_range") == "pc"
    chain = f"scale=out_color_matrix={matrix}:out_range={'pc' if full else 'tv'},format=yuv420p"
    # The tags go on the frames (``setparams``, which newer FFmpeg muxes in preference to output options) and on the
    # output, so neither FFmpeg version's choice drops one.
    tagged = [(name, colour[key]) for key, name in (("color_space", "colorspace"), ("color_primaries", "color_primaries"),
                                                    ("color_transfer", "color_trc"), ("color_range", "range"))
              if colour.get(key)]
    if tagged:
        chain += ",setparams=" + ":".join(f"{name}={value}" for name, value in tagged)
    args = ["-vf", chain]
    for key, flag in (("color_space", "-colorspace"), ("color_primaries", "-color_primaries"),
                      ("color_transfer", "-color_trc"), ("color_range", "-color_range")):
        if colour.get(key):
            args += [flag, str(colour[key])]
    return args


def composite_audio_args(info: Mapping[str, Any], start: float, count: int, video: Path,
                         audio_codec: str) -> tuple[list[str], list[str], dict[str, Any]]:
    """``(input args, map args, report row)`` for the composite's audio: the source's audio from ``start`` over exactly
    the ``count`` frames written (trimmed with ``-t`` when longer, padded with silence by ``apad`` when it ends early),
    never ``-shortest``, which would cut the picture at the audio's end. A window that holds no audio (none in the
    source, or ``start`` at or past its end) gives a composite with no audio track, which the report says."""
    seconds = count / info["fps"]
    end = info.get("audio_end")
    if not info.get("audio"):
        return [], [], {"seconds": None, "reason": "the source has no audio"}
    if end is not None and end <= start + 1e-3:
        return [], [], {"seconds": None, "reason": f"the source's audio ends at {end:.3f} s, before params.start"}
    dur = f"{seconds:.6f}"
    inputs = (["-ss", f"{start:.3f}"] if start else []) + ["-t", dur, *PROTOCOL_WHITELIST, "-i", str(video)]
    maps = ["-map", "0:v", "-map", "1:a:0", "-af", f"apad=whole_dur={dur}", "-c:a", audio_codec, "-b:a", "160k"]
    padded = None if end is None else round(max(0.0, start + seconds - end), 3)
    return inputs, maps, {"seconds": round(seconds, 3), "padded_s": padded}


def check_composite(path: Path, count: int, audio: bool, tools: Mapping[str, str]) -> None:
    """The delivered composite read back: a video stream holding ``count`` frames (by packet count), and an audio
    stream when one was mapped. FFmpeg can exit 0 having written less, so nothing is reported before this passes."""
    text = _call([_tool("ffprobe", tools), *PROTOCOL_WHITELIST, "-v", "error", "-count_packets", "-show_entries",
                  "stream=codec_type,nb_read_packets", "-of", "json", str(path)], f"{path.name} could not be read back")
    try:
        streams = json.loads(text).get("streams") or []
    except ValueError:
        streams = []
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    held = int((video or {}).get("nb_read_packets") or 0)
    if held != count:
        raise FaceReplaceError(f"{path.name} holds {held} video frames; {count} were written")
    if audio and not any(s.get("codec_type") == "audio" for s in streams):
        raise FaceReplaceError(f"{path.name} has no audio stream, though the source's audio was mapped")


def _drop_scratch(scratch: Path, names: Iterable[str]) -> None:
    """Remove scratch planes the call no longer needs. Every memory map of them must already be dropped; one a
    reference still keeps open cannot be deleted on Windows (PermissionError), and is left to the final rmtree rather
    than failing a call whose outputs are written."""
    for name in names:
        try:
            (scratch / name).unlink(missing_ok=True)
        except PermissionError:
            pass


def working_size(width: int, height: int, max_side: int) -> tuple[int, int]:
    """The decoded frame size: the source's, or scaled so its longer side is ``max_side``, both sides even."""
    scale = min(1.0, max_side / max(width, height))
    return max(2, int(round(width * scale / 2)) * 2), max(2, int(round(height * scale / 2)) * 2)


def decode(path: Path, raw: Path, size: tuple[int, int], tools: Mapping[str, str], *, start: float = 0.0,
           frames: int | None = None, pix_fmt: str = "rgb24", decoder: Sequence[str] = ()) -> np.ndarray:
    """Every frame of ``path`` (from ``start``, at most ``frames``) at ``size`` as a read-only memory map
    (N x H x W x C), decoded once to ``raw`` so a long clip does not sit in memory."""
    channels = {"rgb24": 3, "gray": 1, "rgba": 4}[pix_fmt]
    argv = [_tool("ffmpeg", tools), "-nostdin", "-hide_banner", "-loglevel", "error", "-y"]
    argv += (["-ss", f"{start:.3f}"] if start else []) + list(decoder) + [*PROTOCOL_WHITELIST, "-i", str(path)]
    argv += ["-map", "0:v:0", "-fps_mode", "passthrough", "-vf", f"scale={size[0]}:{size[1]}:flags=bicubic",
             "-pix_fmt", pix_fmt, "-f", "rawvideo"] + (["-frames:v", str(frames)] if frames else []) + [str(raw)]
    _call(argv, f"{path.name} could not be decoded")
    count = raw.stat().st_size // (size[0] * size[1] * channels)
    if not count:
        raise FaceReplaceError(f"no frame was read from {path.name}")
    shape = (count, size[1], size[0], channels) if channels > 1 else (count, size[1], size[0])
    return np.memmap(raw, dtype=np.uint8, mode="r", shape=shape)


class Encoder:
    """Frames piped into one FFmpeg encode."""

    def __init__(self, argv: list[str]):
        self.name, self.written = Path(argv[-1]).name, 0
        try:
            self.process = subprocess.Popen(argv, stdin=subprocess.PIPE)
        except OSError as exc:
            raise FaceReplaceError(f"the encode of {self.name} could not start: {exc}") from None

    def write(self, frame: np.ndarray) -> None:
        assert self.process.stdin is not None
        try:
            self.process.stdin.write(np.ascontiguousarray(frame).tobytes())
            self.written += 1
        except (BrokenPipeError, OSError):
            # FFmpeg stopped reading. It may say why in the call log above, or say nothing (an output that ended
            # early exits 0 without a word): the frame count is the fact this side has.
            self.process.kill()
            raise FaceReplaceError(f"the encode of {self.name} stopped reading after {self.written} frames (FFmpeg "
                                   f"exited {self.process.wait()})") from None

    def close(self) -> None:
        assert self.process.stdin is not None
        try:
            self.process.stdin.close()
        except (BrokenPipeError, OSError):
            pass
        if self.process.wait():
            raise FaceReplaceError(f"the encode of {self.name} exited {self.process.returncode}")


def _raw_in(tools: Mapping[str, str], size: tuple[int, int], pix_fmt: str, rate: str) -> list[str]:
    return [_tool("ffmpeg", tools), "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo",
            "-pix_fmt", pix_fmt, "-s", f"{size[0]}x{size[1]}", "-framerate", rate, *PROTOCOL_WHITELIST, "-i", "pipe:0"]


# ---------------------------------------------------------------------------------------------------------------------
# Face Landmarker (MediaPipe, imported here only)


class FaceTracker:
    """MediaPipe's Face Landmarker over frames: 478 landmarks a face, in pixels, plus the head pose matrix."""

    def __init__(self, model: str, max_faces: int, video: bool):
        import mediapipe as mp  # noqa: PLC0415 - lazily, so the pure parts load without MediaPipe
        from mediapipe.tasks.python import BaseOptions, vision  # noqa: PLC0415

        self.mp, self.video = mp, video
        opts = vision.FaceLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=model),
            running_mode=vision.RunningMode.VIDEO if video else vision.RunningMode.IMAGE,
            num_faces=max_faces, min_face_detection_confidence=0.5, min_face_presence_confidence=0.5,
            min_tracking_confidence=0.5, output_facial_transformation_matrixes=True)
        self.landmarker = vision.FaceLandmarker.create_from_options(opts)

    def faces(self, frame: np.ndarray, ms: int = 0) -> list[dict[str, Any]]:
        h, w = frame.shape[:2]
        image = self.mp.Image(image_format=self.mp.ImageFormat.SRGB, data=np.ascontiguousarray(frame))
        result = self.landmarker.detect_for_video(image, ms) if self.video else self.landmarker.detect(image)
        found = []
        matrices = getattr(result, "facial_transformation_matrixes", None) or []
        for k, marks in enumerate(result.face_landmarks or []):
            points = np.array([[m.x * w, m.y * h] for m in marks], np.float64)
            face: dict[str, Any] = {"points": points, "box": box_of(points[:MESH_POINTS])}
            if k < len(matrices):
                r = np.asarray(matrices[k])[:3, :3]
                face["yaw_deg"] = float(math.degrees(math.atan2(r[0, 2], r[2, 2])))
            found.append(face)
        return found

    def faces_in(self, frame: np.ndarray, region: Sequence[int]) -> list[dict[str, Any]]:
        """The faces inside ``region`` (x0, y0, x1, y1) of ``frame``, in frame pixels. A face cut by the region's
        edge (where that edge is not the frame's) is dropped: its landmarks would be bent to fit the cut, and an
        overlapping look sees it whole."""
        x0, y0, x1, y1 = (int(v) for v in region)
        h, w = frame.shape[:2]
        kept = []
        for face in self.faces(frame[y0:y1, x0:x1]):
            bx0, by0, bx1, by1 = face["box"]
            cut = ((bx0 <= 1 and x0 > 0) or (by0 <= 1 and y0 > 0) or (bx1 >= x1 - x0 - 2 and x1 < w)
                   or (by1 >= y1 - y0 - 2 and y1 < h))
            if cut:
                continue
            face["points"] = face["points"] + (x0, y0)
            face["box"] = box_of(face["points"][:MESH_POINTS])
            kept.append(face)
        return kept

    def close(self) -> None:
        self.landmarker.close()


# ---------------------------------------------------------------------------------------------------------------------
# The op


def encode_args(codec: str, crf: int) -> tuple[str, list[str], list[str], str]:
    """``(extension, matte encoder args, composite encoder args, audio encoder)`` for ``codec``: the matte nearly
    lossless (CRF 12), the composite at the call's ``crf``. VP9 runs in constant-quality mode (``-b:v 0``) with
    row threading, so a CRF means the same kind of thing with either codec."""
    if codec not in CODECS:
        raise FaceReplaceError(f"codec is one of {', '.join(CODECS)}")
    ext, encoder, audio = CODECS[codec]
    if codec == "h264":
        return (ext, ["-c:v", encoder, "-pix_fmt", "yuv420p", "-crf", "12"],
                ["-c:v", encoder, "-preset", "medium", "-crf", str(crf), "-pix_fmt", "yuv420p", "-movflags", "+faststart"],
                audio)
    vp9 = ["-c:v", encoder, "-pix_fmt", "yuv420p", "-b:v", "0", "-row-mt", "1", "-deadline", "good", "-cpu-used", "4"]
    return ext, vp9 + ["-crf", "12"], vp9 + ["-crf", str(crf)], audio


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def peak_rss_mib() -> dict[str, float]:
    """Peak resident memory of this process and of its finished children (FFmpeg), in MiB."""
    try:
        import resource  # noqa: PLC0415 - POSIX only
    except ImportError:
        return {}
    unit = 1024 if sys.platform != "darwin" else 1   # ru_maxrss is KiB on Linux, bytes on macOS
    own = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * unit / 2 ** 20
    kids = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss * unit / 2 ** 20
    return {"self": round(own, 1), "children_max": round(kids, 1)}


def _input(workdir: Path, params: Mapping[str, Any], key: str) -> Path | None:
    name = params.get(key)
    if not name:
        return None
    # The name is checked as written (no "..", not absolute), not resolved: a worker may stage inputs as symlinks.
    relative = Path(os.path.normpath(str(name)))
    path = workdir / relative
    if relative.is_absolute() or relative.parts[:1] == ("..",) or not path.is_file():
        raise FaceReplaceError(f"params.{key} names a file among the call's inputs")
    return path


def track_faces(frames: np.ndarray, fps: float, model: str, max_faces: int, max_gap: int, tile_px: int = 480,
                sweep_every: int = 12) -> dict[str, Any]:
    """Stage 1: every face on every frame with a stable track id, and the tracking statistics."""
    # IMAGE mode: every look (crop, frame, tile) is an independent picture; identity comes from ``Tracker`` alone.
    tracker, landmarker = Tracker(max_gap), FaceTracker(model, max_faces, video=False)
    rows: list[dict[str, Any]] = []
    looks = {"crops": 0, "frames": 0, "tiles": 0}
    height, width = frames.shape[1:3]
    tiles = tile_grid(height, width, tile_px) if tile_px else []
    try:
        for i in range(len(frames)):
            frame = frames[i]
            found: list[dict[str, Any]] = []
            expected = tracker.predicted(i)
            # 1. A crop around each live track: a small face fills the crop, so the detector finds it.
            for box in expected.values():
                found += landmarker.faces_in(frame, crop_around(box, height, width))
                looks["crops"] += 1
            # 2. The whole frame: close-ups and faces entering at full size.
            found += landmarker.faces_in(frame, (0, 0, width, height))
            looks["frames"] += 1
            # 3. A sweep of tiles for small faces no track expects yet: on the first frame, every sweep_every
            #    frames, and whenever a track went unfound.
            kept = merge_detections(found)
            if tiles and (i % sweep_every == 0 or len(kept) < len(expected)):
                for tile in tiles:
                    found += landmarker.faces_in(frame, tile)
                    looks["tiles"] += 1
                kept = merge_detections(found)
            faces = [dict(f) for f in kept]
            ids = tracker.update(i, [f["box"] for f in faces])
            for face, tid in zip(faces, ids):
                face["track"] = tid
                face["yaw"] = yaw_proxy(face["points"])
            rows.append({"frame": i, "faces": faces})
    finally:
        landmarker.close()
    summary: dict[int, dict[str, Any]] = {}
    for row in rows:
        for f in row["faces"]:
            s = summary.setdefault(f["track"], {"id": f["track"], "first": row["frame"], "frames": 0, "area": 0.0,
                                                "yaw_min": 1.0, "yaw_max": -1.0, "yaw_deg_min": 180.0,
                                                "yaw_deg_max": -180.0})
            s["last"], s["frames"] = row["frame"], s["frames"] + 1
            s["area"] += (f["box"][2] - f["box"][0]) * (f["box"][3] - f["box"][1])
            s["yaw_min"], s["yaw_max"] = min(s["yaw_min"], f["yaw"]), max(s["yaw_max"], f["yaw"])
            if "yaw_deg" in f:
                s["yaw_deg_min"] = min(s["yaw_deg_min"], f["yaw_deg"])
                s["yaw_deg_max"] = max(s["yaw_deg_max"], f["yaw_deg"])
    for s in summary.values():
        s["mean_area_px"] = round(s.pop("area") / max(1, s["frames"]), 1)
        for k in ("yaw_min", "yaw_max", "yaw_deg_min", "yaw_deg_max"):
            s[k] = round(s[k], 3)
    swaps = order_swaps({f["track"]: _centre(f["box"])[0] for f in row["faces"]} for row in rows)
    return {"rows": rows, "tracks": sorted(summary.values(), key=lambda s: s["id"]),
            "created_after_start": tracker.created_after_start, "bridged_gaps": tracker.bridged_gaps,
            "order_swaps": swaps, "landmarker_looks": looks, "frames_with_faces": sum(1 for r in rows if r["faces"]),
            "max_faces_in_frame": max((len(r["faces"]) for r in rows), default=0)}


def donor_plate(path: Path, workdir: Path, model: str, tools: Mapping[str, str]) -> dict[str, Any]:
    """The donor's frames (a still is one frame) and the landmarks of the largest face on each."""
    info = probe(path, tools)
    size = working_size(info["width"], info["height"], 1280)
    frames = decode(path, workdir / "donor.rgb", size, tools, frames=300)
    finder = FaceTracker(model, 1, video=False)
    points: list[np.ndarray | None] = []
    try:
        for frame in frames:
            faces = finder.faces(frame)
            points.append(faces[0]["points"][:MESH_POINTS] if faces else None)
    finally:
        finder.close()
    good = [k for k, p in enumerate(points) if p is not None]
    if not good:
        raise FaceReplaceError("the donor plate shows no face the landmarker can find")
    # A donor frame without a face borrows the nearest one that has one.
    filled = [points[k] if points[k] is not None else points[min(good, key=lambda g: abs(g - k))]
              for k in range(len(points))]
    return {"frames": frames, "points": filled, "size": size, "found": len(good), "count": len(points),
            "triangles": delaunay(filled[good[0]])}


def _consent(workdir: Path, params: Mapping[str, Any], names: tuple[str, ...], kind: str) -> dict[str, Any]:
    """The call's consent record (``consent_record.py``), checked before anything is decoded; what the report keeps."""
    import importlib.util  # noqa: PLC0415

    found = importlib.util.spec_from_file_location("consent_record", Path(__file__).with_name("consent_record.py"))
    record = importlib.util.module_from_spec(found)
    found.loader.exec_module(record)
    try:
        return record.gate(params, names, getattr(record, kind), workdir)
    except record.ConsentRefusal as refused:
        raise FaceReplaceRefusal(str(refused)) from None


def run(spec: Mapping[str, Any], workdir: Path) -> dict[str, Any]:
    """The whole op over ``workdir`` (inputs at their names; outputs under ``workdir/out``). Returns the report,
    which is also written to ``out/report.json`` without its ``VOLATILE`` keys (timings and peak memory, which differ
    from run to run; the verb puts them in the call's notes)."""
    started = time.monotonic()
    workdir = Path(workdir)
    params = dict(spec.get("params") or {})
    opts = options(params)
    granted = _consent(workdir, params, ("video", "donor" if params.get("donor") else "replacement"), "FACE_ON_FACE")
    tools = dict(spec.get("tools") or {})
    model = str(spec.get("model") or os.environ.get("FACE_LANDMARKER_MODEL") or DEFAULT_MODEL)
    codec = str(spec.get("codec") or "h264")
    if codec not in CODECS:
        raise FaceReplaceError(f"codec is one of {', '.join(CODECS)}")
    out, scratch = workdir / OUT, workdir / ".face"
    out.mkdir(exist_ok=True)
    scratch.mkdir(exist_ok=True)
    timings: dict[str, float] = {}

    def lap(name: str, since: float) -> float:
        now = time.monotonic()
        timings[name] = round(now - since, 3)
        return now

    video = _input(workdir, params, "video")
    donor_path = _input(workdir, params, "donor")
    occlusion_path = _input(workdir, params, "occlusion")
    edited_path = _input(workdir, params, "edited_matte")
    replacement_path = _input(workdir, params, "replacement")
    assert video is not None
    info = probe(video, tools)
    check_components(_tool("ffmpeg", tools), needed_components(codec, audio=bool(info["audio"]),
                                                               composite_only=replacement_path is not None,
                                                               lossless=bool(opts["lossless"])))
    size = working_size(info["width"], info["height"], opts["max_side"])
    width, height = size
    # The scratch disk this call can need, from the frames it may read (max_frames, or fewer when the probe knows
    # the clip is shorter), refused before anything is decoded.
    expected = opts["max_frames"]
    if info["duration"]:
        expected = min(expected, int(math.ceil(max(0.0, info["duration"] - opts["start"]) * info["fps"])) + 2)
    need = raw_frame_bytes(width, height, max(1, expected), occlusion=occlusion_path is not None,
                           edited=edited_path is not None, replacement=replacement_path is not None,
                           lossless=opts["lossless"], donor=replacement_path is None)
    if need > RAW_BUDGET_BYTES:
        raise FaceReplaceError(f"{expected} frames at {width}x{height} need about {need / 2 ** 30:.0f} GiB of scratch "
                               f"disk; a call may use {RAW_BUDGET_BYTES // 2 ** 30} GiB: lower max_frames or max_side")
    t = time.monotonic()
    frames = decode(video, scratch / "source.rgb", size, tools, start=opts["start"], frames=opts["max_frames"])
    count = len(frames)
    t = lap("decode_s", t)
    side = lambda path, name, fmt="gray", dec=(): decode(path, scratch / name, size, tools,  # noqa: E731
                                                         frames=count, pix_fmt=fmt, decoder=dec)
    occlusion = side(occlusion_path, "occlusion.gray") if occlusion_path else None
    edited = side(edited_path, "edited.gray") if edited_path else None
    for name, plane in (("occlusion", occlusion), ("edited_matte", edited)):
        if plane is not None and len(plane) < count:
            raise FaceReplaceError(f"params.{name} has {len(plane)} frames; the video has {count}")
    t = lap("decode_mattes_s", t)

    composite_only = replacement_path is not None
    track: dict[str, Any] = {}
    chosen = None
    if composite_only:
        # libvpx decodes the alpha plane of a VP9 WebM; FFmpeg's own VP9 decoder drops it.
        replaced = side(replacement_path, "replacement.rgba", "rgba", ("-c:v", "libvpx-vp9"))
        if len(replaced) < count:
            raise FaceReplaceError(f"params.replacement has {len(replaced)} frames; the video has {count}")
        t = lap("decode_replacement_s", t)
    else:
        assert donor_path is not None
        track = track_faces(frames, info["fps"], model, opts["max_faces"],
                            max(1, int(round(opts["max_gap_s"] * info["fps"]))), opts["tile_px"])
        t = lap("track_s", t)
        if not track["tracks"]:
            raise FaceReplaceError("the landmarker found no face in the video")
        ids = {s["id"] for s in track["tracks"]}
        chosen = opts["track"] or max(track["tracks"], key=lambda s: (s["frames"], -s["id"]))["id"]
        if chosen not in ids:
            raise FaceReplaceError(f"params.track {chosen} is not a track; the tracks are {sorted(ids)}")
        _write_track(out / "track.json", track, info, size, opts, chosen)
        t = lap("write_track_s", t)
        donor = donor_plate(donor_path, scratch, model, tools)
        t = lap("donor_s", t)

    rate = info["rate"]
    ext, matte_args, comp_args, audio_codec = encode_args(codec, opts["crf"])
    enc_matte = Encoder(_raw_in(tools, size, "gray", rate) + matte_args + [str(out / f"matte.{ext}")])
    enc_rep = None if composite_only else Encoder(
        _raw_in(tools, size, "rgba", rate) + ["-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-crf", "12", "-b:v", "0",
                                              "-auto-alt-ref", "0", "-row-mt", "1", str(out / "replacement.webm")])
    audio, audio_map, audio_row = composite_audio_args(info, opts["start"], count, video, audio_codec)
    enc_comp = Encoder(_raw_in(tools, size, "rgb24", rate) + audio + audio_map + colour_args(info) + comp_args
                       + [str(out / f"composite.{ext}")])
    enc_lossless = Encoder(_raw_in(tools, size, "rgb24", rate) + ["-c:v", "ffv1", "-level", "3", "-pix_fmt", "bgr0",
                                                                  str(out / "composite.mkv")]) if opts["lossless"] else None
    alpha_log = (scratch / "alpha.gray").open("wb") if opts["lossless"] else None

    by_frame = [{f["track"]: f for f in row["faces"]} for row in track.get("rows", [])]
    smoothed: np.ndarray | None = None
    max_outside, touched, replaced_frames, missing, colour_rows = 0, 0, 0, 0, []
    steps = StepMeter()
    beyond_plate = 0   # edited-matte pixels dropped because the plate does not reach them
    face_width_px: list[float] = []
    stage = {"warp_s": 0.0, "matte_s": 0.0, "composite_s": 0.0, "encode_s": 0.0}
    for i in range(count):
        src = np.asarray(frames[i])
        rgba = np.zeros((height, width, 4), np.uint8)
        a0 = time.monotonic()
        if composite_only:
            rgba = np.array(replaced[i])
            alpha = clean_edited(np.asarray(edited[i]), opts["matte_floor"])   # type: ignore[index]
            alpha, dropped = within_plate(alpha, rgba[..., 3], opts["matte_floor"])
            beyond_plate += dropped
            replaced_frames += 1
        else:
            face = by_frame[i].get(chosen)
            alpha = np.zeros((height, width), np.uint8)
            if face is None:
                missing += 1
                smoothed = None   # a reappearing face starts its smoothing afresh rather than sliding in
            else:
                pts = face["points"][:MESH_POINTS]
                smoothed = pts if smoothed is None else opts["smooth"] * smoothed + (1 - opts["smooth"]) * pts
                k = i % donor["count"]
                x0, y0, x1, y1 = roi_of(smoothed, height, width)
                warped, covered = piecewise_affine(donor["frames"][k], donor["points"][k], smoothed,
                                                   donor["triangles"], (y1 - y0, x1 - x0), (x0, y0))
                stage["warp_s"] += time.monotonic() - a0
                m0 = time.monotonic()
                oval = smoothed[list(FACE_OVAL)] - np.array([x0, y0])
                hull = polygon_mask(oval, y1 - y0, x1 - x0) & covered
                fw = float(np.ptp(smoothed[:, 0]))
                face_width_px.append(fw)
                local = face_matte(hull, int(round(opts["erode"] * fw)), opts["feather"] * fw)
                target = src[y0:y1, x0:x1]
                weight = local.astype(np.float64) / 255.0
                matched, stats = match_colour(warped, target, weight, opts["colour_strength"])
                if i % max(1, count // 10) == 0:
                    colour_rows.append({"frame": i, **stats})
                rgba[y0:y1, x0:x1, :3] = np.round(matched).astype(np.uint8)
                rgba[y0:y1, x0:x1, 3] = np.where(covered, 255, 0).astype(np.uint8)
                alpha[y0:y1, x0:x1] = local
                replaced_frames += 1
                stage["matte_s"] += time.monotonic() - m0
            if edited is not None:
                # The corrected matte, but never past the warped plate: on a frame without the face, or where the
                # matte was grown beyond the plate's edge, there is no donor pixel to lay down.
                alpha, dropped = within_plate(clean_edited(np.asarray(edited[i]), opts["matte_floor"]), rgba[..., 3], 0)
                beyond_plate += dropped
        m1 = time.monotonic()
        if occlusion is not None:
            alpha = subtract_occlusion(alpha, np.asarray(occlusion[i]), opts["occlusion_grow_px"],
                                       opts["occlusion_feather_px"])
        stage["matte_s"] += time.monotonic() - m1
        c0 = time.monotonic()
        result = composite_region(src, rgba[..., :3], alpha)
        # The acceptance: outside the final matte the composite is the decoded source, byte for byte. The check runs
        # over the whole frame buffer that is encoded, not only the region that was blended.
        max_outside = max(max_outside, outside_difference(src, result, alpha))
        steps.add(src, result)
        touched += int((alpha > 0).sum())
        stage["composite_s"] += time.monotonic() - c0
        e0 = time.monotonic()
        enc_matte.write(alpha)
        if enc_rep is not None:
            enc_rep.write(rgba)
        enc_comp.write(result)
        if enc_lossless is not None and alpha_log is not None:
            enc_lossless.write(result)
            alpha_log.write(alpha.tobytes())
        stage["encode_s"] += time.monotonic() - e0
    e0 = time.monotonic()
    for enc in (enc_matte, enc_rep, enc_comp, enc_lossless):
        if enc is not None:
            enc.close()
    stage["encode_s"] += time.monotonic() - e0
    check_composite(out / f"composite.{ext}", count, bool(audio_map), tools)
    timings.update({k: round(v, 3) for k, v in stage.items()})
    t = lap("frames_loop_s", t)
    # Free the scratch planes the loop no longer needs before the lossless check decodes another copy of the shot.
    # Every name that still holds a memory map of one (or a view of it) is dropped first: a mapped file cannot be
    # deleted on Windows.
    had_edited = edited is not None
    donor_info = None if composite_only else {"frames": donor["count"], "frames_with_face": donor["found"],
                                              "triangles": len(donor["triangles"])}
    if composite_only:
        del replaced
    donor = occlusion = edited = plane = None
    src = rgba = alpha = result = warped = covered = target = None
    _drop_scratch(scratch, ("replacement.rgba", "edited.gray", "occlusion.gray", "donor.rgb"))

    lossless_check = None
    if alpha_log is not None:
        alpha_log.close()
        lossless_check = ffv1_outside(out / "composite.mkv", scratch, frames, size, tools)
        t = lap("lossless_check_s", t)
    frames = None   # source.rgb: unmapped before the rmtree below, so it is removed on Windows too
    feather_info = {"erode_fraction": opts["erode"], "feather_fraction": opts["feather"],
                    "median_face_width_px": round(float(np.median(face_width_px)), 1) if face_width_px else None,
                    "occlusion_grow_px": opts["occlusion_grow_px"], "occlusion_feather_px": opts["occlusion_feather_px"],
                    "matte_floor": opts["matte_floor"] if had_edited else None,
                    "source": "edited_matte" if had_edited else "computed",
                    "edited_pixels_beyond_plate": beyond_plate if had_edited else None,
                    "occlusion": occlusion_path.name if occlusion_path else None}
    if face_width_px:
        fw = float(np.median(face_width_px))
        sigma = opts["feather"] * fw
        feather_info.update({"erode_px": max(int(round(opts["erode"] * fw)), feather_support(sigma)),
                             "feather_sigma_px": round(sigma, 2), "feather_support_px": feather_support(sigma),
                             "feather_kind": "three box passes (near-Gaussian), hard support"})
    (out / "matte.json").write_text(json.dumps(feather_info, indent=1))

    seconds = count / info["fps"]
    wall = time.monotonic() - started
    report = {
        "op": "video.face_replace", "mode": "composite_only" if composite_only else "full", "codec": codec,
        "frames": count, "fps": round(info["fps"], 3), "size": list(size),
        "source_size": [info["width"], info["height"]], "input_seconds": round(seconds, 3),
        "track": chosen, "tracking": {k: v for k, v in track.items() if k != "rows"} if track else None,
        "replaced_frames": replaced_frames, "frames_without_chosen_face": missing,
        "donor": donor_info, "audio": audio_row,
        "outside_matte_max_abs_diff": max_outside, "matte_pixels_touched": touched, "flicker": steps.report(),
        "lossless": lossless_check, "colour": colour_rows, "matte": feather_info, "options": opts,
        "timings_s": {**timings, "wall": round(wall, 3)},
        "seconds_per_input_second": round(wall / seconds, 3) if seconds else None,
        "peak_rss_mib": peak_rss_mib(),
        "inputs": {p.name: sha256(p) for p in (video, donor_path, occlusion_path, edited_path, replacement_path) if p},
    }
    report["consent"] = granted
    report["outputs"] = {f"out/{p.name}": sha256(p) for p in sorted(out.iterdir()) if p.is_file() and p.name != "report.json"}
    (out / "report.json").write_text(json.dumps({k: v for k, v in report.items() if k not in VOLATILE}, indent=1))
    shutil.rmtree(scratch, ignore_errors=True)
    return report


def ffv1_outside(composite_mkv: Path, scratch: Path, frames: np.ndarray, size: tuple[int, int],
                 tools: Mapping[str, str]) -> dict[str, Any]:
    """The lossless composite decoded back from its file and compared with the decoded source outside the exact
    8-bit mattes the loop used (kept raw in ``scratch/alpha.gray``; ``out/matte.mp4`` is lossy and cannot say where
    alpha is exactly 0). Proves the claim survives an encode, not only in memory."""
    count = len(frames)
    alphas = np.memmap(scratch / "alpha.gray", dtype=np.uint8, mode="r", shape=(count, size[1], size[0]))
    back = decode(composite_mkv, scratch / "back.rgb", size, tools)
    worst = 0
    for i in range(min(len(back), count)):
        worst = max(worst, outside_difference(np.asarray(frames[i]), np.asarray(back[i]), np.asarray(alphas[i])))
    decoded = int(len(back))
    del back, alphas
    (scratch / "back.rgb").unlink(missing_ok=True)
    return {"frames_decoded": decoded, "outside_matte_max_abs_diff_after_ffv1": worst}


def _write_track(path: Path, track: Mapping[str, Any], info: Mapping[str, Any], size: tuple[int, int],
                 opts: Mapping[str, Any], chosen: int) -> None:
    """``out/track.json``: per frame, each face's track id, box, yaw and landmarks (pixels, 0.1 px)."""
    frames = [{"frame": row["frame"], "t": round(opts["start"] + row["frame"] / info["fps"], 4),
               "faces": [{"track": f["track"], "box": [round(v, 1) for v in f["box"]], "yaw": round(f["yaw"], 3),
                          **({"yaw_deg": round(f["yaw_deg"], 1)} if "yaw_deg" in f else {}),
                          "landmarks": np.round(f["points"], 1).tolist()} for f in row["faces"]]}
              for row in track["rows"]]
    doc = {"size": list(size), "fps": info["fps"], "start": opts["start"], "chosen_track": chosen,
           "landmarks": "MediaPipe Face Landmarker, 478 points (468 mesh + 10 iris), pixels",
           "tracks": track["tracks"], "frames": frames}
    path.write_text(json.dumps(doc, separators=(",", ":")))


def main(argv: Sequence[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not 1 <= len(args) <= 2:
        print("usage: face_replace.py <spec.json> [workdir]", file=sys.stderr)
        return 2
    spec = json.loads(Path(args[0]).read_text())
    try:
        report = run(spec, Path(args[1]) if len(args) == 2 else Path.cwd())
    except FaceReplaceError as failure:
        print(f"TOOL_FAILED {failure}", file=sys.stderr)
        return 1
    print(json.dumps({k: report[k] for k in ("frames", "outside_matte_max_abs_diff", "seconds_per_input_second",
                                             "peak_rss_mib", "timings_s")}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
