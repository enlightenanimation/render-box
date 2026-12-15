"""``mesh.fracture``: a convex solid cut into Voronoi pieces, written as OBJ pieces and as a MuJoCo model whose pieces
are free bodies, so ``physics.run`` drops, hits or shatters it.

    python fracture.py cut <spec json>

This is the pre-fracture practice of game and film destruction (Blender's Cell Fracture, Houdini's Voronoi
Fracture): the cut is decided before the run and the pieces then fly apart under rigid contact. It does not predict
where a crack runs in a real material; that needs a fracture-mechanics solver.

The solid is ``box`` [sx, sy, sz] (centred on the origin) or ``mesh``, a convex .obj (each face a half-space; a
vertex outside another face's plane fails the call ``mesh is not convex``). ``pieces`` seed points are drawn inside
the solid with ``seed``; with ``impact`` [x, y, z] and ``cluster`` (0 to 1) a share of the seeds is drawn from a
Gaussian around the impact point, so pieces are small where it is hit and large away from it. Each piece is the solid
clipped by the bisector planes to every nearer seed (exact convex clipping in NumPy), so the pieces tile the solid:
their volumes add to its volume.

Outputs: ``out/pieces/piece_000.obj`` ... (each piece in the solid's own coordinates), ``out/fracture.xml`` (a floor at
the solid's lowest point, each piece a body with a free joint and a convex mesh geom given inline, shrunk toward its
centroid by ``gap`` so neighbours start just apart, ``density`` kg/m^3, and with ``impactor_radius``,
``impactor_mass``, ``impactor_pos`` and ``impactor_vel`` a sphere thrown at it; keyframe 0 holds the start), ``out/pieces.json`` (each piece's volume, centroid
and vertex count, ``volume_error_rel`` of the tiling, the smallest and largest piece) and ``out/report.json``.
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
EPS = 1e-12

Face = np.ndarray  # [k, 3] vertices, counter-clockwise seen from outside


def box_faces(size: Sequence[float]) -> list[Face]:
    hx, hy, hz = (float(s) / 2 for s in size)
    v = np.array([[x, y, z] for x in (-hx, hx) for y in (-hy, hy) for z in (-hz, hz)])
    quads = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return [v[list(q)] for q in quads]


def read_obj(path: str) -> list[Face]:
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
    size = float(np.ptp(v, axis=0).max()) or 1.0
    for f in out:
        n, d = plane(f)
        if np.any(v @ n - d > 1e-6 * size):
            P.fail("mesh is not convex (a vertex lies outside another face's plane): cut a convex solid, or split "
                   "the mesh into convex parts first")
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


def seeds(faces: list[Face], count: int, rng: np.random.Generator, impact: Any, cluster: float) -> np.ndarray:
    v = vertices(faces)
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
        got.extend(p[inside(p, faces)][: count - len(got)])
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


def obj_text(faces: list[Face]) -> str:
    lines, k = [], 1
    for f in faces:
        lines.extend(f"v {x:.9g} {y:.9g} {z:.9g}" for x, y, z in f)
        lines.append("f " + " ".join(str(k + i) for i in range(len(f))))
        k += len(f)
    return "\n".join(lines) + "\n"


def mjcf(pieces: Sequence[Mapping[str, Any]], floor_z: float, density: float, gap: float,
         impactor: Mapping[str, Any] | None) -> str:
    assets, bodies, qpos, qvel = [], [], [], []
    for p in pieces:
        local = (p["verts"] - p["centroid"]) * (1 - gap)
        assets.append(f'    <mesh name="{p["name"]}" vertex="{" ".join(f"{x:.9g}" for x in local.ravel())}"/>')
        c = p["centroid"]
        bodies.append(f'    <body name="{p["name"]}" pos="{c[0]:.9g} {c[1]:.9g} {c[2]:.9g}"><freejoint/>'
                      f'<geom type="mesh" mesh="{p["name"]}" density="{density:g}"/></body>')
        qpos += [*c, 1, 0, 0, 0]
        qvel += [0] * 6
    if impactor:
        r, m = float(impactor["radius"]), float(impactor["mass"])
        pos, vel = impactor["pos"], impactor["vel"]
        bodies.append(f'    <body name="impactor" pos="{pos[0]:g} {pos[1]:g} {pos[2]:g}"><freejoint/>'
                      f'<geom type="sphere" size="{r:g}" mass="{m:g}"/></body>')
        qpos += [*pos, 1, 0, 0, 0]
        qvel += [*vel, 0, 0, 0]
    return "\n".join([
        '<mujoco model="fracture">', '  <option timestep="0.002"/>', "  <asset>", *assets, "  </asset>",
        "  <worldbody>",
        f'    <geom name="floor" type="plane" size="0 0 0.1" pos="0 0 {floor_z:.9g}"/>',
        *bodies, "  </worldbody>", "  <keyframe>",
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
        P.fail("name the solid: params.box [sx, sy, sz] or params.mesh (a convex .obj), not both")
    if "box" in params:
        size = _vec3(params["box"], "params.box")
        if min(size) <= 0:
            P.fail("params.box is three positive lengths")
        faces = box_faces(size)
    else:
        faces = read_obj(params["mesh"])
    count = int(params["pieces"])
    if not 2 <= count <= PIECES_MAX:
        P.fail(f"params.pieces is 2 to {PIECES_MAX}")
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
    rng = np.random.default_rng(int(params.get("seed", 0)))
    pts = seeds(faces, count, rng, impact, cluster)
    pieces = []
    folder = P.OUT / "pieces"
    folder.mkdir(parents=True, exist_ok=True)
    for i, cell in enumerate(cells(faces, pts)):
        if not cell:
            continue
        vol, cen = volume_centroid(cell)
        if vol <= EPS * whole:
            continue
        name = f"piece_{i:03d}"
        (folder / f"{name}.obj").write_text(obj_text(cell))
        pieces.append({"name": name, "volume": vol, "centroid": cen, "verts": vertices(cell), "faces": len(cell)})
    total = sum(p["volume"] for p in pieces)
    floor_z = float(vertices(faces)[:, 2].min())
    (P.OUT / "fracture.xml").write_text(mjcf(pieces, floor_z, density, gap, impactor))
    vols = [p["volume"] for p in pieces]
    doc = {"solid_volume": P._f(whole), "pieces_volume": P._f(total),
           "volume_error_rel": P._f(abs(total - whole) / whole), "pieces": len(pieces),
           "smallest": P._f(min(vols)), "largest": P._f(max(vols)),
           "rows": [{"name": p["name"], "volume": P._f(p["volume"]), "centroid": [P._f(x) for x in p["centroid"]],
                     "vertices": int(len(p["verts"])), "faces": p["faces"]} for p in pieces]}
    (P.OUT / "pieces.json").write_text(json.dumps(doc, sort_keys=True, indent=1))
    report = {"op": "mesh.fracture", "engine": "numpy Voronoi convex clipping", "versions": {"numpy": np.__version__},
              "units": {"length": "m", "density": "kg/m^3"}, "pieces": len(pieces), "seeds": count,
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
