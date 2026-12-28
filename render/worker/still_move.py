#!/usr/bin/env python3
"""``image.camera_move``: a small, phone-like camera move through one still picture, with true parallax.

``tool_run.py`` calls ``run`` with ``{params, ffmpeg, ffprobe, models, rembg, codec}`` in the working folder. The still
becomes a surface: every pixel gets an inverse distance (Video Depth Anything Small, one pass), the soft slope the model
draws across an object's outline is cut into a clean step (at the matte's own edge where BiRefNet lite sees one), and
the camera then really moves, in metres, in front of that surface. What comes free behind an outline is shown from a
second surface: the picture with the near things taken away, filled by LaMa in tiles along the outline, or carried over
from the farther side where one near thing stands before another (a hand before a chest).

The move is asked for and then **held to what the picture can carry**: the strip that comes free at an outline, the zoom
needed to keep every sample inside the picture, and the stretch of any surface each have a limit, and a move that
passes one is made smaller by a plain factor, which the report names (``strength_used``). Nothing outside the picture is ever sampled.

Camera arithmetic, used by the tests without a machine: pixel offsets ``p`` from the picture's centre, focal length ``f``
in pixels, camera moved by ``t`` metres and turned by small angles; a point at inverse distance ``q`` lands at
``zoom * (roll(p - f*t_xy*q) / (1 - t_z*q) + turn)``. The turn holds the subject still, as a person with a phone does.
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any, Mapping, Sequence

OUT = Path("out")
MOVES = ("push_in", "pull_out", "slide_left", "slide_right", "rise", "handheld")
#: A phone's main lens held upright: 26 mm on 36 mm of the picture's long side.
FOCAL_OF_LONG_SIDE = 26 / 36
#: Where the nearest and the farthest thing stand, metres: relative depth has no scale, so these are assumed.
NEAR_M, FAR_M = 0.8, 5.0
#: The move at strength 1: metres over the whole clip, and the hand's sway in metres and degrees.
TRAVEL_M = {"push_in": 0.14, "pull_out": 0.14, "slide_left": 0.10, "slide_right": 0.10, "rise": 0.08, "handheld": 0.0}
SWAY_M, SWAY_DEG = 0.006, 0.28
#: Limits: the strip that comes free (share of the picture's long side), the zoom, and a surface's stretch.
FREE_MOST, ZOOM_MOST, STRETCH_MOST = 0.010, 1.14, 1.25
#: Below this share of the long side, near passing far, a viewer sees a still: the caller may keep the still instead.
SEEN_LEAST = 0.004
#: A step in relative depth (0 to 1) this large within an outline's width is an outline, not a slope.
STEP = 0.085
MOST_FRAMES = 450
#: An outline's soft rim, share of the long side: this much of what stands around a thing (loose hair, the picture's own
#: blur) goes with it and fades into what is behind.
RIM = 0.0032
#: LaMa's squares drawn side by side.
LAMA_HANDS = 4


class MoveFailure(Exception):
    """The plain reason a call cannot finish."""


class MoveAbsent(MoveFailure):
    """The image does not carry a model."""


# -- the camera (standard library only) ----------------------------------------------------------------------------

def sway(t: float, seed: int, channel: int) -> float:
    """A hand's drift at ``t`` seconds, about -1 to 1: three slow sines, never the same twice, no jump anywhere."""
    total = 0.0
    for k, (hz, share) in enumerate(((0.23, 0.6), (0.61, 0.3), (1.37, 0.1))):
        turn = math.sin(seed * 12.9898 + channel * 78.233 + k * 37.719) * 43758.5453
        phase = 2 * math.pi * (turn - math.floor(turn))
        total += share * math.sin(2 * math.pi * hz * (1 + 0.07 * channel) * t + phase)
    return total


def camera_path(move: str, frames: int, fps: float, strength: float, handheld: float, seed: int) -> list[dict[str, float]]:
    """The camera per frame: metres from where the still was taken, and roll in degrees. A slide or a rise passes the
    still's own place in the middle of the clip, so the invented strip is halved on each side."""
    rows = []
    for i in range(frames):
        u = i / max(1, frames - 1)
        far = TRAVEL_M[move] * strength
        x = {"slide_left": 1, "slide_right": -1}.get(move, 0) * far * (0.5 - u)
        y = {"rise": 1}.get(move, 0) * far * (0.5 - u)
        z = {"push_in": u, "pull_out": 1 - u}.get(move, 0) * far
        t, h = i / fps, handheld * min(1.0, strength)
        rows.append({"x": x + h * SWAY_M * sway(t, seed, 0), "y": y + h * SWAY_M * sway(t, seed, 1),
                     "z": z + 0.5 * h * SWAY_M * sway(t, seed, 2),
                     "yaw": h * SWAY_DEG * sway(t, seed, 3), "pitch": h * SWAY_DEG * sway(t, seed, 4),
                     "roll": h * SWAY_DEG * 0.8 * sway(t, seed, 5)})
    return rows


def source_of(px: float, py: float, q: float, cam: Mapping[str, float], f: float, qs: float, zoom: float) -> tuple[float, float]:
    """The still's pixel (offsets from its centre) that a frame's pixel shows when the surface there is at ``q``."""
    (ax, bx), (ay, by) = _lines(px, py, cam, f, qs, zoom)
    return ax + bx * q, ay + by * q


