"""``real2sim.mjcf``: reconstructed parts in captured states assembled into one MuJoCo scene, with each moving part's
joint fitted from how it moved (NumPy; Open3D only to surface a point cloud).

    python real2sim_mjcf.py assemble <spec json>

``scene`` is a .json ``{"parts": [{"name", "file", "parent"?, "poses"?, "joint"?, "density"?, "mass"?}], "ground"?}``.
``file`` is one of the call's ``parts``: an .obj mesh, or a .ply mesh or point cloud (``real2sim.reconstruct``'s
``reference/objects/<name>.ply``), in world coordinates of the first captured state. ``poses`` are 4x4 transforms
(16 numbers, row by row) taking that part from the first state to each later state (``real2sim.fit_pose``'s transform
for the part between two captures); the first state is the identity and needs no entry. ``joint`` is ``auto`` (the
default for a part with a parent: hinge, slide or fixed from the motion), ``hinge``, ``slide``, ``fixed`` or ``free``
(a root part only: a loose object; a root is fixed to the world otherwise).

The joint fit works on each part's motion relative to its parent: a rotation above 2 degrees in any state is a hinge
(axis from the rotations, the axis point by least squares over every state, its range the angles seen), else a
translation above 5 mm is a slide (axis the motion's principal direction, its range the distances seen), else the
part is fixed. Each fit reports its residual: a hinge's slip along and off its axis, a slide's motion off its axis.

A point cloud is surfaced by screened Poisson (normals estimated, the lowest-density 5% of vertices cut, cropped to the
points' box) and reduced to ``triangles``. MuJoCo collides each mesh by its convex hull; a concave part goes on to
``mesh.collision_set``. Mass comes from ``density`` (500 kg/m3) over the mesh, or ``mass``.

Writes ``out/scene.xml`` (bodies nested by parent, one mesh geom each, a ground plane unless ``ground`` is false),
``out/meshes/<name>.obj`` (each part about its body's origin), ``out/scene.json`` (the joints with their axes, ranges
and residuals, each part's volume and the states it was seen in) and ``out/report.json``.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import physics as P  # noqa: E402

KIND = "render.real2sim.scene.v1"
PARTS_MAX = 32
STATES_MAX = 16
HINGE_MIN_DEG = 2.0
SLIDE_MIN_M = 0.005
JOINTS = ("auto", "hinge", "slide", "fixed", "free")


# -- geometry ------------------------------------------------------------------------------------------------------

def read_obj(path: Path) -> tuple[np.ndarray, np.ndarray]:
    verts, faces = [], []
    for line in path.read_text(errors="replace").splitlines():
        bits = line.split()
        if not bits:
            continue
        if bits[0] == "v" and len(bits) >= 4:
            verts.append([float(v) for v in bits[1:4]])
        elif bits[0] == "f" and len(bits) >= 4:
            idx = [int(b.split("/")[0]) for b in bits[1:]]
            idx = [i - 1 if i > 0 else len(verts) + i for i in idx]
            faces += [[idx[0], idx[k], idx[k + 1]] for k in range(1, len(idx) - 1)]
    return np.asarray(verts, dtype=np.float64).reshape(-1, 3), np.asarray(faces, dtype=np.int64).reshape(-1, 3)


def _o3d() -> Any:
    try:
        import open3d  # noqa: PLC0415
    except ImportError:
        P.fail("this image has no Open3D, which surfaces a point cloud", P.NOT_IN_IMAGE)
    return open3d


def surface(points: np.ndarray, triangles: int) -> tuple[np.ndarray, np.ndarray]:
    """A watertight surface over a point cloud: screened Poisson, low-density skin cut, cropped and reduced."""
    o3d = _o3d()
    cloud = o3d.geometry.PointCloud(o3d.utility.Vector3dVector(points))
    span = float(np.linalg.norm(points.max(0) - points.min(0))) or 1.0
    cloud.estimate_normals(o3d.geometry.KDTreeSearchParamHybrid(radius=0.05 * span, max_nn=30))
    cloud.orient_normals_consistent_tangent_plane(20)
    mesh, density = o3d.geometry.TriangleMesh.create_from_point_cloud_poisson(cloud, depth=8)
    density = np.asarray(density)
    mesh.remove_vertices_by_mask(density < np.quantile(density, 0.05))
    mesh = mesh.crop(cloud.get_axis_aligned_bounding_box())
    if len(mesh.triangles) > triangles:
        mesh = mesh.simplify_quadric_decimation(triangles)
    mesh.remove_unreferenced_vertices()
    return np.asarray(mesh.vertices, dtype=np.float64), np.asarray(mesh.triangles, dtype=np.int64)


def read_part(path: Path, triangles: int) -> tuple[np.ndarray, np.ndarray, str]:
    if path.suffix.lower() == ".obj":
        v, f = read_obj(path)
        how = "mesh"
    else:
        o3d = _o3d()
        mesh = o3d.io.read_triangle_mesh(str(path))
        if len(mesh.triangles):
            v, f, how = np.asarray(mesh.vertices, dtype=np.float64), np.asarray(mesh.triangles, dtype=np.int64), "mesh"
        else:
            pts = np.asarray(o3d.io.read_point_cloud(str(path)).points, dtype=np.float64)
            if len(pts) < 50:
                P.fail(f"{path.name}: a point cloud of {len(pts)} points is too thin to surface (50 at least)")
            v, f = surface(pts, triangles)
            how = "poisson"
    if len(v) < 4 or len(f) < 4 or not np.isfinite(v).all():
        P.fail(f"{path.name}: the part has no closed surface of finite vertices")
    return v, f, how


def volume_centre(v: np.ndarray, f: np.ndarray) -> tuple[float, np.ndarray]:
    """Signed volume and centroid by tetrahedra from the origin; an open or flipped shell falls back to the vertex mean."""
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    vol6 = np.einsum("ij,ij->i", a, np.cross(b, c))
    total = float(vol6.sum()) / 6.0
    if abs(total) < 1e-12:
        return 0.0, v.mean(0)
    centre = ((a + b + c) * vol6[:, None]).sum(0) / (4.0 * vol6.sum())
    return abs(total), centre


def write_obj(path: Path, v: np.ndarray, f: np.ndarray) -> None:
    lines = [f"v {x:.6f} {y:.6f} {z:.6f}" for x, y, z in v] + [f"f {a + 1} {b + 1} {c + 1}" for a, b, c in f]
    path.write_text("\n".join(lines) + "\n")


# -- the joint fit -------------------------------------------------------------------------------------------------

def as_matrix(value: Any, where: str) -> np.ndarray:
    m = np.asarray(value, dtype=np.float64)
    if m.size != 16 or not np.isfinite(m).all():
        P.fail(f"{where} is a 4x4 transform, 16 numbers row by row")
    m = m.reshape(4, 4)
    r = m[:3, :3]
    if np.abs(r @ r.T - np.eye(3)).max() > 1e-3 or np.linalg.det(r) <= 0 or np.abs(m[3] - [0, 0, 0, 1]).max() > 1e-9:
        P.fail(f"{where} is a rigid transform (a rotation and a move): scale or shear cannot be a joint")
    return m


def rotvec(r: np.ndarray) -> np.ndarray:
    """The rotation's axis times its angle (rad)."""
    cos = np.clip((np.trace(r) - 1) / 2, -1.0, 1.0)
    ang = float(np.arccos(cos))
    if ang < 1e-9:
        return np.zeros(3)
    w = np.array([r[2, 1] - r[1, 2], r[0, 2] - r[2, 0], r[1, 0] - r[0, 1]])
    if np.linalg.norm(w) < 1e-9:   # half a turn: the axis is the column of R + I with the largest norm
        m = (r + np.eye(3)) / 2
        axis = m[:, int(np.argmax(np.linalg.norm(m, axis=0)))]
        return axis / np.linalg.norm(axis) * ang
    return w / np.linalg.norm(w) * ang


