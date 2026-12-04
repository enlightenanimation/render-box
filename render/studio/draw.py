"""Drawing helpers shared by every evidence picture: one font, timecodes, labels, a colour map and a time grid.

Evidence sheets are read by models, so they share one look: the same font, the same timecode form, viridis for
every level (perceptually even, readable in grey and by most colour-blind readers) and a grey line every second.
Only Pillow and numpy are used.
"""
from __future__ import annotations

from collections.abc import Sequence

import numpy as np
from PIL import ImageDraw, ImageFont

#: Viridis at 16 even steps, darkest first (matplotlib's map, sampled).
VIRIDIS: tuple[tuple[int, int, int], ...] = (
    (68, 1, 84), (72, 26, 108), (71, 47, 125), (65, 68, 135), (57, 86, 140), (49, 104, 142), (42, 120, 142),
    (35, 136, 142), (31, 152, 139), (34, 168, 132), (53, 183, 121), (84, 197, 104), (122, 209, 81), (165, 219, 54),
    (210, 226, 27), (253, 231, 37))
GRID = (90, 90, 90)
CUT = (230, 30, 40)
INK = (235, 235, 235)
PAPER = (18, 18, 22)
Box = tuple[int, int, int, int]


def font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """Pillow's built-in font at ``size`` pixels: the same on every machine, so sheets compare byte for byte."""
    return ImageFont.load_default(size=size)


def timecode(t_s: float, fps: float, *, hours: bool = False) -> str:
    """A time as ``MM:SS f<frame>`` (the ruler form) or, with ``hours``, ``HH:MM:SS:FF f<frame>`` (the tile form).

    The absolute frame number is always given, so a reader can name the exact frame to fix."""
    frame = int(round(t_s * fps))
    whole, within = divmod(frame, int(round(fps)))
    minutes, seconds = divmod(whole, 60)
    if hours:
        h, m = divmod(minutes, 60)
        return f"{h:02d}:{m:02d}:{seconds:02d}:{within:02d} f{frame}"
    return f"{minutes:02d}:{seconds:02d} f{frame}"


def label_box(draw: ImageDraw.ImageDraw, xy: tuple[int, int], text: str, *, size: int = 13,
              fill: tuple[int, int, int] = INK, background: tuple[int, int, int] | None = PAPER, pad: int = 2) -> Box:
    """Write ``text`` with its top left at ``xy`` on a filled box, so it stays legible over a spectrogram; returns
    the box drawn."""
    face = font(size)
    left, top, right, bottom = draw.textbbox(xy, text, font=face)
    box = (left - pad, top - pad, right + pad, bottom + pad)
    if background is not None:
        draw.rectangle(box, fill=background)
    draw.text(xy, text, font=face, fill=fill)
    return box


def colormap(values: np.ndarray, anchors: Sequence[tuple[int, int, int]] = VIRIDIS) -> np.ndarray:
    """Map values in 0..1 (clipped) to RGB uint8 by linear interpolation between the anchors: shape (..., 3)."""
    table = np.asarray(anchors, dtype=np.float64)
    position = np.clip(np.asarray(values, dtype=np.float64), 0.0, 1.0) * (len(table) - 1)
    low = np.minimum(position.astype(int), len(table) - 2)
    t = (position - low)[..., None]
    return np.round(table[low] * (1.0 - t) + table[low + 1] * t).astype(np.uint8)


def time_x(t_s: float, t0: float, px_per_s: float, x0: int) -> int:
    """The pixel column of time ``t_s`` on a strip that starts at column ``x0`` with time ``t0``."""
    return x0 + int(round((t_s - t0) * px_per_s))


def grid_seconds(draw: ImageDraw.ImageDraw, box: Box, t0: float, t1: float, px_per_s: float, *,
                 step_s: float = 1.0, fill: tuple[int, int, int] = GRID) -> list[int]:
    """Draw a one-pixel vertical line inside ``box`` at every multiple of ``step_s`` from ``t0`` to ``t1``; returns
    the columns drawn so a test or a reader can find them."""
    x0, y0, x1, y1 = box
    columns = []
    for k in range(int(np.ceil(t0 / step_s - 1e-9)), int(np.floor(t1 / step_s + 1e-9)) + 1):
        x = time_x(k * step_s, t0, px_per_s, x0)
        if x0 <= x <= x1:
            draw.line([(x, y0), (x, y1)], fill=fill)
            columns.append(x)
    return columns
