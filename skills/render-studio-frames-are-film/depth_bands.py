"""Depth maps and occupied depth bands for the not-slide check, in the one format the kit's depth_hits reads.

Run inside sandbox.run from a bash entry with the ml venv (light set):
    /opt/tools/ml/bin/python depth_bands.py frames/          (PNG frames: Depth Anything V2 Small)
    /opt/tools/ml/bin/python depth_bands.py previs/depth/    (.npy ray-cast grids from previs: numpy only)
Writes out/depth/<frame>.png and out/bands.json. At most 63 frames per call (sandbox.run returns at most 64 files);
split a longer shot into items.

The format: a 16-bit greyscale PNG, larger means farther, normalised between the frame's 1st and 99th depth
percentile to 0..65535. Depth Anything V2 Small gives relative inverse depth (larger is nearer) of unknown scale, so
its map is flipped. A previs grid is uint16 millimetres with 65535 meaning no surface was hit: hits are normalised
between their own p1 and p99 and misses become 65535 (the farthest band). A band is occupied when it holds at least 5%
of the pixels, 8 equal bands. A missing model gives "not_measured" (a fail for the blocker), never "not_applicable".
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image

MODEL = "/opt/tools/models/depth-anything-v2-small"
BANDS = 8
MIN_SHARE = 0.05
MAX_FRAMES = 63
MISS = 65535


def frames(args: list[str]) -> list[Path]:
    """Every PNG or NPY named, or every PNG and NPY inside a named folder, in name order."""
    found: list[Path] = []
    for arg in args:
        path = Path(arg)
        if path.is_dir():
            found.extend(sorted(p for p in path.iterdir() if p.suffix.lower() in (".png", ".npy")))
        else:
            found.append(path)
    return found


def normalise(depth: np.ndarray, valid: np.ndarray | None = None) -> np.ndarray:
    """0..1 between p1 and p99 of the valid pixels, larger = farther; invalid pixels (misses) become 1.0."""
    valid = np.ones(depth.shape, bool) if valid is None else valid
    if not valid.any():
        return np.ones(depth.shape, np.float64)
    lo, hi = np.percentile(depth[valid], [1, 99])
    norm = np.clip((depth.astype(np.float64) - lo) / max(hi - lo, 1e-6), 0.0, 1.0)
    norm[~valid] = 1.0
    return norm


def occupied(norm: np.ndarray) -> tuple[int, list[float]]:
    shares = np.histogram(norm, bins=BANDS, range=(0.0, 1.0))[0] / norm.size
    return int((shares >= MIN_SHARE).sum()), [round(float(s), 4) for s in shares]


def write(report: dict, code: int) -> int:
    Path("out").mkdir(exist_ok=True)
    Path("out/bands.json").write_text(json.dumps(report, indent=1))
    return code


def main(argv: list[str]) -> int:
    paths = frames(argv)
    report = {"schema": "studio.depth_bands.v1", "model": MODEL, "bands": BANDS, "min_share": MIN_SHARE,
              "format": "uint16 PNG, larger = farther, p1..p99 normalised", "status": "measured", "frames": []}
    if len(paths) > MAX_FRAMES:
        report.update(status="fail", reason=f"{len(paths)} frames; at most {MAX_FRAMES} per call, split into items")
        return write(report, 1)
    estimate = None
    if any(p.suffix.lower() == ".png" for p in paths):
        if not Path(MODEL).is_dir():
            report.update(status="not_measured", reason=f"{MODEL} is missing (no light set on this host)")
            return write(report, 1)
        os.environ.setdefault("HF_HUB_OFFLINE", "1")
        from transformers import pipeline  # the ml venv only

        estimate = pipeline("depth-estimation", model=MODEL)
    out = Path("out/depth")
    out.mkdir(parents=True, exist_ok=True)
    for path in paths:
        if path.suffix.lower() == ".npy":
            grid = np.load(path)
            norm = normalise(grid, grid != MISS)
        else:
            result = estimate(Image.open(path).convert("RGB"))
            norm = 1.0 - normalise(np.asarray(result["predicted_depth"], dtype=np.float32).squeeze())
        count, shares = occupied(norm)
        Image.fromarray(np.round(norm * 65535).astype(np.uint16)).save(out / f"{path.stem}.png")
        report["frames"].append({"frame": path.name, "occupied": count, "shares": shares})
    return write(report, 0)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
