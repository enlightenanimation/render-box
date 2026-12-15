"""A fix that works on the whole clip, not on one still: ``video.face_swap`` and ``video.hand_repair``.

The shared helper is ``fix_clip``. It is given a clip and one or more regions followed through it (a box a frame), cuts
each region with a margin, hands the crop to a per-frame model function with the same seed on every frame, steadies
the model's change over time, feathers the result back, and measures the flicker: how much the picture changes from
frame to frame inside the regions against outside them, before and after. Frames a region does not name are not
changed. The sound is the source's.

Steadiness is the simplest method the flicker measure accepts: the crop follows the region, so the region stands still
inside it, and the model's change (its result minus the crop it was given) is averaged with the neighbouring frames'
change in that crop space. It is not optical flow: a region that deforms quickly inside its own box is softened, and
the report says how many frames were averaged.

The two models load only on a machine that holds their weights, through ``_weights_dir``; nothing here was run with a
real model. Needs numpy; the finders need OpenCV and MediaPipe, the models PyTorch and diffusers, all imported late.
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Callable, Iterable, Iterator, Mapping, Sequence

import numpy as np

OUT = Path("out")
LOCAL = ("-protocol_whitelist", "file,pipe")
#: Design limits, not measured on filmed clips. The output is steady when its frame-to-frame change inside the regions
#: is at most FLICKER_MAX times the source's own change there, or within FLICKER_LEVELS 8-bit levels of it.
FLICKER_MAX, FLICKER_LEVELS = 1.5, 1.0
#: The longest clip one call takes, and the most frames one region may have changed (their crops are held in memory).
FRAMES_MAX = 900
#: The weight sets (images/weights/<name>.json) each operation pulls on demand.
FACE_SETS = ("flux2-klein-4b", "bfs-head-swap-klein-4b")
HAND_SETS = ("sd15-inpaint", "handrefiner-depth-control")
#: The adapter's own prompt, from its publisher's page (docs/flux-2-klein.md): picture 1 is the body, picture 2 the head.
FACE_PROMPT = ("head_swap: start with Picture 1 as the base image, keeping its lighting, environment, and background. "
               "remove the head from Picture 1 completely and replace it with the head from Picture 2, strictly "
               "preserving the hair, eye color, and nose structure of Picture 2. copy the direction of the eye, head "
               "rotation, and micro-expressions from Picture 1. Keep the body, clothing, pose, framing, and background "
               "intact.")
#: HandRefiner's own control strength (its README's example), and the smallest hand it recommends repairing.
HAND_STRENGTH, HAND_MIN_PX = 0.55, 60
# HandRefiner's control is a plain Stable Diffusion 1.5 ControlNet (4 latent channels, a 3-channel hint, cross
# attention 768: read from its safetensors header). Given no config, diffusers guesses one and fetches it from the Hub,
# which a machine with closed egress refuses (farm round 3b, 14 Dec 2026); the shape is written here instead.
HAND_CONTROL_CONFIG = {
    "_class_name": "ControlNetModel", "act_fn": "silu", "attention_head_dim": 8,
    "block_out_channels": [320, 640, 1280, 1280], "class_embed_type": None,
    "conditioning_embedding_out_channels": [16, 32, 96, 256], "controlnet_conditioning_channel_order": "rgb",
    "cross_attention_dim": 768, "conditioning_channels": 3,
    "down_block_types": ["CrossAttnDownBlock2D", "CrossAttnDownBlock2D", "CrossAttnDownBlock2D", "DownBlock2D"],
    "downsample_padding": 1, "flip_sin_to_cos": True, "freq_shift": 0, "in_channels": 4, "layers_per_block": 2,
    "mid_block_scale_factor": 1, "norm_eps": 1e-05, "norm_num_groups": 32, "num_class_embeds": None,
    "only_cross_attention": False, "projection_class_embeddings_input_dim": None,
    "resnet_time_scale_shift": "default", "upcast_attention": False, "use_linear_projection": False,
}
HAND_PROMPT = "a natural human hand with five fingers, realistic skin, sharp focus"
#: Every how many frames the face is compared with the person's own picture.
IDENTITY_EVERY = 5
LUMA = np.array([0.299, 0.587, 0.114], dtype=np.float32)

Box = tuple[float, float, float, float]          # x0, y0, x1, y1 in the frame's pixels
Rect = tuple[int, int, int, int]
Model = Callable[..., Any]                        # model(crop, index=, seed=, guide=) -> crop of the same shape


class FixFailure(Exception):
    """The plain reason a call cannot finish."""


class FixAbsent(FixFailure):
    """The image does not carry what the call needs."""


class FixRefusal(FixFailure):
    """A refusal with a code, such as ``WEIGHTS_NOT_MIRRORED:<name>``."""


def _sibling(name: str) -> Any:
    """The module beside this file, when this file was loaded by path and has no package."""
    import importlib.util  # noqa: PLC0415

    path = Path(__file__).with_name(f"{name}.py")
    if not path.exists():
        raise FixAbsent(f"this image does not carry worker/{name}.py")
    spec = importlib.util.spec_from_file_location(f"{name}_beside_region_fix", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _consent(params: Mapping[str, Any], names: tuple[str, ...], kind: str) -> dict[str, Any]:
    """The call's consent record, checked before any frame is read or any weight is pulled (``consent_record.py``)."""
    record = _sibling("consent_record")
    try:
        return record.gate(params, names, getattr(record, kind))
    except record.ConsentRefusal as refused:
        raise FixRefusal(str(refused)) from None


def _weights_dir(name: str) -> Path:
    """The folder that holds the weight set ``name``, each file checked by hash: the only way this module reaches
    weights. Tests replace it."""
    try:
        from . import weights  # noqa: PLC0415
    except ImportError:   # loaded by path beside tool_run.py (-I): no package to import from
        weights = _sibling("weights")
    return weights.ensure(name)


def weight_dirs(names: Sequence[str]) -> dict[str, Path]:
    """Each set's folder, or the plain refusal ``WEIGHTS_NOT_MIRRORED:<name>``."""
    held = {}
    for name in names:
        try:
            held[name] = Path(_weights_dir(name))
        except FixFailure:
            raise
        except Exception as error:  # noqa: BLE001 - the mechanism's own class is looked up by name: it may be absent here
            if type(error).__name__ == "WeightsUnavailable":
                raise FixRefusal(f"WEIGHTS_NOT_MIRRORED:{name}") from None
            raise
    return held


# -- the region followed through the clip ------------------------------------------------------------------------------