def _lines(px: Any, py: Any, cam: Mapping[str, float], f: float, qs: float, zoom: float) -> tuple:
    """``source_of`` as ``a + b*q`` for each axis: the inverse of the landing formula is a line in ``q``."""
    near = 1 - cam["z"] * qs   # the turn that puts the subject back where it was
    tx = f * cam["x"] * qs / near + f * math.radians(cam["yaw"])
    ty = f * cam["y"] * qs / near + f * math.radians(cam["pitch"])
    c, s = math.cos(math.radians(cam["roll"])), math.sin(math.radians(cam["roll"]))
    ux, uy = px / zoom, py / zoom
    ux, uy = c * ux + s * uy - tx, c * uy - s * ux - ty
    return (ux, f * cam["x"] - ux * cam["z"]), (uy, f * cam["y"] - uy * cam["z"])


def fit(cams: Sequence[Mapping[str, float]], size: tuple[int, int], source: tuple[int, int], f: float, qs: float,
        spread: tuple[float, float], step: float) -> dict[str, float]:
    """What a path asks of the picture: the least zoom that keeps every frame's corners inside it for any surface
    between ``spread``'s inverse distances, and the widest strip an outline of inverse-distance ``step`` lays free."""
    w, h, halfw, halfh = size[0] / 2, size[1] / 2, source[0] / 2 - 2, source[1] / 2 - 2
    zoom = 1.0
    for _ in range(12):
        over = 1.0
        for cam in cams:
            for sx in (-1, 1):
                for sy in (-1, 1):
                    for q in spread:
                        x, y = source_of(sx * w, sy * h, q, cam, f, qs, zoom)
                        over = max(over, abs(x) / halfw, abs(y) / halfh)
        if over <= 1.0:
            break
        zoom *= 1 + (over - 1) * 1.25
    free = 0.0
    for cam in cams:
        for sx, sy in ((-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)):
            (_, bx), (_, by) = _lines(sx * w * 0.7, sy * h * 0.7, cam, f, qs, zoom)
            free = max(free, math.hypot(bx, by) * step)
    return {"zoom": zoom, "free_px": free}


def held_path(move: str, frames: int, fps: float, strength: float, handheld: float, seed: int, size: tuple[int, int],
              source: tuple[int, int], f: float, qs: float, spread: tuple[float, float], step: float) -> tuple:
    """The asked move, made smaller until the strip that comes free and the zoom are inside their limits."""
    most = FREE_MOST * max(size)
    s = strength
    for _ in range(24):
        cams = camera_path(move, frames, fps, s, handheld, seed)
        need = fit(cams, size, source, f, qs, spread, step)
        over = max(need["free_px"] / most, (need["zoom"] - 1) / (ZOOM_MOST - 1))
        if over <= 1.0:
            return cams, need, s
        s *= max(0.5, 0.97 / over)
    raise MoveFailure("no move, however small, stays inside this picture")


def seen_move(cams: Sequence[Mapping[str, float]], size: tuple[int, int], f: float, qs: float, zoom: float,
              spread: tuple[float, float]) -> dict[str, float]:
    """What a person sees of a path, in the frame's pixels: ``moved_px``, how far any of nine places in the picture goes
    from its first frame, and ``parallax_px``, how far the near side goes past the far side. A pan alone has none."""
    w, h = size
    moved = apart = 0.0
    for sx in (-0.4, 0.0, 0.4):
        for sy in (-0.4, 0.0, 0.4):
            tracks = [[source_of(sx * w, sy * h, q, cam, f, qs, zoom) for cam in cams] for q in spread]
            gone = [[(x - row[0][0], y - row[0][1]) for x, y in row] for row in tracks]
            moved = max(moved, *(math.hypot(x, y) for row in gone for x, y in row))
            apart = max(apart, *(math.hypot(a[0] - b[0], a[1] - b[1]) for a, b in zip(*gone)))
    return {"moved_px": moved, "parallax_px": apart}


# -- the two surfaces ----------------------------------------------------------------------------------------------

def _model(spec: Mapping[str, Any], name: str) -> Path:
    path = Path(str(spec["models"])) / name
    if not path.exists():
        raise MoveAbsent(f"this image does not carry the model {name}")
    return path


def depth_of(spec: Mapping[str, Any], rgb: Any) -> Any:
    """Relative inverse distance of one picture, near 1 and far 0: one pass of Video Depth Anything Small's network on
    one frame (its video loop would run 32 copies of a still)."""
    import cv2  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415
    import torch  # noqa: PLC0415

    folder = _model(spec, "video-depth-anything-small")
    sys.path.insert(0, str(folder / "src"))
    from video_depth_anything.video_depth import VideoDepthAnything  # noqa: PLC0415
    torch.set_num_threads(os.cpu_count() or 8)
    net = VideoDepthAnything(encoder="vits", features=64, out_channels=[48, 96, 192, 384])
    net.load_state_dict(torch.load(folder / "video_depth_anything_vits.pth", map_location="cpu", weights_only=True), strict=True)
    net = net.eval()
    h, w = rgb.shape[:2]
    scale = 700 / min(h, w)
    size = (round(w * scale / 14) * 14, round(h * scale / 14) * 14)
    x = cv2.resize(rgb, size, interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_CUBIC).astype(np.float32) / 255
    x = ((x - np.array([0.485, 0.456, 0.406], np.float32)) / np.array([0.229, 0.224, 0.225], np.float32)).transpose(2, 0, 1)
    with torch.inference_mode():
        d = net(torch.from_numpy(x)[None, None].float())[0].float().numpy()
    d = d.reshape(d.shape[-2:])
    low, high = float(np.percentile(d, 0.5)), float(np.percentile(d, 99.5))
    return np.clip((cv2.resize(d, (w, h), interpolation=cv2.INTER_CUBIC) - low) / max(1e-6, high - low), 0, 1)


