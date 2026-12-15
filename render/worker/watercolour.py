"""``image.watercolour``: a still repainted as a watercolour wash, in numpy and Pillow, with no trained weights.

Four things make a wash read as watercolour, and each is one setting:

- ``flatten`` (0 to 4 passes of a median filter) removes small detail, as a loaded brush does.
- ``bleed`` (0 to 1) wobbles every edge with a smooth seeded displacement and softens it: pigment that ran in wet paper.
- ``edge`` (0 to 1) darkens the borders of each colour area, where pigment collects as a wash dries.
- ``paper`` (0 to 1) varies the pigment's density with a seeded paper grain and a slow turbulence: granulation.

The last two are one number per pixel, a pigment density ``d`` (1 is the picture as it was). A colour ``C`` (0 to 1)
with density ``d`` becomes ``C - (C - C*C) * (d - 1)``, the density change of Bousseau, Kaplan, Thollot and Sillion's
"Interactive watercolor rendering with temporal coherence and abstraction" (NPAR 2006), in our own code: more pigment
darkens and saturates a mid colour and leaves white paper white. A flat picture with ``paper`` 0 comes back unchanged.

``tool_run.py`` loads this file beside itself in the graphics interpreter (numpy and Pillow).
"""
from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any

OUT = Path("out")
MAX_PIXELS = 8_300_000
KNOWN = {"image", "bleed", "edge", "paper", "flatten", "seed"}


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """The call cannot be run as asked."""


class Failure(Exception):
    """The inputs gave no result worth using."""


def pigment(colour: Any, density: Any) -> Any:
    """``colour`` (0 to 1) at pigment ``density`` (1 leaves it): ``C - (C - C*C) * (d - 1)``."""
    return colour - (colour - colour * colour) * (density - 1.0)


def smooth_noise(rng: Any, width: int, height: int, cell: int) -> Any:
    """Zero-mean noise about ``cell`` px across, in -1 to 1, the same for the same generator state."""
    import numpy as np  # noqa: PLC0415
    from PIL import Image  # noqa: PLC0415

    cell = max(1, int(cell))
    low = rng.standard_normal((height // cell + 3, width // cell + 3)).astype(np.float32)
    big = Image.fromarray(low, "F").resize((width + 2 * cell, height + 2 * cell), Image.Resampling.BICUBIC)
    field = np.asarray(big, np.float64)[cell:cell + height, cell:cell + width]
    field = field - field.mean()
    return field / max(1e-9, float(np.abs(field).max()))


def density_map(luma: Any, edge: float, paper: float, rng: Any) -> Any:
    """The pigment density of each pixel from the wash's own borders (``edge``) and the paper (``paper``)."""
    import numpy as np  # noqa: PLC0415

    height, width = luma.shape
    density = np.ones((height, width))
    if edge > 0:
        gy, gx = np.gradient(luma)
        slope = np.hypot(gx, gy)
        top = float(slope.max())
        if top > 1e-9:
            density += edge * 1.5 * np.sqrt(slope / top)
    if paper > 0:
        grain = smooth_noise(rng, width, height, 2)
        slow = smooth_noise(rng, width, height, max(8, min(width, height) // 12))
        density += paper * (0.35 * grain + 0.45 * slow)
    return np.clip(density, 0.0, 3.0)


def watercolour(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/watercolour.png`` and ``out/watercolour.json``."""
    try:
        import numpy as np  # noqa: PLC0415
        from PIL import Image, ImageFilter  # noqa: PLC0415
    except ImportError:
        raise Absent("this image lacks numpy or Pillow") from None
    unknown = sorted(set(params) - KNOWN)
    if unknown:
        raise Refusal(f"params.{unknown[0]} is not a setting of image.watercolour")
    bleed, edge = float(params.get("bleed", 0.5)), float(params.get("edge", 0.5))
    paper, flatten, seed = float(params.get("paper", 0.4)), int(params.get("flatten", 2)), int(params.get("seed", 0))
    if not (0 <= bleed <= 1 and 0 <= edge <= 1 and 0 <= paper <= 1 and 0 <= flatten <= 4):
        raise Refusal("params.bleed, params.edge and params.paper are 0 to 1 and params.flatten is 0 to 4")
    name = str(params.get("image") or "")
    try:
        with Image.open(name) as opened:
            source = opened.convert("RGB")
    except (OSError, ValueError):
        raise Failure(f"{name} is not a picture this image reads") from None
    width, height = source.size
    if width * height > MAX_PIXELS:
        raise Failure(f"the picture is {width}x{height}: this op takes up to {MAX_PIXELS} pixels (3840x2160)")
    rng = np.random.default_rng(seed)
    wash = source
    for _ in range(flatten):
        wash = wash.filter(ImageFilter.MedianFilter(5))
    moved = 0.0
    if bleed > 0:
        reach = bleed * max(1.0, 0.012 * min(width, height))
        cell = max(4, min(width, height) // 24)
        dx, dy = smooth_noise(rng, width, height, cell) * reach, smooth_noise(rng, width, height, cell) * reach
        ys, xs = np.mgrid[0:height, 0:width]
        sx = np.clip(np.rint(xs + dx), 0, width - 1).astype(np.int64)
        sy = np.clip(np.rint(ys + dy), 0, height - 1).astype(np.int64)
        wash = Image.fromarray(np.asarray(wash)[sy, sx], "RGB").filter(ImageFilter.GaussianBlur(0.6 + bleed * 1.2))
        moved = round(float(np.hypot(dx, dy).max()), 2)
    colour = np.asarray(wash, np.float64) / 255.0
    luma = colour @ np.array([0.2126, 0.7152, 0.0722])
    density = density_map(luma, edge, paper, rng)
    painted = np.clip(pigment(colour, density[..., None]), 0.0, 1.0)
    pixels = (painted * 255.0 + 0.5).astype(np.uint8)
    OUT.mkdir(parents=True, exist_ok=True)
    Image.fromarray(pixels, "RGB").save(OUT / "watercolour.png")
    report = {"schema": "render.watercolour.v1", "op": "image.watercolour", "output": "out/watercolour.png",
              "width": width, "height": height, "bleed": bleed, "edge": edge, "paper": paper, "flatten": flatten,
              "seed": seed, "bleed_reach_px": moved,
              "density": {"min": round(float(density.min()), 4), "mean": round(float(density.mean()), 4),
                          "max": round(float(density.max()), 4)},
              "luma_change": round(float(painted.mean() - np.asarray(source, np.float64).mean() / 255.0), 4),
              "sha256": hashlib.sha256(pixels.tobytes()).hexdigest()}
    (OUT / "watercolour.json").write_text(json.dumps(report, indent=1) + "\n")
    return report