def follow(boxes: Sequence[Box | None], smooth: int = 5) -> list[Box] | None:
    """A box for every frame from the boxes that were found: a gap is filled by a straight line between its
    neighbours, the ends hold the nearest box, and each side is averaged over ``smooth`` frames so the cut does not
    shake. ``None`` when no frame had a box."""
    known = [i for i, box in enumerate(boxes) if box is not None]
    if not known:
        return None
    frames = np.arange(len(boxes))
    track = np.stack([np.interp(frames, known, [boxes[i][k] for i in known]) for k in range(4)], axis=1)
    half = max(0, int(smooth) // 2)
    if half:
        padded = np.concatenate([np.repeat(track[:1], half, 0), track, np.repeat(track[-1:], half, 0)])
        track = np.stack([padded[i:i + 2 * half + 1].mean(0) for i in range(len(boxes))])
    return [tuple(float(v) for v in row) for row in track]


def region_rect(box: Box, margin: float, width: int, height: int) -> Rect:
    """The square cut around ``box`` with ``margin`` of its larger side added all round, moved and shrunk to stay
    inside the picture."""
    side = max(box[2] - box[0], box[3] - box[1]) * (1 + 2 * margin)
    side = int(max(2, min(round(side), width, height)))
    x0 = int(round((box[0] + box[2]) / 2 - side / 2))
    y0 = int(round((box[1] + box[3]) / 2 - side / 2))
    x0, y0 = max(0, min(x0, width - side)), max(0, min(y0, height - side))
    return x0, y0, x0 + side, y0 + side


def resize(picture: Any, height: int, width: int) -> Any:
    """``picture`` at ``height`` by ``width``, bilinear, as float32."""
    picture = np.asarray(picture, dtype=np.float32)
    h, w = picture.shape[:2]
    if (h, w) == (height, width):
        return picture
    ys = np.clip((np.arange(height) + 0.5) * h / height - 0.5, 0, h - 1)
    xs = np.clip((np.arange(width) + 0.5) * w / width - 0.5, 0, w - 1)
    y0, x0 = np.floor(ys).astype(int), np.floor(xs).astype(int)
    y1, x1 = np.minimum(y0 + 1, h - 1), np.minimum(x0 + 1, w - 1)
    wy, wx = (ys - y0)[:, None, None], (xs - x0)[None, :, None]
    top = picture[y0][:, x0] * (1 - wx) + picture[y0][:, x1] * wx
    low = picture[y1][:, x0] * (1 - wx) + picture[y1][:, x1] * wx
    return top * (1 - wy) + low * wy


def feather_mask(height: int, width: int, feather: float) -> Any:
    """1 in the middle of the cut, falling smoothly to 0 at its edge over ``feather`` of its side: the edge row of the
    cut keeps the source's pixels."""
    def ramp(n: int) -> Any:
        edge = max(1.0, feather * n)
        t = np.clip(np.minimum(np.arange(n), n - 1 - np.arange(n)) / edge, 0, 1)
        return t * t * (3 - 2 * t)
    return (ramp(height)[:, None] * ramp(width)[None, :]).astype(np.float32)[:, :, None]


def put_back(frame: Any, patch: Any, rect: Rect, feather: float, matte: Any = None) -> Any:
    """``frame`` with ``patch`` (any size) feathered into ``rect``; nothing outside ``rect`` changes. With ``matte``
    (the cut's own height and width, 0 to 1) only the pixels it marks change, and a pixel it leaves at 0 keeps the
    source's exact value."""
    x0, y0, x1, y1 = rect
    out = frame.copy()
    mask = feather_mask(y1 - y0, x1 - x0, feather)
    if matte is not None:                       # the matte is the whole blend: a marked pixel is fully replaced
        mask = np.asarray(matte, dtype=np.float32).reshape(y1 - y0, x1 - x0, 1)
    under = frame[y0:y1, x0:x1].astype(np.float32)
    mixed = under + (resize(patch, y1 - y0, x1 - x0) - under) * mask
    out[y0:y1, x0:x1] = np.clip(np.rint(mixed), 0, 255).astype(np.uint8)
    return out


def steady(changes: Mapping[int, Any], window: int) -> dict[int, Any]:
    """Each changed frame's change averaged with the changes of the changed frames next to it, in a triangle of
    ``window`` frames (1 leaves it as the model gave it). A neighbour that was not changed takes no part."""
    half = max(0, int(window) // 2)
    if not half:
        return dict(changes)
    out = {}
    for i, change in changes.items():
        total, weight = np.zeros_like(change, dtype=np.float32), 0.0
        for d in range(-half, half + 1):
            if i + d in changes:
                w = float(half + 1 - abs(d))
                total += changes[i + d] * w
                weight += w
        out[i] = total / weight
    return out


def steady_fills(index: int, window: int, rect_of: Callable[[int], Rect], patch_of: Callable[[int], Any],
                 matte_of: Callable[[int], Any], known: Any) -> Any:
    """The fill for frame ``index`` in its own cut, each pixel the mean of what the frames next to it in time drew for
    the same pixel of the picture, in a triangle of ``window`` frames (1 leaves it as the model gave it). Only a frame
    whose matte marks that pixel takes part, so a filmed pixel is never mixed into a fill."""
    x0, y0, x1, y1 = rect_of(index)
    half = max(0, int(window) // 2)
    total = np.zeros((y1 - y0, x1 - x0, 3), dtype=np.float32)
    weight = np.zeros((y1 - y0, x1 - x0, 1), dtype=np.float32)
    for d in range(-half, half + 1):
        j = index + d
        if j not in known:
            continue
        a0, b0, a1, b1 = rect_of(j)
        cx0, cy0, cx1, cy1 = max(x0, a0), max(y0, b0), min(x1, a1), min(y1, b1)
        if cx1 <= cx0 or cy1 <= cy0:
            continue
        marked = np.asarray(matte_of(j), dtype=np.float32)[cy0 - b0:cy1 - b0, cx0 - a0:cx1 - a0, None] * (half + 1 - abs(d))
        total[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0] += patch_of(j)[cy0 - b0:cy1 - b0, cx0 - a0:cx1 - a0] * marked
        weight[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0] += marked
    return np.where(weight > 1e-6, total / np.maximum(weight, 1e-6), patch_of(index))


class Flicker:
    """Change over time inside the regions against outside them, for the source and for the output."""

    def __init__(self) -> None:
        self.before: tuple[Any, Any, Any] | None = None
        self.sums, self.pairs = np.zeros(4), 0

    def add(self, source: Any, output: Any, rects: Sequence[Rect]) -> None:
        s, o = source.astype(np.float32) @ LUMA, output.astype(np.float32) @ LUMA
        mask = np.zeros(s.shape, dtype=bool)
        for x0, y0, x1, y1 in rects:
            mask[y0:y1, x0:x1] = True
        if self.before is not None:
            ps, po, pm = self.before
            inside = mask | pm
            if inside.any() and not inside.all():
                ds, do = np.abs(s - ps), np.abs(o - po)
                self.sums += (ds[inside].mean(), do[inside].mean(), ds[~inside].mean(), do[~inside].mean())
                self.pairs += 1
        self.before = (s, o, mask)

    def report(self) -> dict[str, Any]:
        if not self.pairs:
            return {"frame_pairs": 0, "steady": None, "note": "no two neighbouring frames had a region and a surround"}
        in_s, in_o, out_s, out_o = (float(v) / self.pairs for v in self.sums)
        return {"frame_pairs": self.pairs, "inside_source": round(in_s, 4), "inside_output": round(in_o, 4),
                "outside_source": round(out_s, 4), "outside_output": round(out_o, 4),
                "inside_over_outside_source": None if out_s < 1e-6 else round(in_s / out_s, 4),
                "inside_over_outside_output": None if out_o < 1e-6 else round(in_o / out_o, 4),
                "output_over_source_inside": None if in_s < 1e-6 else round(in_o / in_s, 4),
                "steady": bool(in_o <= max(FLICKER_MAX * in_s, in_s + FLICKER_LEVELS)),
                "limits": {"output_over_source_inside_max": FLICKER_MAX, "or_added_levels_max": FLICKER_LEVELS},
                "note": "mean absolute change of brightness between neighbouring frames, in 8-bit levels; the limits "
                        "are design values, not measured on filmed clips"}


def fix_clip(read: Callable[[], Iterable[Any]], write: Callable[[Any], None], regions: Sequence[Mapping[str, Any]], *,
             size: int = 512, margin: float = 0.4, feather: float = 0.12, window: int = 3, seed: int = 0,
             watch: Callable[[int, Any, Any], None] | None = None) -> dict[str, Any]:
    """The shared helper. ``read()`` gives the clip's frames (height x width x 3, 8-bit) and is called twice; ``write``
    takes each finished frame. A region is ``{"track": [box or None a frame], "model": fn, "only": frames to change
    (absent: all), "guides": {frame: anything the model wants}, "matte": fn (absent: the whole cut)}``.
    ``model(crop, index=, seed=, guide=)`` gets a ``size`` x ``size`` crop and returns one; ``matte(index, rect)`` gives
    the part of that frame's cut that may change (``put_back``). Returns the frames changed a region, the cuts, and the flicker measure."""
    tracks = [follow(region["track"]) for region in regions]
    crops: list[dict[int, Any]] = [{} for _ in regions]
    changes: list[dict[int, Any]] = [{} for _ in regions]
    shape, count = None, 0
    for index, frame in enumerate(read()):
        shape, count = frame.shape, index + 1
        for k, region in enumerate(regions):
            only = region.get("only")
            if tracks[k] is None or index >= len(tracks[k]) or (only is not None and index not in only):
                continue
            if len(crops[k]) >= FRAMES_MAX:
                raise FixFailure(f"more than {FRAMES_MAX} frames to change: cut the clip into shots first")
            x0, y0, x1, y1 = region_rect(tracks[k][index], margin, frame.shape[1], frame.shape[0])
            crop = np.clip(np.rint(resize(frame[y0:y1, x0:x1], size, size)), 0, 255).astype(np.uint8)
            fixed = np.asarray(region["model"](crop, index=index, seed=seed, guide=(region.get("guides") or {}).get(index)))
            if fixed.shape != crop.shape:
                raise FixFailure(f"the model returned {fixed.shape}, not the {crop.shape} crop it was given")
            crops[k][index] = crop
            changes[k][index] = fixed.astype(np.float32) - crop.astype(np.float32)
    if shape is None:
        raise FixFailure("the video has no frames")
    # A region with a matte invents what it puts back: its fills are steadied where they land in the picture
    # (``steady_fills``). Any other region's change is steadied in its followed cut (``steady``).
    filled = [bool(region.get("matte")) for region in regions]
    changes = [change if filled[k] else steady(change, window) for k, change in enumerate(changes)]
    patches: list[dict[int, Any]] = [{} for _ in regions]

    def rect_at(k: int, j: int) -> Rect:
        return region_rect(tracks[k][j], margin, shape[1], shape[0])

    def patch_at(k: int, j: int) -> Any:
        if j not in patches[k]:
            x0, y0, x1, y1 = rect_at(k, j)
            patches[k][j] = resize(crops[k][j].astype(np.float32) + changes[k][j], y1 - y0, x1 - x0)
            for old in [i for i in patches[k] if i < j - window]:
                del patches[k][old]
        return patches[k][j]

    flicker, used = Flicker(), 0
    for index, frame in enumerate(read()):
        out, rects = frame, []
        for k in range(len(regions)):
            if index in changes[k]:
                rect = region_rect(tracks[k][index], margin, frame.shape[1], frame.shape[0])
                if filled[k]:
                    patch = steady_fills(index, window, lambda j, k=k: rect_at(k, j), lambda j, k=k: patch_at(k, j),
                                         lambda j, k=k: regions[k]["matte"](j, rect_at(k, j)), changes[k])
                    out = put_back(out, patch, rect, feather, regions[k]["matte"](index, rect))
                else:
                    out = put_back(out, crops[k][index].astype(np.float32) + changes[k][index], rect, feather)
                rects.append(rect)
            elif tracks[k] is not None and index < len(tracks[k]):
                rects.append(region_rect(tracks[k][index], margin, frame.shape[1], frame.shape[0]))
        used += bool(any(index in change for change in changes))
        flicker.add(frame, out, rects)
        if watch is not None:
            watch(index, frame, out)
        write(out)
    return {"frames": count, "frames_changed": used, "frames_changed_by_region": [len(change) for change in changes],
            "crop_px": size, "margin": margin, "feather": feather, "steady_window": int(window), "seed": int(seed),
            "steadied_by": ("each filled pixel averaged with what the neighbouring frames drew for the same pixel of the "
                            "picture; not optical flow" if filled and all(filled) else
                            "the model's change averaged with its neighbours' in the followed crop; not optical flow"),
            "flicker": flicker.report()}


# -- hands: which frames fail, and the depth picture the repair is guided by -------------------------------------------

#: The hand's bones as pairs of MediaPipe's 21 points, and the palm's outline.
HAND_BONES = tuple((a, b) for chain in ((0, 1, 2, 3, 4), (0, 5, 6, 7, 8), (0, 9, 10, 11, 12), (0, 13, 14, 15, 16),
                                        (0, 17, 18, 19, 20), (5, 9, 13, 17)) for a, b in zip(chain, chain[1:]))


def hand_plan(frames: Sequence[Sequence[Mapping[str, Any]]]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """From each frame's read hands (``{"side", "box", "points", "problems"}``) to one region a side: its box a frame,
    the frames to repair (the hand is implausible, or it is missing between frames that have it) and the points that
    guide each repair (a missing frame takes the nearest found frame's points, moved with the followed box)."""
    regions, sides = [], sorted({hand["side"] for hands in frames for hand in hands})
    failing = 0
    for side in sides:
        found = [next((hand for hand in hands if hand["side"] == side), None) for hands in frames]
        seen = [i for i, hand in enumerate(found) if hand is not None]
        track = follow([None if hand is None else tuple(hand["box"]) for hand in found], smooth=1)
        only, guides = set(), {}
        for i in range(seen[0], seen[-1] + 1):
            hand = found[i]
            if hand is not None and not hand["problems"]:
                continue
            near = min(seen, key=lambda j: (abs(j - i), j))
            points = np.asarray(found[near]["points"], dtype=np.float32).copy()
            old, new = found[near]["box"], track[i]
            scale = max(new[2] - new[0], 1e-6) / max(old[2] - old[0], 1e-6)
            points[:, 0] = (points[:, 0] - (old[0] + old[2]) / 2) * scale + (new[0] + new[2]) / 2
            points[:, 1] = (points[:, 1] - (old[1] + old[3]) / 2) * scale + (new[1] + new[3]) / 2
            only.add(i)
            guides[i] = {"points": points, "box": new}
        failing += len(only)
        regions.append({"side": side, "track": track, "only": only, "guides": guides})
    bad = sorted({i for region in regions for i in region["only"]})
    return regions, {"frames": len(frames), "frames_with_hands": sum(bool(hands) for hands in frames),
                     "frames_failing": len(bad), "hand_frames_failing": failing,
                     "pass_rate": pass_rate(frames, {i: region["only"] for i, region in enumerate(regions)})}


def pass_rate(frames: Sequence[Sequence[Mapping[str, Any]]], missing: Mapping[Any, set[int]] | None = None) -> float | None:
    """The share of read hands with nothing wrong; a hand missing inside its own track counts as read and wrong."""
    good = sum(not hand["problems"] for hands in frames for hand in hands)
    read = sum(len(hands) for hands in frames)
    gone = 0
    if missing:
        wrong = sum(bool(hand["problems"]) for hands in frames for hand in hands)
        gone = max(0, sum(len(v) for v in missing.values()) - wrong)
    return None if not read + gone else round(good / (read + gone), 4)


def hand_depth(points: Any, rect: Rect, size: int) -> Any:
    """The depth picture a hand repair is guided by, drawn from the 21 points alone: every bone a rounded tube, nearer
    is brighter, black where there is no hand. ``points`` are x, y in the frame's pixels and MediaPipe's relative z
    (smaller is nearer); the picture is the ``size`` x ``size`` crop of ``rect``. HandRefiner draws this picture from
    a fitted MANO mesh, whose licence is non-commercial; this is the open stand-in, and how well the control model
    follows it is unmeasured."""
    points = np.asarray(points, dtype=np.float32)
    scale = size / max(rect[2] - rect[0], 1)
    xy = (points[:, :2] - np.array(rect[:2], dtype=np.float32)) * scale
    z = points[:, 2] if points.shape[1] > 2 else np.zeros(len(points), dtype=np.float32)
    palm = float(np.linalg.norm(xy[9] - xy[0])) or 1.0
    near = (z.max() - z) / max(float(z.max() - z.min()), 1e-6)            # 0 far .. 1 near
    radius = 0.13 * palm
    grid = np.stack(np.meshgrid(np.arange(size, dtype=np.float32), np.arange(size, dtype=np.float32)), axis=-1)
    depth = np.zeros((size, size), dtype=np.float32)
    for a, b in HAND_BONES:
        along = xy[b] - xy[a]
        t = np.clip(((grid - xy[a]) @ along) / max(float(along @ along), 1e-6), 0, 1)
        away = np.linalg.norm(grid - (xy[a] + t[..., None] * along), axis=-1)
        bump = np.sqrt(np.clip(1 - (away / radius) ** 2, 0, 1))             # a tube is round: its middle is nearest
        level = 0.35 + 0.45 * (near[a] + t * (near[b] - near[a])) + 0.2 * bump
        depth = np.maximum(depth, np.where(away < radius, level, 0))
    return np.clip(np.rint(depth * 255), 0, 255).astype(np.uint8)


# -- the clip in and out (FFmpeg pipes) --------------------------------------------------------------------------------

def probe(spec: Mapping[str, Any], video: str) -> tuple[int, int, float]:
    done = subprocess.run([spec["ffprobe"], "-v", "error", "-select_streams", "v:0", "-show_entries",
                           "stream=width,height,avg_frame_rate", "-of", "json", video], capture_output=True, text=True)
    try:
        stream = json.loads(done.stdout)["streams"][0]
        up, _, down = str(stream["avg_frame_rate"]).partition("/")
        fps = float(up) / float(down or 1)
        if not (fps > 0 and math.isfinite(fps)):
            raise ValueError
        return int(stream["width"]), int(stream["height"]), fps
    except (ValueError, KeyError, IndexError, ZeroDivisionError):
        raise FixFailure("the video has no picture stream") from None


def frames_of(spec: Mapping[str, Any], video: str, width: int, height: int, most: int) -> Iterator[Any]:
    """The clip's frames as 8-bit RGB arrays, at most ``most`` (a longer clip is a failure, never a silent cut)."""
    reader = subprocess.Popen([spec["ffmpeg"], "-nostdin", "-v", "error", *LOCAL, "-i", video, "-map", "0:v:0", "-f",
                               "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    try:
        size, count = width * height * 3, 0
        while True:
            raw = reader.stdout.read(size)
            if len(raw) < size:
                break
            count += 1
            if count > most:
                raise FixFailure(f"the clip is longer than {most} frames: cut it into shots first, or raise max_frames")
            yield np.frombuffer(raw, dtype=np.uint8).reshape(height, width, 3)
    finally:
        reader.stdout.close()
        reader.kill()
        reader.wait()


class Writer:
    """The finished frames encoded with the source's sound beside them."""

    def __init__(self, spec: Mapping[str, Any], video: str, target: Path, width: int, height: int, fps: float) -> None:
        h264 = target.suffix == ".mp4"
        self.target = target
        self.run = subprocess.Popen(
            [spec["ffmpeg"], "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{width}x{height}",
             "-r", f"{fps:.6f}", "-i", "-", *LOCAL, "-i", video, "-map", "0:v:0", "-map", "1:a?",
             *(("-c:v", "libx264", "-crf", "16", "-c:a", "aac", "-b:a", "192k") if h264
               else ("-c:v", "libvpx-vp9", "-crf", "24", "-b:v", "0", "-c:a", "libopus")), "-pix_fmt", "yuv420p",
             "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2", str(target)], stdin=subprocess.PIPE, stderr=subprocess.PIPE)

    def write(self, frame: Any) -> None:
        self.run.stdin.write(np.ascontiguousarray(frame, dtype=np.uint8).tobytes())

    def close(self) -> None:
        self.run.stdin.close()
        error = self.run.stderr.read().decode(errors="replace")
        if self.run.wait():
            raise FixFailure(f"FFmpeg could not write it: {error.strip()[-240:]}")


def _report(doc: Mapping[str, Any]) -> None:
    (OUT / "report.json").write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")


def _model_file(spec: Mapping[str, Any], name: str) -> Path:
    path = Path(str(spec["models"])) / name
    if not path.exists():
        raise FixAbsent(f"this image does not carry the model {name}")
    return path


def _clip(spec: Mapping[str, Any], name: str) -> tuple[str, int, int, float, int, Path]:
    p = spec["params"]
    width, height, fps = probe(spec, p["video"])
    most = min(FRAMES_MAX, int(p.get("max_frames", 300)))
    target = OUT / (name + (".mp4" if (spec.get("codec") or "h264") == "h264" else ".webm"))
    return p["video"], width, height, fps, most, target


def _options(p: Mapping[str, Any], margin: float) -> dict[str, Any]:
    return {"size": int(p.get("size", 512)), "margin": float(p.get("margin", margin)), "feather": float(p.get("feather", 0.12)),
            "window": int(p.get("steady_frames", 3)), "seed": int(p.get("seed", 0))}


# -- video.face_swap ---------------------------------------------------------------------------------------------------

def face_finder(spec: Mapping[str, Any], width: int, height: int) -> Callable[[Any], Box | None]:
    """The largest face YuNet finds on a frame, as a box in the frame's pixels: the detector the other face tools use."""
    import cv2  # noqa: PLC0415

    finder = _model_file(spec, "opencv-zoo/face_detection_yunet/face_detection_yunet_2023mar.onnx")
    scale = min(1.0, 640 / max(width, height))
    small = (max(2, round(width * scale)), max(2, round(height * scale)))
    detector = cv2.FaceDetectorYN.create(str(finder), "", small, 0.6, 0.3, 5000)

    def find(frame: Any) -> Box | None:
        _, faces = detector.detect(cv2.resize(cv2.cvtColor(frame, cv2.COLOR_RGB2BGR), small))
        if faces is None or not len(faces):
            return None
        x, y, w, h = (float(v) / scale for v in max(faces, key=lambda f: f[2] * f[3])[:4])
        return x, y, x + w, y + h
    return find


def identity_reader(spec: Mapping[str, Any], face: str) -> Callable[[Any], float | None]:
    """A frame's largest face against the person's own picture, as the cosine ``video.face_match`` reports (SFace)."""
    import cv2  # noqa: PLC0415

    finder = _model_file(spec, "opencv-zoo/face_detection_yunet/face_detection_yunet_2023mar.onnx")
    matcher = cv2.FaceRecognizerSF.create(
        str(_model_file(spec, "opencv-zoo/face_recognition_sface/face_recognition_sface_2021dec.onnx")), "")

    def feature(picture: Any) -> Any:
        _, faces = cv2.FaceDetectorYN.create(str(finder), "", picture.shape[1::-1], 0.6, 0.3, 5000).detect(picture)
        return None if faces is None else matcher.feature(matcher.alignCrop(picture, max(faces, key=lambda f: f[2] * f[3])))

    own = cv2.imread(face)
    wanted = None if own is None else feature(own)
    if wanted is None:
        raise FixFailure("no face was found in params.face")

    def read(frame: Any) -> float | None:
        got = feature(cv2.cvtColor(frame, cv2.COLOR_RGB2BGR))
        return None if got is None else float(matcher.match(got, wanted, cv2.FaceRecognizerSF_FR_COSINE))
    return read


def load_face_model(dirs: Mapping[str, Path], face: str, size: int) -> Model:
    """FLUX.2 klein 4B (Apache-2.0) with the BFS head-swap adapter (MIT), one edit a frame. Never run on this
    repository's own machines: it loads only where both weight sets are held."""
    try:
        import diffusers  # noqa: PLC0415
        import torch  # noqa: PLC0415
        from PIL import Image  # noqa: PLC0415
    except ImportError as error:
        raise FixAbsent(f"this image does not carry {error.name}") from None
    if not hasattr(diffusers, "Flux2KleinPipeline"):
        raise FixAbsent(f"this image's diffusers ({diffusers.__version__}) has no Flux2KleinPipeline")
    pipe = diffusers.Flux2KleinPipeline.from_pretrained(str(dirs[FACE_SETS[0]]), torch_dtype=torch.bfloat16, local_files_only=True)
    pipe.load_lora_weights(str(dirs[FACE_SETS[1]]), weight_name="bfs_head_v1_flux-klein_4b.safetensors", local_files_only=True)
    pipe.to("cuda")
    own = Image.open(face).convert("RGB")

    def model(crop: Any, *, index: int, seed: int, guide: Any = None) -> Any:
        made = pipe(prompt=FACE_PROMPT, image=[Image.fromarray(crop), own], height=size, width=size, num_inference_steps=4,
                    guidance_scale=1.0, generator=torch.Generator("cuda").manual_seed(seed)).images[0]
        return np.asarray(made.convert("RGB").resize((size, size)))
    return model


def face_swap(spec: Mapping[str, Any]) -> None:
    """``video.face_swap``: the person's own face put on the clip's largest face, on every frame, steadied over time."""
    p = spec["params"]
    granted = _consent(p, ("video", "face"), "FACE_ON_FACE")
    video, width, height, fps, most, target = _clip(spec, "swapped")
    options = _options(p, 0.6)
    find = face_finder(spec, width, height)
    track = [find(frame) for frame in frames_of(spec, video, width, height, most)]
    if not any(box is not None for box in track):
        raise FixFailure("no face was found in the video")
    match = identity_reader(spec, p["face"])
    model = load_face_model(weight_dirs(FACE_SETS), p["face"], options["size"])
    before, after = [], []

    def watch(index: int, source: Any, output: Any) -> None:
        if index % IDENTITY_EVERY == 0:
            before.append(match(source))
            after.append(match(output))

    writer = Writer(spec, video, target, width, height, fps)
    done = fix_clip(lambda: frames_of(spec, video, width, height, most), writer.write, [{"track": track, "model": model}],
                    watch=watch, **options)
    writer.close()
    _report({**face_report(done, target.name, track, before, after, _sibling("media_match").FACE_SAME), "consent": granted})


def face_report(done: Mapping[str, Any], name: str, track: Sequence[Box | None], before: Sequence[float | None],
                after: Sequence[float | None], same: float) -> dict[str, Any]:
    def middle(values: Sequence[float | None]) -> float | None:
        got = [v for v in values if v is not None]
        return round(float(np.median(got)), 4) if got else None

    got = [v for v in after if v is not None]
    return {"op": "video.face_swap", "output": f"out/{name}", **done,
            "frames_without_face": sum(box is None for box in track),
            "identity": {"frames_read": len(after), "frames_with_face": len(got), "median_cosine_before": middle(before),
                         "median_cosine_after": middle(after), "worst_after": round(min(got), 4) if got else None,
                         "same_person_from": same, "frames_under_it": sum(v < same for v in got),
                         "note": "the largest face of every %d-th frame against params.face, the measure of "
                                 "video.face_match; a measure, not proof of who it is" % IDENTITY_EVERY},
            "weights": list(FACE_SETS),
            "note": "the largest face is followed; a frame with no face takes the box between its neighbours. Look at "
                    "the clip in motion before using it: the flicker measure is the only steadiness check made"}


# -- video.hand_repair -------------------------------------------------------------------------------------------------

def hand_reader(spec: Mapping[str, Any], most: int) -> Callable[[Any], list[dict[str, Any]]]:
    """A frame's hands, read and judged as ``video.hand_check`` does (the same landmarker, the same limits)."""
    import mediapipe as mp  # noqa: PLC0415

    judge = _sibling("media_match").hand_row
    vision = mp.tasks.vision
    finder = vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(_model_file(spec, "hand_landmarker.task"))),
        num_hands=most, running_mode=vision.RunningMode.IMAGE))

    def read(frame: Any) -> list[dict[str, Any]]:
        found = finder.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(frame)))
        hands, height, width = {}, frame.shape[0], frame.shape[1]
        for i, world in enumerate(found.hand_world_landmarks or []):
            side = found.handedness[i][0]
            points = [(m.x * width, m.y * height, m.z) for m in found.hand_landmarks[i]]
            xs, ys = [q[0] for q in points], [q[1] for q in points]
            row = judge([(m.x, m.y, m.z) for m in world], str(side.category_name), float(side.score))
            hands.setdefault(row["handedness"], {"side": row["handedness"], "box": (min(xs), min(ys), max(xs), max(ys)),
                                                 "points": points, "problems": row["problems"]})
        return list(hands.values())
    return read


def load_hand_model(dirs: Mapping[str, Path], size: int, prompt: str) -> Model:
    """Stable Diffusion 1.5 inpainting (CreativeML OpenRAIL-M) under HandRefiner's hand-depth control (Apache-2.0),
    guided by ``hand_depth``. Never run on this repository's own machines."""
    try:
        import diffusers  # noqa: PLC0415
        import torch  # noqa: PLC0415
        from PIL import Image  # noqa: PLC0415
    except ImportError as error:
        raise FixAbsent(f"this image does not carry {error.name}") from None
    shape = Path(tempfile.mkdtemp(prefix="hand-control-"))   # not in out/: it is no output of the call
    (shape / "config.json").write_text(json.dumps(HAND_CONTROL_CONFIG))
    control = diffusers.ControlNetModel.from_single_file(
        str(dirs[HAND_SETS[1]] / "control_sd15_inpaint_depth_hand_fp16.safetensors"), config=str(shape),
        torch_dtype=torch.float16, local_files_only=True)
    pipe = diffusers.StableDiffusionControlNetInpaintPipeline.from_pretrained(
        str(dirs[HAND_SETS[0]]), controlnet=control, variant="fp16", torch_dtype=torch.float16, safety_checker=None,
        feature_extractor=None, requires_safety_checker=False, local_files_only=True).to("cuda")

    def model(crop: Any, *, index: int, seed: int, guide: Any = None) -> Any:
        box = guide["box"]
        rect = guide["rect"]
        depth = hand_depth(guide["points"], rect, size)
        scale = size / max(rect[2] - rect[0], 1)
        mask = np.zeros((size, size), dtype=np.uint8)
        x0, y0, x1, y1 = (int(round((v - rect[k % 2]) * scale)) for k, v in enumerate(box))
        pad = int(0.15 * max(x1 - x0, y1 - y0))
        mask[max(0, y0 - pad):min(size, y1 + pad), max(0, x0 - pad):min(size, x1 + pad)] = 255
        made = pipe(prompt=prompt, image=Image.fromarray(crop), mask_image=Image.fromarray(mask),
                    control_image=Image.fromarray(np.repeat(depth[:, :, None], 3, axis=2)), height=size, width=size,
                    controlnet_conditioning_scale=HAND_STRENGTH, num_inference_steps=20,
                    generator=torch.Generator("cuda").manual_seed(seed)).images[0]
        return np.asarray(made.convert("RGB").resize((size, size)))
    return model


def with_rects(regions: Sequence[dict[str, Any]], margin: float, width: int, height: int) -> None:
    """Each guide learns the cut it will be drawn in."""
    for region in regions:
        for index, guide in region["guides"].items():
            guide["rect"] = region_rect(region["track"][index], margin, width, height)


def hand_repair(spec: Mapping[str, Any]) -> None:
    """``video.hand_repair``: the hands that fail the hand check repaired on their frames; frames that pass are not
    changed."""
    p = spec["params"]
    video, width, height, fps, most, target = _clip(spec, "repaired")
    options = _options(p, 0.4)
    read = hand_reader(spec, int(p.get("max_hands", 2)))
    seen = [read(frame) for frame in frames_of(spec, video, width, height, most)]
    regions, before = hand_plan(seen)
    small = sorted({region["side"] for region in regions for guide in region["guides"].values()
                    if max(guide["box"][2] - guide["box"][0], guide["box"][3] - guide["box"][1]) < HAND_MIN_PX})
    if not before["frames_failing"]:
        _report(hand_report(None, None, before, None, small))
        return
    with_rects(regions, options["margin"], width, height)
    model = load_hand_model(weight_dirs(HAND_SETS), options["size"], HAND_PROMPT)
    again: list[list[dict[str, Any]]] = []
    writer = Writer(spec, video, target, width, height, fps)
    done = fix_clip(lambda: frames_of(spec, video, width, height, most), writer.write,
                    [{**region, "model": model} for region in regions],
                    watch=lambda index, source, output: again.append(read(output)), **options)
    writer.close()
    _report(hand_report(done, target.name, before, hand_plan(again)[1], small))


def hand_report(done: Mapping[str, Any] | None, name: str | None, before: Mapping[str, Any],
                after: Mapping[str, Any] | None, small: Sequence[str]) -> dict[str, Any]:
    doc = {"op": "video.hand_repair", "output": None if name is None else f"out/{name}", "hand_check_before": dict(before),
           "hand_check_after": None if after is None else dict(after), "weights": list(HAND_SETS),
           "hands_under_%d_px" % HAND_MIN_PX: list(small),
           "note": "a hand is repaired on the frames where the hand check finds it implausible, or misses it between "
                   "frames that have it; a hand the landmarker never finds is not seen and not repaired. The after "
                   "reading is the same check on the written frames before the encode; a measure, not a verdict"}
    if done is None:
        doc["repaired"] = False
        doc["reason"] = "every read hand passed the hand check: nothing was changed and no clip was written"
        return doc
    return {**doc, **done, "repaired": True}


# -- video.inpaint: what a mask marks removed through the clip (LaMa, the model image.inpaint runs on a still) ----------

#: LaMa's file in the image's models folder (the one image.inpaint reads) and the side it draws.
FILL_MODEL, FILL_SIDE = "lama/lama_fp32.onnx", 512


def grow_hole(hole: Any, pixels: int) -> Any:
    """``hole`` (true is removed) grown by ``pixels`` in every direction, one pixel at a time."""
    hole = np.asarray(hole, dtype=bool)
    for _ in range(max(0, int(pixels))):
        wide = np.pad(hole, 1)
        hole = wide[1:-1, 1:-1] | wide[:-2, 1:-1] | wide[2:, 1:-1] | wide[1:-1, :-2] | wide[1:-1, 2:]
    return hole


def hole_plan(masks: Iterable[Any], frames: int, grow: int) -> dict[str, Any]:
    """One region from the mask's frames (one frame is a still, held for the whole clip): the hole's box a frame
    as the track, and each frame's grown hole kept as its own small cut. A frame with no white is not changed."""
    track: list[Box | None] = []
    guides: dict[int, dict[str, Any]] = {}
    still = None
    for index, picture in enumerate(masks):
        if index >= frames:
            break
        hole = grow_hole(np.asarray(picture)[..., 0] > 127, grow)
        ys, xs = np.flatnonzero(hole.any(1)), np.flatnonzero(hole.any(0))
        if not len(ys):
            track.append(None)
            continue
        box = (int(xs[0]), int(ys[0]), int(xs[-1]) + 1, int(ys[-1]) + 1)
        track.append(tuple(float(v) for v in box))
        guides[index] = {"box": box, "hole": hole[box[1]:box[3], box[0]:box[2]].copy()}
        still = index if index == 0 else still
    if len(track) == 1 and frames > 1 and still == 0:
        track = track * frames
        guides = {index: guides[0] for index in range(frames)}
    held = len(track) == frames and frames > 1 and len({id(guide) for guide in guides.values()}) == 1
    track += [None] * (frames - len(track))
    return {"track": track, "guides": guides, "only": set(guides), "still": held}


def hole_in(guide: Mapping[str, Any], rect: Rect) -> Any:
    """The frame's grown hole inside ``rect``, as 0 and 1 at the cut's own size."""
    x0, y0, x1, y1 = rect
    bx0, by0, bx1, by1 = guide["box"]
    inside = np.zeros((y1 - y0, x1 - x0), dtype=np.float32)
    ax0, ay0, ax1, ay1 = max(x0, bx0), max(y0, by0), min(x1, bx1), min(y1, by1)
    if ax1 > ax0 and ay1 > ay0:
        inside[ay0 - y0:ay1 - y0, ax0 - x0:ax1 - x0] = guide["hole"][ay0 - by0:ay1 - by0, ax0 - bx0:ax1 - bx0]
    return inside


def load_fill_model(spec: Mapping[str, Any], size: int) -> Model:
    """LaMa on a ``size`` square: the crop with its hole filled, every pixel outside the hole the crop's own."""
    path = _model_file(spec, FILL_MODEL)
    try:
        import onnxruntime  # noqa: PLC0415
    except ImportError:
        raise FixAbsent("this image does not carry onnxruntime") from None
    net = onnxruntime.InferenceSession(str(path), providers=["CPUExecutionProvider"])
    names = {entry.name: entry for entry in net.get_inputs()}
    mask_name = next(n for n in names if "mask" in n.lower())
    image_name = next(n for n in names if n != mask_name)

    def fill(crop: Any, *, index: int, seed: int, guide: Any) -> Any:
        hole = resize(hole_in(guide, guide["rect"])[:, :, None], size, size)[:, :, 0] > 0.01
        made = net.run(None, {image_name: crop.astype(np.float32).transpose(2, 0, 1)[None] / 255.0,
                              mask_name: hole.astype(np.float32)[None, None]})[0][0].transpose(1, 2, 0)
        made = made * 255.0 if float(made.max()) <= 1.5 else made
        return np.where(hole[:, :, None], np.clip(np.rint(made), 0, 255), crop).astype(np.uint8)
    return fill


def inpaint(spec: Mapping[str, Any]) -> None:
    """``video.inpaint``: what the mask marks removed on every frame that has it, the fill steadied over time and put
    back inside the hole only."""
    p = spec["params"]
    video, width, height, fps, most, target = _clip(spec, "removed")
    if probe(spec, p["mask"])[:2] != (width, height):
        raise FixRefusal(f"params.mask is not the video's size ({width}x{height}): white marks what to remove on each frame")
    options = {**_options(p, 0.5), "size": FILL_SIDE}
    count = sum(1 for _ in frames_of(spec, video, width, height, most))
    region = hole_plan(frames_of(spec, p["mask"], width, height, most), count, int(p.get("grow", 4)))
    if not region["guides"]:
        raise FixRefusal("the mask is empty: white marks what to remove")
    followed = follow(region["track"])                   # the cuts fix_clip will make, so the hole sits where the model sees it
    region["guides"] = {index: {**guide, "rect": region_rect(followed[index], options["margin"], width, height)}
                        for index, guide in region["guides"].items()}
    region["model"] = load_fill_model(spec, options["size"])
    region["matte"] = lambda index, rect: hole_in(region["guides"][index], rect)
    outside = [0]

    def watch(index: int, source: Any, output: Any) -> None:
        changed = np.abs(output.astype(np.int16) - source.astype(np.int16)).max(2)
        guide = region["guides"].get(index)
        if guide is not None:
            x0, y0, x1, y1 = guide["box"]
            changed[y0:y1, x0:x1][guide["hole"]] = 0
        outside[0] = max(outside[0], int(changed.max()))

    writer = Writer(spec, video, target, width, height, fps)
    done = fix_clip(lambda: frames_of(spec, video, width, height, most), writer.write, [region], watch=watch, **options)
    writer.close()
    widest = max(max(g["box"][2] - g["box"][0], g["box"][3] - g["box"][1]) for g in region["guides"].values())
    _report({"op": "video.inpaint", "output": f"out/{target.name}", **done, "model": "LaMa (lama_fp32.onnx)",
             "mask": "one still held for the clip" if region["still"] else "a frame of the mask for each frame of the clip", "grow": int(p.get("grow", 4)),
             "hole_px_max": int(widest), "outside_hole_max_abs_diff": outside[0],
             "note": "the fill is invented a frame at a time and steadied by averaging what neighbouring frames drew "
                     "for the same pixel of the picture, not by optical flow: a hole over moving or parallax background can swim, so read "
                     "flicker and look at the clip in motion. outside_hole_max_abs_diff is read on the frames before "
                     "the encode; 0 means every pixel outside the grown hole is the source's"})


# -- video.remove_background -------------------------------------------------------------------------------------------

#: The rembg models video.remove_background offers, the ones image.remove_background offers on a still.
MATTE_MODELS = ("birefnet-general", "birefnet-general-lite", "isnet-general-use", "u2net")


def load_matte_model(spec: Mapping[str, Any], model: str) -> Callable[[Any], Any]:
    """rembg's ``model`` from the image's models folder: a frame in, its matte out (8-bit, white is the subject)."""
    import os  # noqa: PLC0415

    home = Path(str(spec["models"])) / "rembg"
    if not home.is_dir():
        raise FixAbsent("this image does not carry the rembg models")
    os.environ["U2NET_HOME"] = str(home)
    try:
        import onnxruntime as ort  # noqa: PLC0415
        from PIL import Image  # noqa: PLC0415
        from rembg import new_session, remove  # noqa: PLC0415
    except ImportError:
        raise FixAbsent("this image does not carry rembg") from None
    opts = ort.SessionOptions()
    opts.enable_cpu_mem_arena = False            # as image.remove_background: BiRefNet at 1024 px fits only without the arena
    opts.enable_mem_pattern = False
    session = new_session(model, sess_opts=opts, providers=["CPUExecutionProvider"])

    def matte(frame: Any) -> Any:
        return np.asarray(remove(Image.fromarray(frame), session=session, only_mask=True, post_process_mask=True),
                          dtype=np.uint8)
    return matte


def steady_mattes(mattes: Iterable[Any], window: int) -> Iterator[tuple[Any, Any]]:
    """Each raw matte with its steadied form, in order: the median of the ``window`` mattes centred on it (fewer at
    the clip's ends). A median keeps an edge that holds still and drops one that blinks for under half the window."""
    half, held, emitted = max(0, (window - 1) // 2), [], 0
    for index, matte in enumerate(mattes):
        held.append(matte)
        if index - emitted >= half:                     # the frame to emit now has its later neighbours
            lo = max(0, emitted - (index - len(held) + 1) - half)
            k = emitted - (index - len(held) + 1)
            yield held[k], np.median(np.stack(held[lo:k + half + 1]), axis=0).astype(np.uint8)
            emitted += 1
            if k - half > 0:
                del held[0]
    first = emitted - (index + 1 - len(held)) if held else 0
    for k in range(first, len(held)):
        yield held[k], np.median(np.stack(held[max(0, k - half):]), axis=0).astype(np.uint8)


class MatteFlicker:
    """How much the matte changes between neighbouring frames, drawn a frame at a time and steadied."""

    def __init__(self) -> None:
        self.before: tuple[Any, Any] | None = None
        self.sums, self.pairs = np.zeros(2), 0

    def add(self, raw: Any, out: Any) -> None:
        if self.before is not None:
            pr, po = self.before
            self.sums += (np.abs(raw.astype(np.int16) - pr).mean(), np.abs(out.astype(np.int16) - po).mean())
            self.pairs += 1
        self.before = (raw, out)

    def report(self) -> dict[str, Any]:
        if not self.pairs:
            return {"frame_pairs": 0, "steady": None, "note": "the matte never changed between frames"}
        raw, out = (float(v) / self.pairs for v in self.sums)
        return {"frame_pairs": self.pairs, "change_per_frame_matte": round(raw, 4), "change_output": round(out, 4),
                "steady": bool(out <= raw + FLICKER_LEVELS),
                "note": "mean absolute change of the matte between neighbouring frames over the whole picture, in "
                        "8-bit levels; a subject that moves changes it too, so compare the two: steady means the output "
                        "changes no more than the matte drawn a frame at a time (within one level)"}


def remove_background(spec: Mapping[str, Any]) -> None:
    """``video.remove_background``: rembg's matte on every frame, steadied over neighbouring frames by a per-pixel
    median, written as a grey matte clip and the subject over a flat colour."""
    p = spec["params"]
    video, width, height, fps, most, target = _clip(spec, "matte")
    model = str(p.get("model", MATTE_MODELS[0]))
    if model not in MATTE_MODELS:
        raise FixRefusal(f"params.model is one of {', '.join(MATTE_MODELS)}")
    window = int(p.get("steady_frames", 3))
    colour = np.array(p.get("background") or (0, 177, 64), dtype=np.float32)
    matte_of = load_matte_model(spec, model)
    frames: list[Any] = []                                # only window//2 + 1 frames are kept at once

    def raw_mattes() -> Iterator[Any]:
        for frame in frames_of(spec, video, width, height, most):
            frames.append(frame)
            yield matte_of(frame)

    mattes = Writer(spec, video, target, width, height, fps)
    over = Writer(spec, video, target.with_name("cutout" + target.suffix), width, height, fps)
    flicker, count = MatteFlicker(), 0
    for raw, out in steady_mattes(raw_mattes(), window):
        frame = frames.pop(0)
        flicker.add(raw, out)
        mattes.write(np.repeat(out[:, :, None], 3, axis=2))
        a = out[:, :, None].astype(np.float32) / 255.0
        over.write(np.rint(frame * a + colour * (1 - a)))
        count += 1
    mattes.close()
    over.close()
    if not count:
        raise FixFailure("the video has no frames")
    _report({"op": "video.remove_background", "output": f"out/{target.name}", "cutout": f"out/cutout{target.suffix}",
             "frames": count, "model": model, "steady_frames": window, "flicker": flicker.report(),
             "background": [int(v) for v in colour],
             "note": "the matte is drawn a frame at a time by the still model and steadied by a per-pixel median over "
                     "neighbouring frames, not by a temporal matting model: fine hair can still shimmer and a fast "
                     "edge is held back up to steady_frames//2 frames; read flicker and watch the clip. For a clip "
                     "that keeps its alpha, give this matte and the source to video.alpha"})


OPS = {"face_swap": face_swap, "hand_repair": hand_repair, "inpaint": inpaint, "remove_background": remove_background}


def run(verb: str, spec: Mapping[str, Any]) -> None:
    OUT.mkdir(exist_ok=True)
    try:
        OPS[verb](spec)
    except FixFailure:
        raise
    except Exception as error:  # noqa: BLE001 - whatever a model or a decoder raises is the call's plain reason
        raise FixFailure(f"it stopped: {type(error).__name__}: {str(error)[:300]}") from None


def main(argv: list[str]) -> int:
    """``video_region_fix.py <verb> <spec json>`` in the ML set's interpreter, as ``ops_tools`` starts it."""
    if len(argv) != 3 or argv[1] not in OPS:
        print(f"usage: video_region_fix.py {'|'.join(OPS)} <spec json>", file=sys.stderr)
        return 2
    spec = json.loads(argv[2])
    tools = spec.get("tools") or {}
    try:
        run(argv[1], {"params": spec.get("params") or {}, "ffmpeg": tools.get("ffmpeg"), "ffprobe": tools.get("ffprobe"),
                      "models": tools.get("models"), "codec": spec.get("codec")})
    except FixFailure as failure:
        print(f"TOOL_FAILED {failure}", file=sys.stderr, flush=True)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
