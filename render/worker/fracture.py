"""``mesh.fracture``: a solid cut into convex Voronoi pieces, written as OBJ pieces and as a MuJoCo model whose pieces
are free bodies, so ``physics.run`` drops, hits or shatters it.

    python fracture.py cut <spec json>

This is the pre-fracture practice of game and film destruction (Blender's Cell Fracture, Houdini's Voronoi
Fracture): the cut is decided before the run and the pieces then fly apart under rigid contact. It does not predict
where a crack runs in a real material; that needs a fracture-mechanics solver.

The solid is ``box`` [sx, sy, sz] (centred on the origin) or ``mesh``, a closed .obj. A concave one (an L, a wall with an
opening, a column with a hole) is first cut into convex parts along the planes of its own faces at its inward edges
(``convex_parts``, exact solid cuts by manifold3d, Apache-2.0), at most ``PARTS_MAX``; the cells are then cut from each
part, so every piece stays convex and there are more pieces than seeds. ``pieces`` seed points are drawn inside
the solid with ``seed``; with ``impact`` [x, y, z] and ``cluster`` (0 to 1) a share of the seeds is drawn from a
Gaussian around the impact point, so pieces are small where it is hit and large away from it. Each piece is the solid
clipped by the bisector planes to every nearer seed (exact convex clipping in NumPy), so the pieces tile the solid:
their volumes add to its volume.

Outputs: ``out/pieces/piece_000.obj`` ... (each piece in the solid's own coordinates), ``out/fracture.xml`` (a floor at
the solid's lowest point, each piece a body with a free joint and a convex mesh geom given inline, shrunk toward its
centroid by ``gap`` so neighbours start just apart, ``density`` kg/m^3, and with ``impactor_radius``,
``impactor_mass``, ``impactor_pos`` and ``impactor_vel`` a sphere thrown at it; keyframe 0 holds the start), ``out/pieces.json`` (each piece's volume, centroid
and vertex count, ``volume_error_rel`` of the tiling, the smallest and largest piece) and ``out/report.json``.

When ``columns`` is supplied for a convex slab solid, ``fracture_column_slab`` partitions the slab into exact convex
column tributary regions, retains a staggered non-planar punching-shear collar/stub around each column head (flaring
through the slab thickness at a sector-staggered inclination angle), inserts a secondary staggered edge-spall ring,
fractures the remaining slab field with Voronoi seeds, and emits progressive rebar-tie specs (``intact`` -> ``cracked``
-> ``yielding`` -> ``ruptured``) bridging each collar stub to its adjacent slab edge before full separation.
"""
from __future__ import annotations

import json
import math
import os
import sys
import time
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import physics as P  # noqa: E402

PIECES_MAX = 300
#: Convex parts a concave solid may be cut into, and pieces it may end in.
PARTS_MAX = 128
CONCAVE_PIECES_MAX = 600
EPS = 1e-12

#: Default punching-shear cone inclination (between Eurocode 2 ~26.6 deg and ACI 318 ~45 deg).
PUNCH_ANGLE_DEG_DEFAULT = 35.0
PUNCH_ANGLE_RANGE = (18.0, 65.0)
PUNCH_SECTORS_DEFAULT = 8
PUNCH_SECTORS_RANGE = (4, 24)
PUNCH_STAGGER_DEFAULT = 0.35
#: Explicit irreversible rebar-tie lifecycle states.
REBAR_STATES = ("intact", "cracked", "yielding", "ruptured")
#: Grade 60 reinforcing bar hardening factor toward rupture (consistent with collapse.py).
REBAR_BAR_HARDENS = 0.37
REBAR_MODULUS_PA = 200e9
REBAR_DEFAULT_YIELD_MPA = 460.0
REBAR_DEFAULT_RUPTURE_STRAIN = 0.18
REBAR_DEFAULT_BAR_DIAMETER_M = 0.020
REBAR_CRACK_STRAIN = 0.00015
REBAR_DEFAULT_CRACK_STRESS_PA = 0.45e6

Face = np.ndarray  # [k, 3] vertices, counter-clockwise seen from outside


def box_faces(size: Sequence[float]) -> list[Face]:
    hx, hy, hz = (float(s) / 2 for s in size)
    v = np.array([[x, y, z] for x in (-hx, hx) for y in (-hy, hy) for z in (-hz, hz)])
    quads = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return [v[list(q)] for q in quads]


def read_solid(path: str) -> tuple[np.ndarray, list[Face]]:
    verts, faces = [], []
    try:
        lines = Path(path).read_text().splitlines()
    except OSError as e:
        P.fail(f"mesh cannot be read: {str(e)[:200]}")
    for line in lines:
        parts = line.split()
        if parts[:1] == ["v"] and len(parts) >= 4:
            verts.append([float(x) for x in parts[1:4]])
        elif parts[:1] == ["f"] and len(parts) >= 4:
            faces.append([int(p.split("/")[0]) for p in parts[1:]])
    if len(verts) < 4 or len(faces) < 4:
        P.fail("mesh is an .obj with at least 4 vertices and 4 faces")
    v = np.asarray(verts, dtype=np.float64)
    out = [v[[i - 1 if i > 0 else len(v) + i for i in f]] for f in faces]
    return v, out


def is_convex(v: np.ndarray, faces: list[Face]) -> bool:
    """No vertex lies outside a face's plane by more than rounding allows: a face ``thin`` across tilts by the rounding of
    its corners over ``thin``, and that tilt grows over the solid's length."""
    size = float(np.ptp(v, axis=0).max()) or 1.0
    for face in faces:
        n, d = plane(face)
        edge = np.linalg.norm(np.roll(face, -1, axis=0) - face, axis=1).max()
        area = sum(float(np.linalg.norm(np.cross(face[k] - face[0], face[k + 1] - face[0]))) / 2 for k in range(1, len(face) - 1))
        thin = max(area / max(float(edge), 1e-30), 1e-9 * size)
        if np.any(v @ n - d > 1e-6 * size * (1 + size / thin)):
            return False
    return True


def read_obj(path: str) -> list[Face]:
    v, out = read_solid(path)
    if not is_convex(v, out):
        P.fail("mesh is not convex (a vertex lies outside another face's plane): cut it into convex pieces first with "
               "mesh.fracture")
    return out


def merged_faces(tri: np.ndarray, size: float) -> list[Face]:
    """A convex solid's triangles [n, 3, 3] as its faces: the triangles of one plane become one polygon."""
    normal = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    area = np.linalg.norm(normal, axis=1)
    order = np.argsort(-area)
    groups: list[tuple[np.ndarray, float, list[int]]] = []
    for k in order:
        if area[k] <= 1e-14 * size ** 2:
            continue
        n = normal[k] / area[k]
        d = float(n @ tri[k].mean(axis=0))
        for gn, gd, held in groups:
            if gn @ n > 1 - 1e-7 and abs(gd - d) < 1e-6 * size:
                held.append(int(k))
                break
        else:
            groups.append((n, d, [int(k)]))
    out = []
    for n, _, held in groups:
        pts = np.unique(np.round(tri[held].reshape(-1, 3) / size, 7), axis=0) * size
        if len(pts) < 3:
            continue
        c = pts.mean(axis=0)
        u = pts[np.argmax(np.linalg.norm(pts - c, axis=1))] - c
        u /= np.linalg.norm(u)
        w = np.cross(n, u)
        out.append(pts[np.argsort(np.arctan2((pts - c) @ w, (pts - c) @ u))])
    return out