def matte_of(spec: Mapping[str, Any], rgb: Any) -> Any:
    """How much of each pixel belongs to the thing in front (BiRefNet lite), 0 to 1; zeros where the image has none."""
    import cv2  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415
    import onnxruntime as ort  # noqa: PLC0415

    path = Path(str(spec["rembg"])) / "birefnet-general-lite.onnx"
    if not path.exists():
        return np.zeros(rgb.shape[:2], np.float32)
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = os.cpu_count() or 8
    opts.enable_cpu_mem_arena = False
    net = ort.InferenceSession(str(path), sess_options=opts, providers=["CPUExecutionProvider"])
    x = cv2.resize(rgb, (1024, 1024), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    x = ((x - np.array([0.485, 0.456, 0.406], np.float32)) / np.array([0.229, 0.224, 0.225], np.float32)).transpose(2, 0, 1)
    m = 1 / (1 + np.exp(-net.run(None, {net.get_inputs()[0].name: x[None]})[0].reshape(1024, 1024)))
    return cv2.resize(m.astype(np.float32), (rgb.shape[1], rgb.shape[0]), interpolation=cv2.INTER_CUBIC).clip(0, 1)


def _disc(r: int) -> Any:
    import cv2  # noqa: PLC0415
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def clean_steps(d: Any, matte: Any, long_side: int, rgb: Any = None) -> tuple[Any, Any]:
    """The model's soft slope across an outline cut into a step. Where near and far meet within the outline's width,
    a pixel takes the near side's distance or the far side's, by the matte where its edge runs there and is the near
    side, else by the middle of the two. The near side then grows by the outline's own blur, so a pixel that is half
    object, half background travels with the object. Returns the distances grown so far, and the same grown only by the
    blur itself: between the two the still shows the true background."""
    import cv2  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415
    r = max(3, round(long_side * 0.006))
    d = cv2.medianBlur(d.astype(np.float32), 5)
    high, low = cv2.dilate(d, _disc(r)), cv2.erode(d, _disc(r))
    step = high - low > STEP
    near = d > (high + low) / 2
    k = (4 * r + 1, 4 * r + 1)
    inside, outside = cv2.blur(matte, k), cv2.blur(1 - matte, k)
    dn, df = cv2.blur(d * matte, k) / np.maximum(inside, 1e-3), cv2.blur(d * (1 - matte), k) / np.maximum(outside, 1e-3)
    edge = (cv2.dilate(matte, _disc(r)) - cv2.erode(matte, _disc(r)) > 0.6) & (dn > df + STEP / 2)
    # A step counts at the matte's edge too, even where the depth model drew it more softly than the window sees.
    wide = edge & (dn - df > STEP)
    high, low = np.where(wide, np.maximum(high, dn), high), np.where(wide, np.minimum(low, df), low)
    near = np.where(edge, matte > 0.35, near)
    if rgb is not None:   # the depth model's edge lies some pixels beside the true one: the colours on both sides settle it
        for deep in (r, r // 2, r // 2):    # an edge 10 px off spoils the near side's colour, so it starts deep inside
            near = _by_colour(rgb, near, step | wide, r, deep)
    step = step | wide
    # The cut sets in with the step's height, so where an outline dies away in a slope no new step is left behind.
    sure = np.clip((high - low) / STEP - 1, 0, 1) * step
    cut = (d + (np.where(near, high, low) - d) * sure).astype(np.float32)
    cut = cv2.medianBlur(cut, 5)
    grow, own = max(2, round(long_side * RIM * 1.4)), max(1, round(long_side * RIM * 0.65))
    return cv2.dilate(cut, _disc(grow)), cv2.dilate(cut, _disc(own))


def _by_colour(rgb: Any, near: Any, zone: Any, r: int, deep: int) -> Any:
    """In the ``zone`` along an outline, the side whose colour a pixel has, wherever the two sides differ clearly. A
    side's colour is read ``deep`` pixels inside it."""
    import cv2  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415
    share, trust = _whose(rgb, near, ~near, r, deep)
    vote = (near.astype(np.float32) - 0.5) + 1.6 * trust * (np.clip(share, 0, 1) - 0.5)
    picked = cv2.medianBlur(((vote > 0) * 255).astype(np.uint8), 7) > 127
    return np.where(zone, picked, near)


def _whose(rgb: Any, near: Any, far: Any, r: int, deep: int) -> tuple[Any, Any]:
    """How far each pixel's colour lies from the far side's (0) to the near side's (1), both read nearby and ``deep``
    pixels inside their side, and how clearly the two differ there (0 to 1)."""
    import cv2  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415
    k = (6 * r + 1, 6 * r + 1)
    pic = cv2.GaussianBlur(rgb, (0, 0), 1.0).astype(np.float32)
    sides = []
    for side in (near, far):
        sure = cv2.erode(side.astype(np.uint8), _disc(max(2, deep))).astype(np.float32)
        weight = cv2.blur(sure, k)
        sides.append((cv2.blur(pic * sure[..., None], k) / np.maximum(weight, 1e-3)[..., None], weight > 0.02))
    (cn, hn), (cf, hf) = sides
    apart = cn - cf
    far_apart = (apart ** 2).sum(2)
    share = ((pic - cf) * apart).sum(2) / np.maximum(far_apart, 1)      # 1 has the near side's colour, 0 the far side's
    return share, np.clip((np.sqrt(far_apart) - 25) / 40, 0, 1) * (hn & hf)


def next_behind(d: Any, reveal: int) -> tuple[Any, Any]:
    """For every pixel the nearest one that lies a step behind it across an outline, as a flat index, and which pixels
    have one within ``reveal``. The nearest, not the farthest: behind a bowl's rim is the table it stands on, not the
    wall beyond the table."""
    import cv2  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415
    index, reach = np.arange(d.size, dtype=np.int64).reshape(d.shape), np.zeros(d.shape, bool)
    edge = cv2.dilate(((cv2.dilate(d, _disc(3)) - cv2.erode(d, _disc(3))) > STEP * 0.6).astype(np.uint8), _disc(4)) > 0
    deepest = d
    for _ in range(max(1, math.ceil(reveal / 8))):   # small discs in turn: the same reach as one large one, sooner
        deepest = cv2.erode(deepest, _disc(8))
    asks = d - deepest > STEP * 0.6
    if not asks.any():
        return index, reach
    width = STEP * 0.3
    level = np.floor((d - STEP * 0.6) / width).astype(np.int32)
    for step in np.unique(level[asks]):
        here = asks & (level == step)
        behind = d <= step * width
        if not behind.any():
            continue
        dist, label = cv2.distanceTransformWithLabels((~behind).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        ys, xs = np.nonzero(behind)
        table = np.zeros(int(label.max()) + 1, np.int64)
        table[label[ys, xs]] = ys * d.shape[1] + xs
        found = table[label[here]]
        good = (dist[here] <= reveal) & edge.reshape(-1)[found]     # a slope reaches that depth too, but over no outline
        index[here] = np.where(good, found, index[here])
        reach[here] = good
    return index, reach


def back_surface(rgb: Any, d: Any, matte: Any, reveal: int, fill: Any, own: Any = None) -> tuple[Any, Any, Any]:
    """The surface behind: near every outline the next surface behind it runs on under the near thing for ``reveal``
    pixels, and the colour there is invented, but for the seam outside ``own``, where the still has it. Returns colour,
    distance and the strip that is invented."""
    import cv2  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415
    from_, strip = next_behind(d, reveal)
    back = np.where(strip, d.reshape(-1)[from_], d).astype(np.float32)
    back = np.where(strip, cv2.blur(back, (5, 5)), back).astype(np.float32)
    own = d if own is None else own
    unknown = strip & (own - back > STEP * 0.5)
    hole = unknown.astype(np.uint8)
    dist = cv2.distanceTransform(hole, cv2.DIST_L2, 5)
    carried = rgb.reshape(-1, 3)[from_]
    blurred = cv2.GaussianBlur(carried, (0, 0), 5)
    w = np.clip(dist / 14, 0, 1)[..., None]
    carried = (carried * (1 - w) + blurred * w).astype(np.uint8)
    # The outline may lie some pixels outside the thing: there the still shows what is behind, and it stays. Only what
    # hangs together with the visible background is background; a like-coloured patch inside the thing is not.
    r = max(3, round(max(d.shape) * 0.006))
    edge = np.zeros(d.size, np.uint8)
    edge[from_[strip]] = 1
    outside = (hole == 0) & ~strip & (cv2.dilate(edge.reshape(d.shape), _disc(2 * r)) > 0)
    share, trust = _whose(rgb, unknown, outside, r, r)
    true = np.clip((0.40 - share) / 0.2, 0, 1) * trust * (dist < 1.5 * r)
    seen = cv2.morphologyEx((cv2.blur(true.astype(np.float32), (5, 5)) > 0.5).astype(np.uint8), cv2.MORPH_OPEN, _disc(2))
    _, part = cv2.connectedComponents(((seen > 0) | outside).astype(np.uint8), connectivity=4)
    joined = np.isin(part, np.unique(part[outside])) & (part > 0)
    hole = cv2.morphologyEx(hole * (~((seen > 0) & joined)).astype(np.uint8), cv2.MORPH_CLOSE, _disc(2))
    made = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 1.0)[..., None]
    colour = (rgb * (1 - made) + carried * made).astype(np.uint8)
    # Where the room lies free (not a chest, not the inside of a bowl) LaMa draws it.
    room = d < (float(np.median(d[matte > 0.6])) if (matte > 0.6).mean() > 0.01 else 0.5) - 0.15
    behind = (hole > 0) & (matte < 0.5).reshape(-1)[from_] & room.reshape(-1)[from_]
    if fill is not None and behind.any():
        drawn = fill(rgb, (matte > 0.1) | (hole > 0), behind)
        a = cv2.GaussianBlur(behind.astype(np.float32), (0, 0), 1.2)[..., None] * made
        colour = (colour * (1 - a) + drawn * a).astype(np.uint8)
    return colour, back, strip


def rim_of(d: Any, strip: Any, long_side: int) -> Any:
    """How solid each pixel of the front surface is: 0 at an outline, 1 a rim's width inside it."""
    import cv2  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415
    beyond = ((cv2.dilate(d, _disc(1)) - d) > STEP * 0.6).astype(np.uint8)   # the far side's last pixels
    count, parts, facts, _ = cv2.connectedComponentsWithStats(beyond, connectivity=8)
    speck = np.arange(count)[facts[:, cv2.CC_STAT_AREA] < long_side * 0.03]     # a dent in a surface is no outline
    beyond[np.isin(parts, speck)] = 0
    inside = cv2.distanceTransform(1 - beyond, cv2.DIST_L2, 5)
    return np.where(strip, np.clip((inside - 0.5) / max(2.0, long_side * RIM), 0, 1), 1).astype(np.float32)


def lama_tiles(spec: Mapping[str, Any], notes: dict[str, Any]) -> Any:
    """A fill that draws only squares the free strip crosses, near full size, so the invented part keeps the room's
    sharpness (one square over the whole person would be drawn at a quarter of the size)."""
    import cv2  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415
    import onnxruntime as ort  # noqa: PLC0415
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = max(1, (os.cpu_count() or 8) // LAMA_HANDS)
    net = ort.InferenceSession(str(_model(spec, "lama/lama_fp32.onnx")), sess_options=opts, providers=["CPUExecutionProvider"])
    names = {("mask" if "mask" in i.name.lower() else "image"): i.name for i in net.get_inputs()}

    def fill(rgb: Any, hole: Any, wanted: Any) -> Any:
        h, w = wanted.shape
        side = min(h, w, max(512, round(max(h, w) * 0.42)))
        pace = round(side * 0.7)
        total, weight = np.zeros((h, w, 3), np.float32), np.zeros((h, w, 1), np.float32)
        ramp = np.minimum(np.arange(side) + 1, np.arange(side)[::-1] + 1) / (side * 0.15)
        ramp = np.clip(np.minimum.outer(ramp, ramp), 0.01, 1)[..., None].astype(np.float32)
        boxes = []
        for y in sorted({min(y, h - side) for y in range(0, h, pace)}):
            for x in sorted({min(x, w - side) for x in range(0, w, pace)}):
                box = (slice(y, y + side), slice(x, x + side))
                if wanted[box].mean() >= 2e-4:
                    boxes.append(box)

        def draw(box: tuple) -> Any:
            pic = cv2.resize(rgb[box], (512, 512), interpolation=cv2.INTER_AREA).astype(np.float32).transpose(2, 0, 1)[None] / 255
            gap = (cv2.resize(hole[box].astype(np.uint8) * 255, (512, 512), interpolation=cv2.INTER_AREA) > 0).astype(np.float32)[None, None]
            made = net.run(None, {names["image"]: pic, names["mask"]: gap})[0][0].transpose(1, 2, 0)
            return cv2.resize(made * 255 if float(made.max()) <= 1.5 else made, (side, side), interpolation=cv2.INTER_CUBIC)

        with ThreadPoolExecutor(LAMA_HANDS) as pool:
            for box, made in zip(boxes, pool.map(draw, boxes)):
                total[box] += made * ramp
                weight[box] += ramp
        notes["lama_tiles"] = len(boxes)
        return np.clip(np.where(weight > 0, total / np.maximum(weight, 1e-6), rgb), 0, 255)
    return fill


# -- the frames ----------------------------------------------------------------------------------------------------

def _splat(xs: Any, ys: Any, q: Any, heavy: Any, w: int, h: int) -> tuple[Any, Any]:
    """Where the surface lands: the nearest landing point's ``q`` at each frame pixel, and how covered the pixel is."""
    import numpy as np  # noqa: PLC0415
    x0, y0 = np.floor(xs).astype(np.int32), np.floor(ys).astype(np.int32)
    ok = (x0 >= -1) & (y0 >= -1) & (x0 < w) & (y0 < h)
    x0, y0, q, heavy = x0[ok], y0[ok], q[ok], heavy[ok]
    fx, fy = xs[ok] - x0, ys[ok] - y0
    pad = w + 2
    base = (y0 + 1) * pad + x0 + 1
    n = pad * (h + 2)
    cover, top, sum_ = np.zeros(n), np.zeros(n), np.zeros(n)
    for add, part in ((0, (1 - fx) * (1 - fy)), (1, fx * (1 - fy)), (pad, (1 - fx) * fy), (pad + 1, fx * fy)):
        at = base + add
        cover += np.bincount(at, part, n)
        ww = part * heavy
        sum_ += np.bincount(at, ww, n)
        top += np.bincount(at, ww * q, n)
    q_at = top / np.maximum(sum_, 1e-200)   # the farthest landing weighs e^-140 of the nearest
    shape = (h + 2, pad)
    return q_at.reshape(shape)[1:-1, 1:-1].astype(np.float32), cover.reshape(shape)[1:-1, 1:-1].astype(np.float32)


def draw_frame(cam: Mapping[str, float], front: tuple, back: tuple, strip_rows: tuple, geo: Mapping[str, Any]) -> tuple[Any, dict[str, float]]:
    import cv2  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415
    w, h = geo["size"]
    sw, sh = geo["source"]
    f, qs, zoom = geo["f"], geo["qs"], geo["zoom"]
    gx, gy = geo["grid"]          # the frame's pixels, offsets from its centre
    (ax, bx), (ay, by) = _lines(gx, gy, cam, f, qs, zoom)
    ax, bx, ay, by = (np.asarray(v, np.float32) for v in (ax, bx, ay, by))
    c, s = math.cos(math.radians(cam["roll"])), math.sin(math.radians(cam["roll"]))
    near = 1 - cam["z"] * qs
    tx = f * cam["x"] * qs / near + f * math.radians(cam["yaw"])
    ty = f * cam["y"] * qs / near + f * math.radians(cam["pitch"])

    def land(px: Any, py: Any, q: Any) -> tuple[Any, Any]:
        k = 1 / (1 - cam["z"] * q)
        ux, uy = (px - f * cam["x"] * q) * k + tx, (py - f * cam["y"] * q) * k + ty
        return zoom * (c * ux - s * uy) + (w - 1) / 2, zoom * (s * ux + c * uy) + (h - 1) / 2

    def look(picture: Any, dist: Any, q: Any, rounds: int) -> tuple[Any, Any, Any, Any]:
        for _ in range(rounds):   # the landing gave q to a pixel; the surface's own value sharpens it
            mx, my = ax + bx * q + (sw - 1) / 2, ay + by * q + (sh - 1) / 2
            again = cv2.remap(dist, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            q = np.where(np.abs(again - q) < geo["same"], again, q)
        mx, my = ax + bx * q + (sw - 1) / 2, ay + by * q + (sh - 1) / 2
        return cv2.remap(picture, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), mx, my, q

    rgb, q0, px, py, heavy, rim = front
    lx, ly = land(px, py, q0.ravel())
    q, cover = _splat(lx, ly, q0.ravel(), heavy, w, h)
    seen = cover > 0.05
    free = 1 - np.clip(cover * 1.5 * zoom * zoom, 0, 1)
    # A hairline between two landings on one slope is not a gap: only a gap that survives a 3 px opening is.
    solid = cv2.dilate(cv2.erode((free > 0.3).astype(np.uint8), np.ones((3, 3), np.uint8)), np.ones((5, 5), np.uint8))
    free = np.where(solid > 0, free, 0).astype(np.float32)
    fillq = cv2.dilate(np.where(seen, q, 0).astype(np.float32), np.ones((3, 3), np.uint8))
    q = np.where(seen, q, np.where(fillq > 0, fillq, geo["q_far"])).astype(np.float32)
    picture, mx, my, q = look(rgb, q0, q, 2)
    out = picture.astype(np.float32)
    solid_here = cv2.remap(rim, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if (free > 0).any() or (solid_here < 1).any():
        bq0, bpx, bpy, bheavy = strip_rows
        blx, bly = land(bpx, bpy, bq0)
        bq, bcover = _splat(blx, bly, bq0, bheavy, w, h)
        have = (bcover > 0.02).astype(np.float32)
        a, b = cv2.blur(bq * have, (15, 15)), cv2.blur(have, (15, 15))
        bq = np.where(have > 0, bq, np.where(b > 0, a / np.maximum(b, 1e-6), q)).astype(np.float32)
        behind, ux, uy, _ = look(back[0], back[1], bq, 1)
        # An outline fades into what is behind as far as the two have parted; before that the still itself is right.
        parted = np.clip(np.hypot(mx - ux, my - uy) / 5, 0, 1)
        show = np.maximum(cv2.GaussianBlur(free, (3, 3), 0), (1 - solid_here) * parted)
        out = out * (1 - show[..., None]) + behind * show[..., None]
    # Where two distances meet, single pixels can be read from the wrong side: beside a step a pixel that stands alone
    # against all its neighbours takes their middle colour.
    seam = cv2.dilate(((cv2.dilate(q, _disc(1)) - cv2.erode(q, _disc(1))) > geo["same"]).astype(np.uint8), _disc(2)) > 0
    if seam.any():
        now = np.clip(out, 0, 255).astype(np.uint8)
        calm_look = cv2.medianBlur(now, 5)
        alone = seam & (np.abs(now.astype(np.int16) - calm_look).max(2) > 24)
        out = np.where(alone[..., None], calm_look, out)
    inner = free == 0
    jx = np.abs(np.diff(mx, axis=1))[:-1] * zoom
    jy = np.abs(np.diff(my, axis=0))[:, :-1] * zoom
    calm = inner[:-1, :-1] & (jx < 3) & (jy < 3)
    small = np.minimum(jx, jy)[calm]
    facts = {"free_share": float((free > 0.3).mean()),
             "stretch": float(1 / max(1e-3, np.percentile(small[::7], 1))) if small.size else 1.0,
             "outside_px": float(max(0.0, -mx.min(), -my.min(), mx.max() - (sw - 1), my.max() - (sh - 1)))}
    return np.clip(out + 0.5, 0, 255).astype(np.uint8), facts


def _load(folder: Path) -> tuple:
    import numpy as np  # noqa: PLC0415
    plan = json.loads((folder / "plan.json").read_text())
    data = {k: np.load(folder / f"{k}.npy") for k in ("rgb", "q", "back", "backq", "strip", "rim")}
    sh, sw = data["q"].shape
    w, h = plan["size"]
    ys, xs = np.mgrid[0:sh, 0:sw].astype(np.float32)
    px, py = (xs - (sw - 1) / 2), (ys - (sh - 1) / 2)
    qmax, reach = float(data["q"].max()), max(1e-6, float(data["q"].max() - data["q"].min()))
    weigh = lambda q: np.exp((q.astype(np.float64) - qmax) / reach * 140)  # noqa: E731 - e^-140 is 0 in 32 bits
    strip = data["strip"]
    gy, gx = np.mgrid[0:h, 0:w].astype(np.float32)
    geo = {**plan, "source": (sw, sh), "grid": (gx - (w - 1) / 2, gy - (h - 1) / 2), "same": reach * 0.03,
           "q_far": float(data["q"].min())}
    front = (data["rgb"], data["q"], px.ravel(), py.ravel(), weigh(data["q"]).ravel(), data["rim"])
    bq = data["backq"][strip]
    return plan, front, (data["back"], data["backq"]), (bq, px[strip], py[strip], weigh(bq)), geo


def draw_part(folder: Path, part: int, parts: int) -> None:
    """Every ``parts``-th frame from ``part``, raw RGB, one file a frame: one process of several."""
    import cv2  # noqa: PLC0415
    cv2.setNumThreads(1)
    plan, front, back, strip, geo = _load(folder)
    rows = {}
    for i in range(part, len(plan["cams"]), parts):
        frame, rows[i] = draw_frame(plan["cams"][i], front, back, strip, geo)
        half = folder / f"f{i:05d}.part"
        half.write_bytes(frame.tobytes())
        half.rename(folder / f"f{i:05d}.raw")
    (folder / f"facts{part}.json").write_text(json.dumps(rows))


# -- the call ------------------------------------------------------------------------------------------------------

def camera_move(spec: Mapping[str, Any], scratch: Path) -> dict[str, Any]:
    import cv2  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415
    from PIL import Image, ImageOps  # noqa: PLC0415

    p, clock, marks = spec["params"], time.monotonic(), {}

    def mark(name: str) -> None:
        nonlocal clock
        now = time.monotonic()
        marks[name] = round(now - clock, 2)
        clock = now

    move, seconds, fps = str(p.get("move", "push_in")), float(p.get("seconds", 3)), int(p.get("fps", 30))
    w, h = int(p.get("width", 1080)) // 2 * 2, int(p.get("height", 1920)) // 2 * 2
    frames = round(seconds * fps)
    if not 2 <= frames <= MOST_FRAMES:
        raise MoveFailure(f"{frames} frames: a move has 2 to {MOST_FRAMES}")
    try:
        still = ImageOps.exif_transpose(Image.open(p["image"])).convert("RGB")
        given = Image.open(p["depth"]) if p.get("depth") else None
    except (OSError, ValueError) as error:
        raise MoveFailure(f"the picture could not be read: {str(error)[:160]}") from None
    if min(still.size) < 256 or max(still.size) > 8192:
        raise MoveFailure(f"the picture is {still.size[0]}x{still.size[1]}: a side has 256 to 8192 pixels")
    grow = max(w / still.size[0], h / still.size[1])
    source = (max(w, round(still.size[0] * grow)), max(h, round(still.size[1] * grow)))
    rgb = np.asarray(still.resize(source, Image.Resampling.LANCZOS))
    if given is not None:
        d = np.asarray(given.convert("I;16") if given.mode.startswith("I") else given.convert("L"), np.float32)
        if abs(d.shape[1] / d.shape[0] - source[0] / source[1]) > 0.02:
            raise MoveFailure("the depth picture has another shape than the still")
        d = cv2.resize((d - d.min()) / max(1e-6, float(d.max() - d.min())), source, interpolation=cv2.INTER_LINEAR)
    else:
        d = None
    with ThreadPoolExecutor(3) as pool:   # the three models load and look side by side
        seen = pool.submit(depth_of, spec, rgb) if d is None else None
        front_of = pool.submit(matte_of, spec, rgb)
        notes: dict[str, Any] = {}
        drawing = pool.submit(lama_tiles, spec, notes) if p.get("fill", "lama") == "lama" else None
        d, matte = d if seen is None else seen.result(), front_of.result()
        fill = drawing.result() if drawing else None
    mark("look_s")
    d, own = clean_steps(d, matte, max(source), rgb)
    q = 1 / FAR_M + d * (1 / NEAR_M - 1 / FAR_M)
    front = matte > 0.6
    subject = float(np.median(q[front])) if front.mean() > 0.01 else float(np.percentile(q, 70))
    border = np.concatenate([q[:, :8].ravel(), q[:, -8:].ravel(), q[:8].ravel(), q[-8:].ravel()])
    f = FOCAL_OF_LONG_SIDE * max(w, h)
    r = max(3, round(max(source) * 0.004))
    jumps = (cv2.dilate(q, _disc(r)) - cv2.erode(q, _disc(r)))[::4, ::4]
    real = jumps[jumps > STEP * (1 / NEAR_M - 1 / FAR_M)]
    step = float(np.percentile(real, 90)) if real.size > 50 else 0.0
    asked, hand, seed = float(p.get("strength", 1.0)), float(p.get("handheld", 0.5)), int(p.get("seed", 1))
    cams, need, used = held_path(move, frames, fps, asked, hand, seed, (w, h), source, f, subject,
                                 (float(border.min()), float(border.max())), step)
    sight = seen_move(cams, (w, h), f, subject, need["zoom"], (float(np.percentile(q, 5)), float(np.percentile(q, 95))))
    # The limit is read at a usual deep outline; what is drawn behind reaches as far as the deepest one lays free.
    deepest = float(np.percentile(real, 99.8)) if real.size > 50 else 0.0
    reveal = max(8, math.ceil(need["free_px"] * max(1.0, deepest / max(step, 1e-6)) * 1.6 + max(source) * RIM * 3) + 6)
    back, backq, strip = back_surface(rgb, d, matte, reveal, fill, own)
    rim = rim_of(d, strip, max(source))
    backq = (1 / FAR_M + backq * (1 / NEAR_M - 1 / FAR_M)).astype(np.float32)
    # The strip's neighbours come along, so its landing has no rim of its own.
    strip = cv2.dilate(strip.astype(np.uint8), _disc(6)) > 0
    mark("behind_s")
    for name, value in (("rgb", rgb), ("q", q.astype(np.float32)), ("back", back), ("backq", backq), ("strip", strip), ("rim", rim)):
        np.save(scratch / f"{name}.npy", value)
    (scratch / "plan.json").write_text(json.dumps({"size": [w, h], "f": f, "qs": subject, "zoom": need["zoom"], "cams": cams}))
    if p.get("keep_layers"):
        Image.fromarray((d * 65535).round().astype(np.uint16)).save(OUT / "depth.png")
        Image.fromarray(back).save(OUT / "behind.png")
    parts = max(1, min(frames, (os.cpu_count() or 4) - 1))
    alone = {**os.environ, "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}
    hands = [subprocess.Popen([sys.executable, "-I", __file__, "part", str(scratch), str(k), str(parts)], env=alone,
                              stderr=subprocess.PIPE) for k in range(parts)]
    h264 = (spec.get("codec") or "h264") == "h264"
    target = OUT / ("move.mp4" if h264 else "move.webm")
    coder = subprocess.Popen(
        [spec["ffmpeg"], "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps),
         "-i", "pipe:0", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709",
         "-color_primaries", "bt709", "-color_trc", "bt709",
         *(("-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-movflags", "+faststart") if h264
           else ("-c:v", "libvpx-vp9", "-deadline", "realtime", "-cpu-used", "5", "-row-mt", "1", "-crf", "20", "-b:v", "0")),
         str(target)], stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    for i in range(frames):
        path = scratch / f"f{i:05d}.raw"
        while not path.exists():
            if hands[i % parts].poll() not in (None, 0):
                for one in hands:
                    one.kill()
                coder.kill()
                raise MoveFailure(f"a frame could not be drawn: {hands[i % parts].stderr.read().decode()[-300:]}")
            time.sleep(0.01)
        coder.stdin.write(path.read_bytes())
        path.unlink()
    coder.stdin.close()
    if coder.wait():
        raise MoveFailure(f"FFmpeg could not write the clip: {coder.stderr.read().decode()[-240:]}")
    facts: dict[int, dict[str, float]] = {}
    for k, one in enumerate(hands):
        one.wait()
        facts.update({int(i): row for i, row in json.loads((scratch / f"facts{k}.json").read_text()).items()})
    mark("frames_s")
    stretch, outside = max(r["stretch"] for r in facts.values()), max(r["outside_px"] for r in facts.values())
    return {"op": "image.camera_move", "move": move, "size": [w, h], "fps": fps, "frames": frames, "file": target.name,
            "strength_asked": asked, "strength_used": round(used, 3), "made_smaller": used < asked * 0.999,
            "travel_m": round(TRAVEL_M[move] * used, 4), "handheld": hand, "seed": seed,
            "moved_px": round(sight["moved_px"], 1), "parallax_px": round(sight["parallax_px"], 1),
            "too_small_to_see": sight["parallax_px"] < SEEN_LEAST * max(w, h),
            "enlarged": round(grow, 3), "zoom": round(need["zoom"], 4),
            "measured": {"free_strip_px": round(need["free_px"], 1), "free_share_most": round(max(r["free_share"] for r in facts.values()), 5),
                         "stretch_most": round(stretch, 3), "outside_picture_px": round(outside, 2)},
            "limits": {"free_strip_px": round(FREE_MOST * max(w, h), 1), "zoom": ZOOM_MOST, "stretch": STRETCH_MOST},
            "passed": bool(outside <= 0.5 and stretch <= STRETCH_MOST), "seconds": marks, **notes,
            "note": "distances are assumed (nearest 0.8 m, farthest 5 m), never measured; what comes free behind an "
                    "outline is invented; nothing in the picture moves by itself"}


def run(spec: Mapping[str, Any]) -> None:
    import tempfile  # noqa: PLC0415
    OUT.mkdir(exist_ok=True)
    try:
        with tempfile.TemporaryDirectory() as scratch:
            report = camera_move(spec, Path(scratch))
    except MoveFailure:
        raise
    except Exception as error:  # noqa: BLE001 - whatever a model or a decoder raises is the call's plain reason
        raise MoveFailure(f"it stopped: {type(error).__name__}: {str(error)[:300]}") from None
    (OUT / "report.json").write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")


def alone(params_file: str) -> None:
    """The same call in a plain sandbox whose image has the models but not yet the operation:
    ``/opt/tools/ml/bin/python -I still_move.py call <params.json>`` writes ``out/`` as the operation does."""
    import shutil  # noqa: PLC0415
    models = Path("/opt/tools/models")
    try:
        run({"params": json.loads(Path(params_file).read_text()), "ffmpeg": shutil.which("ffmpeg") or "ffmpeg",
             "models": str(models), "rembg": str(models / "rembg"), "codec": "h264"})
    except (MoveFailure, MoveAbsent) as error:
        sys.exit(f"CAMERA_MOVE_FAILED {error}")
    print((OUT / "report.json").read_text())


if __name__ == "__main__" and sys.argv[1:2] == ["part"]:
    draw_part(Path(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]))
elif __name__ == "__main__" and sys.argv[1:2] == ["call"]:
    alone(sys.argv[2])
