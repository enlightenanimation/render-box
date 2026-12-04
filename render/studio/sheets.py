"""Evidence sheets: a film's frames laid out as pictures a model can judge, each with a JSON sidecar it can cite.

A model votes on what it is shown, so every sheet names exactly which frames it shows. Each PNG has a sidecar
(``studio.sheet.v1``) giving every tile's frame number, timecode and pixel box, and a ``text`` line per tile that is
interleaved with the picture in the ballot, so a voter's cite ("f218 looks flat") can be checked against the film.
Every tile has ``HH:MM:SS:FF f<n>`` burned into its lower left corner for the same reason. Every box in a sidecar
is ``[x0, y0, x1, y1]`` in the PNG's pixels, end exclusive, so ``x1 - x0`` is its width.

Kinds (``sheets <kind> spec.json``, written under ``out/``):

- ``contact``: 12 to 16 frames (the first, every cut, the motion peaks, then evenly spread) in a grid.
- ``side-by-side``: two films at matched timecodes, one row per frame, each tile naming its film.
- ``cut-strip``: cut-2, cut-1, a red divider, cut, cut+1; one strip per cut, ``cut_strip_f<cut>.png``.
- ``onion-skin``: several frames laid over each other, the latest strongest, to show spacing.
- ``crop``: boxes cut from frames and enlarged without smoothing, to show detail.
- ``guides``: horizon and vanishing lines (projected from ``camera.json`` by the agent) over a matte or a frame.
- ``metric-plot``: per-frame numbers as lines against their limits.
- ``shot-lengths``: one bar per shot from the cut list.
- ``scopes``: a log luma waveform and an RGB histogram of one frame.

Pictures are made with Pillow and ``draw``; frames are read through ``media.read_frames``.
"""
from __future__ import annotations

import json
import math
import sys
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any, NamedTuple

import numpy as np
from PIL import Image, ImageDraw

from . import draw, media, timeline
from .canon import sha256_bytes

SHEET_SCHEMA = "studio.sheet.v1"
IN_SCHEMA = "studio.sheets_in.v1"
USAGE = ("usage: studio_main.py sheets <kind> <spec.json>   (writes out/<kind>.png with a .json sidecar)\n"
         "kinds: contact, side-by-side, cut-strip, onion-skin, crop, guides, metric-plot, shot-lengths, scopes")
MIN_TILES, MAX_TILES = 12, 16
#: A strip per cut, two files each: 30 strips stay under sandbox.run's 64 outputs.
MAX_STRIPS = 30
GAP = 4
LABEL_SIZE = 14
DIVIDER_W = 6
#: Rec. 709 luma weights: the luma every scope and picture check reads.
LUMA = (0.2126, 0.7152, 0.0722)
HORIZON = (60, 220, 255)
VANISHING = (255, 210, 60)
SERIES = ((120, 200, 255), (255, 170, 120), (170, 255, 150), (230, 150, 255))
EMPTY = (48, 48, 54)
#: Luma levels the waveform marks with a numbered grey line.
GRATICULE = (0, 64, 128, 192, 255)
#: Seconds between numbered ticks on a metric plot: the shortest step whose labels do not touch.
TICK_STEPS_S = (1, 2, 5, 10, 30, 60)
#: A frame: its number in the film and its RGB pixels (uint8, height x width x 3).
Frame = tuple[int, np.ndarray]


class SheetError(ValueError):
    """A sheet that cannot be made as asked; the message says what to change."""


class Sheet(NamedTuple):
    """A picture and its sidecar (``studio.sheet.v1`` before ``save`` adds the PNG's name and digest); ``name`` is
    the file stem when the sheet's content names it, as a cut strip is named by its cut."""

    image: Image.Image
    sidecar: dict[str, Any]
    name: str | None = None


# -- tiles -----------------------------------------------------------------------------------------------------------

def _fit(rgb: np.ndarray, width: int) -> Image.Image:
    """A frame scaled to ``width`` pixels wide with its aspect kept."""
    image = Image.fromarray(np.asarray(rgb, dtype=np.uint8), "RGB")
    height = max(1, round(image.height * width / image.width))
    return image if image.size == (width, height) else image.resize((width, height), Image.Resampling.LANCZOS)


def _text_size(pen: ImageDraw.ImageDraw, text: str, size: int = LABEL_SIZE) -> tuple[int, int]:
    """The width and height ``text`` takes in the sheets' font."""
    left, top, right, bottom = pen.textbbox((0, 0), text, font=draw.font(size))
    return right - left, bottom


def _burn_lines(canvas: Image.Image, box: draw.Box, lines: Sequence[str]) -> None:
    """Write ``lines`` stacked in the lower left of a tile, the last line lowest."""
    pen = ImageDraw.Draw(canvas)
    y = box[3]
    for line in reversed(lines):
        y -= _text_size(pen, line)[1] + 7
        draw.label_box(pen, (box[0] + 4, y), line, size=LABEL_SIZE)


