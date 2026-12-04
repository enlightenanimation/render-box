"""The reference noise: seeded value-noise fBm on an integer hash, the same function as noise.js and noise.glsl.

A height is a pure function of world coordinates, a seed and four parameters, so any tile, any level of detail and
any renderer that evaluates it gets the same number. This file is the reference the other two are checked against.

Write a heightmap PNG (8-bit grey, or 16-bit with ``--bits 16``; row 0 at the top) in ``sandbox.run``::

    {"runtime": "python", "entry": "noise.py",
     "argv": ["--seed", "7", "--size", "512", "512", "--scale", "0.01", "--out", "out/height_7.png"]}

``--origin bottom`` evaluates row r at y = height - r - 0.5, as a fragment shader's gl_FragCoord does; the default
evaluates at the pixel centre (x + 0.5, y + 0.5) from the top. ``--tile tx ty`` with ``--size n n`` puts tile (tx, ty)
at world pixel offset (tx * (n - 1), ty * (n - 1)), so neighbouring tiles share their edge row or column exactly.
Standard library, numpy and Pillow only.
"""
from __future__ import annotations

import argparse
import json
import sys

import numpy as np

M32 = np.uint64(0xFFFFFFFF)


def pcg(v: np.ndarray) -> np.ndarray:
    """PCG hash of uint32 values (the 'pcg' hash from Jarzynski and Olano, 2020): uint32 in, uint32 out."""
    v = v.astype(np.uint64) & M32
    state = (v * np.uint64(747796405) + np.uint64(2891336453)) & M32
    word = (((state >> ((state >> np.uint64(28)) + np.uint64(4))) ^ state) * np.uint64(277803737)) & M32
    return ((word >> np.uint64(22)) ^ word) & M32


def as_u32(i: np.ndarray) -> np.ndarray:
    """Signed integers to their uint32 bit pattern (two's complement), as GLSL's uint(int) and JS's >>> 0 give."""
    return (i.astype(np.int64) & 0xFFFFFFFF).astype(np.uint64)


def lattice(ix: np.ndarray, iy: np.ndarray, seed: int) -> np.ndarray:
    """The value at integer lattice point (ix, iy) for a seed, in [0, 1)."""
    h = pcg(as_u32(ix) + pcg(as_u32(iy) + pcg(as_u32(np.array([seed])))))
    return (h & M32).astype(np.float64) / 4294967296.0


def value_noise(x: np.ndarray, y: np.ndarray, seed: int) -> np.ndarray:
    """Value noise in [0, 1): quintic-smoothed bilinear blend of the four lattice values around (x, y)."""
    x, y = x.astype(np.float32), y.astype(np.float32)
    fx0, fy0 = np.floor(x), np.floor(y)
    ix, iy = fx0.astype(np.int64), fy0.astype(np.int64)
    fx, fy = x - fx0, y - fy0
    ux = fx * fx * fx * (fx * (fx * np.float32(6) - np.float32(15)) + np.float32(10))
    uy = fy * fy * fy * (fy * (fy * np.float32(6) - np.float32(15)) + np.float32(10))
    a, b = lattice(ix, iy, seed), lattice(ix + 1, iy, seed)
    c, d = lattice(ix, iy + 1, seed), lattice(ix + 1, iy + 1, seed)
    return (a + (b - a) * ux) + ((c + (d - c) * ux) - (a + (b - a) * ux)) * uy


def fbm(x: np.ndarray, y: np.ndarray, seed: int, octaves: int = 5, lacunarity: float = 2.0, gain: float = 0.5) -> np.ndarray:
    """Fractal sum of value noise: octave o uses seed + o, frequency lacunarity**o and amplitude gain**o."""
    total, amp, norm, freq = np.zeros_like(x, dtype=np.float64), 1.0, 0.0, 1.0
    for o in range(octaves):
        total += amp * value_noise(x * np.float32(freq), y * np.float32(freq), seed + o)
        norm += amp
        amp *= gain
        freq *= lacunarity
    return total / norm


def heightmap(seed: int, width: int, height: int, scale: float, octaves: int, origin: str, tile: tuple[int, int]) -> np.ndarray:
    """An H x W float64 heightmap in [0, 1) for one tile."""
    ox, oy = tile[0] * (width - 1), tile[1] * (height - 1)
    cols = np.arange(width, dtype=np.float64) + 0.5 + ox
    rows = np.arange(height, dtype=np.float64)
    ys = (height - rows - 0.5 + oy) if origin == "bottom" else rows + 0.5 + oy
    gx, gy = np.meshgrid(cols, ys)
    return fbm((gx * scale).astype(np.float32), (gy * scale).astype(np.float32), seed, octaves)


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--size", type=int, nargs=2, default=[512, 512], metavar=("W", "H"))
    ap.add_argument("--scale", type=float, default=0.01, help="world units per pixel fed to the noise")
    ap.add_argument("--octaves", type=int, default=5)
    ap.add_argument("--origin", choices=("top", "bottom"), default="top")
    ap.add_argument("--tile", type=int, nargs=2, default=[0, 0], metavar=("TX", "TY"))
    ap.add_argument("--bits", type=int, choices=(8, 16), default=8, help="16 for a displacement map (Blender)")
    ap.add_argument("--out", help="the PNG to write (not needed with --probe)")
    ap.add_argument("--probe", type=float, nargs=2, metavar=("X", "Y"), help="print fbm at one point and exit")
    args = ap.parse_args(argv)
    if args.probe:
        v = fbm(np.array([args.probe[0]], dtype=np.float32), np.array([args.probe[1]], dtype=np.float32), args.seed,
                args.octaves)
        print(json.dumps({"seed": args.seed, "x": args.probe[0], "y": args.probe[1], "fbm": round(float(v[0]), 6)}))
        return 0
    if not args.out:
        ap.error("--out is required unless --probe is given")
    from PIL import Image  # noqa: PLC0415
    h = heightmap(args.seed, args.size[0], args.size[1], args.scale, args.octaves, args.origin, tuple(args.tile))
    top = 65535.0 if args.bits == 16 else 255.0
    grey = np.clip(np.round(h * top), 0, top).astype(np.uint16 if args.bits == 16 else np.uint8)
    Image.fromarray(grey).save(args.out)
    print(json.dumps({"out": args.out, "min": round(float(h.min()), 4), "max": round(float(h.max()), 4),
                      "mean": round(float(h.mean()), 4)}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
