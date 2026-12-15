"""``mesh.skin_transfer``: copy a rigged body's skin weights onto clothing or another mesh, and inpaint the rest.

The method is Robust Skin Weights Transfer via Weight Inpainting (Abdrashitov, Raichstat, Monsen and Hill, SIGGRAPH
Asia 2023 Technical Communications), whose sample code (github.com/rin-23/RobustSkinWeightsTransferCode, MIT,
Copyright (c) 2023 Rinat Abdrashitov) this file follows step by step, written on NumPy and SciPy instead of libigl:

1. **Match.** Every target vertex finds the closest point on the source surface; the source weights and normal are
   interpolated there by barycentric coordinates. The match is kept when the squared distance is within ``distance``
   (a share of the target's bounding-box diagonal, default 0.05) and the normals differ by at most ``angle_deg``
   (default 30 degrees).
2. **Inpaint.** The unmatched vertices get weights that minimise the squared Laplacian energy
   ``W' (-L + L M^-1 L) W`` with the matched weights held fixed (``L`` the cotangent Laplacian times two, ``M`` the
   lumped mass: a third of each incident triangle's area, where the sample code uses libigl's Voronoi mass).
3. **Smooth.** The inpainted vertices and their neighbours within ``distance`` are smoothed ``smooth_steps`` times
   (default 10) at ``smooth_alpha`` (default 0.2), as the sample code does.

Then each vertex keeps its ``max_influences`` (default 4) largest weights, negatives become zero and the rest is
rescaled to sum to one. A connected part of the target with no matched vertex cannot be inpainted: it keeps its
closest-point weights and the report counts it.

Inputs are JSON so vertex order is exact (``render.skin_mesh.v1``): ``vertices`` [[x, y, z]...], ``faces`` (triangles,
indices into vertices) and, on the source, ``groups`` {bone: [[vertex, weight]...]}, the shape of Blender's vertex
groups. ``out/weights.json`` (``render.skin_weights.v1``) gives the target's groups in the same shape, and
``out/transfer.json`` the measured result: vertices matched, inpainted and smoothed, the largest sum-to-one error
after normalising, the negatives clamped, and the largest weight jump across one edge (a tear shows as a jump near 2).
The same inputs give the same files.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Mapping

import numpy as np

OUT = Path("out")
PARAMS = {"source", "target", "distance", "angle_deg", "max_influences", "smooth_steps", "smooth_alpha"}
MOST_SOURCE = 500_000
MOST_TARGET = 200_000
MOST_BONES = 256
CANDIDATES = 24


class Absent(Exception):
    """The image lacks what the call needs."""


class Refusal(Exception):
    """The call cannot be served as asked."""


class Failure(Exception):
    """An input gave no answer worth using."""


def read_mesh(path: str, *, skinned: bool) -> dict[str, Any]:
    """A ``render.skin_mesh.v1`` file: vertices, triangle faces and, when ``skinned``, its groups as a dense matrix."""
    try:
        data = json.loads(Path(path).read_text())
    except (OSError, ValueError) as error:
        raise Refusal(f"{Path(path).name} is not readable JSON: {error}") from None
    try:
        v = np.asarray(data["vertices"], dtype=np.float64)
        f = np.asarray(data["faces"], dtype=np.int64)
    except (KeyError, TypeError, ValueError):
        raise Refusal(f"{Path(path).name} needs vertices [[x, y, z]...] and faces [[i, j, k]...]") from None
    if v.ndim != 2 or v.shape[1] != 3 or len(v) < 3 or not np.isfinite(v).all():
        raise Refusal(f"{Path(path).name}: vertices must be at least three finite [x, y, z] rows")
    if f.ndim != 2 or f.shape[1] != 3 or not len(f):
        raise Refusal(f"{Path(path).name}: faces must be triangles [i, j, k]; triangulate first (loop_triangles)")
    if f.min() < 0 or f.max() >= len(v):
        raise Refusal(f"{Path(path).name}: a face names a vertex that does not exist")
    mesh: dict[str, Any] = {"v": v, "f": f}
    if skinned:
        groups = data.get("groups")
        if not isinstance(groups, dict) or not groups:
            raise Refusal(f"{Path(path).name} needs groups {{bone: [[vertex, weight]...]}}")
        if len(groups) > MOST_BONES:
            raise Refusal(f"{Path(path).name} has {len(groups)} groups; at most {MOST_BONES}")
        bones = list(groups)
        w = np.zeros((len(v), len(bones)))
        for b, bone in enumerate(bones):
            for pair in groups[bone]:
                i, weight = int(pair[0]), float(pair[1])
                if not 0 <= i < len(v):
                    raise Refusal(f"{Path(path).name}: group {bone} names vertex {i}, which does not exist")
                w[i, b] = weight
        mesh.update(bones=bones, w=w)
    return mesh


def vertex_normals(v: np.ndarray, f: np.ndarray) -> np.ndarray:
    """Area-weighted vertex normals (a vertex on no face keeps +Z)."""
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    n = np.zeros_like(v)
    for k in range(3):
        np.add.at(n, f[:, k], fn)
    length = np.linalg.norm(n, axis=1)
    n[length == 0] = (0.0, 0.0, 1.0)
    length[length == 0] = 1.0
    return n / length[:, None]


def closest_on_triangles(p: np.ndarray, a: np.ndarray, b: np.ndarray, c: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The closest point of each triangle (a, b, c) to each point p (rows paired) and its barycentric coordinates,
    by Ericson's region tests (Real-Time Collision Detection, 5.1.5)."""
    ab, ac, ap = b - a, c - a, p - a
    d1, d2 = np.einsum("ij,ij->i", ab, ap), np.einsum("ij,ij->i", ac, ap)
    bp = p - b
    d3, d4 = np.einsum("ij,ij->i", ab, bp), np.einsum("ij,ij->i", ac, bp)
    cp = p - c
    d5, d6 = np.einsum("ij,ij->i", ab, cp), np.einsum("ij,ij->i", ac, cp)
    va, vb, vc = d3 * d6 - d5 * d4, d5 * d2 - d1 * d6, d1 * d4 - d3 * d2
    with np.errstate(divide="ignore", invalid="ignore"):
        denom = va + vb + vc
        v_in, w_in = vb / denom, vc / denom
        v_ab = d1 / (d1 - d3)
        w_ac = d2 / (d2 - d6)
        w_bc = (d4 - d3) / ((d4 - d3) + (d5 - d6))
    bary = np.stack([1 - v_in - w_in, v_in, w_in], axis=1)
    regions = [
        ((d1 <= 0) & (d2 <= 0), lambda m: np.tile([1.0, 0, 0], (m.sum(), 1))),
        ((d3 >= 0) & (d4 <= d3), lambda m: np.tile([0, 1.0, 0], (m.sum(), 1))),
        ((d6 >= 0) & (d5 <= d6), lambda m: np.tile([0, 0, 1.0], (m.sum(), 1))),
        ((vc <= 0) & (d1 >= 0) & (d3 <= 0), lambda m: np.stack([1 - v_ab[m], v_ab[m], 0 * v_ab[m]], axis=1)),
        ((vb <= 0) & (d2 >= 0) & (d6 <= 0), lambda m: np.stack([1 - w_ac[m], 0 * w_ac[m], w_ac[m]], axis=1)),
        ((va <= 0) & ((d4 - d3) >= 0) & ((d5 - d6) >= 0),
         lambda m: np.stack([0 * w_bc[m], 1 - w_bc[m], w_bc[m]], axis=1)),
    ]
    done = np.zeros(len(p), dtype=bool)
    for mask, value in regions:
        m = mask & ~done
        if m.any():
            bary[m] = value(m)
            done |= m
    bary = np.nan_to_num(bary, nan=1 / 3)
    point = bary[:, :1] * a + bary[:, 1:2] * b + bary[:, 2:] * c
    return point, bary


