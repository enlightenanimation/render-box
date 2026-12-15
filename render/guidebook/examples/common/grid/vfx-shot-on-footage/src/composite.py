"""A practice composite on a synthetic plate. sandbox.run: runtime python, entry src/composite.py.

Writes out/plate_NN.png, out/comp_NN.png (24 frames, 480 x 270) and out/report.json. numpy and Pillow only.
The plate is made here so the world needs no footage; for a real shot, read the plate frames from assets/ instead.
"""
import json
import os

import numpy as np
from PIL import Image, ImageFilter

W, H, FRAMES, SEED = 480, 270, 24, 3
BLACK, GRAIN, BLUR_PX = 0.06, 0.02, 1.2          # the plate's black level, grain sigma and lens softness
ELEMENT = (0.85, 0.2, 0.15)                      # a clean red disc, as delivered by a renderer


def plate(i, rng):
    """A graded ramp with a drifting soft bar, lifted blacks and grain: stands in for footage."""
    x = np.linspace(0, 1, W)[None, :, None]
    base = BLACK + (1 - BLACK) * 0.6 * x * np.ones((H, W, 3))
    bar = np.exp(-((np.arange(W)[None, :, None] - (120 + 4 * i)) / 30.0) ** 2) * 0.25
    return np.clip(base + bar + rng.normal(0, GRAIN, (H, W, 3)), 0, 1)


def element(i):
    """Colour and alpha of a disc moving 6 px a frame, before any matching."""
    yy, xx = np.mgrid[0:H, 0:W]
    cx, cy = 150 + 6 * i, 135
    alpha = (np.hypot(xx - cx, yy - cy) <= 28).astype(float)
    return np.array(ELEMENT)[None, None, :] * np.ones((H, W, 3)), alpha


def soften(arr, px):
    img = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8))
    return np.asarray(img.filter(ImageFilter.GaussianBlur(px)), dtype=float) / 255


def main():
    os.makedirs("out", exist_ok=True)
    rng = np.random.default_rng(SEED)
    stats = []
    for i in range(FRAMES):
        bg = plate(i, rng)
        colour, alpha = element(i)
        colour = BLACK + (1 - BLACK) * colour                       # 1. black level: nothing darker than the plate
        alpha = soften(np.repeat(alpha[:, :, None], 3, 2), BLUR_PX + 1.5)   # 2. edge: lens softness plus 6 px/frame motion
        comp = bg * (1 - alpha) + colour * alpha                    # 3. over
        comp = np.clip(comp + rng.normal(0, GRAIN, comp.shape) * alpha, 0, 1)   # 4. grain on the element only
        for name, arr in (("plate", bg), ("comp", comp)):
            Image.fromarray((arr * 255).astype(np.uint8)).save("out/%s_%02d.png" % (name, i))
        inside = alpha[:, :, 0] > 0.98
        resid = bg[:, :, 0] - bg[:, :, 0].mean(axis=0, keepdims=True)      # the plate varies along x only: what is left is grain
        stats.append({"frame": i, "element_min": float(comp[inside].min()), "element_grain": float(comp[inside][:, 0].std()),
                      "plate_grain": float(resid[:, 400:].std())})
    grain_ratio = float(np.mean([s["element_grain"] / s["plate_grain"] for s in stats]))
    report = {"frames": FRAMES, "black_level": BLACK, "element_min": min(s["element_min"] for s in stats),
              "grain_ratio": grain_ratio, "passes": {"black": min(s["element_min"] for s in stats) >= BLACK - 3 * GRAIN,
                                                     "grain": 0.8 <= grain_ratio <= 1.2}, "per_frame": stats}
    with open("out/report.json", "w") as fh:
        json.dump(report, fh, indent=1)


if __name__ == "__main__":
    main()
