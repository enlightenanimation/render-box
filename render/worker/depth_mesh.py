"""``mesh.from_depth``: a closed triangle mesh from depth pictures with known cameras.

The call's ``views`` .json names the pictures and their cameras::

    {"intrinsics": {"fx": 600, "fy": 600, "cx": 320, "cy": 240},
     "views": [{"depth": "d000.npy", "pose": [[...4 rows of 4: camera to world...]]}, ...],
     "bounds": [[xmin, ymin, zmin], [xmax, ymax, zmax]], "voxel": 0.005,
     "depth_scale": 0.001, "zero": "far"}

Cameras follow OpenCV (x right, y down, z forward; a pixel's centre at whole coordinates) and depth is the distance
along z (``depth_scale`` turns a 16-bit PNG's units into metres; ``.npy`` is taken as metres unless it is scaled too).
A view may carry its own ``intrinsics``. The pictures are fused into a truncated signed distance (Curless and Levoy
1996): each voxel in front of a surface is free, each near it takes the averaged signed distance, and a voxel that
every view sees only from behind its surface is inside. Marching tetrahedra (six Kuhn tetrahedra a cube, so faces
match between cubes) draws the zero level inside a border of free voxels, so the surface is closed and every edge is
shared by exactly two triangles. Depth 0 means nothing along that ray (``zero``: ``far``) or no reading (``unknown``).

Writes ``out/mesh.obj`` (metres, triangles facing out), ``out/tsdf.npz`` (the field, its weights and the grid) and
``out/metrics.json``: blockers finite, watertight (every edge has two triangles, at least one triangle) and
oriented (positive enclosed volume); warnings observed (at least ``observed_min``, default 0.5, of the voxels near the
surface were seen by some view) and bodies (one closed body, unless the scene has several).
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path
from typing import Any, Mapping

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import physics as P  # noqa: E402
import physics_fit as F  # noqa: E402

rr = F.rr
TOOL = "render-box depth_mesh tsdf v1"
VOXELS_MAX = 8_000_000
VIEWS_MAX = 128
PIXELS_MAX = 4096 * 4096
#: Kuhn's six tetrahedra of the unit cube, by corner index (corner = x + 2 y + 4 z).
KUHN = np.array([[0, 1, 3, 7], [0, 1, 5, 7], [0, 2, 3, 7], [0, 2, 6, 7], [0, 4, 5, 7], [0, 4, 6, 7]])
CORNERS = np.array([[i & 1, (i >> 1) & 1, (i >> 2) & 1] for i in range(8)])


def _intrinsics(doc: Any, what: str) -> tuple[float, float, float, float]:
    if not isinstance(doc, dict) or not all(isinstance(doc.get(k), (int, float)) for k in ("fx", "fy", "cx", "cy")):
        P.fail(f"{what} is {{fx, fy, cx, cy}} in pixels")
    if not doc["fx"] > 0 or not doc["fy"] > 0:
        P.fail(f"{what}: fx and fy are above 0")
    return float(doc["fx"]), float(doc["fy"]), float(doc["cx"]), float(doc["cy"])


def read_depth(name: str, scale: float | None) -> np.ndarray:
    path = Path(name)
    if name.startswith(("/", "-")) or ".." in path.parts or not path.is_file():
        P.fail(f"depth picture {name} is not among the call's inputs")
    if name.lower().endswith(".npy"):
        depth = np.load(path, allow_pickle=False).astype(float)
        depth = depth * (scale if scale is not None else 1.0)
    elif name.lower().endswith(".png"):
        try:
            from PIL import Image  # noqa: PLC0415
        except ImportError:
            P.fail("this interpreter has no Pillow to read a PNG depth picture", "NOT_IN_IMAGE")
        depth = np.asarray(Image.open(path)).astype(float) * (scale if scale is not None else 0.001)
    else:
        P.fail(f"depth picture {name} is a .npy (metres) or a 16-bit .png")
    if depth.ndim != 2 or depth.size > PIXELS_MAX:
        P.fail(f"depth picture {name} is one channel of at most {PIXELS_MAX:,} pixels")
    return depth


def read_views(path: Path) -> dict[str, Any]:
    try:
        doc = json.loads(path.read_text())
    except (OSError, ValueError) as error:
        P.fail(f"params.views does not read as JSON: {error}")
    if not isinstance(doc, dict) or not isinstance(doc.get("views"), list) or not 1 <= len(doc["views"]) <= VIEWS_MAX:
        P.fail(f"params.views is an object whose views list holds 1 to {VIEWS_MAX} pictures")
    bounds = np.asarray(doc.get("bounds"), float) if doc.get("bounds") is not None else None
    if bounds is None or bounds.shape != (2, 3) or not (bounds[1] > bounds[0]).all():
        P.fail("params.views has bounds [[xmin, ymin, zmin], [xmax, ymax, zmax]] in metres")
    voxel = float(doc.get("voxel", 0))
    if not voxel > 0:
        P.fail("params.views has voxel, the cell size in metres, above 0")
    dims = np.ceil((bounds[1] - bounds[0]) / voxel).astype(int) + 1
    if int(np.prod(dims)) > VOXELS_MAX:
        P.fail(f"bounds over voxel make {int(np.prod(dims)):,} voxels, more than {VOXELS_MAX:,}: raise voxel",
               "TOO_LARGE")
    zero = doc.get("zero", "far")
    if zero not in ("far", "unknown"):
        P.fail("params.views zero is far or unknown")
    scale = doc.get("depth_scale")
    base = doc.get("intrinsics")
    views = []
    for i, v in enumerate(doc["views"]):
        if not isinstance(v, dict) or not isinstance(v.get("depth"), str):
            P.fail(f"views[{i}] names its depth picture")
        pose = np.asarray(v.get("pose"), float)
        if pose.shape != (4, 4) or not np.isfinite(pose).all():
            P.fail(f"views[{i}].pose is 4 rows of 4 numbers: camera to world")
        rot = pose[:3, :3]
        if not np.allclose(rot @ rot.T, np.eye(3), atol=1e-4) or np.linalg.det(rot) < 0:
            P.fail(f"views[{i}].pose has a rotation in its top-left 3 by 3")
        views.append({"depth": read_depth(v["depth"], scale), "name": v["depth"], "pose": pose,
                      "k": _intrinsics(v.get("intrinsics", base), f"views[{i}].intrinsics")})
    trunc = float(doc.get("truncation", 3 * voxel))
    if not trunc >= voxel:
        P.fail("params.views truncation is at least one voxel")
    return {"views": views, "bounds": bounds, "voxel": voxel, "dims": dims, "zero": zero, "trunc": trunc}


def fuse(setup: Mapping[str, Any]) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """The truncated signed distance at every voxel centre (positive outside), its weight, and the grid's points."""
    dims, lo, voxel, trunc = setup["dims"], setup["bounds"][0], setup["voxel"], setup["trunc"]
    axes = [lo[a] + voxel * np.arange(dims[a]) for a in range(3)]
    gx, gy, gz = np.meshgrid(*axes, indexing="ij")
    pts = np.stack([gx.ravel(), gy.ravel(), gz.ravel()], 1)
    total, weight = np.zeros(len(pts)), np.zeros(len(pts))
    free, behind = np.zeros(len(pts), bool), np.zeros(len(pts), bool)
    for v in setup["views"]:
        fx, fy, cx, cy = v["k"]
        rot, t = v["pose"][:3, :3], v["pose"][:3, 3]
        cam = (pts - t) @ rot
        z = cam[:, 2]
        ahead = z > 1e-9
        u = np.full(len(pts), -1.0)
        w = np.full(len(pts), -1.0)
        u[ahead] = fx * cam[ahead, 0] / z[ahead] + cx
        w[ahead] = fy * cam[ahead, 1] / z[ahead] + cy
        cols, rows = np.rint(u).astype(int), np.rint(w).astype(int)
        depth = v["depth"]
        seen = ahead & (cols >= 0) & (rows >= 0) & (cols < depth.shape[1]) & (rows < depth.shape[0])
        d = np.full(len(pts), np.nan)
        d[seen] = depth[rows[seen], cols[seen]]
        bad = ~np.isfinite(d) | (d <= 0)
        if setup["zero"] == "far":
            free |= seen & bad
        seen &= ~bad
        sdf = np.where(seen, d - z, 0.0)
        near = seen & (sdf >= -trunc)
        free |= seen & (sdf > trunc)
        behind |= seen & (sdf < -trunc)
        total[near] += np.clip(sdf[near] / trunc, -1, 1)
        weight[near] += 1
    tsdf = np.where(weight > 0, total / np.maximum(weight, 1), np.where(free, 1.0, np.where(behind, -1.0, 1.0)))
    return tsdf.reshape(*dims), weight.reshape(*dims), pts, np.asarray(axes, dtype=object)


