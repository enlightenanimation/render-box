"""``image.hatch``, ``image.boil`` and ``image.datamosh``: three looks worked on frames by code. Hatching turns tone
into ink lines (a darker tone widens the lines, then adds a second, third and fourth direction). Boil redraws a line
drawing through a few wobbled tracings held on twos, the hand-drawn shimmer. Datamosh drags the pixels of one held
frame by the block motion of the frames that follow it, which is what a player shows when the key frame at a cut is
lost. All three are our own numpy code with Pillow for reading and writing; none uses a model."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping

OUT = Path("out")
FRAMES_MAX = 120
MAX_PIXELS = 8_300_000
#: Rec. 709 weights for red, green and blue.
LUMA = (0.2126, 0.7152, 0.0722)
#: What each hatch layer adds to params.angle, in degrees: the first line, its cross, then the two diagonals between.
ANGLES = (0.0, 90.0, 45.0, 135.0)


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """The call cannot be run as asked."""


class Failure(Exception):
    """An input gave no answer worth using."""


def _tools() -> tuple[Any, Any]:
    try:
        import numpy as np
        from PIL import Image
    except ImportError:
        raise Absent("this image lacks numpy or Pillow") from None
    return np, Image


def _only(params: Mapping[str, Any], allowed: set[str]) -> None:
    unknown = set(params) - allowed
    if unknown:
        raise Refusal(f"params.{sorted(unknown)[0]} is not one of this op's")


def _read(params: Mapping[str, Any], least: int) -> list[Any]:
    """The call's frames as RGBA arrays of one size."""
    np, Image = _tools()
    names = list(params.get("frames") or [])
    if not least <= len(names) <= FRAMES_MAX:
        raise Refusal(f"params.frames lists {least} to {FRAMES_MAX} pictures")
    frames: list[Any] = []
    for name in names:
        try:
            with Image.open(str(name)) as opened:
                frames.append(np.asarray(opened.convert("RGBA")))
        except (OSError, ValueError):
            raise Failure(f"{name} is not a picture") from None
        if frames[-1].shape != frames[0].shape:
            raise Failure(f"{name} is {frames[-1].shape[1]} x {frames[-1].shape[0]} and {names[0]} is "
                          f"{frames[0].shape[1]} x {frames[0].shape[0]}: the frames are not one size")
    if frames[0].shape[0] * frames[0].shape[1] > MAX_PIXELS:
        raise Failure(f"a frame is over {MAX_PIXELS} pixels: make it smaller first")
    return frames


def _write(frames: list[Any], stem: str, report: dict[str, Any]) -> None:
    _, Image = _tools()
    folder = OUT / "frames"
    folder.mkdir(parents=True, exist_ok=True)
    for number, frame in enumerate(frames, 1):
        Image.fromarray(frame).save(folder / f"{number:04d}.png")
    report.update(frames=len(frames), width=int(frames[0].shape[1]), height=int(frames[0].shape[0]),
                  files="out/frames/0001.png and on")
    (OUT / f"{stem}.json").write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")


def _rgb(text: str) -> tuple[int, int, int]:
    return int(text[1:3], 16), int(text[3:5], 16), int(text[5:7], 16)


# -- hatch -------------------------------------------------------------------------------------------------------------

def hatch_mask(np: Any, darkness: Any, spacing: int, layers: int, angle: float, weight: float) -> Any:
    """Where ink falls. Layer k draws parallel lines ``spacing`` px apart at ``angle + ANGLES[k]``; a line's width is
    the share of the spacing the tone asks for: nothing until the tone passes k of ``layers`` equal steps, then
    growing to ``weight`` of the spacing over the next step. The pattern is fixed to the pixel grid."""
    height, width = darkness.shape
    yy, xx = np.mgrid[0:height, 0:width].astype(np.float64)
    ink = np.zeros((height, width), dtype=bool)
    for layer in range(layers):
        theta = np.deg2rad(angle + ANGLES[layer])
        phase = ((yy * np.cos(theta) - xx * np.sin(theta)) / spacing) % 1.0
        ink |= phase + 0.5 / spacing < np.clip(darkness * layers - layer, 0.0, 1.0) * weight   # the pixel's centre
    return ink