def fit_joint(rel: Sequence[np.ndarray], centre: np.ndarray, asked: str) -> dict[str, Any]:
    """A part's joint from its transforms relative to its parent in each later state (the first is the identity)."""
    if not rel:
        return {"type": "fixed", "reason": "seen in one state"}
    vecs = [rotvec(m[:3, :3]) for m in rel]
    angles = [float(np.linalg.norm(w)) for w in vecs]
    moves = [float(np.linalg.norm(m[:3, 3])) for m in rel]
    kind = asked
    if asked == "auto":
        kind = "hinge" if max(angles) > np.radians(HINGE_MIN_DEG) else "slide" if max(moves) > SLIDE_MIN_M else "fixed"
    if kind == "fixed":
        return {"type": "fixed", "largest_turn_deg": round(float(np.degrees(max(angles))), 4),
                "largest_move_m": round(max(moves), 6)}
    if kind == "hinge":
        k = int(np.argmax(angles))
        if angles[k] < 1e-6:
            P.fail("a hinge was asked for a part that does not turn between its states")
        axis = vecs[k] / angles[k]
        rows = np.concatenate([np.eye(3) - m[:3, :3] for m in rel])
        rhs = np.concatenate([m[:3, 3] for m in rel])
        point = np.linalg.lstsq(rows, rhs, rcond=None)[0]
        point = point + axis * float(np.dot(centre - point, axis))
        signed = [float(np.dot(w, axis)) for w in vecs]
        slip = [float(np.dot(m[:3, 3] - (np.eye(3) - m[:3, :3]) @ point, axis)) for m in rel]
        off = [float(np.linalg.norm((m[:3, 3] - (np.eye(3) - m[:3, :3]) @ point) - s * axis)) for m, s in zip(rel, slip)]
        tilt = [float(np.degrees(np.linalg.norm(w - s * axis))) for w, s in zip(vecs, signed)]
        return {"type": "hinge", "axis": axis.tolist(), "point": point.tolist(),
                "range": [min(0.0, *signed), max(0.0, *signed)],
                "residual": {"slip_along_axis_m": round(max(map(abs, slip)), 6), "off_axis_m": round(max(off), 6),
                             "axis_tilt_deg": round(max(tilt), 4)}}
    moves_v = np.stack([m[:3, 3] for m in rel])
    _, _, vt = np.linalg.svd(moves_v, full_matrices=False)
    axis = vt[0] if np.dot(vt[0], moves_v[int(np.argmax(moves))]) >= 0 else -vt[0]
    if max(moves) < 1e-9:
        P.fail("a slide was asked for a part that does not move between its states")
    dist = [float(np.dot(t, axis)) for t in moves_v]
    off = [float(np.linalg.norm(t - d * axis)) for t, d in zip(moves_v, dist)]
    return {"type": "slide", "axis": axis.tolist(), "point": centre.tolist(),
            "range": [min(0.0, *dist), max(0.0, *dist)],
            "residual": {"off_axis_m": round(max(off), 6), "turn_deg": round(float(np.degrees(max(angles))), 4)}}


