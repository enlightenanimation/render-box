"""3D liquid on the CPU with containers that hold it and move it: ``fluid.sph``.

    python sph_fluid.py pour <spec json>

Smoothed-particle hydrodynamics by SPlisHSPlasH (MIT, its Python wheel), the divergence-free pressure solver (DFSPH),
on every core. This file turns a ``render.fluid_scene.v1`` scene into solver input (containers as closed meshes
sampled with boundary particles, liquid as a lattice that starts at rest density), moves each container along its
schedule or along a body of a recorded MuJoCo trace, and accounts for every millilitre afterwards: how much is in each
container, spilled and in the air at every sample.

The coupling is one way: the container moves the liquid, the liquid's weight does not push the robot back.

A settled particle of radius r fills 0.92 (2 r)^3, and every volume here is counted that way (the solver itself books
0.8, which reads 13 % low). Surface tension is off unless the caller names it: a thread of honey needs it to hold together,
but it knows only liquid, no wall, and in a pour of coarse particles it scatters the splash.
"""
from __future__ import annotations

import json
import math
import os
import struct
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import media_sim as M  # noqa: E402
import physics as P  # noqa: E402

SCENE = "render.fluid_scene.v1"
#: Liquids: density kg/m3 and kinematic viscosity m2/s, near 20 degrees C.
MATERIALS = {"water": (1000.0, 1.0e-6), "milk": (1030.0, 2.0e-6), "oil": (915.0, 9.0e-5), "syrup": (1330.0, 2.0e-3),
             "honey": (1420.0, 7.0e-3)}
PARTICLES_MAX = 400_000
#: The solver sorts still bodies before moving ones; its sort keeps equal ones in order only up to 16, walls included.
BODIES_MAX = 15
SAMPLES_MAX = 2_000
SEGMENTS = 64
#: The share of a cube of one particle diameter that a settled particle fills. Measured with STANDOFF on 21 Dec 2026 by
#: filling containers to a known volume: at radius 3 mm the level came within 1.5 % (cup), 1 % (bowl), 8 % (tray).
PACKING = 0.92
#: How far behind a wall's true face its samples lie, in particle radii: liquid rests this far off a sampled wall.
STANDOFF = 1.5
#: No kitchen pour or tank slosh is this fast (m/s); a solver that blows apart passes it within a few steps.
SPEED_MAX = 60.0
THREADS_MAX = 16
#: The most points a wall is looked at with before the run. A bigger one is looked at more coarsely, and the report says so.
WALL_POINTS_MAX = 3_000_000
#: The least viscosity a named liquid runs at, m2/s, the same at every particle size: the eddies that calm real water are smaller
#: than a particle, and at water's own 1e-6 a pour stays in the air. Until 22 Dec 2026 it was 0.1 a metre of radius, so a finer
#: pour was a thinner liquid that flew further: a jug emptied in 2 s left 80 % in the bowl at 2.5 mm and 71 % at 1.8 mm.
VISCOSITY_LEAST = 1e-4
#: The least viscosity a wall holds a liquid back with, m2/s: water slides over a wall behind a layer thinner than a particle, so
#: a wall that held it with VISCOSITY_LEAST would hold far too much. Both are set by the measured front of a collapsing water column
#: (Martin and Moyce 1952, table 1, 57 mm): with them the front reached 2 to 7 widths
#: within 7 % of the measured time at 1.3, 1.8, 2.1, 2.5 and 3 mm, and no size was faster than another by more than 6 %.
#: That is a fit, not a proof: the two values were chosen on this same experiment.
WALL_LEAST = 1e-5
#: What one unit of the solver's cohesion gives in N/m. Its force is a pair force that does not know the particle's size; set by
#: the height of puddles on a floor they do not wet against the exact shape (Young and Laplace), 22 Dec 2026: four puddles 13 to
#: 24 particle radii thick agree within 8 %. A thinner layer holds together less than it should, a layer of one particle hardly.
COHESION = 0.05
#: How far the tension's solver may stop from its answer.
TENSION_ERROR = 1e-6
#: How far the viscosity solver may stop from its answer, as a share of all speeds together.
VISCOSITY_ERROR = 1e-6
SHAPES = ("cup", "bowl", "tray", "box", "mesh")
HOLDERS = ("cup", "bowl", "tray", "mesh")


def cores() -> int:
    return len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else os.cpu_count() or 1


# -- shapes: each a closed mesh in its own frame, its bottom centre at the origin, z up ---------------------------------

def revolve(profile: Sequence[Sequence[float]], segments: int = SEGMENTS) -> tuple[np.ndarray, np.ndarray]:
    """A closed profile of (radius, z) points turned round z. Points on the axis become one vertex."""
    verts: list[list[float]] = []
    rings: list[list[int]] = []
    for r, z in profile:
        if r <= 1e-12:
            rings.append([len(verts)] * segments)
            verts.append([0.0, 0.0, z])
        else:
            rings.append(list(range(len(verts), len(verts) + segments)))
            verts += [[r * math.cos(2 * math.pi * k / segments), r * math.sin(2 * math.pi * k / segments), z]
                      for k in range(segments)]
    faces = []
    for a, b in zip(rings, rings[1:]):
        for k in range(segments):
            n = (k + 1) % segments
            for tri in ((a[k], a[n], b[n]), (a[k], b[n], b[k])):
                if len(set(tri)) == 3:
                    faces.append(tri)
    return np.asarray(verts, float), np.asarray(faces, np.int64)


def box_mesh(lo: Sequence[float], hi: Sequence[float]) -> tuple[np.ndarray, np.ndarray]:
    v = np.array([[(lo, hi)[i][0], (lo, hi)[j][1], (lo, hi)[k][2]] for i in (0, 1) for j in (0, 1) for k in (0, 1)], float)
    q = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return v, np.array([t for a, b, c, d in q for t in ((a, b, c), (a, c, d))], np.int64)


def tray_mesh(size: Sequence[float], wall: float) -> tuple[np.ndarray, np.ndarray]:
    """An open box: inner size [x, y, z], five slabs."""
    x, y, z = size[0] / 2, size[1] / 2, size[2] + wall
    parts = [box_mesh([-x - wall, -y - wall, 0], [x + wall, y + wall, wall]),
             box_mesh([-x - wall, -y - wall, wall], [-x, y + wall, z]), box_mesh([x, -y - wall, wall], [x + wall, y + wall, z]),
             box_mesh([-x, -y - wall, wall], [x, -y, z]), box_mesh([-x, y, wall], [x, y + wall, z])]
    verts, faces, at = [], [], 0
    for v, f in parts:
        verts.append(v)
        faces.append(f + at)
        at += len(v)
    return np.concatenate(verts), np.concatenate(faces)


