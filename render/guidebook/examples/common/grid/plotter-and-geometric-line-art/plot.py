"""Plotter line art first test: 200 seeded flow-field lines with a minimum spacing, one stroke width, no fills.

Run with sandbox.run (runtime python, entry plot.py, argv: optional seed). numpy only, then resvg on PATH.
Writes out/plot.svg, out/plot.png (512 px) and out/report.json.
"""
import hashlib
import json
import math
import os
import subprocess
import sys

import numpy as np

SEED = int(sys.argv[1]) if len(sys.argv) > 1 else 1
SIZE = 512.0
MARGIN = 40.0
SEP = 6.0            # minimum distance between lines, px
STEP = 2.0           # integration step, px
MAX_STEPS = 400
LINES = 200
STROKE = 1.2

rng = np.random.default_rng(SEED)
# A smooth angle field from a few seeded sine waves: no noise library needed, same seed gives the same field.
K = rng.uniform(0.004, 0.012, size=(4, 2)) * rng.choice([-1, 1], size=(4, 2))
PH = rng.uniform(0, 2 * math.pi, size=4)


def angle(x, y):
    s = sum(math.sin(K[i, 0] * x + K[i, 1] * y + PH[i]) for i in range(4))
    return s * 0.9


# Spatial grid for the spacing rule: each cell lists the points already drawn in it.
CELL = SEP
grid = {}


def too_close(x, y, own):
    cx, cy = int(x // CELL), int(y // CELL)
    for gx in (cx - 1, cx, cx + 1):
        for gy in (cy - 1, cy, cy + 1):
            for (px, py, owner) in grid.get((gx, gy), ()):
                if owner != own and (px - x) ** 2 + (py - y) ** 2 < SEP * SEP:
                    return True
    return False


def trace(x, y, own):
    pts = []
    for _ in range(MAX_STEPS):
        if not (MARGIN <= x <= SIZE - MARGIN and MARGIN <= y <= SIZE - MARGIN):
            break
        if too_close(x, y, own):          # stop a line when it gets too close to another
            break
        pts.append((x, y))
        a = angle(x, y)
        x, y = x + STEP * math.cos(a), y + STEP * math.sin(a)
    return pts


def main():
    os.makedirs("out", exist_ok=True)
    paths, tries = [], 0
    while len(paths) < LINES and tries < LINES * 40:
        tries += 1
        x0, y0 = rng.uniform(MARGIN, SIZE - MARGIN, size=2)
        pts = trace(float(x0), float(y0), len(paths))
        if len(pts) < 12:                 # drop stubs
            continue
        for (x, y) in pts:
            grid.setdefault((int(x // CELL), int(y // CELL)), []).append((x, y, len(paths)))
        paths.append(pts)
    # One stroke width, no fills, round caps and joins. Fixed number formatting keeps the file byte-stable.
    body = "\n".join('<path d="M' + " L".join("%.1f %.1f" % p for p in pts) + '"/>' for pts in paths)
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">\n'
           '<rect width="512" height="512" fill="#F3EEE2"/>\n'
           '<g fill="none" stroke="#1B1B1F" stroke-width="%.1f" stroke-linecap="round" stroke-linejoin="round">\n'
           '%s\n</g>\n</svg>\n') % (STROKE, body)
    with open("out/plot.svg", "w") as fh:
        fh.write(svg)
    # unverified: resvg flag spelling on the image's version
    subprocess.run(["resvg", "--width", "512", "out/plot.svg", "out/plot.png"], check=True)
    from PIL import Image
    im = np.asarray(Image.open("out/plot.png").convert("L"))
    ink = float((im < 128).mean())
    report = {"seed": SEED, "paths": len(paths), "stroke_widths": [STROKE], "ink_coverage": ink,
              "svg_sha256": hashlib.sha256(svg.encode()).hexdigest()}
    # The paper rectangle is the only filled element; every path group has fill none.
    report["pass"] = 0.05 <= ink <= 0.40 and len(paths) > 0
    with open("out/report.json", "w") as fh:
        json.dump(report, fh, indent=1)


if __name__ == "__main__":
    main()