def convex_parts(faces: list[Face]) -> list[list[Face]]:
    """A closed concave solid cut into convex parts: while a part has an inward edge, it is cut along the plane of the
    face beside the deepest one. The cuts are exact, so the parts tile the solid."""
    try:
        import manifold3d as mf  # noqa: PLC0415 - in the hosted graphics interpreter
    except ImportError:
        P.fail("a concave mesh needs manifold3d, which this engine lacks: run it on the hosted image, or cut a convex "
               "solid", P.NOT_IN_IMAGE)
    tri = np.array([[f[0], f[i], f[i + 1]] for f in faces for i in range(1, len(f) - 1)])
    low = tri.reshape(-1, 3).min(axis=0)
    size = float(np.ptp(tri.reshape(-1, 3), axis=0).max())
    flat = (tri.reshape(-1, 3) - low) / size                       # unit size: manifold3d's meshes are 32-bit
    points, index = np.unique(np.round(flat, 7), axis=0, return_inverse=True)
    mesh = mf.Mesh(vert_properties=np.asarray(points, dtype=np.float32), tri_verts=index.reshape(-1, 3).astype(np.uint32))
    solid = mf.Manifold(mesh)
    if solid.status() != mf.Error.NoError or solid.is_empty() or solid.volume() <= 0:
        P.fail("the concave mesh is not one closed solid with outward faces: repair it first (mesh.collision writes "
               "out/repaired.obj)")
    todo, done = list(solid.decompose()), []
    while todo:
        part = todo.pop()
        if part.volume() < 1e-9:
            continue
        got = part.to_mesh()
        v, t = np.asarray(got.vert_properties, dtype=float)[:, :3], np.asarray(got.tri_verts, dtype=np.int64)
        n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
        double = np.linalg.norm(n, axis=1)
        n = n / np.maximum(double, 1e-30)[:, None]
        owner = {(int(t[k, i]), int(t[k, (i + 1) % 3])): k for k in range(len(t)) for i in range(3)}
        inward = []
        for (a, b), k in owner.items():
            other = owner.get((b, a))
            if other is None or double[k] < 1e-10 or double[other] < 1e-10:
                continue
            apex = next(int(x) for x in t[other] if x not in (a, b))
            up = float(n[k] @ (v[apex] - v[a]))                       # over 0: the neighbour rises above this face
            turn = float(np.linalg.norm(np.cross(n[k], n[other])))
            if up > 1e-5 and turn > 1e-4:
                inward.append((turn, k, float(n[k] @ v[a])))
        # an edge whose plane shaves off nothing is rounding, not a hollow: the next one is tried, then the part is done
        for _, k, d in sorted(inward, reverse=True):
            halves = part.split_by_plane(tuple(float(x) for x in n[k]), d)
            if all(half.volume() > 1e-8 for half in halves):
                todo.extend(piece for half in halves for piece in half.decompose())
                break
        else:
            done.append(part)
        if len(done) + len(todo) > PARTS_MAX:
            P.fail(f"the concave mesh needs more than {PARTS_MAX} convex parts: simplify it, use fewer sides on its round "
                   "holes, or take mesh.collision's hulls")
    out = []
    for part in done:
        got = part.to_mesh()
        v = np.asarray(got.vert_properties, dtype=float)[:, :3] * size + low
        solid_faces = merged_faces(v[np.asarray(got.tri_verts, dtype=np.int64)], size)
        if not is_convex(vertices(solid_faces), solid_faces):
            solid_faces = without_fins(part, solid_faces, size, low)
        out.append(solid_faces)
    return out


def without_fins(part: Any, faces: list[Face], size: float, low: np.ndarray) -> list[Face]:
    """A cut can leave a flat fin of no volume on a convex part. The part is rebuilt from the planes that have none of
    its volume outside them, which a fin's own plane fails."""
    v = vertices(faces)
    middle, span = (v.min(axis=0) + v.max(axis=0)) / 2, np.ptp(v, axis=0)
    out = [f + middle for f in box_faces(span)]
    for face in faces:
        n, d = plane(face)
        if part.split_by_plane(tuple(float(x) for x in n), (d - float(n @ low)) / size)[0].volume() < 1e-8:
            out = clip(out, n, d)
    if not out or abs(volume_centroid(out)[0] / size ** 3 - part.volume()) > 1e-3 * part.volume():
        P.fail("the concave mesh leaves a part that is not convex: thicken walls thinner than a thousandth of its size, "
               "or take mesh.collision's hulls")
    return out


def plane(face: Face) -> tuple[np.ndarray, float]:
    c = face.mean(axis=0)
    n = np.zeros(3)
    for i in range(len(face)):
        a, b = face[i] - c, face[(i + 1) % len(face)] - c
        n += np.cross(a, b)
    n /= max(np.linalg.norm(n), EPS)
    return n, float(n @ c)


def clip(faces: list[Face], n: np.ndarray, d: float) -> list[Face]:
    """The convex polyhedron ``faces`` cut to the side ``n . x <= d``, the cut closed by a cap face."""
    out, cut = [], []
    for f in faces:
        s = f @ n - d
        if np.all(s <= EPS):
            out.append(f)
            continue
        if np.all(s >= -EPS):
            cut.extend(f[np.abs(s) <= EPS])
            continue
        kept = []
        for i in range(len(f)):
            a, b, sa, sb = f[i], f[(i + 1) % len(f)], s[i], s[(i + 1) % len(f)]
            if sa <= EPS:
                kept.append(a)
                if abs(sa) <= EPS:
                    cut.append(a)
            if (sa < -EPS and sb > EPS) or (sa > EPS and sb < -EPS):
                p = a + (b - a) * (sa / (sa - sb))
                kept.append(p)
                cut.append(p)
        if len(kept) >= 3:
            out.append(np.asarray(kept))
    if len(cut) >= 3:
        pts = np.unique(np.round(np.asarray(cut), 12), axis=0)
        if len(pts) >= 3:
            c = pts.mean(axis=0)
            u = pts[0] - c
            u -= n * (u @ n)
            if np.linalg.norm(u) < EPS:
                u = np.cross(n, [1.0, 0, 0]) if abs(n[0]) < 0.9 else np.cross(n, [0, 1.0, 0])
            u /= np.linalg.norm(u)
            w = np.cross(n, u)
            ang = np.arctan2((pts - c) @ w, (pts - c) @ u)
            out.append(pts[np.argsort(ang)])
    return out


def volume_centroid(faces: list[Face]) -> tuple[float, np.ndarray]:
    vol, cen = 0.0, np.zeros(3)
    for f in faces:
        for i in range(1, len(f) - 1):
            a, b, c = f[0], f[i], f[i + 1]
            v = float(np.dot(a, np.cross(b, c))) / 6.0
            vol += v
            cen += v * (a + b + c) / 4.0
    return vol, (cen / vol if abs(vol) > EPS else np.zeros(3))


def vertices(faces: list[Face]) -> np.ndarray:
    return np.unique(np.round(np.concatenate(faces), 12), axis=0)


def inside(points: np.ndarray, faces: list[Face]) -> np.ndarray:
    ok = np.ones(len(points), dtype=bool)
    for f in faces:
        n, d = plane(f)
        ok &= points @ n <= d
    return ok


def seeds(solids: list[list[Face]], count: int, rng: np.random.Generator, impact: Any, cluster: float) -> np.ndarray:
    v = np.concatenate([vertices(faces) for faces in solids])
    lo, hi = v.min(axis=0), v.max(axis=0)
    near = int(round(count * cluster)) if impact is not None else 0
    got: list[np.ndarray] = []
    for _ in range(2000):
        if len(got) >= count:
            break
        if len(got) < near:
            p = np.asarray(impact) + rng.standard_normal((64, 3)) * (hi - lo) * 0.12
        else:
            p = lo + rng.random((64, 3)) * (hi - lo)
        got.extend(p[np.any([inside(p, faces) for faces in solids], axis=0)][: count - len(got)])
    if len(got) < count:
        P.fail("could not place the seeds inside the solid: is it flat?")
    return np.asarray(got[:count])


def cells(faces: list[Face], pts: np.ndarray) -> list[list[Face]]:
    out = []
    for i, s in enumerate(pts):
        cell = faces
        order = np.argsort(np.linalg.norm(pts - s, axis=1))
        for j in order[1:]:
            v = vertices(cell)
            reach = float(np.linalg.norm(v - s, axis=1).max())
            gap = float(np.linalg.norm(pts[j] - s))
            if gap / 2 > reach:
                break
            n = (pts[j] - s) / gap
            cell = clip(cell, n, float(n @ (pts[j] + s) / 2))
            if not cell:
                break
        out.append(cell)
    return out


def _finite_num(value: Any, field: str, lo: float | None = None, hi: float | None = None,
                positive: bool = False) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        P.fail(f"{field} is a finite number")
    out = float(value)
    if positive and out <= 0:
        P.fail(f"{field} must be positive")
    if lo is not None and out < lo:
        P.fail(f"{field} must be at least {lo:g}")
    if hi is not None and out > hi:
        P.fail(f"{field} must be at most {hi:g}")
    return out


