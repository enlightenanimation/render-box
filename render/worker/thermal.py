"""``thermal.register``: a thermal camera's clip laid on a ``heat.grid`` solve, frame by frame (NumPy, CPU).

    python thermal.py register <spec json>

``thermal`` is the whole clip as temperatures: an .npz with ``frames`` [T, H, W] in degrees C and ``t`` [T] s (the
radiometric export most thermal cameras give), or a multi-page .tif / .tiff whose pixel values map linearly from
``levels`` [lo, hi] (the pixel range, default the file's full range) to ``span`` [T_lo, T_hi] degrees C. ``marks``
are four pixel points (u, v each, flat) on the part and ``grid_marks`` the same four points in metres in the solve's
plane (x along the grid's first axis, y its second): a homography maps each grid cell's centre into every frame, so
the clip is sampled at the solve's cells (bilinear). ``sim`` is ``heat.grid``'s ``rows.npz`` (``row`` 0, ``layer``
the z cell, 0) with ``cell_m`` its cell size; the clip's times shift by ``t_offset`` s and each frame meets the solve
interpolated in time.

Writes ``out/registered.npz`` (``t``, ``measured`` and ``simulated`` [T, nx, ny] on the grid, ``valid`` the cells that
fell inside every frame), ``out/metrics.json`` (per frame the RMS, bias and largest difference in kelvin over valid
cells, the whole clip's RMS, a least-squares gain and offset measured = a * simulated + b (an emissivity or
calibration error shows as a far from 1), and the marks' reprojection error in pixels), ``out/frames/*.png`` (measured,
simulated and difference side by side, every ``stride`` frame) and ``out/report.json``.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Mapping

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import physics as P  # noqa: E402

FRAMES_MAX = 20_000
PIXELS_MAX = 4_000_000


def homography(src: np.ndarray, dst: np.ndarray) -> np.ndarray:
    """The 3x3 matrix taking four src points to dst (direct linear transform)."""
    rows = []
    for (x, y), (u, v) in zip(src, dst):
        rows.append([x, y, 1, 0, 0, 0, -u * x, -u * y, -u])
        rows.append([0, 0, 0, x, y, 1, -v * x, -v * y, -v])
    _, _, vt = np.linalg.svd(np.asarray(rows, float))
    h = vt[-1].reshape(3, 3)
    return h / h[2, 2]


def apply(h: np.ndarray, pts: np.ndarray) -> np.ndarray:
    q = np.c_[pts, np.ones(len(pts))] @ h.T
    return q[:, :2] / q[:, 2:3]


def load_clip(p: Mapping[str, Any]) -> tuple[np.ndarray, np.ndarray]:
    path = str(p["thermal"])
    if path.endswith(".npz"):
        z = np.load(path)
        if "frames" not in z:
            P.fail("thermal .npz holds frames [T, H, W] in degrees C and t [T]")
        frames = np.asarray(z["frames"], float)
        t = np.asarray(z["t"], float) if "t" in z else np.arange(len(frames)) / float(p.get("fps", 30))
    else:
        from PIL import Image, ImageSequence  # noqa: PLC0415 - only a .tif clip needs Pillow
        with Image.open(path) as im:
            raw = np.stack([np.asarray(page, float) for page in ImageSequence.Iterator(im)])
        if raw.ndim == 4:
            raw = raw[..., 0]
        lo, hi = (float(v) for v in p.get("levels", [raw.min(), raw.max()]))
        if "span" not in p:
            P.fail("a .tif clip needs params.span [T_lo, T_hi] in degrees C")
        t_lo, t_hi = (float(v) for v in p["span"])
        frames = t_lo + (raw - lo) / max(hi - lo, 1e-12) * (t_hi - t_lo)
        t = np.arange(len(frames)) / float(p.get("fps", 30))
    if frames.ndim != 3 or len(frames) != len(t):
        P.fail("the clip is [T, H, W] with one time a frame")
    if len(frames) > FRAMES_MAX or frames[0].size > PIXELS_MAX:
        P.fail(f"the clip has at most {FRAMES_MAX} frames of {PIXELS_MAX} pixels")
    return frames, t


def bilinear(img: np.ndarray, uv: np.ndarray) -> np.ndarray:
    h, w = img.shape
    u, v = uv[:, 0], uv[:, 1]
    u0, v0 = np.clip(np.floor(u).astype(int), 0, w - 2), np.clip(np.floor(v).astype(int), 0, h - 2)
    fu, fv = np.clip(u - u0, 0, 1), np.clip(v - v0, 0, 1)
    return (img[v0, u0] * (1 - fu) * (1 - fv) + img[v0, u0 + 1] * fu * (1 - fv)
            + img[v0 + 1, u0] * (1 - fu) * fv + img[v0 + 1, u0 + 1] * fu * fv)


def register(spec: Mapping[str, Any]) -> dict[str, Any]:
    started = time.perf_counter()
    p = spec["params"]
    frames, t = load_clip(p)
    t = t + float(p.get("t_offset", 0.0))
    sim = np.load(p["sim"])
    if "field" not in sim:
        P.fail("params.sim is heat.grid's rows.npz (it holds field)")
    field = np.asarray(sim["field"], float)[int(p.get("row", 0)), ..., int(p.get("layer", 0))]
    st = np.asarray(sim["t"], float)[-len(field):]
    nx, ny = field.shape[1:]
    dx = float(p["cell_m"])
    marks = np.asarray(p["marks"], float).reshape(4, 2)
    grid_marks = np.asarray(p["grid_marks"], float).reshape(4, 2)
    h = homography(grid_marks, marks)
    reproj = float(np.abs(apply(h, grid_marks) - marks).max())
    gx, gy = np.meshgrid((np.arange(nx) + 0.5) * dx, (np.arange(ny) + 0.5) * dx, indexing="ij")
    uv = apply(h, np.c_[gx.ravel(), gy.ravel()])
    hh, ww = frames.shape[1:]
    valid = ((uv[:, 0] >= 0) & (uv[:, 0] <= ww - 1) & (uv[:, 1] >= 0) & (uv[:, 1] <= hh - 1)).reshape(nx, ny)
    if not valid.any():
        P.fail("no grid cell falls inside the clip: check marks and grid_marks")
    measured = np.stack([bilinear(f, uv).reshape(nx, ny) for f in frames])
    simulated = np.empty_like(measured)
    for k, tk in enumerate(t):
        j = int(np.clip(np.searchsorted(st, tk), 1, len(st) - 1)) if len(st) > 1 else 0
        if len(st) == 1:
            simulated[k] = field[0]
        else:
            a = float(np.clip((tk - st[j - 1]) / max(st[j] - st[j - 1], 1e-12), 0, 1))
            simulated[k] = field[j - 1] * (1 - a) + field[j] * a
    diff = (measured - simulated)[:, valid]
    per = [{"t": float(tk), "rms_K": float(np.sqrt((d ** 2).mean())), "bias_K": float(d.mean()),
            "max_K": float(np.abs(d).max())} for tk, d in zip(t, diff)]
    a_fit, b_fit = np.polyfit(simulated[:, valid].ravel(), measured[:, valid].ravel(), 1)
    metrics = {"frames": len(t), "valid_cells": int(valid.sum()), "cells": int(nx * ny),
               "rms_K": float(np.sqrt((diff ** 2).mean())), "gain": float(a_fit), "offset_K": float(b_fit),
               "marks_reprojection_px": reproj, "per_frame": per}
    P.OUT.mkdir(exist_ok=True)
    np.savez_compressed(P.OUT / "registered.npz", t=t, measured=measured.astype(np.float32),
                        simulated=simulated.astype(np.float32), valid=valid)
    body = json.dumps(metrics, sort_keys=True)
    (P.OUT / "metrics.json").write_text(body)
    drawn = draw(measured, simulated, valid, int(p.get("stride", max(1, len(t) // 48))), P.OUT / "frames")
    report = {"op": "thermal.register", "engine": "numpy homography + bilinear sampling", "rms_K": metrics["rms_K"],
              "frames": len(drawn), "output_hash": hashlib.sha256(body.encode()).hexdigest(),
              "s_call": round(time.perf_counter() - started, 4)}
    (P.OUT / "report.json").write_text(json.dumps(report, sort_keys=True, indent=1))
    return report


def draw(measured: np.ndarray, simulated: np.ndarray, valid: np.ndarray, stride: int, folder: Path) -> list[str]:
    from PIL import Image  # noqa: PLC0415 - only frames need Pillow
    folder.mkdir(parents=True, exist_ok=True)
    lo, hi = float(min(measured[:, valid].min(), simulated[:, valid].min())), float(max(measured[:, valid].max(), simulated[:, valid].max()))
    span = max(hi - lo, 1e-9)
    dmax = max(float(np.abs(measured - simulated)[:, valid].max()), 1e-9)
    scale = max(1, 240 // max(valid.shape))
    names = []
    for k in range(0, len(measured), stride):
        m, s = (measured[k] - lo) / span, (simulated[k] - lo) / span
        d = (measured[k] - simulated[k]) / dmax
        heat = [np.stack([255 * x, 80 + 0 * x, 255 * (1 - x)], -1) for x in (np.clip(m, 0, 1), np.clip(s, 0, 1))]
        div = np.stack([128 + 127 * np.clip(d, 0, 1), 128 - 127 * np.abs(np.clip(d, -1, 1)), 128 - 127 * np.clip(d, -1, 0)], -1)
        panels = [np.where(valid[..., None], x, 40).transpose(1, 0, 2)[::-1] for x in (*heat, div)]
        img = np.concatenate([np.pad(x, ((4, 4), (4, 4), (0, 0)), constant_values=255) for x in panels], 1).astype(np.uint8)
        pic = Image.fromarray(img).resize((img.shape[1] * scale, img.shape[0] * scale), Image.NEAREST)
        name = f"frame_{k:05d}.png"
        pic.save(folder / name)
        names.append(name)
    return names


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] != "register":
        print("usage: thermal.py register <spec json>", file=sys.stderr)
        return 2
    spec = json.loads(argv[1])
    return P.run_verb(lambda: register(spec))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