def hatch(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/frames/0001.png`` and on, and ``out/hatch.json``, for ``params.frames``."""
    np, _ = _tools()
    _only(params, {"frames", "spacing", "layers", "angle", "weight", "colours"})
    spacing, layers = int(params.get("spacing", 6)), int(params.get("layers", 3))
    angle, weight = float(params.get("angle", 45.0)), float(params.get("weight", 0.6))
    if not 1 <= layers <= len(ANGLES):
        raise Refusal(f"params.layers is 1 to {len(ANGLES)}")
    ink, paper = (_rgb(c) for c in (params.get("colours") or ["#000000", "#ffffff"]))
    done, shares = [], []
    for frame in _read(params, 1):
        darkness = 1.0 - (frame[:, :, :3].astype(np.float64) @ np.array(LUMA)) / 255.0
        mask = hatch_mask(np, darkness, spacing, layers, angle, weight)
        drawn = np.where(mask[:, :, None], np.array(ink, dtype=np.uint8), np.array(paper, dtype=np.uint8))
        done.append(np.dstack([drawn, frame[:, :, 3]]).astype(np.uint8))
        shares.append(round(float(mask.mean()), 4))
    _write(done, "hatch", {"op": "image.hatch", "spacing": spacing, "layers": layers, "weight": weight,
                           "angles": [angle + ANGLES[k] for k in range(layers)], "ink_share": shares,
                           "steady_across_frames": True,
                           "basis": "tone read as stored luma; lines are straight and do not follow the form"})
    return {"frames": len(done), "layers": layers, "ink_share": shares[0]}


# -- boil --------------------------------------------------------------------------------------------------------------

def boil_tracing(frame: int, hold: int, tracings: int) -> int:
    """Which tracing frame ``frame`` (from 0) shows: each held ``hold`` frames, ``tracings`` of them in a cycle."""
    return (frame // hold) % tracings


def boil_field(np: Any, Image: Any, shape: tuple[int, int], scale: int, strength: float, seed: int, tracing: int) -> tuple[Any, Any]:
    """One tracing's wobble: how far each pixel is read from, in x and in y, never more than ``strength`` px."""
    height, width = shape
    rng = np.random.default_rng([seed, tracing])
    cubic = getattr(Image, "Resampling", Image).BICUBIC
    fields = []
    for _ in range(2):
        coarse = rng.standard_normal((height // scale + 3, width // scale + 3)).astype(np.float32)
        fine = np.asarray(Image.fromarray(coarse).resize((width, height), cubic))
        fields.append(fine / (float(np.abs(fine).max()) or 1.0) * strength)
    return fields[0], fields[1]


def warp(np: Any, frame: Any, dx: Any, dy: Any) -> Any:
    """``frame`` read at each pixel's place plus (dx, dy), between pixels by straight-line mixing."""
    height, width = frame.shape[:2]
    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
    sx, sy = np.clip(xx + dx, 0, width - 1), np.clip(yy + dy, 0, height - 1)
    x0, y0 = np.floor(sx).astype(int), np.floor(sy).astype(int)
    x1, y1 = np.minimum(x0 + 1, width - 1), np.minimum(y0 + 1, height - 1)
    fx, fy = (sx - x0)[:, :, None], (sy - y0)[:, :, None]
    source = frame.astype(np.float32)
    top = source[y0, x0] * (1 - fx) + source[y0, x1] * fx
    bottom = source[y1, x0] * (1 - fx) + source[y1, x1] * fx
    return np.clip(np.rint(top * (1 - fy) + bottom * fy), 0, 255).astype(np.uint8)


def boil(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/frames/0001.png`` and on, and ``out/boil.json``, for ``params.frames``."""
    np, Image = _tools()
    _only(params, {"frames", "strength", "hold", "tracings", "scale", "count", "seed"})
    strength, hold = float(params.get("strength", 1.5)), int(params.get("hold", 2))
    tracings, scale, seed = int(params.get("tracings", 3)), int(params.get("scale", 24)), int(params.get("seed", 0))
    frames = _read(params, 1)
    if "count" in params and len(frames) > 1:
        raise Refusal("params.count is how many frames one held drawing becomes: with more than one frame each "
                      "frame gets its own")
    if len(frames) == 1:
        frames = frames * int(params.get("count", hold * tracings))
    if len(frames) > FRAMES_MAX:
        raise Refusal(f"params.count is at most {FRAMES_MAX}")
    fields = {t: boil_field(np, Image, frames[0].shape[:2], scale, strength, seed, t) for t in range(tracings)}
    shown = [boil_tracing(number, hold, tracings) for number in range(len(frames))]
    done = [warp(np, frame, *fields[tracing]) for frame, tracing in zip(frames, shown)]
    _write(done, "boil", {"op": "image.boil", "strength_px": strength, "hold": hold, "tracings": tracings,
                          "scale_px": scale, "seed": seed, "tracing_of_frame": shown})
    return {"frames": len(done), "tracings": tracings, "hold": hold}


# -- datamosh ----------------------------------------------------------------------------------------------------------

def block_motion(np: Any, before: Any, after: Any, block: int, search: int) -> tuple[Any, Any]:
    """For each ``block`` px square of ``after`` (a grey picture), how far away in ``before`` its best match lies
    (rows, columns), looking ``search`` px each way and counting the summed absolute difference. A tie goes to the
    shorter move, so a still area does not drift."""
    height, width = after.shape
    tall, wide = -(-height // block) * block, -(-width // block) * block
    now = np.pad(after, ((0, tall - height), (0, wide - width)), mode="edge")
    then = np.pad(before, ((search, tall - height + search), (search, wide - width + search)), mode="edge")
    best = np.full((tall // block, wide // block), np.inf, dtype=np.float32)
    rows, columns = np.zeros(best.shape, dtype=int), np.zeros(best.shape, dtype=int)
    moves = sorted(((dy, dx) for dy in range(-search, search + 1) for dx in range(-search, search + 1)),
                   key=lambda move: (abs(move[0]) + abs(move[1]), move))
    for dy, dx in moves:
        there = then[search + dy:search + dy + tall, search + dx:search + dx + wide]
        cost = np.abs(now - there).reshape(tall // block, block, wide // block, block).sum(axis=(1, 3))
        better = cost < best
        best[better], rows[better], columns[better] = cost[better], dy, dx
    return rows, columns


def drag(np: Any, held: Any, rows: Any, columns: Any, block: int) -> Any:
    """``held`` with every block fetched from where its motion points: the pixels stay, the movement is borrowed."""
    height, width = held.shape[:2]
    yy, xx = np.mgrid[0:height, 0:width]
    sy = np.clip(yy + np.repeat(np.repeat(rows, block, axis=0), block, axis=1)[:height, :width], 0, height - 1)
    sx = np.clip(xx + np.repeat(np.repeat(columns, block, axis=0), block, axis=1)[:height, :width], 0, width - 1)
    return held[sy, sx]


def mosh(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/frames/0001.png`` and on, and ``out/datamosh.json``, for ``params.frames``."""
    np, _ = _tools()
    _only(params, {"frames", "hold", "length", "block", "search"})
    frames = _read(params, 3)
    hold, block, search = int(params.get("hold", 1)), int(params.get("block", 16)), int(params.get("search", 8))
    if not 1 <= hold <= len(frames) - 2:
        raise Refusal("params.hold names the last clean frame, counted from 1: at least two frames follow it")
    length = min(int(params.get("length", len(frames))), len(frames) - hold)
    grey = [frame[:, :, :3].astype(np.float32) @ np.array(LUMA, dtype=np.float32) for frame in frames]
    done, moved = list(frames[:hold]), []
    for index in range(hold, len(frames)):
        if index >= hold + length:
            done.append(frames[index])                       # the effect is over: the clean frames return
        elif index == hold:
            done.append(done[-1])                            # the cut: its key frame is gone, the held frame stays
            moved.append(0.0)
        else:
            rows, columns = block_motion(np, grey[index - 1], grey[index], block, search)
            done.append(drag(np, done[-1], rows, columns, block))
            moved.append(round(float(np.hypot(rows, columns).mean()), 3))
    _write(done, "datamosh", {"op": "image.datamosh", "hold": hold, "moshed": [hold + 1, hold + length], "block": block,
                              "search": search, "mean_move_px": moved,
                              "basis": "block motion found by search on the frames; no bitstream is edited"})
    return {"frames": len(done), "moshed": length, "block": block}