def _vec2(v: Any, field: str, positive: bool = False) -> list[float]:
    if not (isinstance(v, (list, tuple)) and len(v) == 2
            and all(isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) for x in v)):
        P.fail(f"{field} is [x, y], two finite numbers")
    out = [float(v[0]), float(v[1])]
    if positive and min(out) <= 0:
        P.fail(f"{field} is two positive numbers")
    return out


def _face_area(face: Face) -> float:
    return sum(
        float(np.linalg.norm(np.cross(face[k] - face[0], face[k + 1] - face[0]))) * 0.5
        for k in range(1, len(face) - 1)
    )


def _matching_cut_face(faces: list[Face], normal: np.ndarray, d: float, tol: float) -> Face | None:
    best: tuple[float, Face] | None = None
    for f in faces:
        n, fd = plane(f)
        align = float(n @ normal)
        if align > 1.0 - 1e-5 and abs(fd - d) <= tol:
            area = _face_area(f)
            if best is None or area > best[0]:
                best = (area, f)
    return best[1] if best is not None else None


def _normalize_columns(columns: Any, slab_lo: np.ndarray, slab_hi: np.ndarray) -> list[dict[str, Any]]:
    if not isinstance(columns, Sequence) or isinstance(columns, (str, bytes)) or not columns:
        P.fail("params.columns is a non-empty list of column specs")
    slab_h = float(slab_hi[2] - slab_lo[2])
    if slab_h <= EPS:
        P.fail("slab solid has zero thickness along z")
    seen_ids: set[str] = set()
    centers: list[np.ndarray] = []
    out: list[dict[str, Any]] = []
    for idx, raw in enumerate(columns):
        if not isinstance(raw, Mapping):
            P.fail(f"columns[{idx}] is an object")
        col_id = str(raw.get("id", f"col_{idx}"))
        if not col_id or col_id in seen_ids:
            P.fail(f"columns[{idx}].id must be a unique non-empty name")
        seen_ids.add(col_id)
        center = _vec2(raw.get("center"), f"columns[{idx}].center")
        c2 = np.asarray(center, dtype=np.float64)
        for prev in centers:
            if float(np.linalg.norm(c2 - prev)) < 1e-6:
                P.fail("columns must have distinct horizontal centers")
        centers.append(c2)
        if ("size" in raw) == ("radius" in raw):
            P.fail(f"columns[{idx}] needs either size [wx, wy] or radius, not both")
        if "size" in raw:
            wx, wy = _vec2(raw["size"], f"columns[{idx}].size", positive=True)
        else:
            rad = _finite_num(raw["radius"], f"columns[{idx}].radius", positive=True)
            wx, wy = 2.0 * rad, 2.0 * rad
        angle_deg = _finite_num(
            raw.get("punch_angle_deg", PUNCH_ANGLE_DEG_DEFAULT),
            f"columns[{idx}].punch_angle_deg",
            lo=PUNCH_ANGLE_RANGE[0], hi=PUNCH_ANGLE_RANGE[1],
        )
        sectors_raw = raw.get("sectors", PUNCH_SECTORS_DEFAULT)
        if isinstance(sectors_raw, bool) or not isinstance(sectors_raw, int):
            P.fail(f"columns[{idx}].sectors is an integer")
        if not PUNCH_SECTORS_RANGE[0] <= sectors_raw <= PUNCH_SECTORS_RANGE[1]:
            P.fail(f"columns[{idx}].sectors is {PUNCH_SECTORS_RANGE[0]} to {PUNCH_SECTORS_RANGE[1]}")
        default_lip = 0.12 * min(wx, wy, 2.0 * slab_h)
        collar_lip = _finite_num(raw.get("collar_lip_m", default_lip), f"columns[{idx}].collar_lip_m", lo=0.0)
        spall_ring = _finite_num(raw.get("spall_ring_m", 0.8 * slab_h), f"columns[{idx}].spall_ring_m", lo=0.0)
        stagger = _finite_num(raw.get("stagger", PUNCH_STAGGER_DEFAULT), f"columns[{idx}].stagger", lo=0.0, hi=0.8)
        support_side = str(raw.get("support_side", "bottom"))
        if support_side not in ("bottom", "top"):
            P.fail(f"columns[{idx}].support_side is 'bottom' or 'top'")
        bars_raw = raw.get("bars_per_sector", 2)
        if isinstance(bars_raw, bool) or not isinstance(bars_raw, int) or not 1 <= bars_raw <= 8:
            P.fail(f"columns[{idx}].bars_per_sector is an integer from 1 to 8")
        bar_d = _finite_num(raw.get("bar_diameter_m", REBAR_DEFAULT_BAR_DIAMETER_M),
                            f"columns[{idx}].bar_diameter_m", positive=True)
        bar_yield_mpa = _finite_num(raw.get("bar_yield_mpa", REBAR_DEFAULT_YIELD_MPA),
                                    f"columns[{idx}].bar_yield_mpa", positive=True)
        bar_rupture_strain = _finite_num(raw.get("bar_rupture_strain", REBAR_DEFAULT_RUPTURE_STRAIN),
                                         f"columns[{idx}].bar_rupture_strain", lo=0.01, hi=0.6)
        crack_stress_pa = _finite_num(raw.get("concrete_crack_stress_pa", REBAR_DEFAULT_CRACK_STRESS_PA),
                                      f"columns[{idx}].concrete_crack_stress_pa", positive=True)
        out.append({
            "id": col_id,
            "center": center,
            "size": [wx, wy],
            "punch_angle_deg": angle_deg,
            "sectors": sectors_raw,
            "collar_lip_m": collar_lip,
            "spall_ring_m": spall_ring,
            "stagger": stagger,
            "support_side": support_side,
            "bars_per_sector": bars_raw,
            "bar_diameter_m": bar_d,
            "bar_yield_mpa": bar_yield_mpa,
            "bar_rupture_strain": bar_rupture_strain,
            "concrete_crack_stress_pa": crack_stress_pa,
        })
    return out


def _tributary_regions(slab_faces: list[Face], columns: Sequence[Mapping[str, Any]]) -> list[list[Face]]:
    """Exact XY Voronoi partition of ``slab_faces`` across column centers."""
    if len(columns) == 1:
        return [slab_faces]
    centers = [np.asarray([c["center"][0], c["center"][1], 0.0], dtype=np.float64) for c in columns]
    regions: list[list[Face]] = []
    for i, ci in enumerate(centers):
        region = slab_faces
        for j, cj in enumerate(centers):
            if i == j:
                continue
            delta = cj - ci
            dist = float(np.linalg.norm(delta))
            n = delta / dist
            mid = 0.5 * (ci + cj)
            region = clip(region, n, float(n @ mid))
            if not region:
                break
        regions.append(region)
    return regions


def _sector_wedges(region: list[Face], center: Sequence[float], count: int, stagger: float,
                   rng: np.random.Generator, min_vol: float) -> list[tuple[int, float, float, list[Face]]]:
    """Partition ``region`` into convex angular wedges around ``center`` with deterministic azimuthal jitter."""
    c3 = np.asarray([center[0], center[1], 0.0], dtype=np.float64)
    step = 2.0 * math.pi / count
    base = np.linspace(0.0, 2.0 * math.pi, count, endpoint=False)
    offsets = rng.uniform(-0.26, 0.26, size=count) * stagger * step
    phis = np.sort((base + offsets) % (2.0 * math.pi))
    wedges: list[tuple[int, float, float, list[Face]]] = []
    for k in range(count):
        phi_lo = float(phis[k])
        phi_hi = float(phis[k + 1] if k + 1 < count else phis[0] + 2.0 * math.pi)
        if phi_hi - phi_lo <= 1e-6:
            continue
        if phi_hi - phi_lo >= 0.96 * math.pi:
            # Keep every wedge strictly convex (< pi) even under extreme jitter.
            P.fail("sector wedge exceeds convex limit; increase column sectors")
        n_lo = np.array([math.sin(phi_lo), -math.cos(phi_lo), 0.0], dtype=np.float64)
        n_hi = np.array([-math.sin(phi_hi), math.cos(phi_hi), 0.0], dtype=np.float64)
        wedge = clip(region, n_lo, float(n_lo @ c3))
        if wedge:
            wedge = clip(wedge, n_hi, float(n_hi @ c3))
        if wedge and volume_centroid(wedge)[0] > min_vol:
            wedges.append((k, phi_lo, phi_hi, wedge))
    return wedges