def march(field: np.ndarray, lo: np.ndarray, voxel: float) -> tuple[np.ndarray, np.ndarray]:
    """The zero level of ``field`` (negative inside) by marching tetrahedra, inside a border of positive values, so
    every edge of the result is shared by two triangles; triangles face from negative to positive."""
    f = np.pad(field, 1, constant_values=1.0)
    f = np.where(f == 0, 1e-9, f)
    origin = lo - voxel
    nx, ny, nz = f.shape
    idx = np.arange(f.size).reshape(f.shape)
    base = idx[:-1, :-1, :-1].ravel()
    corner = np.array([c[0] * ny * nz + c[1] * nz + c[2] for c in CORNERS])
    cube = base[:, None] + corner[None, :]
    vals = f.ravel()[cube]
    mixed = (vals.min(axis=1) < 0) & (vals.max(axis=1) > 0)
    tets = cube[mixed][:, KUHN].reshape(-1, 4)
    tv = f.ravel()[tets]
    inside = tv < 0
    k = inside.sum(axis=1)
    tets, tv, inside, k = tets[(k > 0) & (k < 4)], tv[(k > 0) & (k < 4)], inside[(k > 0) & (k < 4)], k[(k > 0) & (k < 4)]
    tris = []
    odd = (k == 1) | (k == 3)
    if odd.any():
        t, ins = tets[odd], inside[odd]
        lone_in = (k[odd] == 1)[:, None]
        lone = np.where(lone_in, ins, ~ins)
        order = np.argsort(~lone, axis=1, kind="stable")
        s = np.take_along_axis(t, order, axis=1)
        tris.append(np.stack([np.stack([s[:, 0], s[:, j]], 1) for j in (1, 2, 3)], 1))
    two = k == 2
    if two.any():
        t, ins = tets[two], inside[two]
        order = np.argsort(~ins, axis=1, kind="stable")
        s = np.take_along_axis(t, order, axis=1)
        a, b, c, d = s.T
        ac, ad, bd, bc = (np.stack(p, 1) for p in ((a, c), (a, d), (b, d), (b, c)))
        tris.append(np.stack([ac, ad, bd], 1))
        tris.append(np.stack([ac, bd, bc], 1))
    if not tris:
        return np.zeros((0, 3)), np.zeros((0, 3), int)
    tri_edges = np.concatenate(tris)
    flat = np.sort(tri_edges.reshape(-1, 2), axis=1)
    keys, inverse = np.unique(flat, axis=0, return_inverse=True)
    faces = inverse.reshape(-1, 3)
    grid = np.stack(np.unravel_index(keys.ravel(), f.shape), 1).reshape(-1, 2, 3) * voxel + origin
    va, vb = f.ravel()[keys[:, 0]], f.ravel()[keys[:, 1]]
    share = (va / (va - vb))[:, None]
    verts = grid[:, 0] + share * (grid[:, 1] - grid[:, 0])
    # face out: the normal points from the inside end of the triangle's first edge to its outside end
    e0 = tri_edges[:, 0]
    pa = np.stack(np.unravel_index(e0[:, 0], f.shape), 1) * voxel
    pb = np.stack(np.unravel_index(e0[:, 1], f.shape), 1) * voxel
    out_dir = np.where((f.ravel()[e0[:, 0]] < 0)[:, None], pb - pa, pa - pb)
    tri = verts[faces]
    normal = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    flip = (normal * out_dir).sum(axis=1) < 0
    faces[flip] = faces[flip][:, [0, 2, 1]]
    return verts, faces


