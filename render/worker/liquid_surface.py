"""``liquid.surface``: particles from a liquid simulation turned into a surface mesh per frame, or binned into cubes.

``tool_run.py`` loads this file beside itself in the main interpreter (NumPy and scikit-image) and calls ``surface``.
``Refusal`` is a call that cannot be run as asked; ``Failure`` an input that gave no result worth using; ``Absent`` the
image's lack of scikit-image (only the ``surface`` mode needs it).

Particles are an ``.npz`` holding ``positions``, frames by particles by 3 (or particles by 3 for one frame), in metres,
as ``particles.batch`` and ``physics.run`` write them, or a ``.csv`` of x, y, z rows. ``surface`` splats each particle
onto a grid of ``cell`` metres as a smooth bump of ``radius`` and takes the ``iso`` level of the density with marching
cubes (scikit-image), so a liquid reads as one skin; ``voxels`` fills every cell that holds a particle and keeps only the
cube faces that can be seen, the chunky look of a voxel game. Each frame is written as ``out/frames/<n>.obj`` (Blender
imports an OBJ sequence), and ``out/liquid.json`` gives each frame's vertices, triangles and enclosed volume.
"""
from __future__ import annotations

import csv
import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import numpy as np

OUT = Path("out")
#: The most frames, particles a frame and grid cells a side the call takes.
FRAMES_MAX = 600
PARTICLES_MAX = 2_000_000
GRID_SIDE_MAX = 256


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The input gave no result worth using."""


def read_particles(path: str) -> np.ndarray:
    """Frames by particles by 3."""
    try:
        if path.lower().endswith(".csv"):
            with open(path, newline="", encoding="utf-8") as handle:
                rows = [[float(v) for v in row[:3]] for row in csv.reader(handle) if row and row[0][:1] not in "#xX"]
            pos = np.asarray(rows, float)[None]
        else:
            pos = np.asarray(np.load(path)["positions"], float)
    except (OSError, KeyError, ValueError) as error:
        raise Failure(f"{path} holds no particle positions: {error}") from None
    if pos.ndim == 2:
        pos = pos[None]
    if pos.ndim != 3 or pos.shape[2] != 3 or not pos.shape[1]:
        raise Failure(f"positions are frames x particles x 3; this file holds {pos.shape}")
    if pos.shape[0] > FRAMES_MAX or pos.shape[1] > PARTICLES_MAX:
        raise Refusal(f"at most {FRAMES_MAX} frames of {PARTICLES_MAX} particles")
    return pos


def volume(verts: np.ndarray, faces: np.ndarray) -> float:
    a, b, c = verts[faces[:, 0]], verts[faces[:, 1]], verts[faces[:, 2]]
    return float(abs(np.einsum("ij,ij->i", a, np.cross(b, c)).sum()) / 6)


def write_obj(path: Path, verts: np.ndarray, faces: np.ndarray) -> None:
    lines = [f"v {x:.5f} {y:.5f} {z:.5f}" for x, y, z in verts] + [f"f {a + 1} {b + 1} {c + 1}" for a, b, c in faces]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


QUADS = {(1, 0, 0): [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)], (-1, 0, 0): [(0, 0, 1), (0, 1, 1), (0, 1, 0), (0, 0, 0)],
         (0, 1, 0): [(0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)], (0, -1, 0): [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)],
         (0, 0, 1): [(1, 0, 1), (1, 1, 1), (0, 1, 1), (0, 0, 1)], (0, 0, -1): [(0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)]}


def cubes(filled: np.ndarray, origin: np.ndarray, cell: float) -> tuple[np.ndarray, np.ndarray]:
    verts, faces = [], []
    padded = np.pad(filled, 1)
    for (dx, dy, dz), quad in QUADS.items():
        open_side = filled & ~padded[1 + dx:1 + dx + filled.shape[0], 1 + dy:1 + dy + filled.shape[1],
                                     1 + dz:1 + dz + filled.shape[2]]
        for x, y, z in np.argwhere(open_side):
            base = len(verts)
            verts += [origin + cell * np.array((x + a, y + b, z + c)) for a, b, c in quad]
            faces += [(base, base + 2, base + 1), (base, base + 3, base + 2)]
    return np.array(verts, float).reshape(-1, 3), np.array(faces, int).reshape(-1, 3)


def splat(points: np.ndarray, origin: np.ndarray, shape: tuple[int, int, int], cell: float, radius: float) -> np.ndarray:
    """Density on the grid: each particle adds a smooth bump (1 - (d/r)^2)^3 within ``radius``."""
    grid = np.zeros(shape)
    reach = int(np.ceil(radius / cell))
    local = (points - origin) / cell
    base = np.floor(local).astype(int)
    for ox in range(-reach, reach + 1):
        for oy in range(-reach, reach + 1):
            for oz in range(-reach, reach + 1):
                idx = base + (ox, oy, oz)
                d2 = (((idx + 0.5) - local) ** 2).sum(axis=1) * cell * cell / (radius * radius)
                keep = (d2 < 1) & np.all(idx >= 0, axis=1) & np.all(idx < shape, axis=1)
                np.add.at(grid, tuple(idx[keep].T), (1 - d2[keep]) ** 3)
    return grid


def surface(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/frames/<n>.obj`` and ``out/liquid.json`` from ``params.particles``."""
    pos = read_particles(str(params["particles"]))
    mode, cell = str(params.get("mode") or "surface"), float(params.get("cell") or 0.02)
    radius, iso = float(params.get("radius") or 2 * cell), float(params.get("iso", 0.5))
    lo = pos.reshape(-1, 3).min(axis=0) - 2 * radius
    hi = pos.reshape(-1, 3).max(axis=0) + 2 * radius
    shape = tuple(int(s) for s in np.ceil((hi - lo) / cell).astype(int) + 1)
    if max(shape) > GRID_SIDE_MAX:
        raise Refusal(f"the particles span {shape} cells of {cell} m; at most {GRID_SIDE_MAX} a side: raise cell")
    if mode == "surface":
        try:
            from skimage.measure import marching_cubes  # noqa: PLC0415 - the main interpreter's
        except ImportError:
            raise Absent("this interpreter has no scikit-image for marching cubes (mode voxels needs none)") from None
    (OUT / "frames").mkdir(parents=True, exist_ok=True)
    frames = []
    for n, points in enumerate(pos):
        points = points[np.all(np.isfinite(points), axis=1)]
        if mode == "voxels":
            filled = np.zeros(shape, bool)
            idx = np.floor((points - lo) / cell).astype(int)
            filled[tuple(idx.T)] = True
            verts, faces = cubes(filled, lo, cell)
        else:
            grid = splat(points, lo, shape, cell, radius)
            if grid.max() < iso:
                raise Failure(f"frame {n}: the density never reaches iso {iso}: raise radius or lower iso")
            verts, faces, _normals, _values = marching_cubes(grid, level=iso, spacing=(cell,) * 3)
            verts = verts + lo + cell / 2
            faces = faces[:, ::-1]
        write_obj(OUT / "frames" / f"{n:04d}.obj", verts, faces)
        frames.append({"frame": n, "particles": int(len(points)), "vertices": int(len(verts)),
                       "triangles": int(len(faces)), "volume_m3": round(volume(verts, faces), 6) if len(faces) else 0})
    doc = {"mode": mode, "cell_m": cell, "radius_m": radius, "iso": iso, "grid": list(shape), "frames": frames}
    (OUT / "liquid.json").write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return {"frames": len(frames), "mode": mode}
