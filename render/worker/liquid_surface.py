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


#: Default minimum neighbor count (excluding self) within ``radius`` to keep a particle in surface mode.
OUTLIER_MIN_NEIGHBORS = 2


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


def signed_volume(verts: np.ndarray, faces: np.ndarray) -> float:
    """Signed enclosed volume; positive means outward-facing winding."""
    if not len(faces):
        return 0.0
    a, b, c = verts[faces[:, 0]], verts[faces[:, 1]], verts[faces[:, 2]]
    return float(np.einsum("ij,ij->i", a, np.cross(b, c)).sum()) / 6


def volume(verts: np.ndarray, faces: np.ndarray) -> float:
    return abs(signed_volume(verts, faces))


def _compact_mesh(verts: np.ndarray, faces: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    if not len(faces):
        return np.empty((0, 3), float), np.empty((0, 3), int)
    used, inverse = np.unique(faces.ravel(), return_inverse=True)
    return verts[used], inverse.reshape(-1, 3)


def _connected_face_components(n_verts: int, faces: np.ndarray) -> list[np.ndarray]:
    """Partition triangle indices into vertex-connected components via iterative union-find."""
    parent = np.arange(n_verts, dtype=np.int64)

    def find(x: int) -> int:
        root = x
        while parent[root] != root:
            root = int(parent[root])
        while parent[x] != root:
            nxt = int(parent[x])
            parent[x] = root
            x = nxt
        return root

    for a, b, c in faces:
        ra, rb, rc = find(int(a)), find(int(b)), find(int(c))
        if ra != rb:
            parent[rb] = ra
        if ra != rc:
            parent[rc] = ra
    roots = np.array([find(int(a)) for a in faces[:, 0]], dtype=np.int64)
    order = np.argsort(roots, kind="stable")
    sorted_roots = roots[order]
    splits = np.flatnonzero(sorted_roots[1:] != sorted_roots[:-1]) + 1
    return np.split(order, splits)


def ensure_outward_normals(
    verts: np.ndarray,
    faces: np.ndarray,
    *,
    remove_cavities: bool = False,
    min_component_faces: int = 4,
) -> tuple[np.ndarray, np.ndarray]:
    """Orient closed mesh components outward and optionally drop enclosed negative-volume cavity shells.

    When ``remove_cavities`` is true, any negative-volume component (after aligning global orientation to the largest
    component) whose bounding box lies strictly inside a larger positive-volume component is dropped as a trapped
    density-dip air pocket that would cause dark internal-reflection specks in thick refractive liquids. Disjoint
    inverted islands are flipped so their normals point outward.
    """
    verts = np.asarray(verts, float)
    faces = np.asarray(faces, int).reshape(-1, 3)
    if len(faces) == 0:
        return verts, faces
    components = [comp for comp in _connected_face_components(len(verts), faces) if len(comp) >= min_component_faces]
    if not components:
        return np.empty((0, 3), float), np.empty((0, 3), int)
    svs = [signed_volume(verts, faces[comp]) for comp in components]
    dominant = max(range(len(components)), key=lambda i: abs(svs[i]))
    flip_all = svs[dominant] < 0.0
    if flip_all:
        svs = [-s for s in svs]
    boxes = []
    for comp in components:
        pts = verts[np.unique(faces[comp])]
        boxes.append((pts.min(axis=0), pts.max(axis=0)))
    kept_faces = []
    for i, comp in enumerate(components):
        comp_faces = faces[comp][:, ::-1] if flip_all else faces[comp]
        sv = svs[i]
        if sv < 0.0:
            lo_i, hi_i = boxes[i]
            enclosed = remove_cavities and any(
                svs[j] > abs(sv) and bool(np.all(lo_i > boxes[j][0])) and bool(np.all(hi_i < boxes[j][1]))
                for j in range(len(components)) if j != i
            )
            if enclosed:
                continue
            comp_faces = comp_faces[:, ::-1]
        kept_faces.append(comp_faces)
    if not kept_faces:
        return np.empty((0, 3), float), np.empty((0, 3), int)
    merged = np.concatenate(kept_faces, axis=0)
    return _compact_mesh(verts, merged) if len(merged) != len(faces) else (verts, merged)


def filter_isolated_particles(
    points: np.ndarray,
    radius: float,
    *,
    min_neighbors: int = OUTLIER_MIN_NEIGHBORS,
) -> tuple[np.ndarray, int]:
    """Drop isolated stray/micro-droplet particles with fewer than ``min_neighbors`` other neighbors within ``radius``.

    Returns ``(kept_points, removed_count)``. Uses integer cell hashing without bounded grid allocation so distant
    outliers cannot overflow 64-bit indices.
    """
    points = np.asarray(points, float).reshape(-1, 3)
    if min_neighbors <= 0 or len(points) <= min_neighbors:
        return points, 0
    reach = max(float(radius), 1e-12)
    r2 = reach * reach
    center = np.median(points, axis=0)
    shifted = points - center
    in_range = np.all(np.abs(shifted) <= 1e12 * reach, axis=1)
    work_idx = np.flatnonzero(in_range)
    if len(work_idx) <= min_neighbors:
        return points, 0
    work = shifted[work_idx]
    cells = np.floor(work / reach).astype(np.int64)
    unique_cells, inv = np.unique(cells, axis=0, return_inverse=True)
    order = np.argsort(inv, kind="stable")
    sorted_inv = inv[order]
    splits = np.flatnonzero(sorted_inv[1:] != sorted_inv[:-1]) + 1 if len(sorted_inv) > 1 else np.array([], dtype=int)
    groups = np.split(order, splits)
    cell_map = {tuple(int(v) for v in c): i for i, c in enumerate(unique_cells)}
    counts = np.zeros(len(work), dtype=np.int64)
    offsets = [(ox, oy, oz) for ox in (-1, 0, 1) for oy in (-1, 0, 1) for oz in (-1, 0, 1)]
    chunk = 256
    for i, c in enumerate(unique_cells):
        cx, cy, cz = int(c[0]), int(c[1]), int(c[2])
        nbr_groups = [groups[cell_map[(cx + ox, cy + oy, cz + oz)]]
                      for ox, oy, oz in offsets if (cx + ox, cy + oy, cz + oz) in cell_map]
        if not nbr_groups:
            continue
        nbr_idx = np.concatenate(nbr_groups)
        src_idx = groups[i]
        nbr_pts = work[nbr_idx]
        for start in range(0, len(src_idx), chunk):
            part = src_idx[start:start + chunk]
            diff = work[part, None, :] - nbr_pts[None, :, :]
            d2 = np.einsum("ijk,ijk->ij", diff, diff)
            counts[part] = (d2 <= r2).sum(axis=1) - 1  # exclude self
    keep_local = counts >= min_neighbors
    if not keep_local.any():
        return points, 0
    kept = points[work_idx[keep_local]]
    return kept, int(len(points) - len(kept))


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
            faces += [(base, base + 1, base + 2), (base, base + 2, base + 3)]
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
    filter_outliers = bool(params.get("filter_outliers", mode == "surface"))
    min_neighbors = int(params.get("min_neighbors", OUTLIER_MIN_NEIGHBORS))
    if mode == "surface":
        try:
            from skimage.measure import marching_cubes  # noqa: PLC0415 - the main interpreter's
        except ImportError:
            raise Absent("this interpreter has no scikit-image for marching cubes (mode voxels needs none)") from None
    prepared: list[tuple[np.ndarray, int]] = []
    for points in pos:
        finite = points[np.all(np.isfinite(points), axis=1)]
        if filter_outliers and len(finite):
            kept, removed = filter_isolated_particles(finite, radius, min_neighbors=min_neighbors)
        else:
            kept, removed = finite, 0
        prepared.append((kept, removed))
    non_empty = [pts for pts, _ in prepared if len(pts)]
    if not non_empty:
        raise Failure("no finite particles remain to surface")
    all_pts = np.concatenate(non_empty, axis=0)
    lo = all_pts.min(axis=0) - 2 * radius
    hi = all_pts.max(axis=0) + 2 * radius
    shape = tuple(int(s) for s in np.ceil((hi - lo) / cell).astype(int) + 1)
    if max(shape) > GRID_SIDE_MAX:
        raise Refusal(f"the particles span {shape} cells of {cell} m; at most {GRID_SIDE_MAX} a side: raise cell")
    (OUT / "frames").mkdir(parents=True, exist_ok=True)
    frames = []
    for n, (points, removed) in enumerate(prepared):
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
            verts, faces = ensure_outward_normals(verts, faces, remove_cavities=True)
        write_obj(OUT / "frames" / f"{n:04d}.obj", verts, faces)
        frames.append({"frame": n, "particles": int(len(points)), "outliers_removed": int(removed),
                       "vertices": int(len(verts)), "triangles": int(len(faces)),
                       "volume_m3": round(volume(verts, faces), 6) if len(faces) else 0})
    doc = {"mode": mode, "cell_m": cell, "radius_m": radius, "iso": iso, "grid": list(shape), "frames": frames}
    (OUT / "liquid.json").write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return {"frames": len(frames), "mode": mode}