def read_mesh(path: str) -> tuple[np.ndarray, np.ndarray]:
    import trimesh  # noqa: PLC0415 - the graphics set
    try:
        mesh = trimesh.load(path, force="mesh")
        verts, faces = np.asarray(mesh.vertices, float), np.asarray(mesh.faces, np.int64)
    except Exception as e:  # noqa: BLE001 - any unreadable mesh is the caller's file
        P.fail(f"{path} is not a mesh trimesh reads ({type(e).__name__}): send a triangulated .obj or .stl in metres")
    if len(faces) and np.isfinite(verts).all():
        # a file keeps a corner once for each texture coordinate and normal: joined by place, or a sound jug with a seam reads as open
        _, first, same = np.unique(np.round(verts, 7), axis=0, return_index=True, return_inverse=True)
        verts, faces = verts[first], same.reshape(-1)[faces]
        faces = faces[outward(verts, faces)[1]]
    if len(faces) < 4 or not np.isfinite(verts).all():
        P.fail(f"{path} holds no closed surface: send a triangulated .obj or .stl in metres")
    return verts, faces


def outward(verts: np.ndarray, faces: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Each face's unit normal out of the solid (zero for a face without area), and which faces have an area."""
    tri = verts[faces]
    normal = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    if float(np.einsum("ij,ij->", tri[:, 0], normal)) < 0:  # the signed volume: faces wound inward
        normal = -normal
    area = np.linalg.norm(normal, axis=1)
    keep = area > 1e-14
    return np.where(keep[:, None], normal / np.maximum(area, 1e-14)[:, None], 0.0), keep


def shifted(verts: np.ndarray, faces: np.ndarray, by: np.ndarray) -> np.ndarray:
    """A closed mesh's vertices moved so that each face goes ``by`` (one length a face) into its solid: along the
    least-squares normal, so flat faces and square edges both move by exactly that much."""
    normal, keep = outward(verts, faces)
    normal, tris, by = normal[keep], faces[keep], by[keep]
    lhs, rhs = np.tile(np.eye(3) * 1e-3, (len(verts), 1, 1)), np.zeros((len(verts), 3))
    for k in range(3):
        np.add.at(lhs, tris[:, k], normal[:, :, None] * normal[:, None, :])
        np.add.at(rhs, tris[:, k], normal * by[:, None])
    move = np.linalg.solve(lhs, rhs[:, :, None])[:, :, 0]
    size = np.linalg.norm(move, axis=1, keepdims=True)
    return verts - move * np.minimum(1.0, 3.0 * np.abs(by).max(initial=0) / np.maximum(size, 1e-12))


def spread(verts: np.ndarray, faces: np.ndarray, step: float, most: int = WALL_POINTS_MAX) -> tuple[np.ndarray, np.ndarray, float]:
    """Points on every face, the face each lies on, and how far apart they are: ``step`` or, where that passes ``most`` points in
    all, coarser. Rows along the longest edge, the first on it, each cut by its own length: a sliver costs its area and not its length
    squared, and its sharp ends are not left bare."""
    tri = verts[faces]
    length = np.linalg.norm(np.roll(tri, -1, axis=1) - tri, axis=2)
    turn_by = (length.argmax(axis=1)[:, None] + np.arange(3)) % 3
    a, b, c = np.moveaxis(tri[np.arange(len(tri))[:, None], turn_by], 1, 0)  # a to b is the longest edge
    longest = length.max(axis=1)
    high = np.linalg.norm(np.cross(b - a, c - a), axis=1) / np.maximum(longest, 1e-12)
    while True:
        rows = np.maximum(np.ceil(1.25 * high / step), 1)
        if ((rows + 1) / 2 * longest / step + rows).sum() <= most or step > longest.max():
            break
        step *= 1.25
    rows = rows.astype(np.int64)
    of = np.repeat(np.arange(len(tri)), rows)
    up = (np.arange(len(of)) - np.repeat(np.cumsum(rows) - rows, rows)) / rows[of]
    count = np.maximum(np.ceil(longest[of] * (1 - up) / step), 1).astype(np.int64)
    row = np.repeat(np.arange(len(of)), count)
    along = ((np.arange(len(row)) - np.repeat(np.cumsum(count) - count, count) + 0.5) / count[row])[:, None]
    owner, up = of[row], up[row][:, None]
    return (1 - up) * ((1 - along) * a[owner] + along * b[owner]) + up * c[owner], owner, step


def wall_offsets(verts: np.ndarray, faces: np.ndarray, hull: np.ndarray, standoff: float) -> tuple[np.ndarray, float]:
    """How far each face of a mesh goes into its solid before it is sampled. ``standoff``, unless the wall there is thinner
    than two of them: then the outer face would come out inside the container and throw the liquid (22 Dec 2026, a
    3.5 mm jug wall from particle radius 1.9 mm). The face that holds the liquid, the one that looks across the cavity,
    keeps its standoff and the outer one lies on it, as in the built-in shapes. A thin plate, or a sheet without thickness,
    has no such side and keeps the standoff all over. Also how far apart the points were that it looked with."""
    from scipy.spatial import cKDTree  # noqa: PLC0415
    by = np.full(len(faces), standoff)
    normal, keep = outward(verts, faces)
    points, owner, step = spread(verts, faces, standoff)
    points, owner = points[keep[owner]], owner[keep[owner]]
    centre, tree = verts[faces].mean(axis=1), cKDTree(points)
    thick, across = np.full(len(faces), np.inf), np.zeros(len(faces), int)
    for u in np.arange(0.125, 2.1, 0.25):
        near = tree.query(centre - normal * u * standoff, k=min(8, len(points)))[1].reshape(len(faces), -1)
        for q in near.T:
            back = np.einsum("ij,ij->i", centre - points[q], normal)
            aside = np.linalg.norm(centre - points[q] - back[:, None] * normal, axis=1)
            facing = np.einsum("ij,ij->i", normal, normal[owner[q]]) < -0.5
            better = keep & facing & (back > 1e-9) & (aside < 0.75 * step) & (back < thick)
            thick[better], across[better] = back[better], q[better]
    thin = np.flatnonzero(thick < 2 * standoff)

    planes = np.unique(hull.round(9), axis=0)

    def way_out(p: np.ndarray, along: np.ndarray) -> np.ndarray:
        """How far each point sees along its direction before it leaves the mesh's hull."""
        parts = [np.zeros(0)]
        for k in range(0, len(p), 4096):
            slope, gap = along[k:k + 4096] @ planes[:, :3].T, -(p[k:k + 4096] @ planes[:, :3].T + planes[:, 3])
            parts.append(np.where(slope > 1e-6, gap / np.maximum(slope, 1e-6), np.inf).min(axis=1))
        return np.concatenate(parts)

    # out of the outer face the hull ends at once; out of the inner one the whole cavity lies before it
    t = thick[thin]
    outer = (way_out(points[across[thin]], -normal[thin]) - way_out(centre[thin], normal[thin])) / t
    by[thin] = np.where(outer > 0.25, t - standoff, standoff)
    return by, step


class Body:
    """One container or solid: its mesh in its own frame, where liquid counts as inside it, and its pose in time."""

    def __init__(self, doc: Mapping[str, Any], index: int, inputs: Sequence[str]) -> None:
        self.name = str(doc.get("name") or f"body{index}")
        self.shape = doc.get("shape")
        where = f"scene bodies[{index}] ({self.name})"
        if self.shape not in SHAPES:
            P.fail(f"{where}: shape is one of {', '.join(SHAPES)}")
        known = {"name", "shape", "radius", "height", "wall", "size", "mesh", "pos", "euler_deg", "quat", "path", "pivot",
                 "body"}
        if set(doc) - known:
            P.fail(f"{where}: unknown field {', '.join(sorted(set(doc) - known))}; it takes {', '.join(sorted(known))}")
        self.wall = float(doc.get("wall", 0.004))
        self.radius = float(doc.get("radius", 0.04))
        self.height = float(doc.get("height", 0.1))
        if not (0 < self.wall < 1 and 0 < self.radius < 10 and 0 < self.height < 10):
            P.fail(f"{where}: wall, radius and height are positive metres (inner radius, inner height)")
        self.size = np.zeros(3)
        self.hull: np.ndarray | None = None
        self.looked = 0.0  # how far apart the points were that looked for thin walls
        w, r, h = self.wall, self.radius, self.height
        if self.shape == "cup":
            self.verts, self.faces = revolve([(0, 0), (r + w, 0), (r + w, h + w), (r, h + w), (r, w), (0, w)])
        elif self.shape == "bowl":
            arc = np.linspace(0, math.pi / 2, 17)
            outer = [((r + w) * math.sin(a), (h + w) * (1 - math.cos(a))) for a in arc]
            inner = [(r * math.sin(a), w + h * (1 - math.cos(a))) for a in arc[::-1]]
            self.verts, self.faces = revolve(outer + inner)
        elif self.shape in ("tray", "box"):
            self.size = M.numbers(doc.get("size"), 3, f"{where} size")
            if (self.size <= 0).any():
                P.fail(f"{where}: size is three positive metres")
            if self.shape == "tray":
                self.verts, self.faces = tray_mesh(self.size, w)
            else:
                x, y, z = self.size
                self.verts, self.faces = box_mesh([-x / 2, -y / 2, 0], [x / 2, y / 2, z])
        else:
            mesh = doc.get("mesh")
            if mesh not in inputs:
                P.fail(f"{where}: mesh names a .obj or .stl among the call's inputs")
            self.verts, self.faces = read_mesh(mesh)
            from scipy.spatial import ConvexHull  # noqa: PLC0415
            self.hull = ConvexHull(self.verts).equations
        self.pivot = M.numbers(doc.get("pivot", [0, 0, 0]), 3, f"{where} pivot")
        self.pos = M.numbers(doc.get("pos", [0, 0, 0]), 3, f"{where} pos")
        self.quat = turn(doc, where)
        self.path = doc.get("path")
        self.follows = doc.get("body")
        if self.path is not None and self.follows is not None:
            P.fail(f"{where}: give path (a schedule) or body (a body of the trace), not both")
        self.keys: tuple[np.ndarray, np.ndarray, np.ndarray] | None = None
        if self.path is not None:
            self.keys = path_keys(self.path, self, where)

    def wall_mesh(self, standoff: float) -> tuple[np.ndarray, np.ndarray]:
        """The surface the solver samples. Liquid particles rest ``standoff`` away from sampled walls, so each wall is
        sampled that far behind its true face and the liquid's face lands on it."""
        w, r, h, s = self.wall, self.radius, self.height, standoff
        out = max(w, s + 1e-4)
        if self.shape == "cup":
            return revolve([(0, w - out), (r + out, w - out), (r + out, h + w), (r + s, h + w), (r + s, w - s), (0, w - s)])
        if self.shape == "bowl":
            arc = np.linspace(0, math.pi / 2, 17)
            outer = [((r + out) * math.sin(a), h + w - (h + out) * math.cos(a)) for a in arc]
            return revolve(outer + [((r + s) * math.sin(a), h + w - (h + s) * math.cos(a)) for a in arc[::-1]])
        if self.shape == "tray":
            verts, faces = tray_mesh(self.size + np.array([2 * s, 2 * s, s]), out)
            return verts + np.array([0, 0, w - s - out]), faces
        by = np.full(len(self.faces), s)  # a box is solid
        if self.hull is not None:
            by, self.looked = wall_offsets(self.verts, self.faces, self.hull, s)
        return shifted(self.verts, self.faces, by), self.faces

    @property
    def moving(self) -> bool:
        return self.keys is not None and len(self.keys[0]) > 1

    def pose(self, t: float) -> tuple[np.ndarray, np.ndarray]:
        """The origin's position and the rotation (w, x, y, z) at ``t``, held past the ends."""
        if self.keys is None:
            return self.pos, self.quat
        times, pos, quat = self.keys
        k = int(np.clip(np.searchsorted(times, t, "right") - 1, 0, max(len(times) - 2, 0)))
        if len(times) == 1:
            return pos[0], quat[0]
        u = float(np.clip((t - times[k]) / max(times[k + 1] - times[k], 1e-12), 0, 1))
        q = slerp(quat[k], quat[k + 1], u)
        if self.path is None:
            return pos[k] + u * (pos[k + 1] - pos[k]), q
        # a schedule moves the pivot in a straight line and turns the body about it
        a, b = (pos[i] + rotate(quat[i], self.pivot) for i in (k, k + 1))
        return a + u * (b - a) - rotate(q, self.pivot), q

    def local(self, x: np.ndarray, t: float) -> np.ndarray:
        pos, quat = self.pose(t)
        return (x - pos) @ matrix(quat)

    def holds(self, x: np.ndarray, t: float, margin: float) -> np.ndarray:
        """Which points are in the container: between its floor and its rim (plus ``margin``), within its walls."""
        p = self.local(x, t)
        if self.shape == "box":
            return np.zeros(len(p), bool)
        if self.shape == "mesh":
            return (p @ self.hull[:, :3].T + self.hull[:, 3] <= 1e-9).all(axis=1)
        return self.cavity(p, 0.0, margin)

    def cavity(self, p: np.ndarray, inset: float, above: float = 0.0) -> np.ndarray:
        z = p[:, 2] - self.wall
        inside = (z >= inset - self.wall * 0.5 * (inset == 0)) & (z <= self.height_inner - inset + above)
        if self.shape == "tray":
            return inside & (np.abs(p[:, :2]) <= self.size[:2] / 2 - inset + self.wall * 0.5 * (inset == 0)).all(axis=1)
        r = np.hypot(p[:, 0], p[:, 1])
        slack = self.wall * 0.5 * (inset == 0)
        if self.shape == "cup":
            return inside & (r <= self.radius - inset + slack)
        down = np.clip((self.height_inner - z) / self.height_inner, 0, None)  # an ellipsoid bowl
        return inside & ((r / (self.radius - inset + slack)) ** 2 + (down * self.height_inner /
                                                                     (self.height_inner - inset + slack)) ** 2 <= 1)

    @property
    def height_inner(self) -> float:
        return float(self.size[2]) if self.shape == "tray" else self.height


# -- turning ---------------------------------------------------------------------------------------------------

def matrix(q: np.ndarray) -> np.ndarray:
    w, x, y, z = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
                     [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
                     [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])


def rotate(q: np.ndarray, v: np.ndarray) -> np.ndarray:
    return matrix(q) @ np.asarray(v, float)


def multiply(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    w, v, s, u = a[0], a[1:], b[0], b[1:]
    return np.r_[w * s - v @ u, w * u + s * v + np.cross(v, u)]


def slerp(a: np.ndarray, b: np.ndarray, u: float) -> np.ndarray:
    d = float(a @ b)
    if d < 0:
        b, d = -b, -d
    if d > 1 - 1e-9:
        q = a + u * (b - a)
    else:
        th = math.acos(min(d, 1.0))
        q = (math.sin((1 - u) * th) * a + math.sin(u * th) * b) / math.sin(th)
    return q / np.linalg.norm(q)


def turn(doc: Mapping[str, Any], where: str) -> np.ndarray:
    """``quat`` [w, x, y, z], or ``euler_deg`` [x, y, z] turned about the fixed x, then y, then z axis."""
    if doc.get("quat") is not None and doc.get("euler_deg") is not None:
        P.fail(f"{where}: give quat or euler_deg, not both")
    if doc.get("quat") is not None:
        q = M.numbers(doc["quat"], 4, f"{where} quat")
        if np.linalg.norm(q) < 1e-6:
            P.fail(f"{where}: quat [w, x, y, z] is not zero")
        return q / np.linalg.norm(q)
    q = np.array([1.0, 0, 0, 0])
    for axis, deg in enumerate(M.numbers(doc.get("euler_deg", [0, 0, 0]), 3, f"{where} euler_deg")):
        half = math.radians(deg) / 2
        q = multiply(np.r_[math.cos(half), np.eye(3)[axis] * math.sin(half)], q)
    return q


def path_keys(path: Any, body: Body, where: str) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """A schedule of {t, pos?, euler_deg? or quat?}: a missing pos stays, and a turn is about ``pivot`` (a point in the
    body's frame), so a jug tips about its lip when its lip is the pivot."""
    if not isinstance(path, list) or not path or not all(isinstance(k, Mapping) and "t" in k for k in path):
        P.fail(f"{where}: path is a list of {{t, pos, euler_deg or quat}}")
    times = np.array([float(k["t"]) for k in path])
    if not np.isfinite(times).all() or (np.diff(times) <= 0).any():
        P.fail(f"{where}: path times rise")
    quats = np.array([turn(k, f"{where} path[{i}]") if ("quat" in k or "euler_deg" in k) else body.quat
                      for i, k in enumerate(path)])
    pos = np.array([M.numbers(k.get("pos", body.pos), 3, f"{where} path[{i}].pos") + body.pivot - rotate(q, body.pivot)
                    for i, (k, q) in enumerate(zip(path, quats))])
    return times, pos, quats


def follow_trace(bodies: Sequence[Body], params: Mapping[str, Any]) -> None:
    """Each container that names a ``body`` takes that body's recorded motion: one row of a physics trace (``t`` and
    ``qpos``) replayed through the model's kinematics. ``pos`` and the turn are the container's place in the body."""
    wanted = [b for b in bodies if b.follows is not None]
    if not wanted:
        if params.get("trace"):
            P.fail("params.trace moves no container: name its body in scene bodies[].body")
        return
    if not (params.get("trace") and params.get("model")):
        P.fail("scene bodies[].body follows a recorded body: send params.trace (the .npz a physics run wrote, with t and "
               "qpos) and params.model (the .xml it ran)")
    import mujoco  # noqa: PLC0415 - the graphics set
    try:
        with np.load(params["trace"]) as npz:
            times, qpos = np.asarray(npz["t"], float), np.asarray(npz["qpos"], float)
    except (OSError, KeyError, ValueError) as e:
        P.fail(f"params.trace is the .npz a physics run wrote, with t and qpos ({e})")
    row = int(params.get("row", 0))
    if qpos.ndim == 3:
        if not 0 <= row < len(qpos):
            P.fail(f"params.row is 0 to {len(qpos) - 1}: the trace holds {len(qpos)} rows")
        qpos = qpos[row]
    times = times.reshape(-1)
    try:
        model = mujoco.MjModel.from_xml_path(str(params["model"]))
    except ValueError as e:
        P.fail(f"params.model does not load in MuJoCo: {str(e)[:300]}")
    if qpos.shape != (len(times), model.nq):
        P.fail(f"params.trace holds qpos {qpos.shape} for {len(times)} times, and params.model has nq {model.nq}: send the "
               "model that made the trace")
    ids = {}
    for b in wanted:
        ids[b.name] = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, str(b.follows))
        if ids[b.name] < 0:
            names = [model.body(i).name for i in range(1, model.nbody)]
            P.fail(f"scene body {b.follows!r} is not in the model; it has {', '.join(n for n in names if n)[:300]}")
    data = mujoco.MjData(model)
    seen: dict[str, list[tuple[np.ndarray, np.ndarray]]] = {b.name: [] for b in wanted}
    for q in qpos:
        data.qpos[:] = q
        mujoco.mj_kinematics(model, data)
        for b in wanted:
            xpos, xquat = data.xpos[ids[b.name]].copy(), data.xquat[ids[b.name]].copy()
            seen[b.name].append((xpos + rotate(xquat, b.pos), multiply(xquat, b.quat)))
    for b in wanted:
        b.keys = (times - times[0], np.array([p for p, _ in seen[b.name]]), np.array([q for _, q in seen[b.name]]))


# -- liquid ----------------------------------------------------------------------------------------------------

def particle_volume(radius: float) -> float:
    return PACKING * (2 * radius) ** 3


def lattice(lo: np.ndarray, hi: np.ndarray, step: float) -> np.ndarray:
    axes = [np.arange(a + step / 2, b - step / 2 + 1e-9, step) for a, b in zip(lo, hi)]
    if min(len(a) for a in axes) == 0:
        return np.zeros((0, 3))
    if np.prod([len(a) for a in axes], dtype=float) > 8 * PARTICLES_MAX:
        P.fail(f"the liquid is past {PARTICLES_MAX:,} particles: raise params.radius (a particle's radius) or use less liquid")
    # z slowest: the first points are the lowest layers, as a container fills
    z, y, x = np.meshgrid(axes[2], axes[1], axes[0], indexing="ij")
    return np.c_[x.ravel(), y.ravel(), z.ravel()]


def fill(doc: Mapping[str, Any], index: int, bodies: Sequence[Body], radius: float) -> np.ndarray:
    """One liquid's start positions, one diameter apart: looser than it settles, so nothing starts squeezed and it sinks the last
    tenth by itself in the first moments. Packed as tight as it settles, a cup, a tub and a jug 10 to 38 particles deep flew apart
    within 6 ms, and a water column 16 deep shot forward (22 Dec 2026). Only a container named so full that a loose liquid
    does not fit starts packed."""
    try:
        return packed(doc, index, bodies, radius, 2 * radius)
    except P.PhysicsFailure:
        return packed(doc, index, bodies, radius, 2 * radius * PACKING ** (1 / 3))


def packed(doc: Mapping[str, Any], index: int, bodies: Sequence[Body], radius: float, step: float) -> np.ndarray:
    """The start positions of one liquid: a container filled to ``volume_ml`` or ``level`` m, or a ``box`` or
    ``cylinder`` in the world."""
    where = f"scene fluid[{index}]"

    def lowest(pts: np.ndarray, volume_ml: Any, what: str) -> np.ndarray:
        """The whole particles nearest to a named volume, from the bottom up: the same amount at every radius."""
        want = int(round(float(volume_ml) * 1e-6 / particle_volume(radius)))
        if not 1 <= want <= len(pts):
            P.fail(f"{where}: {what} holds {len(pts) * particle_volume(radius) * 1e6:.0f} ml at params.radius {radius} "
                   "(whole particles): ask for between one particle and that")
        return pts[:want]

    if doc.get("in") is None:
        if doc.get("box") is not None:
            b = M.numbers(doc["box"], 6, f"{where} box")
            pts = lattice(b[:3], b[3:], step)
            return pts if doc.get("volume_ml") is None else lowest(pts, doc["volume_ml"], "the box")
        if doc.get("cylinder") is not None:
            x, y, z, r, h = M.numbers(doc["cylinder"], 5, f"{where} cylinder")
            pts = lattice(np.array([x - r, y - r, z]), np.array([x + r, y + r, z + h]), step)
            pts = pts[np.hypot(pts[:, 0] - x, pts[:, 1] - y) <= r - radius]
            return pts if doc.get("volume_ml") is None else lowest(pts, doc["volume_ml"], "the cylinder")
        P.fail(f"{where}: name a container to fill (in, with volume_ml or level), a box [x0, y0, z0, x1, y1, z1] or a "
               "cylinder [x, y, z, r, h]")
    body = next((b for b in bodies if b.name == doc["in"]), None)
    if body is None or body.shape not in ("cup", "bowl", "tray"):
        P.fail(f"{where}: in names a cup, bowl or tray of the scene; fill a mesh with a box or cylinder of liquid instead")
    pos, quat = body.pose(0.0)
    if matrix(quat)[2, 2] < 0.999:
        P.fail(f"{where}: {body.name} starts tilted; start it upright and tilt it on its path")
    half = body.size[:2] / 2 if body.shape == "tray" else np.array([body.radius, body.radius])
    # the lattice is centred on the container's axis, so the fill is symmetric
    n = np.maximum(np.floor((half - radius) / step + 0.5), 1)
    span = n * step
    pts = lattice(np.r_[-span, body.wall + radius - step / 2], np.r_[span, body.wall + body.height_inner], step)
    pts = pts[body.cavity(pts, radius * 0.98)]
    if len(np.unique(np.round(pts[:, 0], 9))) < 5:
        P.fail(f"{where}: {body.name} is under 5 particles across; lower params.radius (a cup wants 10 or more)")
    if (doc.get("volume_ml") is None) == (doc.get("level") is None):
        P.fail(f"{where}: give volume_ml or level (metres above the container's floor), one of them")
    volume = doc.get("volume_ml")
    if volume is None:
        volume = int((pts[:, 2] <= body.wall + float(doc["level"])).sum()) * particle_volume(radius) * 1e6
    pts = lowest(pts, volume, f"{body.name}, below its rim,")
    return pts @ matrix(quat).T + pos


def clear_of_sheets(bodies: Sequence[Body], points: np.ndarray, radius: float) -> None:
    """A mesh that is an open sheet has no inside, so its samples may land on the liquid's side: refused before the run."""
    from scipy.spatial import cKDTree  # noqa: PLC0415
    for b in bodies:
        if b.shape != "mesh" or not len(points):
            continue
        edges = np.sort(np.concatenate([b.faces[:, [0, 1]], b.faces[:, [1, 2]], b.faces[:, [2, 0]]]), axis=1)
        if (np.unique(edges, axis=0, return_counts=True)[1] % 2 == 0).all():
            continue
        wall, _, step = spread(*b.wall_mesh(STANDOFF * radius), radius)
        if cKDTree(wall).query(b.local(points, 0.0))[0].min() < max(radius, 0.75 * step):
            P.fail(f"{b.name} is an open surface without an inside, and liquid starts against it: give the mesh a wall "
                   "(a closed surface with an inner and an outer face), or use the shape cup, bowl or tray")


def inflows(scene: Mapping[str, Any], seconds: float) -> list[dict[str, Any]]:
    out = []
    for i, f in enumerate(scene.get("inflow") or []):
        where = f"scene inflow[{i}]"
        pos = M.numbers(f.get("pos"), 3, f"{where} pos")
        way = M.numbers(f.get("direction", [0, 0, -1]), 3, f"{where} direction")
        r, speed = float(f.get("radius", 0)), float(f.get("speed", 0))
        start, stop = float(f.get("start", 0)), min(float(f.get("stop", seconds)), seconds)
        if np.linalg.norm(way) < 1e-9 or not 0 < r <= 1 or not 0 < speed <= 20 or not 0 <= start < stop:
            P.fail(f"{where}: pos, direction, radius (m), speed (m/s, at most 20) and start before stop (s)")
        out.append({"pos": pos, "way": way / np.linalg.norm(way), "radius": r, "speed": speed, "start": start, "stop": stop})
    return out


def liquid(params: Mapping[str, Any]) -> tuple[float, float, float, float]:
    """Density, viscosity, the viscosity it meets a wall with, and surface tension. None of
    them knows the particle's size."""
    density, viscosity = MATERIALS[params.get("material", "water")]
    own = float(params.get("viscosity", viscosity))
    least = 0.0 if "viscosity" in params else VISCOSITY_LEAST
    return (float(params.get("density", density)), max(own, least), max(own, WALL_LEAST),
            float(params.get("surface_tension", 0.0)))


# -- the solver --------------------------------------------------------------------------------------------------

def load_solver() -> Any:
    """SPlisHSPlasH with one OpenGL dispatcher. Its wheel carries its own libGLdispatch and also needs the system's
    libGL, which loads a second one; the two together crash the import (3.0.0 on Ubuntu 24.04, 21 Dec 2026). So the
    process starts again with the wheel's own copies under the system's names. No window is ever opened."""
    if os.environ.get("SPH_FLUID_GL") != "1":
        import importlib.util  # noqa: PLC0415
        spec = importlib.util.find_spec("pysplishsplash")
        if spec is None or not spec.origin:
            P.fail("this engine has no SPlisHSPlasH (pip install pysplishsplash==3.0.0): use the hosted image", "TOOL_MISSING")
        links = tempfile.mkdtemp(prefix="sphgl")
        held = Path(spec.origin).parent / "pysplishsplash.libs"
        for lib in ("GLdispatch", "GLX", "OpenGL"):
            for found in held.glob(f"lib{lib}-*"):
                os.symlink(found, os.path.join(links, f"lib{lib}.so.0"))
        old = os.environ.get("LD_LIBRARY_PATH")
        # waiting threads sleep: spinning ones starve each other when two calls share a machine
        env = {"OMP_NUM_THREADS": str(min(THREADS_MAX, cores())), "OMP_WAIT_POLICY": "passive", **os.environ,
               "SPH_FLUID_GL": "1", "LD_LIBRARY_PATH": f"{links}:{old}" if old else links}
        os.execve(sys.executable, [sys.executable, "-I", os.path.abspath(__file__), *sys.argv[1:]], env)
    import pysplishsplash  # noqa: PLC0415
    return pysplishsplash


def write_obj(path: Path, verts: np.ndarray, faces: np.ndarray) -> None:
    path.write_text("".join(f"v {x:.7f} {y:.7f} {z:.7f}\n" for x, y, z in verts)
                    + "".join(f"f {a + 1} {b + 1} {c + 1}\n" for a, b, c in faces))


def bgeo(points: np.ndarray) -> bytes:
    """Points at rest in Houdini's version 5 .bgeo, which the solver's reader (Partio) takes; its Python writer takes
    one point only."""
    head = struct.pack(">4sc10i", b"Bgeo", b"V", 5, len(points), 0, 0, 0, 0, 0, 0, 0, 0)
    return head[:-4] + np.c_[points, np.ones(len(points))].astype(">f4").tobytes() + b"\x00\xff"


def simulate(scene: Mapping[str, Any], bodies: Sequence[Body], points: np.ndarray, streams: Sequence[Mapping[str, Any]],
             domain: np.ndarray, params: Mapping[str, Any], density: float, viscosity: float, drag: float,
             tension: float) -> dict[str, Any]:
    sph = load_solver()
    radius, seconds, fps = float(params["radius"]), float(params["seconds"]), float(params.get("fps", 30))
    gravity = M.numbers(params.get("gravity", [0, 0, -9.81]), 3, "params.gravity")
    work = Path(tempfile.mkdtemp(prefix="sph"))
    rigid = []
    order = sorted(bodies, key=lambda b: b.moving)

    def boundary(name: str, pos: np.ndarray, quat: np.ndarray, animated: bool) -> dict[str, Any]:
        half = float(np.linalg.norm(quat[1:]))
        axis = quat[1:] / half if half > 1e-9 else np.array([1.0, 0, 0])
        return {"geometryFile": str(work / name), "translation": pos.tolist(), "rotationAxis": axis.tolist(),
                "rotationAngle": 2 * math.atan2(half, float(quat[0])), "scale": [1, 1, 1], "isDynamic": False,
                "isWall": False, "isAnimated": animated, "samplingMode": 1}

    lo, hi = domain[:3], domain[3:]
    standoff = STANDOFF * radius
    walls = box_mesh(lo - standoff, np.r_[hi[:2] + standoff, hi[2]])
    write_obj(work / "walls.obj", walls[0], np.array([f for f in walls[1] if not (walls[0][f][:, 2] == hi[2]).all()]))
    rigid.append(boundary("walls.obj", np.zeros(3), np.array([1.0, 0, 0, 0]), False))
    for i, b in enumerate(order):
        write_obj(work / f"b{i}.obj", *b.wall_mesh(standoff))
        rigid.append(boundary(f"b{i}.obj", *b.pose(0.0), b.moving))
    dt_max = float(params.get("dt", min(0.004, 0.4 * 2 * radius)))  # 2.5 m/s crosses one particle diameter a step
    doc: dict[str, Any] = {
        "Configuration": {"particleRadius": radius, "sim2D": False, "timeStepSize": min(dt_max, 0.0005), "stopAt": seconds,
                          "gravitation": gravity.tolist(), "simulationMethod": 4, "boundaryHandlingMethod": 0,
                          "enableZSort": False, "cflMethod": 1, "cflFactor": 0.5, "cflMinTimeStepSize": 1e-6,
                          "cflMaxTimeStepSize": dt_max,
                          "DFSPH": {"maxIterations": 100, "maxError": 0.05, "maxIterationsV": 100, "maxErrorV": 0.1,
                                    "enableDivergenceSolver": True}},
        "RigidBodies": rigid,
        "Materials": [{"id": "Fluid", "density0": density, "viscosityMethod": 6, "maxEmitterParticles": 0,
                       # read only inside this group: at the material's own level the solver ignores both in silence
                       # it starts from its last change and stops on the error summed over all particles: at its own
                       # 0.01 a lone droplet kept its last push, gained speed step by step and half the pours blew up
                       "Weiler et al. 2018": {"viscosity": viscosity, "viscosityBoundary": drag,
                                              "viscoMaxIter": 200, "viscoMaxError": VISCOSITY_ERROR}}]}
    if tension:
        # implicit cohesion of Jeske et al. 2023: steady where the solver's explicit methods blew a honey pour apart
        doc["Materials"][0].update({"surfaceTensionMethod": 4, "Jeske et al. 2023": {
            "surfaceTension": tension / COHESION, "surfaceTensionBoundary": 0.0, "surfaceTensionViscosity": 0.0,
            "surfaceTensionViscosityBoundary": 0.0, "surfaceTensionXSPH": 0.0, "surfaceTensionMaxIter": 200,
            "surfaceTensionMaxError": TENSION_ERROR}})
    if len(points):
        (work / "fluid.bgeo").write_bytes(bgeo(points))
        doc["FluidModels"] = [{"id": "Fluid", "particleFile": str(work / "fluid.bgeo"), "translation": [0, 0, 0],
                               "rotationAxis": [1, 0, 0], "rotationAngle": 0, "scale": [1, 1, 1]}]
    if streams:
        most = sum(math.ceil(1.5 * math.pi * s["radius"] ** 2 * s["speed"] * (s["stop"] - s["start"])
                             / particle_volume(radius)) + 200 for s in streams)
        doc["Materials"][0]["maxEmitterParticles"] = int(most)
        doc["Emitters"] = []
        for s in streams:
            axis = np.cross([1.0, 0, 0], s["way"])
            axis = axis / np.linalg.norm(axis) if np.linalg.norm(axis) > 1e-9 else np.array([0, 0, 1.0])
            across = max(int(round(s["radius"] / radius)), 1)
            doc["Emitters"].append({"id": "Fluid", "type": 1, "width": across, "height": across,
                                    "translation": s["pos"].tolist(), "rotationAxis": axis.tolist(),
                                    "rotationAngle": math.acos(float(np.clip(s["way"][0], -1, 1))), "velocity": s["speed"],
                                    "emitStartTime": s["start"], "emitEndTime": s["stop"]})
    (work / "scene.json").write_text(json.dumps(doc))
    base = sph.Exec.SimulatorBase()
    base.init(useGui=False, sceneFile=str(work / "scene.json"), outputDir=str(work / "o"))
    base.initSimulation()
    sim, clock = sph.Simulation.getCurrent(), sph.TimeManager.getCurrent()
    fluid = sim.getFluidModel(0)
    movers = [(i + 1, b) for i, b in enumerate(order) if b.moving]

    def place(t: float) -> None:
        """Every moving container where it is at ``t``, with the speed it has there: the walls drag the liquid."""
        h = 1e-4
        for i, b in movers:
            rb = sim.getBoundaryModel(i).getRigidBodyObject()
            pos, quat = b.pose(t)
            rb.setPosition(pos.astype(np.float32))
            rb.setRotation(np.r_[quat[1:], quat[0]].astype(np.float32))
            (pa, qa), (pb, qb) = b.pose(max(t - h, 0.0)), b.pose(t + h)
            span = t + h - max(t - h, 0.0)
            spin = multiply(qb, qa * np.array([1, -1, -1, -1]))
            spin = spin if spin[0] >= 0 else -spin
            rb.setVelocity(((pb - pa) / span).astype(np.float32))
            rb.setAngularVelocity((2 * spin[1:] / span).astype(np.float32))
        if movers:
            base.updateBoundaryParticles(True)

    def read() -> np.ndarray:
        n = fluid.numActiveParticles()
        return np.array(fluid.getFieldBuffer("position"), dtype=np.float32).reshape(-1, 3)[:n] if n else np.zeros((0, 3), np.float32)

    count = int(round(seconds * fps))
    frames, last, steps = [points.astype(np.float32)], [0.0, points.astype(np.float32)], [0]
    failed: list[BaseException] = []

    def after_step() -> None:
        # the solver picks its own step length, so each sample is read between the two steps around it
        if failed:
            return
        try:
            now, x = clock.getTime(), read()
            steps[0] += 1
            while len(frames) <= count and len(frames) / fps <= now + 1e-9:
                u = (len(frames) / fps - last[0]) / max(now - last[0], 1e-12)
                mid = x.copy()
                mid[:len(last[1])] = last[1] + np.float32(u) * (x[:len(last[1])] - last[1])
                frames.append(mid)
            fastest = np.linalg.norm(x[:len(last[1])] - last[1], axis=1).max(initial=0) / max(now - last[0], 1e-9)
            if not np.isfinite(fastest) or fastest > SPEED_MAX:
                P.fail(f"the liquid blew apart at {now:.4f} s ({fastest:.0f} m/s): it starts squeezed or a container moves "
                       "through it. Leave a particle diameter between liquid and walls, slow the path, or lower params.dt",
                       "UNSTABLE")
            last[:] = [now, x]
            place(now)
        except Exception as e:  # noqa: BLE001 - raised again once the solver returns
            failed.append(e)
            base.setValueFloat(base.STOP_AT, 1e-9)  # the solver's loop ends at its next step

    base.addTimeStepCB(after_step)
    started = time.perf_counter()
    base.runSimulation()
    if failed:
        raise failed[0]
    if len(frames) == count:
        frames.append(last[1])
    times = np.arange(len(frames)) / fps
    n = fluid.numActiveParticles()
    dens = np.array(fluid.getFieldBuffer("density"), dtype=np.float64).reshape(-1)[:n]
    vel = np.array(fluid.getFieldBuffer("velocity"), dtype=np.float64).reshape(-1, 3)[:n]
    most = max(len(f) for f in frames)
    pos = np.full((len(frames), most, 3), np.nan, np.float32)
    for k, f in enumerate(frames):
        pos[k, :len(f)] = f
    edges = sum(sim.getBoundaryModel(i).numberOfParticles() for i in range(sim.numberOfBoundaryModels()))
    return {"t": np.asarray(times), "positions": pos, "density": dens, "velocity": vel, "steps": steps[0],
            "boundary_particles": int(edges), "solve_s": round(time.perf_counter() - started, 2)}


# -- accounts ----------------------------------------------------------------------------------------------------

def account(bodies: Sequence[Body], ran: Mapping[str, Any], domain: np.ndarray, radius: float) -> dict[str, Any]:
    """Millilitres in each container, spilled and in the air at every sample. In the air is outside every container,
    faster than 0.2 m/s and more than two diameters above the floor; what is left outside is spilled."""
    pos, t = ran["positions"], ran["t"]
    ml = particle_volume(radius) * 1e6
    holders = [b for b in bodies if b.shape in HOLDERS]
    held = np.zeros((len(t), len(holders)))
    spilled, air, outside, total = np.zeros(len(t)), np.zeros(len(t)), np.zeros(len(t), int), np.zeros(len(t))
    lo, hi = domain[:3] - 2 * radius, np.r_[domain[3:5] + 2 * radius, np.inf]
    for k in range(len(t)):
        live = np.isfinite(pos[k, :, 0])
        x = pos[k, live].astype(np.float64)
        total[k] = len(x) * ml
        free = np.ones(len(x), bool)
        for j, b in enumerate(holders):
            inside = free & b.holds(x, float(t[k]), radius)
            held[k, j] = inside.sum() * ml
            free &= ~inside
        outside[k] = int(((x < lo) | (x > hi)).any(axis=1).sum())
        before = pos[max(k - 1, 0), np.flatnonzero(live)].astype(np.float64)
        span = float(t[k] - t[k - 1]) if k else 1.0
        speed = np.nan_to_num(np.linalg.norm(x - before, axis=1) / max(span, 1e-9))
        flying = free & (speed > 0.2) & (x[:, 2] > domain[2] + 4 * radius)
        air[k], spilled[k] = flying.sum() * ml, (free & ~flying).sum() * ml
    return {"names": [b.name for b in holders], "held": held, "spilled": spilled, "air": air, "outside": outside, "total": total}


def level(body: Body, x: np.ndarray, t: float, radius: float) -> float | None:
    """The liquid's surface above the container's floor: the median height of the highest particle in each column."""
    p = body.local(x[body.holds(x, t, radius)], t)
    if len(p) < 20 or matrix(body.pose(t)[1])[2, 2] < 0.999 or body.shape == "mesh":
        return None
    cell = np.floor(p[:, :2] / (3 * radius)).astype(int)
    tops: dict[tuple[int, int], float] = {}
    for c, z in zip(map(tuple, cell), p[:, 2]):
        tops[c] = max(tops.get(c, -1.0), z)
    # the topmost centres of a column 1.5 diameters wide sit half a spacing below the surface
    return float(np.median(list(tops.values()))) + radius * PACKING ** (1 / 3) - body.wall


def run(spec: Mapping[str, Any]) -> dict[str, Any]:
    started, params = time.perf_counter(), dict(spec["params"])
    scene = M.read_json(params.get("scene"), SCENE, "scene")
    unknown = set(scene) - {"schema", "domain", "bodies", "fluid", "inflow"}
    if unknown:
        P.fail(f"scene holds domain, bodies, fluid and inflow, not {', '.join(sorted(unknown))}")
    radius = params["radius"] = float(params.get("radius", 0.003))
    seconds, fps = float(params["seconds"]), float(params.get("fps", 30))
    if round(seconds * fps) < 1 or seconds * fps > SAMPLES_MAX:
        P.fail(f"params.seconds times params.fps is 1 to {SAMPLES_MAX:,} samples")
    density, viscosity, drag, tension = liquid(params)
    domain = M.numbers(scene.get("domain"), 6, "scene domain [x0, y0, z0, x1, y1, z1]")
    if (domain[3:] - domain[:3] < 10 * radius).any():
        P.fail("scene domain is [x0, y0, z0, x1, y1, z1], at least 10 particle radii a side")
    docs = scene.get("bodies") or []
    if len(docs) > BODIES_MAX:
        P.fail(f"scene bodies is at most {BODIES_MAX}")
    bodies = [Body(doc, i, spec.get("inputs") or []) for i, doc in enumerate(docs)]
    if len({b.name for b in bodies}) != len(bodies):
        P.fail("scene bodies have a name each, no two the same")
    follow_trace(bodies, params)
    parts = [fill(doc, i, bodies, radius) for i, doc in enumerate(scene.get("fluid") or [])]
    points = np.concatenate(parts) if parts else np.zeros((0, 3))
    streams = inflows(scene, seconds)
    if not len(points) and not streams:
        P.fail("scene has no liquid: add fluid (a filled container, a box or a cylinder) or inflow")
    if len(points) > PARTICLES_MAX:
        P.fail(f"{len(points):,} particles are past {PARTICLES_MAX:,}: raise params.radius or use less liquid")
    if len(points) and ((points < domain[:3]) | (points > domain[3:])).any():
        P.fail("scene fluid starts outside the domain: widen the domain or move the liquid")
    clear_of_sheets(bodies, points, radius)
    ran = simulate(scene, bodies, points, streams, domain, params, density, viscosity, drag, tension)
    pos, t = ran["positions"], ran["t"]
    finite = bool(np.isfinite(pos[-1]).all() and np.isfinite(ran["density"]).all())
    books = account(bodies, ran, domain, radius)
    # only squeezing counts: a free surface always reads under the rest density
    squeeze = float(np.mean(np.maximum(ran["density"] / density - 1, 0))) if finite else math.inf
    end = pos[-1][np.isfinite(pos[-1][:, 0])].astype(float)
    total = float(books["total"][-1])
    share = {n: M.rnd(books["held"][-1, j] / total, 4) for j, n in enumerate(books["names"])}
    vel = ran["velocity"]
    checks = {"finite": finite, "inside_domain": int(books["outside"].max()) == 0,
              "density": squeeze <= float(params.get("density_tolerance", 0.02))}
    row = {"id": "r0", "particles": int(len(end)), "volume_ml": M.rnd(total, 3),
           "start_ml": M.rnd(books["total"][0], 3), "inflow_ml": M.rnd(total - books["total"][0], 3),
           "container_ml": {n: M.rnd(books["held"][-1, j], 3) for j, n in enumerate(books["names"])},
           "container_fraction": share, "spilled_ml": M.rnd(books["spilled"][-1], 3),
           "spilled_fraction": M.rnd(books["spilled"][-1] / total, 4), "airborne_ml": M.rnd(books["air"][-1], 3),
           "level_m": {b.name: M.rnd(level(b, end, float(t[-1]), radius), 5) for b in bodies if b.shape in HOLDERS},
           "outside_domain_max": int(books["outside"].max()), "density_error_mean": M.rnd(squeeze, 5),
           "speed_mean": M.rnd(np.mean(np.linalg.norm(vel, axis=1)), 5),
           "kinetic_j": M.rnd(0.5 * density * particle_volume(radius) * float(np.sum(vel ** 2)), 7), **M.verdict(checks)}
    arrays = {"t": t, "positions": pos, "container_ml": books["held"], "spilled_ml": books["spilled"],
              "airborne_ml": books["air"], "container_names": np.asarray(books["names"], dtype=str),
              "container_pos": np.array([[b.pose(float(s))[0] for b in bodies] for s in t]).reshape(len(t), len(bodies), 3),
              "container_quat": np.array([[b.pose(float(s))[1] for b in bodies] for s in t]).reshape(len(t), len(bodies), 4)}
    P.OUT.mkdir(exist_ok=True)
    P.write_trace(arrays, P.OUT / "particles.npz")
    for b in bodies:
        if b.shape != "mesh":
            (P.OUT / "bodies").mkdir(exist_ok=True)
            write_obj(P.OUT / "bodies" / f"{b.name}.obj", b.verts, b.faces)
    (P.OUT / "measures.json").write_text(json.dumps({"measures": ["fluid"], "rows": [row]}, sort_keys=True))
    report = {"op": "fluid.sph", "engine": "SPlisHSPlasH 3.0.0 (DFSPH)", "verdict": row["verdict"], "failed": row["failed"],
              "radius_m": radius, "density": density, "viscosity_m2_s": viscosity, "wall_viscosity_m2_s": drag,
              "surface_tension_n_m": tension, "steps": ran["steps"],
              "threads": int(os.environ.get("OMP_NUM_THREADS", 0)),
              "mesh_walls_looked_at_every_m": {b.name: M.rnd(b.looked, 5) for b in bodies if b.shape == "mesh"},
              "boundary_particles": ran["boundary_particles"], "solve_s": ran["solve_s"], "coupling": "one way",
              "s_call": round(time.perf_counter() - started, 2), "output_hash": P.arrays_hash(arrays).hexdigest()}
    (P.OUT / "report.json").write_text(json.dumps(report, sort_keys=True, indent=1))
    return report


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] != "pour":
        print("usage: sph_fluid.py pour <spec json>", file=sys.stderr)
        return 2
    return P.run_verb(lambda: run(json.loads(argv[1])))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