def _punch_plane(center: Sequence[float], z0: float, z1: float, hx: float, hy: float,
                 phi_lo: float, phi_hi: float, angle_deg: float, collar_lip: float,
                 stagger: float, support_side: str,
                 rng: np.random.Generator) -> tuple[np.ndarray, float, float, float, np.ndarray]:
    """Inclined, sector-staggered punching-shear plane separating retained collar stub (n.x <= d) from slab."""
    slab_h = z1 - z0
    span = phi_hi - phi_lo
    phi_mid = 0.5 * (phi_lo + phi_hi)
    twist = float(rng.uniform(-0.18, 0.18)) * stagger * min(span, 0.8)
    u = np.array([math.cos(phi_mid + twist), math.sin(phi_mid + twist), 0.0], dtype=np.float64)
    r_col = hx * abs(float(u[0])) + hy * abs(float(u[1]))
    lip_extra = float(rng.uniform(0.0, max(collar_lip, 0.35 * slab_h))) * stagger
    r_base = r_col + collar_lip + lip_extra
    theta_deg = float(np.clip(angle_deg + rng.uniform(-12.0, 12.0) * stagger, *PUNCH_ANGLE_RANGE))
    theta = math.radians(theta_deg)
    nz = -math.cos(theta) if support_side == "bottom" else math.cos(theta)
    n = np.array([math.sin(theta) * u[0], math.sin(theta) * u[1], nz], dtype=np.float64)
    n /= float(np.linalg.norm(n))
    z_ref = z0 if support_side == "bottom" else z1
    p_ref = np.array([center[0] + u[0] * r_base, center[1] + u[1] * r_base, z_ref], dtype=np.float64)
    return n, float(n @ p_ref), r_base, theta_deg, u


def _spall_plane(collar_faces: list[Face], center: Sequence[float], slab_h: float,
                 phi_lo: float, phi_hi: float, angle_deg: float, spall_ring_m: float,
                 stagger: float, support_side: str,
                 rng: np.random.Generator) -> tuple[np.ndarray, float]:
    """Secondary staggered non-planar fracture plane strictly outside the retained punching collar."""
    span = phi_hi - phi_lo
    phi_mid = 0.5 * (phi_lo + phi_hi)
    twist = float(rng.uniform(-0.22, 0.22)) * stagger * min(span, 0.8)
    u = np.array([math.cos(phi_mid + twist), math.sin(phi_mid + twist), 0.0], dtype=np.float64)
    theta_deg = float(np.clip(angle_deg + 15.0 + rng.uniform(-14.0, 14.0) * stagger, 22.0, 82.0))
    theta = math.radians(theta_deg)
    nz = -math.cos(theta) if support_side == "bottom" else math.cos(theta)
    n = np.array([math.sin(theta) * u[0], math.sin(theta) * u[1], nz], dtype=np.float64)
    n /= float(np.linalg.norm(n))
    collar_verts = vertices(collar_faces)
    outermost = float((collar_verts @ n).max())
    # Keep minimum clearance so edge-spall wedges never collapse or intersect the retained collar.
    clearance = max(spall_ring_m * (1.0 + float(rng.uniform(-0.45, 0.65)) * stagger), 0.05 * slab_h, 0.01)
    # Use the center only to keep deterministic RNG ordering independent of vertex sort order.
    _ = center
    return n, outermost + clearance


def _allocate_counts(volumes: Sequence[float], total: int) -> list[int]:
    if total <= 0 or not volumes:
        return [1] * len(volumes)
    n = len(volumes)
    if total <= n:
        return [1] * n
    vol_sum = sum(volumes)
    if vol_sum <= EPS:
        return [1] * n
    extra = total - n
    raw = [extra * (v / vol_sum) for v in volumes]
    alloc = [1 + int(math.floor(x)) for x in raw]
    rem = total - sum(alloc)
    order = sorted(range(n), key=lambda i: raw[i] - math.floor(raw[i]), reverse=True)
    for i in order[:rem]:
        alloc[i] += 1
    return alloc


def _build_sector_rebar_ties(col: Mapping[str, Any], sector: int, phi_mid: float,
                             collar_name: str, slab_name: str, collar_faces: list[Face],
                             cut_normal: np.ndarray, cut_d: float, slab_h: float,
                             rng: np.random.Generator) -> list[dict[str, Any]]:
    tol = max(1e-5, 1e-4 * slab_h)
    cut_face = _matching_cut_face(collar_faces, cut_normal, cut_d, tol)
    if cut_face is None or len(cut_face) < 3:
        return []
    face_area = _face_area(cut_face)
    if face_area <= EPS:
        return []
    face_c = cut_face.mean(axis=0)
    up = np.array([0.0, 0.0, 1.0], dtype=np.float64)
    t_hat = np.cross(up, cut_normal)
    if float(np.linalg.norm(t_hat)) < 1e-6:
        t_hat = np.cross(np.array([1.0, 0.0, 0.0], dtype=np.float64), cut_normal)
    t_hat /= float(np.linalg.norm(t_hat))
    s_hat = np.cross(cut_normal, t_hat)
    s_hat /= float(np.linalg.norm(s_hat))
    # Orient s_hat upward along the face so "top" maps to the slab tension face.
    if s_hat[2] < 0:
        s_hat = -s_hat

    bars = int(col["bars_per_sector"])
    rel = cut_face - face_c
    t_coords = rel @ t_hat
    t_lo, t_hi = float(t_coords.min()), float(t_coords.max())
    area_m2 = math.pi * (0.5 * float(col["bar_diameter_m"])) ** 2
    embed_m = max(0.6 * slab_h, 2.5 * float(col["bar_diameter_m"]))
    embed_offset = min(0.08 * slab_h, 0.025)
    tributary_area = face_area / bars
    out: list[dict[str, Any]] = []
    for b in range(bars):
        layer = "top" if b % 2 == 0 else "bottom"
        frac = (b + 0.5) / bars
        t_pos = t_lo + (t_hi - t_lo) * (0.20 + 0.60 * frac)
        s_shift = (0.24 if layer == "top" else -0.24) * slab_h
        candidate = face_c + t_hat * t_pos + s_hat * s_shift
        # Pull toward the face centroid so anchors always stay strictly inside the polygonal cut face.
        p_face = face_c + 0.65 * (candidate - face_c)
        # Keep point projected onto the exact fracture plane.
        p_face = p_face - cut_normal * float(cut_normal @ p_face - cut_d)
        p_collar = p_face - cut_normal * embed_offset
        p_slab = p_face + cut_normal * embed_offset

        yield_scatter = 1.0 + float(rng.uniform(-0.06, 0.06))
        crack_scatter = 1.0 + float(rng.uniform(-0.15, 0.15))
        strain_scatter = 1.0 + float(rng.uniform(-0.08, 0.08))
        yield_force = area_m2 * float(col["bar_yield_mpa"]) * 1e6 * yield_scatter
        k_el = REBAR_MODULUS_PA * area_m2 / embed_m
        yield_disp = yield_force / k_el
        rupture_force = yield_force * (1.0 + REBAR_BAR_HARDENS)
        rupture_disp = max(float(col["bar_rupture_strain"]) * embed_m * strain_scatter, yield_disp * 5.0)
        hardening_k = (rupture_force - yield_force) / (rupture_disp - yield_disp)
        raw_crack_force = tributary_area * float(col["concrete_crack_stress_pa"]) * crack_scatter
        crack_force = min(raw_crack_force, 0.65 * yield_force)
        crack_disp = min(max(REBAR_CRACK_STRAIN * embed_m, 1e-6), 0.35 * yield_disp)

        out.append({
            "id": f"tie_{col['id']}_s{sector:02d}_b{b}",
            "column_id": col["id"],
            "sector": sector,
            "azimuth_rad": float(phi_mid),
            "collar_piece": collar_name,
            "slab_piece": slab_name,
            "layer": layer,
            "anchor_collar": [float(x) for x in p_collar],
            "anchor_slab": [float(x) for x in p_slab],
            "normal": [float(x) for x in cut_normal],
            "area_m2": float(area_m2),
            "embed_length_m": float(embed_m),
            "concrete_crack_force_n": float(crack_force),
            "concrete_crack_disp_m": float(crack_disp),
            "yield_force_n": float(yield_force),
            "yield_disp_m": float(yield_disp),
            "rupture_force_n": float(rupture_force),
            "rupture_disp_m": float(rupture_disp),
            "stiffness_n_m": float(k_el),
            "hardening_stiffness_n_m": float(hardening_k),
            "state": "intact",
            "peak_disp_m": 0.0,
            "plastic_disp_m": 0.0,
        })
    return out


