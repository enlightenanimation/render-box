"""``image.paint``: a picture repainted as layered brush strokes, after Hertzmann's curved-stroke method (1998) in
our own numpy and Pillow code. The largest brush lays the picture in; each smaller brush paints only where the canvas
still differs from the picture blurred to that brush's size. A stroke starts at the worst pixel of a grid cell, takes
the picture's colour there and follows the edge (across the brightness gradient) until the canvas already fits better
than the stroke would. The same picture, settings and seed give the same strokes, and the stroke list is saved."""
from __future__ import annotations

import json
import math
import random
from pathlib import Path
from typing import Any, Mapping

OUT = Path("out")
MAX_PIXELS = 2_100_000
BRUSHES = (32, 16, 8, 4)
#: The eye's weights for red, green and blue (Rec. 601 luma).
EYE = (0.299, 0.587, 0.114)


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The picture gave no result worth using."""


def paint(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    try:
        import numpy as np
        from PIL import Image, ImageDraw, ImageFilter
    except ImportError:
        raise Absent("this image lacks numpy or Pillow") from None
    unknown = set(params) - {"image", "brushes", "stroke_min", "stroke_max", "curvature", "error_threshold", "seed"}
    if unknown:
        raise Refusal(f"params.{sorted(unknown)[0]} is not one of this op's")
    try:
        with Image.open(str(params["image"])) as opened:
            source = opened.convert("RGB")
    except (OSError, ValueError):
        raise Failure(f"{params['image']} is not a picture") from None
    width, height = source.size
    if width * height > MAX_PIXELS:
        raise Failure(f"the picture is {width}x{height}: this op paints up to {MAX_PIXELS} pixels (1920x1080)")
    brushes = sorted({int(b) for b in params.get("brushes") or BRUSHES}, reverse=True)
    least, most = int(params.get("stroke_min", 4)), int(params.get("stroke_max", 16))
    if least > most:
        raise Refusal("params.stroke_min is at most params.stroke_max")
    bend, threshold = float(params.get("curvature", 1.0)), float(params.get("error_threshold", 50))
    order = random.Random(int(params.get("seed", 0)))
    target = np.asarray(source, dtype=np.float32)
    ground = tuple(int(c) for c in target.reshape(-1, 3).mean(0))
    canvas = Image.new("RGB", (width, height), ground)
    draw = ImageDraw.Draw(canvas)
    layers, strokes = [], []
    for radius in brushes:
        blurred = np.asarray(source.filter(ImageFilter.GaussianBlur(radius)), dtype=np.float32)
        before = np.asarray(canvas, dtype=np.float32)
        error = np.abs(before - blurred).sum(axis=2)
        down, across = np.gradient(blurred @ np.array(EYE, dtype=np.float32))
        starts = []
        for top in range(0, height, radius):
            for left in range(0, width, radius):
                cell = error[top:top + radius, left:left + radius]
                if cell.mean() > threshold:
                    worst = int(cell.argmax())
                    starts.append((left + worst % cell.shape[1], top + worst // cell.shape[1]))
        order.shuffle(starts)
        for x, y in starts:
            colour = blurred[y, x]
            points, fx, fy, lx, ly = [(x, y)], float(x), float(y), 0.0, 0.0
            for step in range(1, most + 1):
                xi, yi = int(round(fx)), int(round(fy))
                if step > least and np.abs(blurred[yi, xi] - before[yi, xi]).sum() < np.abs(blurred[yi, xi] - colour).sum():
                    break                             # the canvas here is already nearer the picture than this stroke
                ax, ay = float(across[yi, xi]), float(down[yi, xi])
                size = math.hypot(ax, ay)
                if size < 1e-6:
                    break                             # flat colour: nothing to follow
                dx, dy = -ay / size, ax / size        # along the edge, across the gradient
                if lx * dx + ly * dy < 0:
                    dx, dy = -dx, -dy
                dx, dy = bend * dx + (1 - bend) * lx, bend * dy + (1 - bend) * ly
                size = math.hypot(dx, dy) or 1.0
                dx, dy = dx / size, dy / size
                fx, fy = fx + radius * dx, fy + radius * dy
                if not (0 <= fx <= width - 1 and 0 <= fy <= height - 1):
                    break
                lx, ly = dx, dy
                points.append((int(round(fx)), int(round(fy))))
            fill = tuple(int(round(float(c))) for c in colour)
            if len(points) > 1:
                draw.line(points, fill=fill, width=2 * radius, joint="curve")
            for px, py in (points[0], points[-1]):
                draw.ellipse((px - radius, py - radius, px + radius, py + radius), fill=fill)
            strokes.append({"r": radius, "c": "#%02x%02x%02x" % fill, "p": [list(p) for p in points]})
        layers.append({"radius": radius, "strokes": len(starts)})
    left_over = round(float(np.abs(np.asarray(canvas, dtype=np.float32) - target).mean()), 2)
    OUT.mkdir(parents=True, exist_ok=True)
    canvas.save(OUT / "painted.png")
    (OUT / "strokes.json").write_text(json.dumps(
        {"schema": "render.strokes.v1", "size": [width, height], "ground": "#%02x%02x%02x" % ground, "layers": layers,
         "mean_error": left_over, "strokes": strokes}, separators=(",", ":")) + "\n")
    return {"strokes": len(strokes), "layers": layers, "mean_error": left_over}
