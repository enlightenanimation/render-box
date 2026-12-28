"""Closed meshes as solids: which points of a lattice they hold, and a distance field that moves with the mesh.

``cloth.sim`` rests cloth on them; ``softbody.mpm`` fills them with material. NumPy only."""
from __future__ import annotations

from typing import Sequence

import numpy as np

import physics as P

CELLS = 96
BAND = 4
FACES_MAX = 60_000


def lattice_inside(axes: Sequence[np.ndarray], verts: np.ndarray, faces: np.ndarray) -> np.ndarray:
    """A boolean [x, y, z] of the lattice points a closed mesh holds: an odd number of faces lie above them."""
    x, y = axes[0] + 1.234e-7, axes[1] + 2.345e-7  # off the edges of faces that follow the lattice
    z = axes[2]
    held = np.zeros((len(x), len(y), len(z) + 1), np.int32)
    for a, b, c in verts[faces]:
        i0, i1 = np.searchsorted(x, min(a[0], b[0], c[0])), np.searchsorted(x, max(a[0], b[0], c[0]), "right")
        j0, j1 = np.searchsorted(y, min(a[1], b[1], c[1])), np.searchsorted(y, max(a[1], b[1], c[1]), "right")
        det = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if i0 >= i1 or j0 >= j1 or abs(det) < 1e-18:
            continue
        px, py = np.meshgrid(x[i0:i1] - c[0], y[j0:j1] - c[1], indexing="ij")
        u = ((b[1] - c[1]) * px + (c[0] - b[0]) * py) / det
        v = ((c[1] - a[1]) * px + (a[0] - c[0]) * py) / det
        i, j = np.nonzero((u >= 0) & (v >= 0) & (u + v <= 1))
        height = u[i, j] * a[2] + v[i, j] * b[2] + (1 - u[i, j] - v[i, j]) * c[2]
        np.add.at(held, (i + i0, j + j0, np.searchsorted(z, height, "left")), 1)
    # a face counts for every point below it
    return np.cumsum(held[:, :, ::-1], axis=2)[:, :, ::-1][:, :, 1:] % 2 == 1


def triangle_gap(p: np.ndarray, a: np.ndarray, b: np.ndarray, c: np.ndarray) -> np.ndarray:
    """Each point's distance to one triangle."""
    ab, ac, n = b - a, c - a, np.cross(b - a, c - a)
    nn = float(n @ n)
    best = np.full(len(p), np.inf)
    for s, e in ((a, b), (b, c), (c, a)):
        d = e - s
        t = np.clip((p - s) @ d / max(float(d @ d), 1e-18), 0, 1)
        best = np.minimum(best, np.linalg.norm(p - s - t[:, None] * d, axis=1))
    if nn > 1e-24:
        w = p - a
        v, u = np.cross(ab, w) @ n / nn, np.cross(w, ac) @ n / nn
        over = (u >= 0) & (v >= 0) & (u + v <= 1)
        best[over] = np.minimum(best[over], np.abs(w[over] @ n) / np.sqrt(nn))
    return best


class Solid:
    """A closed mesh with its signed distance on a grid (exact within ``BAND`` cells of the surface)."""

    def __init__(self, verts: np.ndarray, faces: np.ndarray, where: str) -> None:
        if len(faces) > FACES_MAX:
            P.fail(f"{where} has {len(faces):,} faces, past {FACES_MAX:,}: decimate it first")
        lo, hi = verts.min(0), verts.max(0)
        self.h = h = float((hi - lo).max()) / CELLS
        self.lo = lo - (BAND + 1) * h
        n = np.ceil((hi - lo) / h).astype(int) + 2 * BAND + 3
        axes = [self.lo[k] + np.arange(n[k]) * h for k in range(3)]
        far = BAND * h
        gap = np.full(n, far)
        for tri in verts[faces]:
            a = np.maximum(np.floor((tri.min(0) - far - self.lo) / h).astype(int), 0)
            b = np.minimum(np.ceil((tri.max(0) + far - self.lo) / h).astype(int) + 1, n)
            block = np.stack(np.meshgrid(*[axes[k][a[k]:b[k]] for k in range(3)], indexing="ij"), -1)
            near = gap[a[0]:b[0], a[1]:b[1], a[2]:b[2]]
            np.minimum(near, triangle_gap(block.reshape(-1, 3), *tri).reshape(near.shape), out=near)
        inside = lattice_inside(axes, verts, faces)
        if not inside.any():
            P.fail(f"{where} holds nothing: send a closed mesh in metres")
        self.gap = np.where(inside, -gap, gap)

    def at(self, p: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Signed distance and outward normal at points of the mesh's own frame."""
        s = (p - self.lo) / self.h
        i = np.floor(s).astype(int)
        out = np.full(len(p), BAND * self.h)
        normal = np.zeros_like(p)
        ok = ((i >= 0) & (i < np.array(self.gap.shape) - 1)).all(axis=1)
        if not ok.any():
            return out, normal
        i, f = i[ok], (s - i)[ok]
        corner = np.empty((2, 2, 2, len(i)))
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1):
                    corner[a, b, c] = self.gap[i[:, 0] + a, i[:, 1] + b, i[:, 2] + c]
        along = lambda q, t: q[0] * (1 - t) + q[1] * t  # noqa: E731
        fx, fy, fz = f.T
        out[ok] = along(along(along(corner, fx), fy), fz)
        g = np.c_[along(along(corner[1] - corner[0], fy), fz), along(along(corner[:, 1] - corner[:, 0], fx), fz),
                  along(along(corner[:, :, 1] - corner[:, :, 0], fx), fy)]
        normal[ok] = g / np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]
        return out, normal