def _burn_timecode(canvas: Image.Image, box: draw.Box, frame: int, fps: float, label: str | None = None) -> str:
    """Write ``HH:MM:SS:FF f<n>`` (after ``label`` when given, so the tile names its film) in the lower left of a
    tile and return the timecode."""
    code = draw.timecode(frame / fps, fps, hours=True)
    _burn_lines(canvas, box, [f"{label}  {code}" if label else code])
    return code


def _tile(index: int, frame: int | None, code: str, box: draw.Box, label: str | None = None) -> dict[str, Any]:
    """One sidecar tile entry."""
    entry: dict[str, Any] = {"index": index, "frame": frame, "timecode": code, "box": list(box)}
    if label is not None:
        entry["label"] = label
    return entry


def _text(tiles: Sequence[Mapping[str, Any]]) -> list[str]:
    """The ballot lines for a sheet's tiles: one per tile, in reading order."""
    return [f"tile {t['index'] + 1}: {t['timecode']}" + (f" ({t['label']})" if "label" in t else "") for t in tiles]


def _sidecar(kind: str, image: Image.Image, fps: float | None, tiles: Sequence[Mapping[str, Any]],
             **extra: Any) -> dict[str, Any]:
    """A ``studio.sheet.v1`` sidecar."""
    return {"schema": SHEET_SCHEMA, "kind": kind, "width": image.width, "height": image.height, "fps": fps,
            "tiles": [dict(t) for t in tiles], "text": _text(tiles), **extra}


