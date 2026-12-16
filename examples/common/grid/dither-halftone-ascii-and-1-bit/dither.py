"""Dither first test: a turning shaded cube, screen-fixed Bayer 4 x 4, two tints, 128 px enlarged to 512.

Run with sandbox.run (runtime python, entry dither.py). numpy, Pillow and ffmpeg are in the image.
Writes out/f_000..059.png, out/dither.mp4 and out/report.json.
"""
import json
import math
import os
import subprocess

import numpy as np
from PIL import Image

W = H = 128          # dither small ...
SCALE = 4            # ... and enlarge by a whole number, so each dither cell is 4 x 4 screen pixels
FRAMES, FPS = 60, 30
DARK = np.array([32, 28, 54], np.uint8)      # two tints, not pure black and white
LIGHT = np.array([236, 226, 198], np.uint8)
BAYER4 = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + 0.5) / 16.0
# The threshold map is tiled once in screen space and never moves: that is what stops the crawl.
THRESH = np.tile(BAYER4, (H // 4, W // 4))


def shade(frame):
    """Brightness image 0..1 of a cube turning about the vertical axis, by ray casting three slabs."""
    a = 2 * math.pi * frame / (FRAMES * 4)             # a quarter turn over the clip: slow
    ys, xs = np.mgrid[0:H, 0:W]
    u = (xs - W / 2) / (W / 2) * 1.6                   # orthographic rays along -z
    v = (H / 2 - ys) / (H / 2) * 1.6
    ca, sa = math.cos(a), math.sin(a)
    # Ray origin and direction in the cube's own frame (rotate by -a about y).
    ox, oz = u * ca - 4.0 * sa, u * sa + 4.0 * ca
    dx, dz = sa, -ca
    oy = v
    tmin = np.full(u.shape, -1e9)
    tmax = np.full(u.shape, 1e9)
    normal = np.zeros(u.shape, int)
    for axis, (o, d) in enumerate(((ox, dx), (oy, 0.0), (oz, dz))):
        if isinstance(d, float) and abs(d) < 1e-9:
            inside = np.abs(o) <= 1.0
            tmin = np.where(inside, tmin, 1e9)
            continue
        t1, t2 = (-1.0 - o) / d, (1.0 - o) / d
        near, far = np.minimum(t1, t2), np.maximum(t1, t2)
        normal = np.where(near > tmin, axis, normal)
        tmin = np.maximum(tmin, near)
        tmax = np.minimum(tmax, far)
    hit = tmin <= tmax
    # Hard light: each face gets one brightness; the ground is a vertical ramp so the dither has a gradient to show.
    face = np.where(normal == 0, 0.78, 0.38)
    ground = 0.15 + 0.5 * (ys / H)
    img = np.where(hit, face, ground)
    img[:8, :] = 0.5                                   # a static strip for the frame-to-frame check
    return img


def main():
    os.makedirs("out", exist_ok=True)
    strips, two_colour = [], True
    for f in range(FRAMES):
        bits = shade(f) > THRESH                       # the whole dither
        rgb = np.where(bits[..., None], LIGHT, DARK).astype(np.uint8)
        big = np.repeat(np.repeat(rgb, SCALE, axis=0), SCALE, axis=1)   # nearest neighbour, whole number
        Image.fromarray(big).save("out/f_%03d.png" % f)
        two_colour &= len(np.unique(big.reshape(-1, 3), axis=0)) == 2
        strips.append(big[: 8 * SCALE].copy())
    static_ok = all(np.array_equal(strips[0], s) for s in strips)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", "out/f_%03d.png",
                    "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", "out/dither.mp4"], check=True)
    # Read one encoded frame back and see how much of it still sits near the two tints.
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/dither.mp4", "-vf", "select=eq(n\\,30)",
                    "-frames:v", "1", "out/back.png"], check=True)
    back = np.asarray(Image.open("out/back.png").convert("RGB")).astype(int)
    near = (np.abs(back - DARK.astype(int)).sum(-1) < 48) | (np.abs(back - LIGHT.astype(int)).sum(-1) < 48)
    report = {"two_colour_frames": bool(two_colour), "static_strip_identical": bool(static_ok),
              "encoded_share_near_tints": float(near.mean())}
    report["pass"] = two_colour and static_ok and report["encoded_share_near_tints"] >= 0.95
    with open("out/report.json", "w") as fh:
        json.dump(report, fh, indent=1)


if __name__ == "__main__":
    main()