def closest_on_surface(p: np.ndarray, v: np.ndarray, f: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """For each point, the squared distance to the surface (v, f), the triangle and its barycentric coordinates.
    Candidates are the triangles whose centres lie nearest, widened to every triangle that could still be closer."""
    from scipy.spatial import cKDTree

    centres = v[f].mean(axis=1)
    reach = np.linalg.norm(v[f] - centres[:, None, :], axis=2).max(axis=1)
    tree = cKDTree(centres)
    k = min(CANDIDATES, len(f))
    best_d = np.full(len(p), np.inf)
    best_t = np.zeros(len(p), dtype=np.int64)
    best_b = np.zeros((len(p), 3))

    def consider(rows: np.ndarray, tris: np.ndarray) -> None:
        point, bary = closest_on_triangles(p[rows], *(v[f[tris, j]] for j in range(3)))
        d = ((point - p[rows]) ** 2).sum(axis=1)
        order = np.lexsort((tris, d, rows))
        rows, tris, d, bary = rows[order], tris[order], d[order], bary[order]
        first = np.r_[True, rows[1:] != rows[:-1]]
        rows, tris, d, bary = rows[first], tris[first], d[first], bary[first]
        better = d < best_d[rows]
        best_d[rows[better]], best_t[rows[better]], best_b[rows[better]] = d[better], tris[better], bary[better]

    _, near = tree.query(p, k=k)
    near = np.asarray(near).reshape(len(p), k)
    consider(np.repeat(np.arange(len(p)), k), near.ravel())
    # any triangle whose centre is within the best distance plus the largest reach may still be closer
    radius = np.sqrt(best_d) + reach.max()
    for i, found in enumerate(tree.query_ball_point(p, radius)):
        extra = np.setdiff1d(np.asarray(found, dtype=np.int64), near[i], assume_unique=False)
        if len(extra):
            consider(np.full(len(extra), i), extra)
    return best_d, best_t, best_b


def cotangent_laplacian(v: np.ndarray, f: np.ndarray):
    """libigl's cotmatrix convention: off-diagonal half the sum of the opposite cotangents, rows summing to zero."""
    from scipy import sparse

    rows, cols, vals = [], [], []
    for i, j, k in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
        u, w = v[f[:, i]] - v[f[:, k]], v[f[:, j]] - v[f[:, k]]
        cross = np.linalg.norm(np.cross(u, w), axis=1)
        cot = np.einsum("ij,ij->i", u, w) / np.maximum(cross, 1e-20)
        rows += [f[:, i], f[:, j]]
        cols += [f[:, j], f[:, i]]
        vals += [0.5 * cot, 0.5 * cot]
    n = len(v)
    off = sparse.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(n, n))
    return off - sparse.diags(np.asarray(off.sum(axis=1)).ravel())