def _grid(frames: Sequence[Frame], fps: float, columns: int, tile_w: int, kind: str,
          labels: Sequence[str | None] | None = None, *, fit: bool = True, burn_labels: bool = False) -> Sheet:
    """Frames in a grid of ``columns`` cells ``tile_w`` wide, each with its timecode (and, with ``burn_labels``,
    its label) burned in. Without ``fit`` the pixels are pasted as they are, never rescaled."""
    if not frames:
        raise SheetError(f"a {kind} sheet needs at least one frame")
    pictures = [_fit(rgb, tile_w) if fit else Image.fromarray(np.asarray(rgb, np.uint8), "RGB") for _, rgb in frames]
    tile_h = max(p.height for p in pictures)
    rows = math.ceil(len(pictures) / columns)
    canvas = Image.new("RGB", (columns * (tile_w + GAP) + GAP, rows * (tile_h + GAP) + GAP), draw.PAPER)
    tiles = []
    for i, ((number, _), picture) in enumerate(zip(frames, pictures)):
        x, y = GAP + (i % columns) * (tile_w + GAP), GAP + (i // columns) * (tile_h + GAP)
        canvas.paste(picture, (x, y))
        box = (x, y, x + picture.width, y + picture.height)
        label = labels[i] if labels else None
        code = _burn_timecode(canvas, box, number, fps, label if burn_labels else None)
        tiles.append(_tile(i, number, code, box, label))
    return Sheet(canvas, _sidecar(kind, canvas, fps, tiles))


# -- choosing frames -------------------------------------------------------------------------------------------------

def _peaks(motion: Sequence[float], count: int) -> list[int]:
    """The ``count`` highest local maxima of a per-frame motion series, as frame numbers."""
    m = np.asarray(motion, dtype=np.float64)
    if len(m) < 3 or count <= 0:
        return []
    inner = np.flatnonzero((m[1:-1] > m[:-2]) & (m[1:-1] >= m[2:])) + 1
    return sorted(int(f) for f in inner[np.argsort(-m[inner], kind="stable")][:count])


def _evenly(items: Sequence[int], count: int) -> list[int]:
    """At most ``count`` items spread evenly across ``items``."""
    if len(items) <= count:
        return list(items)
    return [items[round(i * (len(items) - 1) / (count - 1))] for i in range(count)] if count > 1 else [items[0]]


def pick_frames(total_frames: int, cuts: Sequence[int] = (), motion: Sequence[float] | None = None,
                count: int = MIN_TILES) -> list[int]:
    """The frames a contact sheet shows: the first frame of every shot (at most half the sheet), the motion peaks
    (at most a quarter), then frames spread evenly until ``count`` (12 to 16) are chosen; sorted, never repeated."""
    if not MIN_TILES <= count <= MAX_TILES:
        raise SheetError(f"a contact sheet shows {MIN_TILES} to {MAX_TILES} frames")
    count = min(count, total_frames)
    chosen = set(_evenly(sorted({0, *(c for c in cuts if 0 <= c < total_frames)}), count // 2))
    chosen |= {f for f in _peaks(() if motion is None else motion, count // 4) if f < total_frames}
    spread = count
    while len(chosen) < count:  # ends by spread == total_frames, where every frame is a candidate
        spare = [f for f in (int((i + 0.5) * total_frames / spread) for i in range(spread)) if f not in chosen]
        spare.sort(key=lambda f: -min((abs(f - c) for c in chosen), default=total_frames))  # widest gap first
        chosen.update(spare[:count - len(chosen)])
        spread += 1
    return sorted(chosen)


# -- the sheets ------------------------------------------------------------------------------------------------------

def contact_sheet(frames: Sequence[Frame], fps: float, columns: int = 4, tile_w: int = 384) -> Sheet:
    """Up to 16 frames in a grid, each with ``HH:MM:SS:FF f<n>`` burned lower left (pick them with
    ``pick_frames``)."""
    if len(frames) > MAX_TILES:
        raise SheetError(f"a contact sheet shows at most {MAX_TILES} frames; make another sheet for the rest")
    return _grid(frames, fps, columns, tile_w, "contact")


def side_by_side(left: Sequence[Frame], right: Sequence[Frame], fps: float, labels: tuple[str, str] = ("A", "B"),
                 tile_w: int = 512) -> Sheet:
    """Two films at matched timecodes: row ``k`` shows frame ``k`` of each, left then right, so a voter compares
    like with like. Each tile has its film's label burned in beside the timecode. Frames must pair by number."""
    if [n for n, _ in left] != [n for n, _ in right]:
        raise SheetError("side by side pairs frames at the same timecodes: give both films the same frame numbers")
    pairs = [frame for row in zip(left, right) for frame in row]
    names = [labels[i % 2] for i in range(len(pairs))]
    sheet = _grid(pairs, fps, 2, tile_w, "side_by_side", names, burn_labels=True)
    return Sheet(sheet.image, {**sheet.sidecar, "labels": list(labels)})


def _empty_tile(canvas: Image.Image, box: draw.Box, why: str) -> None:
    """A grey tile reading "no frame" and ``why``, for a strip slot that falls outside the film."""
    pen = ImageDraw.Draw(canvas)
    pen.rectangle((box[0], box[1], box[2] - 1, box[3] - 1), fill=EMPTY)
    text = f"no frame: {why}"
    w, h = _text_size(pen, text)
    draw.label_box(pen, ((box[0] + box[2] - w) // 2, (box[1] + box[3] - h) // 2), text, size=LABEL_SIZE,
                   background=None)


def cut_strip(frames: Mapping[int, np.ndarray], cut: int, fps: float, total_frames: int, tile_w: int = 320) -> Sheet:
    """Frames cut-2, cut-1, a red divider, cut and cut+1 in one row: how the cut reads in motion. ``frames`` maps
    each of those frame numbers inside the film (``0 .. total_frames - 1``) to its pixels; a slot before the start
    or past the end is a grey "no frame" tile, so the divider always sits between the second and third tile. The
    sidecar's ``divider`` is the red band's columns."""
    if not 0 <= cut < total_frames:
        raise SheetError(f"cut {cut} is not a frame of the {total_frames}-frame film")
    numbers = [cut - 2, cut - 1, cut, cut + 1]
    inside = [n for n in numbers if 0 <= n < total_frames]
    missing = [n for n in inside if n not in frames]
    if missing:
        raise SheetError(f"a cut strip at frame {cut} needs frames {inside} (missing {missing})")
    pictures = {n: _fit(frames[n], tile_w) for n in inside}
    tile_h = max(p.height for p in pictures.values())
    canvas = Image.new("RGB", (4 * tile_w + 5 * GAP + DIVIDER_W, tile_h + 2 * GAP), draw.PAPER)
    tiles, x = [], GAP
    for i, number in enumerate(numbers):
        if i == 2:
            divider = (x, x + DIVIDER_W)
            ImageDraw.Draw(canvas).rectangle((x, 0, divider[1] - 1, canvas.height - 1), fill=draw.CUT)
            x += DIVIDER_W + GAP
        side = "after the cut" if number >= cut else "before the cut"
        if number in pictures:
            canvas.paste(pictures[number], (x, GAP))
            box = (x, GAP, x + tile_w, GAP + pictures[number].height)
            tiles.append(_tile(i, number, _burn_timecode(canvas, box, number, fps), box, side))
        else:
            box, why = (x, GAP, x + tile_w, GAP + tile_h), "before the film starts" if number < 0 else "past the end"
            _empty_tile(canvas, box, why)
            tiles.append(_tile(i, None, "no frame", box, why))
        x += tile_w + GAP
    return Sheet(canvas, _sidecar("cut_strip", canvas, fps, tiles, cut=cut, divider=list(divider)),
                 f"cut_strip_f{cut:05d}")


def _legend(pen: ImageDraw.ImageDraw, entries: Sequence[str], width: int) -> list[str]:
    """``entries`` joined by `` · `` into as few lines as fit ``width`` pixels."""
    lines: list[str] = []
    for entry in entries:
        joined = f"{lines[-1]} · {entry}" if lines else entry
        if lines and _text_size(pen, joined)[0] <= width:
            lines[-1] = joined
        else:
            lines.append(entry)
    return lines


def onion_skin(frames: Sequence[Frame], fps: float, tile_w: int = 640, alpha: float = 0.5) -> Sheet:
    """Frames laid over each other in order, each new one blended in at ``alpha``, so the last is strongest and
    the spacing of a move shows in one picture. A legend along the bottom names every frame with its weight
    (``f60 .125 · f66 .250 · f72 .500``) under the latest frame's timecode; the sidecar gives the same weights."""
    if len(frames) < 2:
        raise SheetError("an onion skin lays at least two frames over each other")
    pictures = [np.asarray(_fit(rgb, tile_w), dtype=np.float64) for _, rgb in frames]
    if len({p.shape for p in pictures}) != 1:
        raise SheetError("onion-skin frames share one size")
    blend = pictures[0]
    for picture in pictures[1:]:
        blend = blend * (1.0 - alpha) + picture * alpha
    n = len(pictures)
    weights = [(1.0 - alpha) ** (n - 1)] + [alpha * (1.0 - alpha) ** (n - 1 - k) for k in range(1, n)]
    canvas = Image.fromarray(np.round(blend).astype(np.uint8), "RGB")
    box = (0, 0, canvas.width, canvas.height)
    codes = [draw.timecode(number / fps, fps, hours=True) for number, _ in frames]
    entries = [f"f{number} {f'{w:.3f}'.lstrip('0')}" for (number, _), w in zip(frames, weights)]
    _burn_lines(canvas, box, [codes[-1], *_legend(ImageDraw.Draw(canvas), entries, canvas.width - 12)])
    tiles = [_tile(i, number, code, box, f"weight {w:.3f}")
             for i, ((number, _), code, w) in enumerate(zip(frames, codes, weights))]
    return Sheet(canvas, _sidecar("onion_skin", canvas, fps, tiles, weights=weights))


def crop_sheet(frames: Sequence[Frame], boxes: Sequence[Sequence[int]], fps: float, scale: int = 2,
               columns: int = 4) -> Sheet:
    """A box from each frame (``[x0, y0, x1, y1]`` in that frame's pixels, end exclusive) enlarged ``scale`` times
    by repeating pixels, so a voter sees the real detail and no smoothing invents any."""
    if len(frames) != len(boxes):
        raise SheetError("a crop sheet takes one box per frame")
    crops = []
    for (number, rgb), box in zip(frames, boxes):
        x0, y0, x1, y1 = (int(v) for v in box)
        h, w = rgb.shape[:2]
        if not (0 <= x0 < x1 <= w and 0 <= y0 < y1 <= h):
            raise SheetError(f"crop box {list(box)} is not inside frame {number} ({w}x{h})")
        crops.append((number, np.repeat(np.repeat(rgb[y0:y1, x0:x1], scale, axis=0), scale, axis=1)))
    tile_w = max(c.shape[1] for _, c in crops)
    sheet = _grid(crops, fps, min(columns, len(crops)), tile_w, "crop", [f"box {list(b)}" for b in boxes], fit=False)
    return Sheet(sheet.image, {**sheet.sidecar, "scale": scale})


def guides(image: np.ndarray | Image.Image, lines: Sequence[Mapping[str, Any]]) -> Sheet:
    """Horizon and vanishing lines over a matte or frame. Each line is ``{from: [x, y], to: [x, y], kind?:
    "horizon"|"vanishing", label?}`` in 0..1 of the picture's width and height, so a line projected from
    ``camera.json`` at render size lands right on a matte of any size. Horizon lines are cyan, the rest yellow; each
    label sits by the line's start, pulled inside the picture when the line starts at an edge."""
    canvas = (image if isinstance(image, Image.Image) else Image.fromarray(np.asarray(image, np.uint8))).convert("RGB")
    pen = ImageDraw.Draw(canvas)
    drawn = []
    for i, line in enumerate(lines):
        (ax, ay), (bx, by) = line["from"], line["to"]
        a = (round(ax * (canvas.width - 1)), round(ay * (canvas.height - 1)))
        b = (round(bx * (canvas.width - 1)), round(by * (canvas.height - 1)))
        kind = line.get("kind", "vanishing")
        pen.line([a, b], fill=HORIZON if kind == "horizon" else VANISHING, width=2)
        label = str(line.get("label", f"{kind} {i + 1}"))
        w, h = _text_size(pen, label)
        origin = (max(4, min(a[0] + 4, canvas.width - w - 6)), max(4, min(a[1] + 4, canvas.height - h - 6)))
        draw.label_box(pen, origin, label, size=LABEL_SIZE)
        drawn.append({"kind": kind, "label": label, "from_px": list(a), "to_px": list(b)})
    return Sheet(canvas, _sidecar("guides", canvas, None, [], lines=drawn))


def _tick_step(pen: ImageDraw.ImageDraw, seconds: float, fps: float, px_per_s: float) -> int:
    """The seconds between numbered time ticks: the shortest of ``TICK_STEPS_S`` whose labels do not touch."""
    widest = _text_size(pen, draw.timecode(seconds, fps), 12)[0] + 12
    return next((s for s in TICK_STEPS_S if s * px_per_s >= widest), TICK_STEPS_S[-1])


def metric_plot(series: Mapping[str, Sequence[float]], fps: float, limits: Mapping[str, float] | None = None,
                title: str = "", width: int = 1200, height: int = 360) -> Sheet:
    """Per-frame numbers as lines on one axis, a grey line every second, numbered ``MM:SS f<n>`` along the bottom
    (every few seconds on a long plot, so the numbers never touch), the y axis numbered at its bottom, middle and
    top. Each limit is a dashed line in its series' colour named ``<series> limit <value>`` at its right end, so a
    voter sees where a measure crosses which limit. The sidecar lists each series' range and the frames over its
    limit."""
    if not series or not all(len(v) for v in series.values()):
        raise SheetError("a metric plot needs at least one non-empty series")
    limits = dict(limits or {})
    values = [float(v) for s in series.values() for v in s] + list(limits.values())
    low, high = min(values), max(values)
    high = high if high > low else low + 1.0
    frames = max(len(s) for s in series.values())
    plot = (60, 28, width - 10, height - 24)
    canvas = Image.new("RGB", (width, height), draw.PAPER)
    pen = ImageDraw.Draw(canvas)
    seconds = frames / fps
    px_per_s = (plot[2] - plot[0]) / max(seconds, 1.0 / fps)
    draw.grid_seconds(pen, plot, 0.0, seconds, px_per_s)
    step = _tick_step(pen, seconds, fps, px_per_s)
    for t in range(0, int(seconds + 1e-9) + 1, step):
        x = draw.time_x(t, 0.0, px_per_s, plot[0])
        label = draw.timecode(t, fps)
        draw.label_box(pen, (min(x + 2, width - _text_size(pen, label, 12)[0] - 4), plot[3] + 6), label, size=12)

    def y(v: float) -> int:
        return round(plot[3] - (v - low) / (high - low) * (plot[3] - plot[1]))

    colours = {name: SERIES[k % len(SERIES)] for k, name in enumerate(series)}
    summary = {}
    legend_x = draw.label_box(pen, (plot[0], 6), title)[2] + 12 if title else plot[0]
    for name, data in series.items():
        points = [(draw.time_x(f / fps, 0.0, px_per_s, plot[0]), y(float(v))) for f, v in enumerate(data)]
        pen.line(points if len(points) > 1 else points * 2, fill=colours[name], width=2)
        legend_x = draw.label_box(pen, (legend_x, 6), name, fill=colours[name])[2] + 12
        over = [f for f, v in enumerate(data) if name in limits and float(v) > limits[name]]
        summary[name] = {"min": min(map(float, data)), "max": max(map(float, data)), "frames_over_limit": over}
    for name, limit in limits.items():
        colour = colours.get(name, draw.CUT)
        for x in range(plot[0], plot[2], 12):
            pen.line([(x, y(limit)), (min(x + 6, plot[2]), y(limit))], fill=colour, width=2)
        label = f"{name} limit {limit:.3g}"
        draw.label_box(pen, (plot[2] - _text_size(pen, label, 12)[0] - 4, y(limit) - 18), label, size=12,
                       fill=colour)
    for v in (high, (low + high) / 2, low):
        draw.label_box(pen, (4, y(v) - 7), f"{v:.3g}", size=12)
    return Sheet(canvas, _sidecar("metric_plot", canvas, fps, [], series=summary, limits=limits,
                                  plot_box=list(plot), y_range=[low, high], tick_step_s=step))


def shot_length_chart(cuts: Mapping[str, Any] | Path, width: int = 1200, bar_h: int = 18) -> Sheet:
    """One horizontal bar per shot of a ``studio.cuts.v1`` cut list, its length in seconds written beside it, so
    the rhythm of the edit reads at a glance."""
    doc = timeline.load_cuts(cuts)
    fps, edges = float(doc["fps"]), [0, *(c["frame"] for c in doc["cuts"]), doc["frames"]]
    shots = [{"index": i, "f0": a, "f1": b, "seconds": (b - a) / fps} for i, (a, b) in enumerate(zip(edges, edges[1:]))]
    longest = max(s["seconds"] for s in shots)
    canvas = Image.new("RGB", (width, GAP + len(shots) * (bar_h + GAP)), draw.PAPER)
    pen = ImageDraw.Draw(canvas)
    left, right = 70, width - 90
    for s in shots:
        top = GAP + s["index"] * (bar_h + GAP)
        pen.rectangle((left, top, left + max(1, round(s["seconds"] / longest * (right - left))), top + bar_h - 1),
                      fill=draw.VIRIDIS[10])
        draw.label_box(pen, (4, top + 2), f"shot {s['index'] + 1}", size=12)
        draw.label_box(pen, (right + 6, top + 2), f"{s['seconds']:.2f} s", size=12)
    return Sheet(canvas, _sidecar("shot_lengths", canvas, fps, [], shots=shots))


def luma(rgb: np.ndarray) -> np.ndarray:
    """Rec. 709 luma of RGB pixels as float64 in 0..255."""
    return np.asarray(rgb, dtype=np.float64)[..., :3] @ np.asarray(LUMA)


def luma_waveform(rgb: np.ndarray, columns: int = 256) -> np.ndarray:
    """A luma waveform as counts of shape (256, columns): column ``c`` covers that slice of the picture's width,
    row ``r`` counts its pixels of luma ``255 - r`` (white at the top, as on a monitor)."""
    levels = np.clip(np.round(luma(rgb)), 0, 255).astype(np.int64)
    slot = (np.arange(levels.shape[1]) * columns // levels.shape[1])[None, :].repeat(levels.shape[0], axis=0)
    counts = np.zeros((256, columns), dtype=np.int64)
    np.add.at(counts, (255 - levels.ravel(), slot.ravel()), 1)
    return counts


def _log_grey(counts: np.ndarray) -> np.ndarray:
    """Counts as 0..255 grey on a log scale, so a few pixels still show beside a large flat area."""
    top = np.log1p(counts.max()) if counts.max() > 0 else 1.0
    return np.round(np.log1p(counts) / top * 255).astype(np.uint8)


def _waveform_panel(rgb: np.ndarray, columns: int) -> np.ndarray:
    """The log luma waveform as RGB, with a grey line at each ``GRATICULE`` level under the trace."""
    grey = _log_grey(luma_waveform(rgb, columns))
    for level in GRATICULE:
        grey[255 - level] = np.maximum(grey[255 - level], draw.GRID[0])
    return np.repeat(grey[..., None], 3, axis=2)


def _histogram_panel(rgb: np.ndarray, height: int = 128) -> np.ndarray:
    """A log RGB histogram as a ``height`` x 256 picture: per channel, one filled column per pair of levels (the
    taller of the two, so the empty levels an 8-bit conversion leaves never comb the plot), the channels added so
    overlaps read yellow, cyan, magenta and white."""
    pixels = np.asarray(rgb)[..., :3].reshape(-1, 3)
    counts = np.stack([np.bincount(pixels[:, c], minlength=256) for c in range(3)])
    pooled = counts.reshape(3, 128, 2).max(axis=2).repeat(2, axis=1)
    bars = np.round(np.log1p(pooled) / max(np.log1p(pooled.max()), 1.0) * height).astype(int)
    rows = np.arange(height)[::-1, None]
    return np.stack([np.where(rows < bars[c][None, :], 255, 0) for c in range(3)], axis=-1).astype(np.uint8)


def scopes(rgb: np.ndarray, frame: int | None = None, fps: float | None = None, columns: int = 256) -> Sheet:
    """A log luma waveform beside a log RGB histogram of one frame, each titled: crushed blacks and clipped whites
    show as bright rows at the bottom and top of the waveform, against grey lines numbered at luma 0, 64, 128, 192
    and 255; the histogram is ticked at 0, 128 and 255. The sidecar gives each panel's box so a reader can crop it
    exactly."""
    margin, header, hist_h = 34, 22, 128
    x0 = margin + columns + GAP
    canvas = Image.new("RGB", (x0 + 256 + GAP, header + 256 + 22), draw.PAPER)
    canvas.paste(Image.fromarray(_waveform_panel(rgb, columns), "RGB"), (margin, header))
    canvas.paste(Image.fromarray(_histogram_panel(rgb, hist_h), "RGB"), (x0, header))
    pen = ImageDraw.Draw(canvas)
    draw.label_box(pen, (margin, 4), "luma waveform (log)", size=12)
    draw.label_box(pen, (x0, 4), "RGB histogram (log)", size=12)
    for level in GRATICULE:
        draw.label_box(pen, (2, min(header + 255 - level - 6, header + 256 - 14)), str(level), size=11)
    for level in (0, 128, 255):
        text_w = _text_size(pen, str(level), 11)[0]
        pen.line([(x0 + level, header + hist_h), (x0 + level, header + hist_h + 4)], fill=draw.INK)
        draw.label_box(pen, (min(x0 + level - text_w // 2, x0 + 256 - text_w), header + hist_h + 7), str(level),
                       size=11)
    tiles = []
    if frame is not None and fps:
        code = draw.timecode(frame / fps, fps, hours=True)
        draw.label_box(pen, (x0, header + hist_h + 30), code, size=12)
        tiles = [_tile(0, frame, code, (0, 0, canvas.width, canvas.height))]
    return Sheet(canvas, _sidecar("scopes", canvas, fps, tiles, waveform_box=[margin, header, margin + columns,
                                                                              header + 256],
                                  histogram_box=[x0, header, x0 + 256, header + hist_h]))


# -- writing ---------------------------------------------------------------------------------------------------------

def save(sheet: Sheet, out: Path, name: str) -> dict[str, Any]:
    """Write ``<name>.png`` and its sidecar ``<name>.json`` under ``out``; returns the sidecar with ``png`` and
    ``png_sha256`` filled in."""
    out.mkdir(parents=True, exist_ok=True)
    sheet.image.save(out / f"{name}.png", optimize=True)
    sidecar = {**sheet.sidecar, "png": f"{name}.png", "png_sha256": sha256_bytes((out / f"{name}.png").read_bytes())}
    (out / f"{name}.json").write_text(json.dumps(sidecar, indent=1))
    return sidecar


# -- the command -----------------------------------------------------------------------------------------------------

def _path(base: Path, value: Any) -> Path:
    """A spec path, read relative to the spec's folder."""
    if not isinstance(value, str) or not (base / value).is_file():
        raise SheetError(f"{value!r} is not a file next to the spec")
    return base / value


def _cut_list(base: Path, value: Any, fps: float) -> dict[str, Any]:
    """A cut list given inline or as a path (OpenTimelineIO JSON is read too), refused when its fps is not the
    spec's: frames are sought at the spec's fps, so another rate would show the wrong frames."""
    doc = timeline.load_cuts(value if isinstance(value, Mapping) else _path(base, value))
    if float(doc["fps"]) != fps:
        raise SheetError(f"the cut list's fps {doc['fps']} differs from the spec's fps {fps:g}; give the spec the "
                         "cut list's fps")
    return doc


def _read(base: Path, video: Any, numbers: Sequence[int], fps: float, width: int) -> list[Frame]:
    """Frames by number from a film, read at ``width`` pixels wide. A negative frame is refused, since ffmpeg would
    quietly show frame 0 in its place."""
    if any(n < 0 for n in numbers):
        raise SheetError(f"frame numbers start at 0 (asked for {[n for n in numbers if n < 0]})")
    found = media.read_frames(_path(base, video), [n / fps for n in numbers], width)
    if found is None:
        raise SheetError("ffmpeg and ffprobe are needed to read frames and are not installed")
    return list(zip(numbers, found))


def _picture(base: Path, spec: Mapping[str, Any], fps: float, width: int) -> tuple[int | None, np.ndarray]:
    """One picture: ``image`` (a PNG) or frame ``frame`` of ``video``."""
    if "image" in spec:
        return None, np.asarray(Image.open(_path(base, spec["image"])).convert("RGB"))
    number, rgb = _read(base, spec["video"], [int(spec["frame"])], fps, width)[0]
    return number, rgb


def _video_stream(base: Path, video: Any) -> tuple[dict[str, Any], dict[str, Any]]:
    """ffprobe's first video stream of a film and its format block."""
    info = media.probe(_path(base, video))
    if info is None:
        raise SheetError("ffprobe is needed to read the film and is not installed")
    stream = next((s for s in info.get("streams") or [] if s.get("codec_type") == "video"), None)
    if stream is None:
        raise SheetError(f"{video} has no video stream")
    return stream, info.get("format") or {}


def _clock_s(text: str) -> float:
    """``HH:MM:SS.fff`` (Matroska's ``DURATION`` tag) in seconds."""
    hours, minutes, seconds = text.split(":")
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)


def _total_frames(base: Path, video: Any, fps: float) -> int:
    """A film's length in picture frames: the video stream's frame count or duration (WebM keeps it in a
    ``DURATION`` tag), and only without either the container's, which also covers any longer audio."""
    stream, container = _video_stream(base, video)
    if str(stream.get("nb_frames", "")).isdigit():
        return max(1, int(stream["nb_frames"]))
    duration = stream.get("duration")
    if duration in (None, "N/A"):
        tag = (stream.get("tags") or {}).get("DURATION")
        seconds = _clock_s(tag) if tag else float(container["duration"])
    else:
        seconds = float(duration)
    return max(1, int(seconds * fps + 1e-6))


def _source_width(base: Path, video: Any) -> int:
    """The film's own picture width, so a crop shows its real pixels, neither upscaled nor shrunk."""
    return int(_video_stream(base, video)[0]["width"])


def _contact(base: Path, spec: Mapping[str, Any], fps: float) -> list[Sheet]:
    tile_w = int(spec.get("tile_w", 384))
    numbers = spec.get("frames")
    if numbers is None:
        cuts = [c["frame"] for c in _cut_list(base, spec["cuts"], fps)["cuts"]] if "cuts" in spec else []
        numbers = pick_frames(_total_frames(base, spec["video"], fps), cuts, spec.get("motion"),
                              int(spec.get("count", MIN_TILES)))
    return [contact_sheet(_read(base, spec["video"], numbers, fps, tile_w), fps, int(spec.get("columns", 4)), tile_w)]


def _side_by_side(base: Path, spec: Mapping[str, Any], fps: float) -> list[Sheet]:
    tile_w = int(spec.get("tile_w", 512))
    left = _read(base, spec["left"], spec["frames"], fps, tile_w)
    right = _read(base, spec["right"], spec["frames"], fps, tile_w)
    return [side_by_side(left, right, fps, tuple(spec.get("labels", ("A", "B"))), tile_w)]


def _cut_strips(base: Path, spec: Mapping[str, Any], fps: float) -> list[Sheet]:
    if "cuts" in spec:
        doc = _cut_list(base, spec["cuts"], fps)
        cuts, total = [c["frame"] for c in doc["cuts"]], int(doc["frames"])
    else:
        cuts, total = [int(c) for c in spec["cut_frames"]], _total_frames(base, spec["video"], fps)
    if len(cuts) > MAX_STRIPS:
        raise SheetError(f"{len(cuts)} cuts make more than {MAX_STRIPS} strips; split them over two calls")
    tile_w = int(spec.get("tile_w", 320))
    strips = []
    for cut in cuts:
        numbers = [n for n in range(cut - 2, cut + 2) if 0 <= n < total]
        strips.append(cut_strip(dict(_read(base, spec["video"], numbers, fps, tile_w)), cut, fps, total, tile_w))
    return strips


def _onion(base: Path, spec: Mapping[str, Any], fps: float) -> list[Sheet]:
    tile_w = int(spec.get("tile_w", 640))
    return [onion_skin(_read(base, spec["video"], spec["frames"], fps, tile_w), fps, tile_w)]


def _crops(base: Path, spec: Mapping[str, Any], fps: float) -> list[Sheet]:
    width = int(spec.get("width") or _source_width(base, spec["video"]))
    frames = _read(base, spec["video"], [c["frame"] for c in spec["crops"]], fps, width)
    return [crop_sheet(frames, [c["box"] for c in spec["crops"]], fps, int(spec.get("scale", 2)))]


def _guides(base: Path, spec: Mapping[str, Any], fps: float) -> list[Sheet]:
    return [guides(_picture(base, spec, fps, int(spec.get("width", 1280)))[1], spec["lines"])]


def _metric(base: Path, spec: Mapping[str, Any], fps: float) -> list[Sheet]:
    return [metric_plot(spec["series"], fps, spec.get("limits"), str(spec.get("title", "")))]


def _shot_lengths(base: Path, spec: Mapping[str, Any], fps: float) -> list[Sheet]:
    cuts = spec["cuts"]
    return [shot_length_chart(cuts if isinstance(cuts, Mapping) else _path(base, cuts))]


def _scopes(base: Path, spec: Mapping[str, Any], fps: float) -> list[Sheet]:
    number, rgb = _picture(base, spec, fps, int(spec.get("width", 640)))
    return [scopes(rgb, number, fps)]


KINDS: dict[str, Callable[[Path, Mapping[str, Any], float], list[Sheet]]] = {
    "contact": _contact, "side-by-side": _side_by_side, "cut-strip": _cut_strips, "onion-skin": _onion,
    "crop": _crops, "guides": _guides, "metric-plot": _metric, "shot-lengths": _shot_lengths, "scopes": _scopes}


def build(kind: str, spec: Mapping[str, Any], base: Path, out: Path) -> list[dict[str, Any]]:
    """Make the sheets of ``kind`` for a ``studio.sheets_in.v1`` spec (paths read from ``base``) and write them
    under ``out``; returns their sidecars."""
    if kind not in KINDS:
        raise SheetError(f"kind is one of {', '.join(KINDS)}")
    if not isinstance(spec, Mapping) or spec.get("schema") != IN_SCHEMA:
        raise SheetError(f"the spec is a {IN_SCHEMA} object")
    fps = spec.get("fps", 24)
    if not isinstance(fps, (int, float)) or isinstance(fps, bool) or fps <= 0:
        raise SheetError("fps is a number above 0")
    made = KINDS[kind](base, spec, float(fps))
    return [save(sheet, out, sheet.name or kind.replace("-", "_")) for sheet in made]


def main(argv: Sequence[str]) -> int:
    """``sheets <kind> <spec.json>``: write the sheets under ``out/``. Returns 0 when written, 1 when the spec or an
    input is refused (the reason on stderr), 2 for a wrong command line."""
    if list(argv[:1]) in (["-h"], ["--help"]):
        print(USAGE)
        return 0
    if len(argv) != 2:
        print(USAGE, file=sys.stderr)
        return 2
    kind, spec_path = argv[0], Path(argv[1])
    try:
        made = build(kind, json.loads(spec_path.read_text()), spec_path.parent, Path("out"))
    except KeyError as missing:
        print(f"sheets: the {kind} spec needs {missing}", file=sys.stderr)
        return 1
    except (OSError, ValueError, media.MediaError) as refused:
        print(f"sheets: {refused}", file=sys.stderr)
        return 1
    print(f"sheets: {kind}: " + ", ".join(s["png"] for s in made))
    return 0