def _advance_single_tie(tie: Mapping[str, Any], disp_m: float,
                        time_s: float | None) -> tuple[dict[str, Any], float, float, list[dict[str, Any]]]:
    """Advance one rebar tie deterministically along intact -> cracked -> yielding -> ruptured."""
    nxt = dict(tie)
    state = str(nxt.get("state", "intact"))
    if state not in REBAR_STATES:
        P.fail(f"unknown rebar tie state: {state}")
    u = max(0.0, float(disp_m))
    peak = max(float(nxt.get("peak_disp_m", 0.0)), u)
    plastic = float(nxt.get("plastic_disp_m", 0.0))
    nxt["peak_disp_m"] = peak
    k_el = float(nxt["stiffness_n_m"])
    crack_d = float(nxt["concrete_crack_disp_m"])
    crack_f = float(nxt["concrete_crack_force_n"])
    yield_d = float(nxt["yield_disp_m"])
    yield_f = float(nxt["yield_force_n"])
    rupture_d = float(nxt["rupture_disp_m"])
    hard_k = float(nxt["hardening_stiffness_n_m"])

    events: list[dict[str, Any]] = []

    def record(new_state: str, ev_disp: float, ev_force: float) -> None:
        ev: dict[str, Any] = {
            "tie_id": nxt["id"],
            "column_id": nxt["column_id"],
            "sector": nxt["sector"],
            "layer": nxt["layer"],
            "state": new_state,
            "disp_m": float(ev_disp),
            "force_n": float(ev_force),
        }
        if time_s is not None:
            ev["t_s"] = float(time_s)
        events.append(ev)

    if state == "intact" and peak >= crack_d:
        state = "cracked"
        record("cracked", min(peak, crack_d), crack_f)
    if state == "cracked" and peak >= yield_d:
        state = "yielding"
        record("yielding", min(peak, yield_d), yield_f)
    if state == "yielding":
        envelope = yield_f + hard_k * (min(peak, rupture_d) - yield_d)
        plastic = max(plastic, max(0.0, peak - envelope / k_el))
        nxt["plastic_disp_m"] = plastic
        if peak >= rupture_d:
            state = "ruptured"
            record("ruptured", min(peak, rupture_d), 0.0)

    nxt["state"] = state
    if state == "intact":
        k_comp = crack_f / max(crack_d, EPS)
        force = k_comp * u
        stiff_ratio = 1.0
    elif state == "cracked":
        force = k_el * u
        stiff_ratio = 1.0
    elif state == "yielding":
        envelope = yield_f + hard_k * (peak - yield_d)
        force = min(envelope, max(0.0, k_el * (u - plastic)))
        stiff_ratio = (force / max(u, EPS)) / k_el if u > EPS else hard_k / k_el
    else:
        force = 0.0
        stiff_ratio = 0.0
    return nxt, float(force), float(stiff_ratio), events