def lumped_mass(v: np.ndarray, f: np.ndarray) -> np.ndarray:
    """A third of each incident triangle's area per vertex (a vertex on no face gets the smallest positive mass)."""
    area = 0.5 * np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1)
    m = np.zeros(len(v))
    for k in range(3):
        np.add.at(m, f[:, k], area / 3)
    positive = m[m > 0]
    m[m <= 0] = positive.min() if len(positive) else 1.0
    return m


def components(n: int, f: np.ndarray) -> np.ndarray:
    """The connected part each vertex belongs to."""
    from scipy import sparse
    from scipy.sparse.csgraph import connected_components

    a = sparse.coo_matrix((np.ones(3 * len(f)), (np.concatenate([f[:, 0], f[:, 1], f[:, 2]]),
                                                 np.concatenate([f[:, 1], f[:, 2], f[:, 0]]))), shape=(n, n))
    return connected_components(a, directed=False)[1]


def inpaint(v: np.ndarray, f: np.ndarray, w: np.ndarray, matched: np.ndarray) -> np.ndarray:
    """Solve for the unmatched rows of w with the matched rows fixed (module docstring, step 2)."""
    from scipy import sparse
    from scipy.sparse.linalg import splu

    lap = 2 * cotangent_laplacian(v, f)
    q = (-lap + lap @ sparse.diags(1 / lumped_mass(v, f)) @ lap).tocsc()
    free, fixed = np.flatnonzero(~matched), np.flatnonzero(matched)
    if not len(free):
        return w.copy()
    qff = q[free][:, free].tocsc() + sparse.identity(len(free), format="csc") * 1e-12
    rhs = -(q[free][:, fixed] @ w[fixed])
    out = w.copy()
    out[free] = splu(qff).solve(np.asarray(rhs))
    if not np.isfinite(out).all():
        raise Failure("the inpainting system had no finite solution (degenerate triangles in the target)")
    return out


def smooth(v: np.ndarray, f: np.ndarray, w: np.ndarray, matched: np.ndarray, reach: float, steps: int,
           alpha: float) -> tuple[np.ndarray, np.ndarray]:
    """Smooth the unmatched vertices and their neighbours within reach (module docstring, step 3)."""
    neighbours: list[set[int]] = [set() for _ in range(len(v))]
    for i, j, k in f.tolist():
        neighbours[i].update((j, k))
        neighbours[j].update((i, k))
        neighbours[k].update((i, j))
    chosen = ~matched
    for start in np.flatnonzero(~matched):
        queue = [int(start)]
        while queue:
            for nn in neighbours[queue.pop()]:
                if not chosen[nn] and np.linalg.norm(v[start] - v[nn]) < reach:
                    chosen[nn] = True
                    queue.append(nn)
    out = w.copy()
    order = [(i, sorted(neighbours[i])) for i in np.flatnonzero(chosen) if neighbours[i]]
    for _ in range(steps):
        for i, nbrs in order:
            out[i] = (1 - alpha) * out[i] + alpha * out[nbrs].mean(axis=0)
    return out, chosen