def surface_facts(verts: np.ndarray, faces: np.ndarray) -> dict[str, Any]:
    if len(faces) == 0:
        return {"triangles": 0, "vertices": 0, "watertight": False, "volume": 0.0, "bodies": 0, "bad_edges": 0}
    e = np.sort(faces[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), axis=1)
    _, counts = np.unique(e, axis=0, return_counts=True)
    tri = verts[faces]
    volume = float(np.einsum("ij,ij->i", tri[:, 0], np.cross(tri[:, 1], tri[:, 2])).sum() / 6)
    # bodies: connected pieces through shared vertices
    from scipy.sparse import coo_matrix  # noqa: PLC0415
    from scipy.sparse.csgraph import connected_components  # noqa: PLC0415
    n = len(verts)
    graph = coo_matrix((np.ones(2 * len(faces)), (np.r_[faces[:, 0], faces[:, 1]], np.r_[faces[:, 1], faces[:, 2]])),
                       shape=(n, n))
    labels = connected_components(graph, directed=False)[1]
    bodies = len(np.unique(labels[faces[:, 0]]))
    lo, hi = verts.min(axis=0), verts.max(axis=0)
    return {"triangles": int(len(faces)), "vertices": int(len(verts)), "watertight": bool((counts == 2).all()),
            "bad_edges": int((counts != 2).sum()), "volume": volume, "bodies": int(bodies),
            "extent": (hi - lo).tolist(), "centre": ((hi + lo) / 2).tolist()}