def step_rebar_ties(ties: Sequence[Mapping[str, Any]], displacements: Sequence[float] | Mapping[str, float],
                    time_s: float | None = None) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Step a collection of rebar ties forward under normal crack-opening displacements (metres)."""
    next_ties: list[dict[str, Any]] = []
    forces: list[float] = []
    states: list[str] = []
    ratios: list[float] = []
    all_events: list[dict[str, Any]] = []
    by_col: dict[str, list[str]] = {}
    for idx, tie in enumerate(ties):
        if isinstance(displacements, Mapping):
            disp = float(displacements.get(tie["id"], 0.0))
        else:
            disp = float(displacements[idx])
        nxt, force, ratio, evs = _advance_single_tie(tie, disp, time_s)
        next_ties.append(nxt)
        forces.append(force)
        states.append(nxt["state"])
        ratios.append(ratio)
        all_events.extend(evs)
        by_col.setdefault(str(nxt["column_id"]), []).append(nxt["state"])
    col_sep = {cid: all(s == "ruptured" for s in st_list) for cid, st_list in by_col.items()}
    return next_ties, {
        "forces_n": forces,
        "states": states,
        "stiffness_ratios": ratios,
        "events": all_events,
        "column_separated": col_sep,
        "separated": bool(next_ties) and all(s == "ruptured" for s in states),
    }


def _tie_force_preview(tie: Mapping[str, Any], disp_m: float) -> float:
    _, force, _, _ = _advance_single_tie(tie, disp_m, None)
    return force


def simulate_rebar_separation(rebar_ties: Sequence[Mapping[str, Any]], load_rate_n_s: float, *,
                              dt_s: float = 0.005, max_steps: int = 4000,
                              eccentricity: float = 0.18,
                              eccentricity_rad: float = 0.4) -> dict[str, Any]:
    """Deterministic quasi-static load ramp proving progressive crack -> yield -> rupture before slab separation."""
    if not rebar_ties:
        return {"columns": {}, "events": [], "timeline": [], "separated": False}
    rate = _finite_num(load_rate_n_s, "load_rate_n_s", positive=True)
    dt = _finite_num(dt_s, "dt_s", positive=True)
    ecc = _finite_num(eccentricity, "eccentricity", lo=0.0, hi=0.6)
    if isinstance(max_steps, bool) or not isinstance(max_steps, int) or max_steps < 1:
        P.fail("max_steps is a positive integer")

    ties = [dict(t) for t in rebar_ties]
    by_col: dict[str, list[int]] = {}
    for i, t in enumerate(ties):
        by_col.setdefault(str(t["column_id"]), []).append(i)

    weights = np.ones(len(ties), dtype=np.float64)
    col_u = {cid: 0.0 for cid in by_col}
    for cid, idxs in by_col.items():
        raw_w = np.array([1.0 + ecc * math.cos(float(ties[i]["azimuth_rad"]) - eccentricity_rad) for i in idxs])
        raw_w /= float(raw_w.mean())
        for i, w in zip(idxs, raw_w):
            weights[i] = float(w)

    events: list[dict[str, Any]] = []
    timeline: list[dict[str, Any]] = []
    col_milestones: dict[str, dict[str, float | None | bool]] = {
        cid: {
            "first_crack_s": None,
            "first_yield_s": None,
            "first_rupture_s": None,
            "full_separation_s": None,
            "separated": False,
        }
        for cid in by_col
    }

    for step_idx in range(1, max_steps + 1):
        t_s = round(step_idx * dt, 9)
        applied_total = rate * t_s
        step_disp = np.zeros(len(ties), dtype=np.float64)
        for cid, idxs in by_col.items():
            sub_ties = [ties[i] for i in idxs]
            if all(t["state"] == "ruptured" for t in sub_ties):
                step_disp[idxs] = col_u[cid] * weights[idxs]
                continue
            target = applied_total / max(len(by_col), 1)
            u = col_u[cid]
            if sum(_tie_force_preview(t, u * float(weights[i])) for i, t in zip(idxs, sub_ties)) < target:
                min_yd = min(float(t["yield_disp_m"]) for t in sub_ties)
                min_rd = min(float(t["rupture_disp_m"]) for t in sub_ties)
                du = 0.2 * min_yd if any(t["state"] in ("intact", "cracked") for t in sub_ties) else 0.008 * min_rd
                # Grow displacement monotonically so snap-through catches on rebar ties without jumping past rupture.
                for _ in range(2500):
                    u_next = u + du
                    sub_next = [_advance_single_tie(t, u_next * float(weights[i]), None) for i, t in zip(idxs, sub_ties)]
                    resisted_next = sum(item[1] for item in sub_next)
                    all_dead = all(item[0]["state"] == "ruptured" for item in sub_next)
                    u = u_next
                    sub_ties = [item[0] for item in sub_next]
                    if all_dead or resisted_next >= target:
                        break
                    if any(item["state"] in ("intact", "cracked") for item in sub_ties):
                        du = 0.2 * min_yd
                    else:
                        du = 0.008 * min_rd
            col_u[cid] = u
            step_disp[idxs] = u * weights[idxs]

        ties, summary = step_rebar_ties(ties, step_disp.tolist(), time_s=t_s)
        events.extend(summary["events"])
        for ev in summary["events"]:
            m = col_milestones[ev["column_id"]]
            if ev["state"] == "cracked" and m["first_crack_s"] is None:
                m["first_crack_s"] = t_s
            elif ev["state"] == "yielding" and m["first_yield_s"] is None:
                m["first_yield_s"] = t_s
            elif ev["state"] == "ruptured" and m["first_rupture_s"] is None:
                m["first_rupture_s"] = t_s
        for cid, sep in summary["column_separated"].items():
            if sep and not col_milestones[cid]["separated"]:
                col_milestones[cid]["separated"] = True
                col_milestones[cid]["full_separation_s"] = t_s

        counts = {s: sum(1 for st in summary["states"] if st == s) for s in REBAR_STATES}
        timeline.append({
            "t_s": t_s,
            "applied_force_n": float(applied_total),
            "resisted_force_n": float(sum(summary["forces_n"])),
            "disp_max_m": float(step_disp.max()),
            **counts,
            "separated": summary["separated"],
        })
        if summary["separated"]:
            break

    return {
        "columns": col_milestones,
        "events": events,
        "timeline": timeline,
        "separated": bool(ties) and all(t["state"] == "ruptured" for t in ties),
    }


def _perimeter_metrics(pieces: Sequence[Mapping[str, Any]], solid_vol: float) -> dict[str, Any]:
    collars = [p for p in pieces if p["role"] == "collar"]
    spalls = [p for p in pieces if p["role"] == "edge_spall"]
    fields = [p for p in pieces if p["role"] == "slab_field"]
    total_vol = sum(float(p["volume"]) for p in pieces)
    collar_vol = sum(float(p["volume"]) for p in collars)
    radial_offsets = [float(p["radial_offset_m"]) for p in collars if p["radial_offset_m"] is not None]
    angles = [float(p["punch_angle_deg"]) for p in collars if p["punch_angle_deg"] is not None]
    normals = [np.asarray(p["cut_normal"], dtype=np.float64) for p in collars if p["cut_normal"] is not None]
    distinct_normals: list[np.ndarray] = []
    for n in normals:
        if not any(float(n @ prev) > 1.0 - 1e-4 for prev in distinct_normals):
            distinct_normals.append(n)
    coplanar_adj = 0
    by_col: dict[str, list[Mapping[str, Any]]] = {}
    for p in collars:
        by_col.setdefault(str(p["column_id"]), []).append(p)
    for col_collars in by_col.values():
        ordered = sorted(col_collars, key=lambda p: int(p["sector"]))
        for a, b in zip(ordered, ordered[1:] + ordered[:1]):
            if a is b:
                continue
            na = np.asarray(a["cut_normal"], dtype=np.float64)
            nb = np.asarray(b["cut_normal"], dtype=np.float64)
            if float(na @ nb) > 1.0 - 1e-4 and abs(float(a["radial_offset_m"]) - float(b["radial_offset_m"])) < 1e-4:
                coplanar_adj += 1
    return {
        "collar_count": len(collars),
        "spall_count": len(spalls),
        "field_count": len(fields),
        "collar_volume_ratio": P._f(collar_vol / solid_vol) if solid_vol > EPS else 0.0,
        "radial_stagger_std_m": P._f(float(np.std(radial_offsets))) if radial_offsets else 0.0,
        "radial_stagger_span_m": P._f(max(radial_offsets) - min(radial_offsets)) if radial_offsets else 0.0,
        "angle_spread_deg": P._f(max(angles) - min(angles)) if angles else 0.0,
        "distinct_cut_normals": len(distinct_normals),
        "coplanar_adjacent_pairs": coplanar_adj,
        "volume_error_rel": P._f(abs(total_vol - solid_vol) / solid_vol) if solid_vol > EPS else 0.0,
        "all_convex": all(is_convex(p["verts"], p["faces"]) for p in pieces),
    }


def fracture_column_slab(solid: Sequence[float] | list[Face], columns: Sequence[Mapping[str, Any]], *,
                         field_pieces: int = 0, seed: int = 0, impact: Sequence[float] | None = None,
                         cluster: float = 0.0) -> dict[str, Any]:
    """Partition a convex slab into retained punching-shear collars, staggered spall rings, slab field, and rebar ties."""
    if isinstance(solid, Sequence) and len(solid) == 3 and isinstance(solid[0], (int, float)):
        slab_faces = box_faces(solid)
    else:
        slab_faces = list(solid)  # type: ignore[arg-type]
    slab_verts = vertices(slab_faces)
    if not is_convex(slab_verts, slab_faces):
        P.fail("column-slab punching fracture requires a convex slab solid")
    solid_vol, _ = volume_centroid(slab_faces)
    if solid_vol <= 0:
        P.fail("the solid has no volume: are its faces counter-clockwise seen from outside?")
    if isinstance(field_pieces, bool) or not isinstance(field_pieces, int) or not 0 <= field_pieces <= PIECES_MAX:
        P.fail(f"field_pieces is 0 to {PIECES_MAX}")
    slab_lo, slab_hi = slab_verts.min(axis=0), slab_verts.max(axis=0)
    z0, z1 = float(slab_lo[2]), float(slab_hi[2])
    slab_h = z1 - z0
    cols = _normalize_columns(columns, slab_lo, slab_hi)
    rng = np.random.default_rng(int(seed))
    regions = _tributary_regions(slab_faces, cols)
    min_vol = EPS * solid_vol

    pieces: list[dict[str, Any]] = []
    anchors: list[dict[str, Any]] = []
    welds: list[dict[str, str]] = []
    rebar_ties: list[dict[str, Any]] = []
    outer_wedges: list[tuple[Mapping[str, Any], int, list[Face]]] = []

    for col, region in zip(cols, regions):
        hx, hy = 0.5 * col["size"][0], 0.5 * col["size"][1]
        z_support = z0 if col["support_side"] == "bottom" else z1
        anchors.append({
            "id": col["id"],
            "center": list(col["center"]),
            "size": list(col["size"]),
            "z_support": z_support,
            "support_side": col["support_side"],
        })
        if not region or volume_centroid(region)[0] <= min_vol:
            continue
        wedges = _sector_wedges(region, col["center"], col["sectors"], col["stagger"], rng, min_vol)
        for sector, phi_lo, phi_hi, wedge in wedges:
            n1, d1, r_base, theta_deg, _ = _punch_plane(
                col["center"], z0, z1, hx, hy, phi_lo, phi_hi,
                col["punch_angle_deg"], col["collar_lip_m"], col["stagger"],
                col["support_side"], rng,
            )
            collar_faces = clip(wedge, n1, d1)
            outer_faces = clip(wedge, -n1, -d1)
            has_collar = bool(collar_faces) and volume_centroid(collar_faces)[0] > min_vol
            has_outer = bool(outer_faces) and volume_centroid(outer_faces)[0] > min_vol

            collar_name = f"{col['id']}_collar_{sector:02d}"
            if has_collar:
                vol, cen = volume_centroid(collar_faces)
                pieces.append({
                    "name": collar_name,
                    "role": "collar",
                    "column_id": col["id"],
                    "sector": sector,
                    "faces": collar_faces,
                    "verts": vertices(collar_faces),
                    "volume": vol,
                    "centroid": cen,
                    "punch_angle_deg": theta_deg,
                    "radial_offset_m": r_base,
                    "cut_normal": [float(x) for x in n1],
                    "anchored": True,
                })
                welds.append({"collar": collar_name, "anchor": col["id"]})

            if has_outer:
                if has_collar and col["spall_ring_m"] > 0:
                    n2, d2 = _spall_plane(
                        collar_faces, col["center"], slab_h, phi_lo, phi_hi,
                        col["punch_angle_deg"], col["spall_ring_m"],
                        col["stagger"], col["support_side"], rng,
                    )
                    spall_faces = clip(outer_faces, n2, d2)
                    field_faces = clip(outer_faces, -n2, -d2)
                    has_spall = bool(spall_faces) and volume_centroid(spall_faces)[0] > min_vol
                    has_field = bool(field_faces) and volume_centroid(field_faces)[0] > min_vol
                else:
                    spall_faces, field_faces = [], outer_faces
                    has_spall, has_field = False, True

                if has_spall:
                    spall_name = f"{col['id']}_spall_{sector:02d}"
                    svol, scen = volume_centroid(spall_faces)
                    pieces.append({
                        "name": spall_name,
                        "role": "edge_spall",
                        "column_id": col["id"],
                        "sector": sector,
                        "faces": spall_faces,
                        "verts": vertices(spall_faces),
                        "volume": svol,
                        "centroid": scen,
                        "punch_angle_deg": theta_deg,
                        "radial_offset_m": r_base,
                        "cut_normal": [float(x) for x in n1],
                        "anchored": False,
                    })
                    if has_collar:
                        rebar_ties.extend(_build_sector_rebar_ties(
                            col, sector, 0.5 * (phi_lo + phi_hi), collar_name, spall_name,
                            collar_faces, n1, d1, slab_h, rng,
                        ))
                elif has_collar and has_field:
                    # Direct collar -> slab-field boundary when spall_ring_m == 0.
                    field_stub = f"slab_field_{len(outer_wedges):03d}"
                    rebar_ties.extend(_build_sector_rebar_ties(
                        col, sector, 0.5 * (phi_lo + phi_hi), collar_name, field_stub,
                        collar_faces, n1, d1, slab_h, rng,
                    ))

                if has_field:
                    outer_wedges.append((col, sector, field_faces))

    outer_vols = [volume_centroid(wf)[0] for _, _, wf in outer_wedges]
    alloc = _allocate_counts(outer_vols, field_pieces)
    impact_arr = np.asarray(impact, dtype=np.float64) if impact is not None else None
    field_idx = 0
    for (col, sector, wfaces), sub_count in zip(outer_wedges, alloc):
        if sub_count <= 1:
            sub_cells = [wfaces]
        else:
            wv = vertices(wfaces)
            wlo, whi = wv.min(axis=0), wv.max(axis=0)
            margin = 0.25 * (whi - wlo) + 1e-3
            use_impact = impact_arr is not None and np.all((impact_arr >= wlo - margin) & (impact_arr <= whi + margin))
            pts = seeds([wfaces], sub_count, rng, impact_arr if use_impact else None, cluster if use_impact else 0.0)
            sub_cells = [c for c in cells(wfaces, pts) if c and volume_centroid(c)[0] > min_vol]
        for scell in sub_cells:
            vol, cen = volume_centroid(scell)
            pieces.append({
                "name": f"slab_field_{field_idx:03d}",
                "role": "slab_field",
                "column_id": col["id"],
                "sector": sector,
                "faces": scell,
                "verts": vertices(scell),
                "volume": vol,
                "centroid": cen,
                "punch_angle_deg": None,
                "radial_offset_m": None,
                "cut_normal": None,
                "anchored": False,
            })
            field_idx += 1

    if len(pieces) > CONCAVE_PIECES_MAX:
        P.fail(f"column-slab fracture produced {len(pieces)} pieces (max {CONCAVE_PIECES_MAX}): ask for fewer pieces")
    # Update any direct collar -> field tie to point at the concrete field piece sharing its cut face.
    piece_by_name = {p["name"]: p for p in pieces}
    for tie in rebar_ties:
        if tie["slab_piece"] in piece_by_name:
            continue
        p_slab = np.asarray(tie["anchor_slab"], dtype=np.float64)
        candidates = [p for p in pieces if p["role"] == "slab_field" and p["column_id"] == tie["column_id"]]
        if not candidates:
            candidates = [p for p in pieces if p["role"] == "slab_field"]
        if candidates:
            tie["slab_piece"] = min(candidates, key=lambda p: float(np.linalg.norm(p["centroid"] - p_slab)))["name"]

    metrics = _perimeter_metrics(pieces, solid_vol)
    return {
        "pieces": pieces,
        "anchors": anchors,
        "welds": welds,
        "rebar_ties": rebar_ties,
        "perimeter_metrics": metrics,
        "seed": int(seed),
        "solid_volume": solid_vol,
        "pieces_volume": sum(float(p["volume"]) for p in pieces),
    }


def obj_text(faces: list[Face]) -> str:
    lines, k = [], 1
    for f in faces:
        lines.extend(f"v {x:.9g} {y:.9g} {z:.9g}" for x, y, z in f)
        lines.append("f " + " ".join(str(k + i) for i in range(len(f))))
        k += len(f)
    return "\n".join(lines) + "\n"


def mjcf(pieces: Sequence[Mapping[str, Any]], floor_z: float, density: float, gap: float,
         impactor: Mapping[str, Any] | None, *,
         anchors: Sequence[Mapping[str, Any]] | None = None,
         welds: Sequence[Mapping[str, Any]] | None = None,
         tendons: Sequence[Mapping[str, Any]] | None = None) -> str:
    assets, bodies, qpos, qvel = [], [], [], []
    sites_by_body: dict[str, list[tuple[str, list[float]]]] = {}
    piece_map = {p["name"]: p for p in pieces}
    for t in tendons or ():
        for side_key, body_key, anchor_key in (("c", "collar_piece", "anchor_collar"), ("s", "slab_piece", "anchor_slab")):
            bname = str(t[body_key])
            if bname not in piece_map:
                continue
            cen = piece_map[bname]["centroid"]
            local = (np.asarray(t[anchor_key], dtype=np.float64) - cen) * (1.0 - gap)
            sites_by_body.setdefault(bname, []).append((f"{t['id']}_{side_key}", [float(x) for x in local]))

    for a in anchors or ():
        hx, hy = 0.5 * float(a["size"][0]), 0.5 * float(a["size"][1])
        hz = 0.25
        pad = max(gap, 0.002)
        cz = float(a["z_support"]) - hz - pad if a["support_side"] == "bottom" else float(a["z_support"]) + hz + pad
        bodies.append(
            f'    <body name="anchor_{a["id"]}" pos="{a["center"][0]:.9g} {a["center"][1]:.9g} {cz:.9g}">'
            f'<geom type="box" size="{hx:.9g} {hy:.9g} {hz:.9g}"/></body>'
        )
    for p in pieces:
        local = (p["verts"] - p["centroid"]) * (1 - gap)
        assets.append(f'    <mesh name="{p["name"]}" vertex="{" ".join(f"{x:.9g}" for x in local.ravel())}"/>')
        c = p["centroid"]
        site_xml = "".join(
            f'<site name="{sname}" pos="{sp[0]:.9g} {sp[1]:.9g} {sp[2]:.9g}" size="0.01"/>'
            for sname, sp in sites_by_body.get(p["name"], ())
        )
        bodies.append(f'    <body name="{p["name"]}" pos="{c[0]:.9g} {c[1]:.9g} {c[2]:.9g}"><freejoint/>'
                      f'<geom type="mesh" mesh="{p["name"]}" density="{density:g}"/>{site_xml}</body>')
        qpos += [*c, 1, 0, 0, 0]
        qvel += [0] * 6
    if impactor:
        r, m = float(impactor["radius"]), float(impactor["mass"])
        pos, vel = impactor["pos"], impactor["vel"]
        bodies.append(f'    <body name="impactor" pos="{pos[0]:g} {pos[1]:g} {pos[2]:g}"><freejoint/>'
                      f'<geom type="sphere" size="{r:g}" mass="{m:g}"/></body>')
        qpos += [*pos, 1, 0, 0, 0]
        qvel += [*vel, 0, 0, 0]

    extra_sections: list[str] = []
    if welds:
        weld_lines = [
            f'    <weld name="weld_{w["collar"]}" body1="anchor_{w["anchor"]}" body2="{w["collar"]}" solref="0.005 1"/>'
            for w in welds
        ]
        extra_sections += ["  <equality>", *weld_lines, "  </equality>"]
    if tendons:
        tendon_lines: list[str] = []
        for t in tendons:
            if t["collar_piece"] not in piece_map or t["slab_piece"] not in piece_map:
                continue
            pc = piece_map[t["collar_piece"]]
            ps = piece_map[t["slab_piece"]]
            wc = pc["centroid"] + (np.asarray(t["anchor_collar"], dtype=np.float64) - pc["centroid"]) * (1.0 - gap)
            ws = ps["centroid"] + (np.asarray(t["anchor_slab"], dtype=np.float64) - ps["centroid"]) * (1.0 - gap)
            rest_len = float(np.linalg.norm(ws - wc))
            hi_len = rest_len + float(t["rupture_disp_m"])
            k_eff = min(float(t["stiffness_n_m"]), 5e4)
            damp = 2.0 * 0.3 * math.sqrt(k_eff * max(density * min(float(pc["volume"]), float(ps["volume"])), 1.0))
            tendon_lines.append(
                f'    <spatial name="{t["id"]}" stiffness="{k_eff:.9g}" damping="{damp:.9g}" '
                f'springlength="{rest_len:.9g}" limited="true" range="0 {hi_len:.9g}">'
                f'<site site="{t["id"]}_c"/><site site="{t["id"]}_s"/></spatial>'
            )
        if tendon_lines:
            extra_sections += ["  <tendon>", *tendon_lines, "  </tendon>"]

    return "\n".join([
        '<mujoco model="fracture">', '  <option timestep="0.002"/>', "  <asset>", *assets, "  </asset>",
        "  <worldbody>",
        f'    <geom name="floor" type="plane" size="0 0 0.1" pos="0 0 {floor_z:.9g}"/>',
        *bodies, "  </worldbody>", *extra_sections, "  <keyframe>",
        f'    <key name="start" qpos="{" ".join(f"{x:.9g}" for x in qpos)}" qvel="{" ".join(f"{x:g}" for x in qvel)}"/>',
        "  </keyframe>", "</mujoco>", ""])


def _vec3(v: Any, field: str) -> list[float]:
    if not (isinstance(v, list) and len(v) == 3 and all(isinstance(x, (int, float)) and not isinstance(x, bool)
                                                        and math.isfinite(x) for x in v)):
        P.fail(f"{field} is [x, y, z], three finite numbers")
    return [float(x) for x in v]


def cut(spec: Mapping[str, Any]) -> dict[str, Any]:
    started = time.perf_counter()
    params = spec["params"]
    if ("box" in params) == ("mesh" in params):
        P.fail("name the solid: params.box [sx, sy, sz] or params.mesh (a closed .obj), not both")
    parts: list[list[Face]] | None = None
    if "box" in params:
        size = _vec3(params["box"], "params.box")
        if min(size) <= 0:
            P.fail("params.box is three positive lengths")
        faces = box_faces(size)
    else:
        points, faces = read_solid(params["mesh"])
        if not is_convex(points, faces):
            parts = convex_parts(faces)
    impact = _vec3(params["impact"], "params.impact") if "impact" in params else None
    cluster = float(params.get("cluster", 0.5 if impact is not None else 0.0))
    gap = float(params.get("gap", 0.002))
    density = float(params.get("density", 1000.0))
    impactor = None
    keys = ("impactor_radius", "impactor_mass", "impactor_pos", "impactor_vel")
    if any(k in params for k in keys):
        if not all(k in params for k in keys):
            P.fail("an impactor needs params.impactor_radius, impactor_mass, impactor_pos and impactor_vel")
        impactor = {"radius": float(params["impactor_radius"]), "mass": float(params["impactor_mass"]),
                    "pos": _vec3(params["impactor_pos"], "params.impactor_pos"),
                    "vel": _vec3(params["impactor_vel"], "params.impactor_vel")}
    whole, _ = volume_centroid(faces)
    if whole <= 0:
        P.fail("the solid has no volume: are its faces counter-clockwise seen from outside?")
    seed = int(params.get("seed", 0))
    folder = P.OUT / "pieces"
    folder.mkdir(parents=True, exist_ok=True)
    floor_z = float(vertices(faces)[:, 2].min())

    anchors = None
    welds = None
    tendons = None
    extra_doc: dict[str, Any] = {}
    extra_report: dict[str, Any] = {}
    if "columns" in params:
        if parts is not None:
            P.fail("column-slab punching fracture requires a convex slab solid")
        count = int(params.get("pieces", 0))
        if not 0 <= count <= PIECES_MAX:
            P.fail(f"params.pieces is 0 to {PIECES_MAX} when params.columns is set")
        result = fracture_column_slab(
            faces, params["columns"], field_pieces=count, seed=seed, impact=impact, cluster=cluster,
        )
        pieces = result["pieces"]
        for p in pieces:
            (folder / f"{p['name']}.obj").write_text(obj_text(p["faces"]))
        rows = [
            {
                "name": p["name"],
                "role": p["role"],
                "column_id": p["column_id"],
                "sector": p["sector"],
                "anchored": p["anchored"],
                "volume": P._f(p["volume"]),
                "centroid": [P._f(x) for x in p["centroid"]],
                "vertices": int(len(p["verts"])),
                "faces": len(p["faces"]),
                "punch_angle_deg": P._f(p["punch_angle_deg"]) if p["punch_angle_deg"] is not None else None,
                "radial_offset_m": P._f(p["radial_offset_m"]) if p["radial_offset_m"] is not None else None,
            }
            for p in pieces
        ]
        anchors = result["anchors"]
        welds = result["welds"]
        tendons = result["rebar_ties"]
        engine_name = "numpy punching-shear + Voronoi convex clipping"
        convex_parts_count = 1
        extra_doc = {
            "anchors": anchors,
            "welds": welds,
            "rebar_ties": tendons,
            "perimeter_metrics": result["perimeter_metrics"],
        }
        extra_report = {
            "anchors": len(anchors),
            "rebar_ties": len(tendons),
            "punching_shear": result["perimeter_metrics"],
        }
    else:
        count = int(params["pieces"])
        if not 2 <= count <= PIECES_MAX:
            P.fail(f"params.pieces is 2 to {PIECES_MAX}")
        rng = np.random.default_rng(seed)
        solids = parts or [faces]
        pts = seeds(solids, count, rng, impact, cluster)
        pieces = []
        cut_cells = [cell for part in solids for cell in cells(part, pts)]
        if parts and sum(bool(c) for c in cut_cells) > CONCAVE_PIECES_MAX:
            P.fail(f"{len(parts)} convex parts by {count} seeds is more than {CONCAVE_PIECES_MAX} pieces: ask for fewer pieces")
        for i, cell in enumerate(cut_cells):
            if not cell:
                continue
            vol, cen = volume_centroid(cell)
            if vol <= (1e-6 if parts else EPS) * whole:      # a concave solid's cuts leave slivers no engine can weigh
                continue
            name = f"piece_{len(pieces) if parts else i:03d}"
            (folder / f"{name}.obj").write_text(obj_text(cell))
            pieces.append({"name": name, "volume": vol, "centroid": cen, "verts": vertices(cell), "faces": len(cell)})
        rows = [{"name": p["name"], "volume": P._f(p["volume"]), "centroid": [P._f(x) for x in p["centroid"]],
                 "vertices": int(len(p["verts"])), "faces": p["faces"]} for p in pieces]
        engine_name = "numpy Voronoi convex clipping"
        convex_parts_count = len(solids)

    vols = [p["volume"] for p in pieces]
    total = sum(vols)
    (P.OUT / "fracture.xml").write_text(mjcf(
        pieces, floor_z, density, gap, impactor,
        anchors=anchors, welds=welds, tendons=tendons,
    ))
    doc = {"solid_volume": P._f(whole), "pieces_volume": P._f(total),
           "volume_error_rel": P._f(abs(total - whole) / whole), "pieces": len(pieces),
           "smallest": P._f(min(vols)), "largest": P._f(max(vols)),
           "rows": rows, **extra_doc}
    (P.OUT / "pieces.json").write_text(json.dumps(doc, sort_keys=True, indent=1))
    report = {"op": "mesh.fracture", "engine": engine_name, "versions": {"numpy": np.__version__},
              "units": {"length": "m", "density": "kg/m^3"}, "pieces": len(pieces), "seeds": count,
              "convex_parts": convex_parts_count, **extra_report,
              "volume_error_rel": doc["volume_error_rel"], "impactor": impactor is not None, "gap": gap,
              "determinism": "the same solid and seed cut the same pieces",
              "s_call": round(time.perf_counter() - started, 4),
              "files": {"model": "out/fracture.xml", "sha256": P._sha(P.OUT / "fracture.xml")}}
    (P.OUT / "report.json").write_text(json.dumps(report, sort_keys=True, indent=1, default=str))
    return report


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] != "cut":
        print("usage: fracture.py cut <spec json>", file=sys.stderr)
        return 2
    spec = json.loads(argv[1])
    return P.run_verb(lambda: cut(spec))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