def finish(w: np.ndarray, most: int) -> tuple[np.ndarray, int]:
    """Keep each row's ``most`` largest weights, zero the negatives, rescale to sum one; returns the negatives seen."""
    negatives = int((w < -1e-9).sum())
    w = np.clip(w, 0, None)
    if w.shape[1] > most:
        cut = np.argsort(-w, axis=1, kind="stable")[:, most:]
        np.put_along_axis(w, cut, 0.0, axis=1)
    total = w.sum(axis=1, keepdims=True)
    empty = total[:, 0] <= 0
    w[~empty] /= total[~empty]
    return w, negatives


def transfer(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """Transfer ``source``'s groups to ``target`` (module docstring). Returns the report."""
    p = params
    if unknown := sorted(set(p) - PARAMS):
        raise Refusal(f"mesh.skin_transfer takes no param {unknown[0]}")
    try:
        import scipy  # noqa: F401
    except ImportError:
        raise Absent("SciPy is not in this interpreter") from None
    src = read_mesh(p["source"], skinned=True)
    tgt = read_mesh(p["target"], skinned=False)
    if len(src["v"]) > MOST_SOURCE or len(tgt["v"]) > MOST_TARGET:
        raise Refusal(f"at most {MOST_SOURCE} source and {MOST_TARGET} target vertices")
    share = float(p.get("distance", 0.05))
    angle = float(p.get("angle_deg", 30))
    most = int(p.get("max_influences", 4))
    steps, alpha = int(p.get("smooth_steps", 10)), float(p.get("smooth_alpha", 0.2))
    diagonal = float(np.linalg.norm(tgt["v"].max(axis=0) - tgt["v"].min(axis=0)))
    reach = share * diagonal

    sqr, tri, bary = closest_on_surface(tgt["v"], src["v"], src["f"])
    corners = src["f"][tri]
    w_near = np.einsum("ij,ijk->ik", bary, src["w"][corners])
    n_near = np.einsum("ij,ijk->ik", bary, vertex_normals(src["v"], src["f"])[corners])
    n_near /= np.maximum(np.linalg.norm(n_near, axis=1, keepdims=True), 1e-20)
    cos = np.clip(np.einsum("ij,ij->i", n_near, vertex_normals(tgt["v"], tgt["f"])), -1, 1)
    matched = (sqr <= reach * reach) & (np.degrees(np.arccos(cos)) <= angle)
    if not matched.any():
        raise Failure(f"no target vertex lies within {share:g} of the diagonal ({reach:.4g} units) of the source "
                      f"with normals within {angle:g} degrees: are the two meshes in the same place and scale?")

    part = components(len(tgt["v"]), tgt["f"])
    lonely = np.setdiff1d(np.unique(part), np.unique(part[matched]))
    fixed = matched | np.isin(part, lonely)
    w = inpaint(tgt["v"], tgt["f"], w_near, fixed)
    w, chosen = smooth(tgt["v"], tgt["f"], w, fixed, reach, steps, alpha)
    w, negatives = finish(w, most)

    edges = np.concatenate([tgt["f"][:, [0, 1]], tgt["f"][:, [1, 2]], tgt["f"][:, [2, 0]]])
    jump = float(np.abs(w[edges[:, 0]] - w[edges[:, 1]]).sum(axis=1).max())
    sums = w.sum(axis=1)
    groups = {bone: [[int(i), round(float(w[i, b]), 6)] for i in np.flatnonzero(w[:, b] > 0)]
              for b, bone in enumerate(src["bones"])}
    OUT.mkdir(exist_ok=True)
    (OUT / "weights.json").write_text(json.dumps({"format": "render.skin_weights.v1", "bones": src["bones"],
                                                  "groups": {k: g for k, g in groups.items() if g}}))
    report = {"op": "mesh.skin_transfer", "method": "Robust Skin Weights Transfer via Weight Inpainting (SA 2023)",
              "source_vertices": len(src["v"]), "target_vertices": len(tgt["v"]), "bones": len(src["bones"]),
              "distance": share, "distance_units": round(reach, 6), "angle_deg": angle,
              "matched": int(matched.sum()), "matched_share": round(float(matched.mean()), 4),
              "inpainted": int((~fixed).sum()), "smoothed": int(chosen.sum()),
              "parts_without_match": int(len(lonely)),
              "kept_closest_in_unmatched_parts": int((fixed & ~matched).sum()),
              "max_influences": most, "negatives_clamped": negatives,
              "max_sum_error": round(float(np.abs(sums - 1).max()), 9), "max_edge_jump": round(jump, 4),
              "outputs": ["weights.json", "transfer.json"]}
    (OUT / "transfer.json").write_text(json.dumps(report, indent=1))
    if not math.isfinite(report["max_sum_error"]) or report["max_sum_error"] > 1e-6:
        raise Failure(f"weights do not sum to one (largest error {report['max_sum_error']})")
    return report