# -- the scene -----------------------------------------------------------------------------------------------------

def parse_scene(doc: Any, files: Mapping[str, Path]) -> list[dict[str, Any]]:
    if not isinstance(doc, dict) or not isinstance(doc.get("parts"), list) or not 1 <= len(doc["parts"]) <= PARTS_MAX:
        P.fail(f"params.scene lists 1 to {PARTS_MAX} parts")
    parts, names = [], set()
    for k, p in enumerate(doc["parts"]):
        name = p.get("name") if isinstance(p, dict) else None
        if not isinstance(name, str) or not name.replace("_", "").replace("-", "").isalnum() or name in names:
            P.fail(f"scene parts[{k}].name is a distinct word (letters, digits, - and _)")
        names.add(name)
        file = str(p.get("file", ""))
        if Path(file).name not in files:
            P.fail(f"scene part {name}: file {file!r} is not one of params.parts")
        poses = p.get("poses") or []
        if not isinstance(poses, list) or len(poses) > STATES_MAX - 1:
            P.fail(f"scene part {name}: poses lists at most {STATES_MAX - 1} later states")
        joint = str(p.get("joint", "auto" if p.get("parent") else "fixed"))
        if joint not in JOINTS or (joint == "free" and p.get("parent")):
            P.fail(f"scene part {name}: joint is one of {', '.join(JOINTS)}, free for a root part only")
        density, mass = p.get("density", 500.0), p.get("mass")
        if not (isinstance(density, (int, float)) and 1 <= density <= 30_000) or \
                (mass is not None and not (isinstance(mass, (int, float)) and 0 < mass <= 100_000)):
            P.fail(f"scene part {name}: density is 1 to 30,000 kg/m3 and mass above 0 kg")
        parts.append({"name": name, "file": files[Path(file).name], "parent": p.get("parent"),
                      "poses": [as_matrix(m, f"scene part {name} poses[{i}]") for i, m in enumerate(poses)],
                      "joint": joint, "density": float(density), "mass": None if mass is None else float(mass)})
    by = {p["name"]: p for p in parts}
    for p in parts:
        seen, q = set(), p
        while q["parent"] is not None:
            if q["parent"] not in by or q["name"] in seen:
                P.fail(f"scene part {p['name']}: its parent chain names a missing part or loops")
            seen.add(q["name"])
            q = by[q["parent"]]
    return parts


def states_of(part: Mapping[str, Any], by: Mapping[str, Mapping[str, Any]], n: int) -> list[np.ndarray]:
    """The part's world transform in each later state; a part without poses moves with its parent."""
    if part["poses"]:
        if len(part["poses"]) != n:
            P.fail(f"scene part {part['name']}: every part with poses lists the same {n} later states")
        return list(part["poses"])
    if part["parent"] is None:
        return [np.eye(4)] * n
    return states_of(by[part["parent"]], by, n)