def write_obj(path: Path, verts: np.ndarray, faces: np.ndarray) -> None:
    lines = [f"v {x:.6f} {y:.6f} {z:.6f}" for x, y, z in verts]
    lines += [f"f {a + 1} {b + 1} {c + 1}" for a, b, c in faces]
    path.write_text("# mesh.from_depth\n" + "\n".join(lines) + "\n")


def verb_fuse(spec: Mapping[str, Any]) -> dict[str, Any]:
    params = spec["params"]
    views_path = Path(params["views"])
    setup = read_views(views_path)
    observed_min = float(params.get("observed_min", 0.5))
    tsdf, weight, _, _ = fuse(setup)
    verts, faces = march(tsdf, setup["bounds"][0], setup["voxel"])
    facts = surface_facts(verts, faces)
    band = np.abs(tsdf) < 1
    observed = float((weight[band] > 0).mean()) if band.any() else 0.0
    facts.update(voxels=int(tsdf.size), dims=setup["dims"].tolist(), voxel=setup["voxel"], views=len(setup["views"]),
                 truncation=setup["trunc"], observed=observed)
    finite = bool(np.isfinite(verts).all())
    checks = [rr.check("finite", "blocker", "pass" if finite else "fail", finite, True, tool=TOOL),
              rr.check("watertight", "blocker", "pass" if facts["watertight"] else "fail", facts["bad_edges"], 0,
                       tool=TOOL),
              rr.check("oriented", "blocker", "pass" if facts["volume"] > 0 else "fail", facts["volume"], 0, tool=TOOL),
              rr.check("observed", "warning", "pass" if observed >= observed_min else "fail", round(observed, 4),
                       observed_min, tool=TOOL),
              rr.check("bodies", "warning", "pass" if facts["bodies"] == 1 else "fail", facts["bodies"], 1, tool=TOOL)]
    inputs = {views_path.name: P._sha(views_path), **{v["name"]: P._sha(Path(v["name"])) for v in setup["views"]}}
    digest = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    out = rr.metrics_doc("mesh.from_depth", inputs=inputs, checks=checks, code_digest=digest,
                         thresholds={"observed_min": observed_min}, extra={"mesh": facts})
    P.OUT.mkdir(exist_ok=True)
    write_obj(P.OUT / "mesh.obj", verts, faces)
    np.savez_compressed(P.OUT / "tsdf.npz", tsdf=tsdf.astype(np.float32), weight=weight.astype(np.float32),
                        origin=setup["bounds"][0], voxel=setup["voxel"])
    (P.OUT / "metrics.json").write_text(json.dumps(out, sort_keys=True, indent=1) + "\n")
    return {"engine": "numpy"}


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] != "fuse":
        print("usage: depth_mesh.py fuse <spec json>", file=sys.stderr)
        return 2
    spec = json.loads(argv[1])
    return P.run_verb(lambda: verb_fuse(spec))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