def body_xml(part: Mapping[str, Any], kids: Mapping[str, list], info: Mapping[str, Mapping[str, Any]],
             parent_pos: np.ndarray, depth: int) -> list[str]:
    me = info[part["name"]]
    pad = "  " * depth
    pos = me["centre"] - parent_pos
    out = [f'{pad}<body name="{part["name"]}" pos="{_v(pos)}">']
    joint = me["joint"]
    if joint["type"] == "free":
        out.append(f'{pad}  <freejoint name="{part["name"]}_free"/>')
    elif joint["type"] in ("hinge", "slide"):
        lo, hi = joint["range"]
        out.append(f'{pad}  <joint name="{part["name"]}_{joint["type"]}" type="{joint["type"]}" '
                   f'pos="{_v(np.asarray(joint["point"]) - me["centre"])}" axis="{_v(joint["axis"])}" '
                   f'range="{lo:.6f} {hi:.6f}" limited="true" damping="0.1"/>')
    weight = f'mass="{part["mass"]:.6f}"' if part["mass"] is not None else f'density="{part["density"]:.3f}"'
    out.append(f'{pad}  <geom type="mesh" mesh="{part["name"]}" {weight}/>')
    for kid in kids.get(part["name"], []):
        out += body_xml(kid, kids, info, me["centre"], depth + 1)
    out.append(f"{pad}</body>")
    return out


def _v(x: Any) -> str:
    return " ".join(f"{float(c):.6f}" for c in x)


def assemble(spec: Mapping[str, Any]) -> dict[str, Any]:
    started = time.perf_counter()
    params = spec["params"]
    files = {Path(f).name: Path(f) for f in params["parts"]}
    try:
        doc = json.loads(Path(params["scene"]).read_text())
    except (OSError, ValueError) as e:
        P.fail(f"params.scene does not read: {str(e)[:200]}")
    triangles = int(params.get("triangles", 20_000))
    if not 100 <= triangles <= 500_000:
        P.fail("params.triangles is 100 to 500,000")
    parts = parse_scene(doc, files)
    by = {p["name"]: p for p in parts}
    n = max((len(p["poses"]) for p in parts), default=0)
    info: dict[str, dict[str, Any]] = {}
    out_dir = P.OUT / "meshes"
    out_dir.mkdir(parents=True, exist_ok=True)
    for p in parts:
        v, f, how = read_part(p["file"], triangles)
        vol, centre = volume_centre(v, f)
        write_obj(out_dir / f"{p['name']}.obj", v - centre, f)
        info[p["name"]] = {"centre": centre, "volume_m3": vol, "lowest_z": float(v[:, 2].min()), "surface": how, "vertices": int(len(v)),
                           "triangles": int(len(f))}
    for p in parts:
        me = info[p["name"]]
        if p["parent"] is None:
            me["joint"] = {"type": "free" if p["joint"] == "free" else "fixed"}
            continue
        mine, theirs = states_of(p, by, n), states_of(by[p["parent"]], by, n)
        rel = [np.linalg.inv(b) @ a for a, b in zip(mine, theirs)]
        me["joint"] = fit_joint(rel, me["centre"], p["joint"])
    kids: dict[str, list] = {}
    for p in parts:
        if p["parent"] is not None:
            kids.setdefault(p["parent"], []).append(p)
    lines = ['<mujoco model="real2sim">', '  <compiler angle="radian" meshdir="meshes"/>', "  <asset>"]
    lines += [f'    <mesh name="{p["name"]}" file="{p["name"]}.obj"/>' for p in parts]
    lines += ["  </asset>", "  <worldbody>"]
    if params.get("ground", doc.get("ground", True)):
        floor = min(info[p["name"]]["lowest_z"] for p in parts)
        lines.append(f'    <geom name="ground" type="plane" size="0 0 0.05" pos="0 0 {floor:.6f}"/>')
    for p in parts:
        if p["parent"] is None:
            lines += body_xml(p, kids, info, np.zeros(3), 2)
    lines += ["  </worldbody>", "</mujoco>"]
    xml = "\n".join(lines) + "\n"
    (P.OUT / "scene.xml").write_text(xml)
    table = [{"name": p["name"], "parent": p["parent"], "states": 1 + len(p["poses"]),
              **{k: (v.tolist() if isinstance(v, np.ndarray) else v) for k, v in info[p["name"]].items()}} for p in parts]
    moving = [t for t in table if t["joint"]["type"] in ("hinge", "slide")]
    result = {"kind": KIND, "scene": "scene.xml", "parts": table, "states": n + 1, "moving_parts": len(moving)}
    (P.OUT / "scene.json").write_text(json.dumps(result, sort_keys=True, indent=1))
    report = {"op": "real2sim.mjcf", "parts": len(parts), "states": n + 1,
              "joints": {t["name"]: t["joint"]["type"] for t in table}, "versions": {"numpy": np.__version__},
              "s_call": round(time.perf_counter() - started, 4),
              "output_hash": hashlib.sha256(xml.encode()).hexdigest()}
    (P.OUT / "report.json").write_text(json.dumps(report, sort_keys=True, indent=1))
    return report


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] != "assemble":
        print("usage: real2sim_mjcf.py assemble <spec json>", file=sys.stderr)
        return 2
    spec = json.loads(argv[1])
    return P.run_verb(lambda: assemble(spec))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
