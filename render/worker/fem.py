"""``mesh.volume`` and ``fem.solve``: an open CPU volume mesher and linear finite-element solves (NumPy and SciPy).

``mesh.volume`` (verb ``mesh``) fills a domain with linear simplices: triangles in 2D, tetrahedra in 3D. The domain is a
``.json`` of signed-distance shapes (``box``/``rect``, ``sphere``/``circle``, ``cylinder``, ``polygon``, ``extrude``:
a polygon between two heights) joined by union, minus ``subtract``, or a closed ``.obj``/``.stl`` surface. A regular
grid of cell size ``h`` keeps the cells whose centre is inside; each square splits into two triangles and each cube
into the six Kuhn tetrahedra, which conform across neighbours. Boundary vertices then move onto the true boundary: for
shapes, along each of their outward grid axes to where the distance changes sign (a box keeps its edges and corners);
for a surface, to the nearest surface point (sharp edges come out rounded by up to about ``h``). A move that would
fold an element is undone. Writes
``out/mesh.npz`` (``points``, ``cells``, ``facets``: the boundary), ``out/mesh.vtu`` (VTK XML, ASCII), ``out/quality.json``
and ``out/metrics.json``.

``fem.solve`` (verb ``solve``) reads that mesh and a ``problem`` ``.json`` and solves with linear (P1) elements:
``poisson`` and ``heat`` (steady, or transient by backward Euler), ``elasticity`` (small strain, isotropic; plane stress or
plane strain in 2D), ``modes`` (the lowest eigenpairs of the elastic or scalar operator) and ``helmholtz`` (a
frequency-domain scalar wave, optionally with absorbing boundaries). Boundary conditions pick boundary facets by a
``where`` rule. Writes ``out/solution.npz``, ``out/solution.vtu``, ``out/field.png`` (a colour map with a scalar bar),
``out/probes.json`` and ``out/metrics.json`` (``studio.report.v1``): blockers finite, residual and balance (the
reactions balance the applied loads); for modes, the eigen residual.

Expressions (a source, a boundary value, an initial state) are numbers or short formulas in ``x, y, z, t`` with ``pi``,
``e`` and ``sin cos tan exp log sqrt abs tanh sinh cosh``: parsed by ``ast`` against that list, never ``eval``'d freely.
"""
from __future__ import annotations

import ast
import hashlib
import json
import math
import os
import sys
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import physics as P  # noqa: E402
import physics_fit as F  # noqa: E402

rr = F.rr
TOOL_MESH = "render-box mesher v1"
TOOL_FEM = "render-box fem v1"
NODES_MAX = 400_000
DOFS_MAX = 600_000
DIRECT_MAX = 80_000
TRIS_MAX = 200_000


def code_digest() -> str:
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


# -- expressions -------------------------------------------------------------------------------------------------------
_FUNCS = {n: getattr(np, n) for n in ("sin", "cos", "tan", "exp", "log", "sqrt", "abs", "tanh", "sinh", "cosh")}
_CONSTS = {"pi": math.pi, "e": math.e}
_BIN = {ast.Add: np.add, ast.Sub: np.subtract, ast.Mult: np.multiply, ast.Div: np.divide, ast.Pow: np.power}


def expression(text: Any, what: str) -> Callable[[np.ndarray, float], np.ndarray]:
    """A number or formula in x, y, z, t as a function of (points (n, d), t) -> (n,)."""
    if isinstance(text, (int, float)) and not isinstance(text, bool):
        value = float(text)
        return lambda pts, t=0.0: np.full(len(pts), value)
    if not isinstance(text, str) or len(text) > 400:
        P.fail(f"{what} is a number or a formula in x, y, z, t of at most 400 characters")
    try:
        tree = ast.parse(text, mode="eval").body
    except SyntaxError:
        P.fail(f"{what} is not a formula: {text[:80]}")

    def ev(node: ast.AST, env: Mapping[str, Any]) -> Any:
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return float(node.value)
        if isinstance(node, ast.Name) and node.id in env:
            return env[node.id]
        if isinstance(node, ast.Name) and node.id in _CONSTS:
            return _CONSTS[node.id]
        if isinstance(node, ast.BinOp) and type(node.op) in _BIN:
            return _BIN[type(node.op)](ev(node.left, env), ev(node.right, env))
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
            v = ev(node.operand, env)
            return -v if isinstance(node.op, ast.USub) else v
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in _FUNCS
                and len(node.args) == 1 and not node.keywords):
            return _FUNCS[node.func.id](ev(node.args[0], env))
        P.fail(f"{what} uses something outside x, y, z, t, numbers, + - * / ** and the listed functions: {text[:80]}")

    def fn(pts: np.ndarray, t: float = 0.0) -> np.ndarray:
        env = {"x": pts[:, 0], "y": pts[:, 1], "z": pts[:, 2] if pts.shape[1] > 2 else np.zeros(len(pts)), "t": t}
        with np.errstate(all="ignore"):
            return np.broadcast_to(np.asarray(ev(tree, env), dtype=float), (len(pts),)).copy()
    fn(np.zeros((1, 3)))  # a formula outside the list is refused here, before any mesh or matrix is built
    return fn


# -- shapes ------------------------------------------------------------------------------------------------------------
def _seg_dist(p: np.ndarray, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    ab = b - a
    s = np.clip(((p - a) @ ab) / max(float(ab @ ab), 1e-300), 0, 1)
    return np.linalg.norm(p - (a + s[:, None] * ab), axis=1)


def _polygon_sdf(p: np.ndarray, poly: np.ndarray) -> np.ndarray:
    d = np.min([_seg_dist(p, poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly))], axis=0)
    inside = np.zeros(len(p), bool)
    x, y = p[:, 0], p[:, 1]
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % len(poly)]
        cross = (y1 > y) != (y2 > y)
        with np.errstate(all="ignore"):
            xi = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
        inside ^= cross & (x < xi)
    return np.where(inside, -d, d)


def shape_sdf(shape: Mapping[str, Any], dim: int) -> Callable[[np.ndarray], np.ndarray]:
    kind = shape.get("kind")

    def vec(key: str, n: int = dim) -> np.ndarray:
        v = shape.get(key)
        if not isinstance(v, list) or len(v) != n or not all(isinstance(c, (int, float)) for c in v):
            P.fail(f"a {kind} shape's {key} lists {n} numbers")
        return np.asarray(v, float)

    def num(key: str) -> float:
        v = shape.get(key)
        if not isinstance(v, (int, float)) or isinstance(v, bool) or not v > 0:
            P.fail(f"a {kind} shape's {key} is a number above 0")
        return float(v)

    if kind in ("box", "rect"):
        lo, hi = vec("min"), vec("max")
        if not np.all(hi > lo):
            P.fail("a box's max is above its min on every axis")
        c, half = (lo + hi) / 2, (hi - lo) / 2

        def box(p: np.ndarray) -> np.ndarray:
            q = np.abs(p - c) - half
            return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(axis=1), 0)
        return box
    if kind in ("sphere", "circle"):
        c, r = vec("center"), num("radius")
        return lambda p: np.linalg.norm(p - c, axis=1) - r
    if kind == "cylinder" and dim == 3:
        a, b, r = vec("p0"), vec("p1"), num("radius")
        axis = b - a
        length = float(np.linalg.norm(axis))
        if length <= 0:
            P.fail("a cylinder's p0 and p1 differ")
        u = axis / length

        def cyl(p: np.ndarray) -> np.ndarray:
            s = (p - a) @ u
            radial = np.linalg.norm((p - a) - s[:, None] * u, axis=1) - r
            along = np.abs(s - length / 2) - length / 2
            q = np.stack([radial, along], 1)
            return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(axis=1), 0)
        return cyl
    if kind in ("polygon", "extrude"):
        pts = shape.get("points")
        if not isinstance(pts, list) or not 3 <= len(pts) <= 512:
            P.fail(f"a {kind}'s points list 3 to 512 [x, y] pairs")
        poly = np.asarray(pts, float)
        if poly.shape != (len(pts), 2):
            P.fail(f"a {kind}'s points are [x, y] pairs")
        if kind == "polygon" and dim == 2:
            return lambda p: _polygon_sdf(p, poly)
        if kind == "extrude" and dim == 3:
            z0, z1 = vec("z", 2)

            def ext(p: np.ndarray) -> np.ndarray:
                q = np.stack([_polygon_sdf(p[:, :2], poly), np.abs(p[:, 2] - (z0 + z1) / 2) - (z1 - z0) / 2], 1)
                return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(axis=1), 0)
            return ext
    P.fail(f"shape kind {kind!r} is not one of box, rect, sphere, circle, cylinder (3D), polygon (2D), extrude (3D) "
           f"for a {dim}D domain")


def domain_sdf(doc: Mapping[str, Any]) -> tuple[int, Callable[[np.ndarray], np.ndarray], np.ndarray]:
    dim = doc.get("dim")
    if dim not in (2, 3):
        P.fail("params.domain's dim is 2 or 3")
    shapes, cuts = doc.get("shapes"), doc.get("subtract", [])
    if not isinstance(shapes, list) or not 1 <= len(shapes) <= 64 or not isinstance(cuts, list) or len(cuts) > 64:
        P.fail("params.domain lists 1 to 64 shapes and at most 64 subtract shapes")
    adds = [shape_sdf(s, dim) for s in shapes if isinstance(s, dict)]
    subs = [shape_sdf(s, dim) for s in cuts if isinstance(s, dict)]

    def sdf(p: np.ndarray) -> np.ndarray:
        d = np.min([f(p) for f in adds], axis=0)
        for f in subs:
            d = np.maximum(d, -f(p))
        return d
    bounds = doc.get("bounds")
    if bounds is None:
        lo, hi = np.full(dim, np.inf), np.full(dim, -np.inf)
        for s in shapes:
            if s.get("kind") in ("box", "rect"):
                lo, hi = np.minimum(lo, s["min"]), np.maximum(hi, s["max"])
            elif s.get("kind") in ("sphere", "circle"):
                lo, hi = np.minimum(lo, np.subtract(s["center"], s["radius"])), np.maximum(hi, np.add(s["center"], s["radius"]))
            elif s.get("kind") == "cylinder":
                ends = np.array([s["p0"], s["p1"]], float)
                lo, hi = np.minimum(lo, ends.min(0) - s["radius"]), np.maximum(hi, ends.max(0) + s["radius"])
            else:
                pts = np.asarray(s["points"], float)
                if dim == 2:
                    lo, hi = np.minimum(lo, pts.min(0)), np.maximum(hi, pts.max(0))
                else:
                    lo = np.minimum(lo, [*pts.min(0), min(s["z"])])
                    hi = np.maximum(hi, [*pts.max(0), max(s["z"])])
        bounds = [list(lo), list(hi)]
    box = np.asarray(bounds, float)
    if box.shape != (2, dim) or not np.all(box[1] > box[0]):
        P.fail("params.domain bounds is [[min...], [max...]] with max above min")
    return dim, sdf, box


# -- surfaces ----------------------------------------------------------------------------------------------------------
def read_surface(path: Path) -> tuple[np.ndarray, np.ndarray]:
    raw = path.read_bytes()
    if path.suffix.lower() == ".obj":
        verts, faces = [], []
        for line in raw.decode("utf-8", "replace").splitlines():
            parts = line.split()
            if not parts:
                continue
            if parts[0] == "v":
                verts.append([float(c) for c in parts[1:4]])
            elif parts[0] == "f":
                ids = [int(c.split("/")[0]) for c in parts[1:]]
                ids = [i - 1 if i > 0 else len(verts) + i for i in ids]
                faces += [[ids[0], ids[k], ids[k + 1]] for k in range(1, len(ids) - 1)]
        v, f = np.asarray(verts, float), np.asarray(faces, int)
    else:
        if raw[:5].lower() == b"solid" and b"facet" in raw[:2000]:
            nums = [float(t) for line in raw.decode("ascii", "replace").splitlines()
                    if line.strip().startswith("vertex") for t in line.split()[1:4]]
            tri = np.asarray(nums, float).reshape(-1, 3, 3)
        else:
            count = int(np.frombuffer(raw[80:84], "<u4")[0])
            if len(raw) < 84 + 50 * count:
                P.fail("params.surface is a truncated binary STL")
            rec = np.frombuffer(raw[84:84 + 50 * count], dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]))
            tri = rec["v"].astype(float)
        v, inv = np.unique(np.round(tri.reshape(-1, 3), 9), axis=0, return_inverse=True)
        f = inv.reshape(-1, 3)
    if len(f) == 0 or len(f) > TRIS_MAX or f.min() < 0 or f.max() >= len(v):
        P.fail(f"params.surface holds 1 to {TRIS_MAX:,} triangles that index its vertices")
    edges = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), axis=1)
    _, counts = np.unique(edges, axis=0, return_counts=True)
    if np.any(counts != 2):
        P.fail("params.surface is not closed: every edge must join exactly two triangles", "MESH_NOT_WATERTIGHT")
    return v, f


def surface_volume(v: np.ndarray, f: np.ndarray) -> float:
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    return float(np.einsum("ij,ij->i", a, np.cross(b, c)).sum() / 6)


def inside_surface(v: np.ndarray, f: np.ndarray, xs: np.ndarray, ys: np.ndarray, zs: np.ndarray) -> np.ndarray:
    """Parity of +z ray crossings for every (x, y) column of the grid: inside[i, j, k]."""
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    gx, gy = np.meshgrid(xs + 1.234567e-7, ys + 2.345678e-7, indexing="ij")
    cols = np.stack([gx.ravel(), gy.ravel()], 1)
    inside = np.zeros((len(cols), len(zs)), bool)
    det = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1])
    keep = np.abs(det) > 1e-18
    a, b, c, det = a[keep], b[keep], c[keep], det[keep]
    for s in range(0, len(cols), 256):
        p = cols[s:s + 256, None, :]
        w1 = ((p[..., 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (p[..., 1] - a[:, 1])) / det
        w2 = ((b[:, 0] - a[:, 0]) * (p[..., 1] - a[:, 1]) - (p[..., 0] - a[:, 0]) * (b[:, 1] - a[:, 1])) / det
        hit = (w1 >= 0) & (w2 >= 0) & (w1 + w2 <= 1)
        zhit = np.where(hit, a[:, 2] + w1 * (b[:, 2] - a[:, 2]) + w2 * (c[:, 2] - a[:, 2]), np.inf)
        inside[s:s + 256] = (zhit[:, :, None] < zs[None, None, :]).sum(axis=1) % 2 == 1
    return inside.reshape(len(xs), len(ys), len(zs))


def closest_on_triangles(p: np.ndarray, a: np.ndarray, b: np.ndarray, c: np.ndarray) -> np.ndarray:
    """Closest points on triangles (a, b, c) to points p, all (n, 3) (Ericson, Real-Time Collision Detection 5.1.5)."""
    ab, ac, ap = b - a, c - a, p - a
    d1, d2 = np.einsum("ij,ij->i", ab, ap), np.einsum("ij,ij->i", ac, ap)
    bp, cp = p - b, p - c
    d3, d4 = np.einsum("ij,ij->i", ab, bp), np.einsum("ij,ij->i", ac, bp)
    d5, d6 = np.einsum("ij,ij->i", ab, cp), np.einsum("ij,ij->i", ac, cp)
    va, vb, vc = d3 * d6 - d5 * d4, d5 * d2 - d1 * d6, d1 * d4 - d3 * d2
    with np.errstate(all="ignore"):
        denom = 1.0 / (va + vb + vc)
        out = a + ab * (vb * denom)[:, None] + ac * (vc * denom)[:, None]
        rules = [
            ((d1 <= 0) & (d2 <= 0), a),
            ((d3 >= 0) & (d4 <= d3), b),
            ((d6 >= 0) & (d5 <= d6), c),
            ((vc <= 0) & (d1 >= 0) & (d3 <= 0), a + ab * (d1 / (d1 - d3))[:, None]),
            ((vb <= 0) & (d2 >= 0) & (d6 <= 0), a + ac * (d2 / (d2 - d6))[:, None]),
            ((va <= 0) & (d4 - d3 >= 0) & (d5 - d6 >= 0),
             b + (c - b) * ((d4 - d3) / ((d4 - d3) + (d5 - d6)))[:, None]),
        ]
    for mask, value in reversed(rules):
        out = np.where(mask[:, None], value, out)
    return out


# -- simplices ---------------------------------------------------------------------------------------------------------
def geometry(points: np.ndarray, cells: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Signed measures (n,) and barycentric gradients (n, d+1, d) of every simplex."""
    x = points[cells]
    n, k, d = x.shape
    a = np.ones((n, k, k))
    a[:, 1:, :] = np.transpose(x, (0, 2, 1))
    det = np.linalg.det(a)
    bad = np.abs(det) <= 1e-12 * max(float(np.abs(det).max(initial=0.0)), 1e-300)
    a[bad] = np.eye(k)
    inv = np.linalg.inv(a)
    return det / math.factorial(d), inv[:, :, 1:]


def quality(points: np.ndarray, cells: np.ndarray, vol: np.ndarray) -> np.ndarray:
    """Mean-ratio quality: 1 for a regular simplex, 0 for a flat one."""
    d = points.shape[1]
    x = points[cells]
    pairs = [(i, j) for i in range(d + 1) for j in range(i + 1, d + 1)]
    l2 = sum(np.sum((x[:, i] - x[:, j]) ** 2, axis=1) for i, j in pairs)
    if d == 2:
        return 4 * math.sqrt(3) * vol / np.maximum(l2, 1e-300)
    return 12 * np.cbrt(3 * np.maximum(vol, 0)) ** 2 / np.maximum(l2, 1e-300)


def boundary_facets(cells: np.ndarray) -> np.ndarray:
    k = cells.shape[1]
    faces = np.concatenate([np.delete(cells, i, axis=1) for i in range(k)])
    key = np.sort(faces, axis=1)
    _, first, counts = np.unique(key, axis=0, return_index=True, return_counts=True)
    return faces[first[counts == 1]]


def grid_mesh(dim: int, lo: np.ndarray, hi: np.ndarray, h: float,
              inside_cells: Callable[[list[np.ndarray]], np.ndarray]) -> tuple[np.ndarray, np.ndarray]:
    # a small fixed shift keeps cell centres off planes the shapes are aligned with, where inside is a tie
    lo = lo - h * np.array([0.0123, 0.0234, 0.0345])[:dim]
    counts = np.maximum(1, np.ceil((hi - lo) / h - 1e-9).astype(int))
    if int(np.prod(counts + 1)) > NODES_MAX * 4:
        P.fail(f"params.h is too small for this domain: more than {NODES_MAX * 4:,} grid nodes", "TOO_LARGE")
    axes = [lo[i] + np.arange(counts[i] + 1) * h for i in range(dim)]
    centres = [a[:-1] + h / 2 for a in axes]
    keep = inside_cells(centres)
    idx = np.argwhere(keep)
    shape = counts + 1

    def node(offset: Sequence[int]) -> np.ndarray:
        return np.ravel_multi_index(tuple((idx + np.asarray(offset)).T), shape)
    if dim == 2:
        c = [node(o) for o in ((0, 0), (1, 0), (0, 1), (1, 1))]
        cells = np.concatenate([np.stack([c[0], c[1], c[3]], 1), np.stack([c[0], c[3], c[2]], 1)])
    else:
        corner = {(i, j, k): node((i, j, k)) for i in (0, 1) for j in (0, 1) for k in (0, 1)}
        tets = []
        for perm in ((0, 1, 2), (0, 2, 1), (1, 0, 2), (1, 2, 0), (2, 0, 1), (2, 1, 0)):
            path, at = [(0, 0, 0)], [0, 0, 0]
            for ax in perm:
                at[ax] = 1
                path.append(tuple(at))
            tets.append(np.stack([corner[p] for p in path], 1))
        cells = np.concatenate(tets)
    grids = np.meshgrid(*axes, indexing="ij")
    points = np.stack([g.ravel() for g in grids], 1)
    used, cells = np.unique(cells, return_inverse=True)
    cells = cells.reshape(-1, dim + 1)
    points = points[used]
    if len(points) > NODES_MAX:
        P.fail(f"the mesh would hold more than {NODES_MAX:,} nodes: raise params.h", "TOO_LARGE")
    vol, _ = geometry(points, cells)
    flip = vol < 0
    cells[flip, 0], cells[flip, 1] = cells[flip, 1].copy(), cells[flip, 0].copy()
    return points, cells


def outward_axes(points: np.ndarray, cells: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Boundary nodes of a grid mesh and, for each, its outward grid directions (n, d) in {-1, 0, 1}: one for a face
    node, two for an edge node, three for a corner (the facets of a grid mesh lie on grid planes)."""
    n_e, k = cells.shape
    d = points.shape[1]
    faces = np.concatenate([np.delete(cells, i, axis=1) for i in range(k)])
    opposite = np.concatenate([cells[:, i] for i in range(k)])
    key = np.sort(faces, axis=1)
    _, first, counts = np.unique(key, axis=0, return_index=True, return_counts=True)
    one = first[counts == 1]
    f, opp = faces[one], opposite[one]
    cent = points[f].mean(axis=1)
    out = cent - points[opp]
    axes = np.zeros((len(points), d))
    for a in range(d):
        # a facet on a grid plane normal to a: its nodes share that coordinate
        flat = np.ptp(points[f][:, :, a], axis=1) < 1e-12
        sign = np.sign(out[:, a]) * flat
        pos, neg = np.zeros(len(points)), np.zeros(len(points))
        for c in range(f.shape[1]):
            np.maximum.at(pos, f[:, c], np.where(sign > 0, 1.0, 0.0))
            np.minimum.at(neg, f[:, c], np.where(sign < 0, -1.0, 0.0))
        axes[:, a] = pos + neg
    nodes = np.unique(f)
    return nodes, axes[nodes]


def snap(points: np.ndarray, cells: np.ndarray, target: Callable[[np.ndarray, np.ndarray], np.ndarray],
         h: float) -> tuple[np.ndarray, int]:
    """Moves boundary vertices to target(boundary vertices, their outward axes); undoes moves that fold or crush an
    element."""
    vol0, _ = geometry(points, cells)
    bnodes, axes = outward_axes(points, cells)
    moved = points.copy()
    goal = target(points[bnodes], axes)
    step = np.linalg.norm(goal - points[bnodes], axis=1)
    ok = np.isfinite(step) & (step <= 0.9 * h * math.sqrt(points.shape[1]))
    moved[bnodes[ok]] = goal[ok]
    undone = 0
    for _ in range(6):
        vol, _ = geometry(moved, cells)
        bad = vol < 0.05 * np.abs(vol0)
        if not bad.any():
            break
        back = np.intersect1d(np.unique(cells[bad]), bnodes)
        back = back[np.any(moved[back] != points[back], axis=1)]
        if not len(back):
            break
        undone += len(back)
        moved[back] = points[back]
    return moved, undone


def march(sdf: Callable[[np.ndarray], np.ndarray], p: np.ndarray, axes: np.ndarray, h: float) -> np.ndarray:
    """Moves each point along each of its outward axes to where the distance changes sign. Each axis is searched one
    cell either way on a line pulled one cell inward along the point's other outward axes, so a node outside two faces
    of a box still finds both, and edges and corners land on the box's edges and corners. An axis with no crossing
    keeps its coordinate."""
    q = p.copy()
    d = p.shape[1]
    for a in range(d):
        s = axes[:, a]
        go = s != 0
        if not go.any():
            continue
        base = p[go].copy()
        others = axes[go].copy()
        others[:, a] = 0
        base -= others * h
        e = np.zeros(d)
        e[a] = 1.0
        direction = s[go][:, None] * e
        lo_t, hi_t = np.full(go.sum(), -h), np.full(go.sum(), h)
        f_lo = sdf(base + lo_t[:, None] * direction)
        f_hi = sdf(base + hi_t[:, None] * direction)
        cross = np.sign(f_lo) != np.sign(f_hi)
        for _ in range(40):
            mid = (lo_t + hi_t) / 2
            same = np.sign(sdf(base + mid[:, None] * direction)) == np.sign(f_lo)
            lo_t, hi_t = np.where(same, mid, lo_t), np.where(same, hi_t, mid)
        t = np.where(cross, (lo_t + hi_t) / 2, 0.0)
        q[go, a] = p[go, a] + t * s[go]
    # on a curved boundary the axis moves of an edge node leave it off the surface: finish with Newton steps along the
    # distance gradient (a box's edges and corners are already at distance 0 and stay)
    eps = h * 1e-4
    for _ in range(8):
        dist = sdf(q)
        off = np.abs(dist) > h * 1e-7
        if not off.any():
            break
        qo = q[off]
        grad = np.stack([(sdf(qo + eps * e) - sdf(qo - eps * e)) / (2 * eps) for e in np.eye(d)], 1)
        q[off] = qo - (dist[off] / np.maximum((grad ** 2).sum(axis=1), 1e-12))[:, None] * grad
    return q


def write_vtu(path: Path, points: np.ndarray, cells: np.ndarray, point_data: Mapping[str, np.ndarray] | None = None,
              cell_data: Mapping[str, np.ndarray] | None = None) -> None:
    d = points.shape[1]
    pts = points if d == 3 else np.hstack([points, np.zeros((len(points), 1))])
    vtk_type = 10 if d == 3 else 5

    def arr(name: str, a: np.ndarray) -> str:
        a = np.asarray(a, float)
        comps = 1 if a.ndim == 1 else a.shape[1]
        if comps == 2:
            a, comps = np.hstack([a, np.zeros((len(a), 1))]), 3
        body = " ".join(f"{v:.9g}" for v in a.ravel())
        return f'<DataArray type="Float64" Name="{name}" NumberOfComponents="{comps}" format="ascii">{body}</DataArray>'
    lines = ['<?xml version="1.0"?>', '<VTKFile type="UnstructuredGrid" version="0.1" byte_order="LittleEndian">',
             "<UnstructuredGrid>", f'<Piece NumberOfPoints="{len(pts)}" NumberOfCells="{len(cells)}">',
             "<Points>", arr("points", pts), "</Points>", "<Cells>",
             '<DataArray type="Int64" Name="connectivity" format="ascii">' + " ".join(map(str, cells.ravel())) + "</DataArray>",
             '<DataArray type="Int64" Name="offsets" format="ascii">'
             + " ".join(map(str, (np.arange(len(cells)) + 1) * cells.shape[1])) + "</DataArray>",
             '<DataArray type="UInt8" Name="types" format="ascii">' + " ".join([str(vtk_type)] * len(cells)) + "</DataArray>",
             "</Cells>"]
    if point_data:
        lines += ["<PointData>", *[arr(k, v) for k, v in point_data.items()], "</PointData>"]
    if cell_data:
        lines += ["<CellData>", *[arr(k, v) for k, v in cell_data.items()], "</CellData>"]
    lines += ["</Piece>", "</UnstructuredGrid>", "</VTKFile>"]
    path.write_text("\n".join(lines) + "\n")


# -- pictures ----------------------------------------------------------------------------------------------------------
def _ramp(t: np.ndarray) -> np.ndarray:
    """A perceptually ordered blue-to-yellow ramp (viridis-like anchors), t in [0, 1] -> uint8 RGB."""
    anchors = np.array([[68, 1, 84], [59, 82, 139], [33, 145, 140], [94, 201, 98], [253, 231, 37]], float)
    s = np.clip(t, 0, 1) * (len(anchors) - 1)
    i = np.minimum(s.astype(int), len(anchors) - 2)
    f = (s - i)[..., None]
    return (anchors[i] * (1 - f) + anchors[i + 1] * f).astype(np.uint8)


def field_png(path: Path, image: np.ndarray, label: str,
              limits: tuple[float, float] | None = None) -> dict[str, float]:
    """Writes a colour map of image (rows top to bottom; NaN = outside) with a labelled scalar bar; limits fixes the
    colour range (frames of a film share one)."""
    from PIL import Image, ImageDraw  # noqa: PLC0415 - only a picture needs Pillow

    finite = image[np.isfinite(image)]
    if limits is not None:
        lo, hi = float(limits[0]), float(limits[1])
    else:
        lo, hi = (float(finite.min()), float(finite.max())) if finite.size else (0.0, 1.0)
    span = hi - lo if hi > lo else 1.0
    rgb = _ramp((np.nan_to_num(image, nan=lo) - lo) / span)
    rgb[~np.isfinite(image)] = 255
    hgt, wid = image.shape
    bar_w, pad = 24, 70
    canvas = np.full((hgt + 40, wid + bar_w + pad + 20, 3), 255, np.uint8)
    canvas[20:20 + hgt, 10:10 + wid] = rgb
    ramp = _ramp(np.linspace(1, 0, hgt))[:, None, :].repeat(bar_w, axis=1)
    canvas[20:20 + hgt, wid + 20:wid + 20 + bar_w] = ramp
    pic = Image.fromarray(canvas)
    draw = ImageDraw.Draw(pic)
    for frac in (0.0, 0.5, 1.0):
        y = 20 + int((1 - frac) * (hgt - 1))
        draw.text((wid + 24 + bar_w, y - 6), f"{lo + frac * span:.4g}", fill=(0, 0, 0))
    draw.text((10, 4), label[:60], fill=(0, 0, 0))
    pic.save(path)
    return {"min": lo, "max": hi}


def raster(points: np.ndarray, cells: np.ndarray, values: np.ndarray, px: int = 360) -> np.ndarray:
    """Samples a P1 field on a picture grid: 2D exactly by point location; 3D on the mid plane of z by interpolation."""
    from scipy.interpolate import LinearNDInterpolator  # noqa: PLC0415

    d = points.shape[1]
    lo, hi = points[:, :2].min(0), points[:, :2].max(0)
    span = np.maximum(hi - lo, 1e-12)
    wid = px if span[0] >= span[1] else max(16, int(px * span[0] / span[1]))
    hgt = px if span[1] >= span[0] else max(16, int(px * span[1] / span[0]))
    gx, gy = np.meshgrid(np.linspace(lo[0], hi[0], wid), np.linspace(hi[1], lo[1], hgt))
    if d == 2:
        tri_vals = LinearNDInterpolator(points, values)(gx, gy)
        # mask what lies outside the mesh (a hole the convex hull would fill)
        inside = _locate(points, cells, np.stack([gx.ravel(), gy.ravel()], 1)).reshape(gx.shape)
        return np.where(inside, tri_vals, np.nan)
    zmid = (points[:, 2].min() + points[:, 2].max()) / 2
    near = np.abs(points[:, 2] - zmid) <= np.ptp(points[:, 2]) * 0.25 + 1e-12
    interp = LinearNDInterpolator(points[near], values[near])
    return interp(gx, gy, np.full_like(gx, zmid))


def _locate(points: np.ndarray, cells: np.ndarray, q: np.ndarray) -> np.ndarray:
    from scipy.spatial import cKDTree  # noqa: PLC0415

    cent = points[cells].mean(axis=1)
    tree = cKDTree(cent)
    _, near = tree.query(q, k=min(8, len(cells)))
    near = np.atleast_2d(near.T).T if near.ndim == 1 else near
    found = np.zeros(len(q), bool)
    for col in range(near.shape[1]):
        tri = cells[near[:, col]]
        a, b, c = points[tri[:, 0]], points[tri[:, 1]], points[tri[:, 2]]
        det = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1])
        w1 = ((q[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (q[:, 1] - a[:, 1])) / det
        w2 = ((b[:, 0] - a[:, 0]) * (q[:, 1] - a[:, 1]) - (q[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1])) / det
        found |= (w1 >= -1e-9) & (w2 >= -1e-9) & (w1 + w2 <= 1 + 1e-9)
    return found


# -- mesh.volume -------------------------------------------------------------------------------------------------------
def make_mesh(params: Mapping[str, Any]) -> tuple[np.ndarray, np.ndarray, dict[str, Any]]:
    h = float(params.get("h", 0))
    if not h > 0:
        P.fail("params.h is the cell size, above 0")
    info: dict[str, Any] = {"h": h}
    if params.get("domain"):
        doc = json.loads(Path(params["domain"]).read_text())
        dim, sdf, box = domain_sdf(doc)
        pad = h * 0.5

        def inside_cells(centres: list[np.ndarray]) -> np.ndarray:
            grids = np.meshgrid(*centres, indexing="ij")
            pts = np.stack([g.ravel() for g in grids], 1)
            return (sdf(pts) < 0).reshape(grids[0].shape)
        points, cells = grid_mesh(dim, box[0] - pad, box[1] + pad, h, inside_cells)

        def target(p: np.ndarray, axes: np.ndarray) -> np.ndarray:
            return march(sdf, p, axes, h)
        # the reference volume: the indicator on a grid four times finer
        fine = max(h / 4, float(np.prod(box[1] - box[0])) ** (1 / dim) / 400)
        axes = [np.arange(box[0][i] + fine / 2, box[1][i], fine) for i in range(dim)]
        ref = 0.0
        for s in range(len(axes[0])):
            grids = np.meshgrid(axes[0][s:s + 1], *axes[1:], indexing="ij")
            ref += float((sdf(np.stack([g.ravel() for g in grids], 1)) < 0).sum())
        info["reference_measure"] = ref * fine ** dim
        info["reference"] = "the domain's indicator sampled on a grid of cell h/4"
        info["source"] = Path(params["domain"]).name
    else:
        v, f = read_surface(Path(params["surface"]))
        dim = 3
        lo, hi = v.min(0) - h / 2, v.max(0) + h / 2

        def inside_cells(centres: list[np.ndarray]) -> np.ndarray:
            return inside_surface(v, f, *centres)
        points, cells = grid_mesh(3, lo, hi, h, inside_cells)
        from scipy.spatial import cKDTree  # noqa: PLC0415

        tri = v[f]
        tree = cKDTree(tri.mean(axis=1))

        def target(p: np.ndarray, axes: np.ndarray) -> np.ndarray:
            _, near = tree.query(p, k=min(16, len(f)))
            near = near.reshape(len(p), -1)
            best, bestd = p.copy(), np.full(len(p), np.inf)
            for col in range(near.shape[1]):
                t = tri[near[:, col]]
                q = closest_on_triangles(p, t[:, 0], t[:, 1], t[:, 2])
                dist = np.linalg.norm(q - p, axis=1)
                take = dist < bestd
                best[take], bestd[take] = q[take], dist[take]
            return best
        info["reference_measure"] = abs(surface_volume(v, f))
        info["reference"] = "the surface's enclosed volume (divergence theorem)"
        info["source"] = Path(params["surface"]).name
    if len(cells) == 0:
        P.fail("no cell centre lies inside the domain: lower params.h or check the shapes", "EMPTY_MESH")
    if params.get("snap", True):
        points, undone = snap(points, cells, target, h)
        info["snap_undone"] = undone
    info["dim"] = dim
    return points, cells, info


def mesh_report(points: np.ndarray, cells: np.ndarray, info: Mapping[str, Any], tolerance: float,
                inputs: Mapping[str, str]) -> tuple[dict[str, Any], dict[str, Any]]:
    vol, _ = geometry(points, cells)
    q = quality(points, cells, np.abs(vol))
    measure = float(np.abs(vol).sum())
    ref = float(info.get("reference_measure") or 0)
    rel = abs(measure - ref) / ref if ref > 0 else float("inf")
    facets = boundary_facets(cells)
    stats = {"nodes": len(points), "cells": len(cells), "boundary_facets": len(facets), "dim": int(info["dim"]),
             "measure": measure, "reference_measure": ref, "measure_error": rel, "quality_min": float(q.min()),
             "quality_mean": float(q.mean()), "inverted": int((vol <= 0).sum()), "h": info["h"],
             "snap_undone": int(info.get("snap_undone", 0)), "reference": info.get("reference")}
    finite = bool(np.isfinite(points).all())
    checks = [rr.check("finite", "blocker", "pass" if finite else "fail", finite, True, tool=TOOL_MESH),
              rr.check("inverted", "blocker", "pass" if stats["inverted"] == 0 else "fail", stats["inverted"], 0,
                       tool=TOOL_MESH),
              rr.check("measure", "warning", "pass" if rel <= tolerance else "fail", float(f"{rel:.6g}"), tolerance,
                       tool=TOOL_MESH),
              rr.check("quality_min", "warning", "pass" if stats["quality_min"] >= 0.1 else "fail",
                       round(stats["quality_min"], 4), 0.1, tool=TOOL_MESH)]
    out = rr.metrics_doc("mesh.volume", inputs=inputs, thresholds={"tolerance": tolerance, "quality_min": 0.1},
                         checks=checks, code_digest=code_digest(),
                         quality={"measure": max(0.0, 1 - rel / tolerance) if math.isfinite(rel) else 0.0,
                                  "shape": min(1.0, stats["quality_min"] / 0.1)},
                         extra={"mesh": stats})
    problems = rr.metrics_problems(out)
    if problems:
        raise P.PhysicsFailure(f"the report breaks its rules: {problems[0]}")
    return out, stats


def verb_mesh(spec: Mapping[str, Any]) -> dict[str, Any]:
    params = spec["params"]
    if bool(params.get("domain")) == bool(params.get("surface")):
        P.fail("give exactly one of params.domain (.json shapes) and params.surface (a closed .obj or .stl)")
    tolerance = float(params.get("tolerance", 0.03))
    points, cells, info = make_mesh(params)
    src = Path(params.get("domain") or params["surface"])
    out, stats = mesh_report(points, cells, info, tolerance, {src.name: P._sha(src)})
    P.OUT.mkdir(exist_ok=True)
    np.savez_compressed(P.OUT / "mesh.npz", points=points, cells=cells, facets=boundary_facets(cells))
    write_vtu(P.OUT / "mesh.vtu", points, cells)
    (P.OUT / "quality.json").write_text(json.dumps(stats, sort_keys=True, indent=1) + "\n")
    (P.OUT / "metrics.json").write_text(json.dumps(out, sort_keys=True, indent=1) + "\n")
    return out


# -- fem.solve ---------------------------------------------------------------------------------------------------------
def load_mesh(path: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    with np.load(path) as z:
        if "points" not in z or "cells" not in z:
            P.fail("params.mesh is mesh.volume's mesh.npz (points, cells)")
        points, cells = np.asarray(z["points"], float), np.asarray(z["cells"], np.int64)
    d = points.shape[1] if points.ndim == 2 else 0
    if d not in (2, 3) or cells.ndim != 2 or cells.shape[1] != d + 1 or cells.min() < 0 or cells.max() >= len(points):
        P.fail("params.mesh holds 2D triangles or 3D tetrahedra whose cells index its points")
    if len(points) > NODES_MAX:
        P.fail(f"params.mesh holds more than {NODES_MAX:,} nodes", "TOO_LARGE")
    return points, cells, boundary_facets(cells)


def select(points: np.ndarray, facets: np.ndarray, where: Any, what: str) -> np.ndarray:
    """Boundary facets a rule picks: "all", {"x": v} (every node within tol of the plane), {"box": [[min], [max]]},
    {"sphere": {"center", "radius"}} (centroid inside), with optional "tol" (default a millionth of the mesh size for a plane, a fifth of the mean boundary edge
    otherwise)."""
    cent = points[facets].mean(axis=1)
    d = points.shape[1]
    span = float(np.ptp(points, axis=0).max())
    if where == "all":
        return np.ones(len(facets), bool)
    if not isinstance(where, dict):
        P.fail(f"{what}.where is \"all\" or a rule: {{\"x\"|\"y\"|\"z\": value}}, {{\"box\": [[min], [max]]}} or "
               f"{{\"sphere\": {{\"center\", \"radius\"}}}}, each with an optional tol")
    # box and sphere rules test the centroid with a fifth of the mean boundary edge as the default margin; a plane rule
    # needs every node of the facet within a millionth of the mesh's size
    edge = float(np.linalg.norm(points[facets[:, 1]] - points[facets[:, 0]], axis=1).mean()) if len(facets) else span
    tol = float(where.get("tol", 0.2 * edge))
    flat = float(where.get("tol", span * 1e-6 + 1e-12))
    pick = np.ones(len(facets), bool)
    for i, axis in enumerate("xyz"[:d]):
        if axis in where:
            # every node of the facet on the plane: mesh.volume puts a flat face's nodes on it to 1e-9 of the cell
            pick &= np.all(np.abs(points[facets][:, :, i] - float(where[axis])) <= flat, axis=1)
    if "box" in where:
        lo, hi = np.asarray(where["box"], float)
        pick &= np.all((cent >= lo - tol) & (cent <= hi + tol), axis=1)
    if "sphere" in where:
        sph = where["sphere"]
        pick &= np.linalg.norm(cent - np.asarray(sph["center"], float), axis=1) <= float(sph["radius"]) + tol
    if not any(k in where for k in (*"xyz"[:d], "box", "sphere")):
        P.fail(f"{what}.where names no rule it knows")
    if not pick.any():
        P.fail(f"{what}.where picks no boundary facet: check the plane or box against the mesh", "EMPTY_SELECTION")
    return pick


def cell_values(points: np.ndarray, cells: np.ndarray, prob: Mapping[str, Any], key: str, default: float) -> np.ndarray:
    """One material value a cell: material[key], overridden in each problem.regions entry ({"box": [[min], [max]]} or
    {"sphere": {"center", "radius"}}, tested at the cell's centre, later entries winning) that names key."""
    value = np.full(len(cells), float(prob.get("material", {}).get(key, default)))
    regions = prob.get("regions") or []
    if not isinstance(regions, list) or len(regions) > 64:
        P.fail("problem.regions lists at most 64 regions")
    cent = points[cells].mean(axis=1)
    for k, reg in enumerate(regions):
        if not isinstance(reg, dict) or key not in reg:
            continue
        inside = np.zeros(len(cells), bool)
        if "box" in reg:
            lo, hi = np.asarray(reg["box"], float)
            inside = np.all((cent >= lo) & (cent <= hi), axis=1)
        elif "sphere" in reg:
            inside = np.linalg.norm(cent - np.asarray(reg["sphere"]["center"], float), axis=1) <= float(reg["sphere"]["radius"])
        else:
            P.fail(f"problem.regions[{k}] is a box or a sphere with material values")
        value[inside] = float(reg[key])
    return value


def facet_measure(points: np.ndarray, facets: np.ndarray) -> np.ndarray:
    x = points[facets]
    if facets.shape[1] == 2:
        return np.linalg.norm(x[:, 1] - x[:, 0], axis=1)
    return 0.5 * np.linalg.norm(np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]), axis=1)


def _coo(rows: np.ndarray, cols: np.ndarray, vals: np.ndarray, n: int) -> Any:
    from scipy.sparse import coo_matrix  # noqa: PLC0415

    return coo_matrix((vals.ravel(), (rows.ravel(), cols.ravel())), shape=(n, n)).tocsr()


def scalar_matrices(points: np.ndarray, cells: np.ndarray, k: np.ndarray) -> tuple[Any, Any, np.ndarray]:
    vol, grads = geometry(points, cells)
    vol = np.abs(vol)
    n, m = len(points), cells.shape[1]
    d = points.shape[1]
    ke = (k * vol)[:, None, None] * np.einsum("eid,ejd->eij", grads, grads)
    me = (vol / ((d + 1) * (d + 2)))[:, None, None] * (np.ones((m, m)) + np.eye(m))
    rows = np.repeat(cells[:, :, None], m, axis=2)
    cols = np.repeat(cells[:, None, :], m, axis=1)
    return _coo(rows, cols, ke, n), _coo(rows, cols, me, n), vol


def facet_mass(points: np.ndarray, facets: np.ndarray, coeff: float, n: int) -> Any:
    meas = facet_measure(points, facets)
    m = facets.shape[1]
    me = (coeff * meas / (m * (m + 1)))[:, None, None] * (np.ones((m, m)) + np.eye(m))
    rows = np.repeat(facets[:, :, None], m, axis=2)
    cols = np.repeat(facets[:, None, :], m, axis=1)
    return _coo(rows, cols, me, n)


def elastic_matrices(points: np.ndarray, cells: np.ndarray, young: np.ndarray, poisson: np.ndarray, density: np.ndarray,
                     plane: str) -> tuple[Any, Any, np.ndarray, np.ndarray, np.ndarray]:
    """Stiffness and consistent mass of isotropic linear elements; young, poisson and density are one value a cell.
    D comes back one matrix a cell (n, k, k)."""
    vol, grads = geometry(points, cells)
    vol = np.abs(vol)
    d = points.shape[1]
    n_e, m = cells.shape
    lam = young * poisson / ((1 + poisson) * (1 - 2 * poisson))
    mu = young / (2 * (1 + poisson))
    if d == 2:
        if plane == "stress":
            lam = 2 * lam * mu / (lam + 2 * mu)
        D = np.zeros((n_e, 3, 3))
        D[:, 0, 0] = D[:, 1, 1] = lam + 2 * mu
        D[:, 0, 1] = D[:, 1, 0] = lam
        D[:, 2, 2] = mu
        B = np.zeros((n_e, 3, 2 * m))
        B[:, 0, 0::2] = grads[:, :, 0]
        B[:, 1, 1::2] = grads[:, :, 1]
        B[:, 2, 0::2] = grads[:, :, 1]
        B[:, 2, 1::2] = grads[:, :, 0]
    else:
        D = np.zeros((n_e, 6, 6))
        D[:, :3, :3] = lam[:, None, None]
        for i in range(3):
            D[:, i, i] += 2 * mu
            D[:, 3 + i, 3 + i] = mu
        B = np.zeros((n_e, 6, 3 * m))
        gx, gy, gz = grads[:, :, 0], grads[:, :, 1], grads[:, :, 2]
        B[:, 0, 0::3], B[:, 1, 1::3], B[:, 2, 2::3] = gx, gy, gz
        B[:, 3, 1::3], B[:, 3, 2::3] = gz, gy
        B[:, 4, 0::3], B[:, 4, 2::3] = gz, gx
        B[:, 5, 0::3], B[:, 5, 1::3] = gy, gx
    ke = vol[:, None, None] * np.einsum("eki,ekl,elj->eij", B, D, B)
    dofs = (cells[:, :, None] * d + np.arange(d)).reshape(n_e, -1)
    k = dofs.shape[1]
    rows = np.repeat(dofs[:, :, None], k, axis=2)
    cols = np.repeat(dofs[:, None, :], k, axis=1)
    me_s = (density * vol / ((d + 1) * (d + 2)))[:, None, None] * (np.ones((m, m)) + np.eye(m))
    me = np.einsum("eij,ab->eiajb", me_s, np.eye(d)).reshape(n_e, k, k)
    n = len(points) * d
    return _coo(rows, cols, ke, n), _coo(rows, cols, me, n), B, D, vol


def solve_linear(A: Any, b: np.ndarray) -> np.ndarray:
    from scipy.sparse.linalg import cg, spsolve  # noqa: PLC0415

    if A.shape[0] <= DIRECT_MAX or np.iscomplexobj(A) or np.iscomplexobj(b):
        return np.asarray(spsolve(A.tocsc(), b))
    diag = A.diagonal()
    from scipy.sparse.linalg import LinearOperator  # noqa: PLC0415

    pre = LinearOperator(A.shape, matvec=lambda v: v / np.where(diag != 0, diag, 1.0))
    x, _ = cg(A, b, rtol=1e-10, maxiter=20_000, M=pre)
    return x


def _probe(points: np.ndarray, cells: np.ndarray, values: np.ndarray, probes: Any) -> list[dict[str, Any]]:
    if not probes:
        return []
    if not isinstance(probes, list) or len(probes) > 256:
        P.fail("problem.probes lists at most 256 points")
    from scipy.spatial import cKDTree  # noqa: PLC0415

    q = np.asarray(probes, float).reshape(len(probes), -1)
    if q.shape[1] != points.shape[1]:
        P.fail("each probe has the mesh's dimension")
    tree = cKDTree(points[cells].mean(axis=1))
    _, near = tree.query(q, k=min(24, len(cells)))
    near = np.atleast_2d(near)
    out = []
    for i, p in enumerate(q):
        found = None
        for e in near[i]:
            x = points[cells[e]]
            A = np.vstack([np.ones(len(x)), x.T])
            w = np.linalg.solve(A, np.concatenate([[1.0], p]))
            if np.all(w >= -1e-9):
                found = (e, w)
                break
        if found is None:
            out.append({"at": p.tolist(), "value": None, "reason": "outside the mesh"})
            continue
        e, w = found
        val = np.tensordot(w, values[cells[e]], axes=1)
        out.append({"at": p.tolist(), "value": val.tolist() if np.ndim(val) else float(val)})
    return out


def _dirichlet(points: np.ndarray, facets: np.ndarray, rules: Any, comps: int, t: float = 0.0) -> tuple[np.ndarray, np.ndarray]:
    """Fixed dofs and their values from [{"where", "value"}] (scalar) or [{"where", "value": [..] or "fix": [axes]}]."""
    n = len(points) * comps
    fixed, value = np.zeros(n, bool), np.zeros(n)
    if not isinstance(rules, list) or len(rules) > 64:
        P.fail("problem.dirichlet lists at most 64 rules")
    for k, rule in enumerate(rules):
        nodes = np.unique(facets[select(points, facets, rule.get("where"), f"problem.dirichlet[{k}]")])
        if comps == 1:
            fixed[nodes] = True
            value[nodes] = expression(rule.get("value", 0.0), f"problem.dirichlet[{k}].value")(points[nodes], t)
        else:
            axes = rule.get("fix", list(range(comps)))
            vals = rule.get("value", [0.0] * comps)
            if not isinstance(vals, list):
                vals = [vals] * comps
            for a in axes:
                if a not in range(comps):
                    P.fail(f"problem.dirichlet[{k}].fix lists axes 0 to {comps - 1}")
                fixed[nodes * comps + a] = True
                value[nodes * comps + a] = expression(vals[a] if a < len(vals) else 0.0,
                                                      f"problem.dirichlet[{k}].value")(points[nodes], t)
    return fixed, value


def _facet_load(points: np.ndarray, facets: np.ndarray, rules: Any, comps: int, key: str) -> tuple[np.ndarray, float | np.ndarray]:
    n = len(points)
    load = np.zeros(n * comps)
    total = np.zeros(comps)
    for k, rule in enumerate(rules or []):
        pick = select(points, facets, rule.get("where"), f"problem.{key}[{k}]")
        f = facets[pick]
        meas = facet_measure(points, f)
        m = f.shape[1]
        if comps == 1:
            q = expression(rule.get("flux", 0.0), f"problem.{key}[{k}].flux")(points[f].mean(axis=1))
            np.add.at(load, f.ravel(), np.repeat(q * meas / m, m))
            total[0] += float((q * meas).sum())
        else:
            tr = rule.get("traction")
            if not isinstance(tr, list) or len(tr) != comps:
                P.fail(f"problem.{key}[{k}].traction lists {comps} numbers (force per area)")
            for a in range(comps):
                np.add.at(load, f.ravel() * comps + a, np.repeat(float(tr[a]) * meas / m, m))
                total[a] += float(tr[a]) * float(meas.sum())
    return load, total


def _reduce(A: Any, b: np.ndarray, fixed: np.ndarray, value: np.ndarray) -> tuple[np.ndarray, float]:
    free = ~fixed
    rhs = b[free] - A[free][:, fixed] @ value[fixed]
    Aff = A[free][:, free]
    u = value.astype(np.result_type(value, rhs, Aff.dtype)).copy()
    if free.any():
        u[free] = solve_linear(Aff, rhs)
        res = float(np.linalg.norm(Aff @ u[free] - rhs) / max(np.linalg.norm(rhs), 1e-300))
    else:
        res = 0.0
    return u, res


COOLANT_MAX, SEGMENTS_MAX = 8, 2000


def coolant_solve(points: np.ndarray, facets: np.ndarray, A: Any, H: Any, f: np.ndarray, fixed: np.ndarray,
                  value: np.ndarray, rules: Any, neu_total: Any, out: dict[str, Any],
                  robin_total: float = 0.0) -> dict[str, Any]:
    """Steady conjugate heat transfer with a coolant channel: each rule's facets are wetted by a stream whose bulk
    temperature rises along ``axis`` as it takes up heat. The channel is cut into ``segments`` cells in flow order;
    cell k exchanges h (T_wall - Tb_k) over its facets and Tb_k follows the upwind energy balance
    mass_flow cp (Tb_k - Tb_{k-1}) = heat taken up in cell k, from Tb_{-1} = inlet. The solid and every bulk
    temperature are one linear system, so the wall and the coolant agree exactly; the outlet tends to the
    exponential law of a channel as segments grow (first order in the segment length). A segment is no finer than
    the wetted facets: ``segments_wetted`` reports how many hold one, and a finer mesh resolves the stream better."""
    from scipy.sparse import bmat, coo_matrix, csr_matrix  # noqa: PLC0415
    from scipy.sparse.linalg import spsolve  # noqa: PLC0415

    if not isinstance(rules, list) or not 1 <= len(rules) <= COOLANT_MAX:
        P.fail(f"problem.coolant lists 1 to {COOLANT_MAX} streams [{{where, inlet, mass_flow, cp, h, axis, direction, segments}}]")
    n, d, m = len(points), points.shape[1], facets.shape[1]
    cols, Hc, streams = [], None, []
    for j, rule in enumerate(rules):
        what = f"problem.coolant[{j}]"
        if not isinstance(rule, dict):
            P.fail(f"{what} is an object")
        pick = select(points, facets, rule.get("where"), what)
        try:
            hc, mdot, cp = float(rule.get("h", 0)), float(rule.get("mass_flow", 0)), float(rule.get("cp", 4186.0))
            tin, nseg = float(rule.get("inlet", 0)), int(rule.get("segments", 50))
            sign = float(rule.get("direction", 1))
        except (TypeError, ValueError):
            P.fail(f"{what} gives h, mass_flow, cp, inlet, direction and segments as numbers")
        axis = rule.get("axis", "x")
        if not (hc > 0 and mdot > 0 and cp > 0 and np.isfinite(tin)) or sign not in (1.0, -1.0):
            P.fail(f"{what}: h, mass_flow and cp are above 0, inlet is a number, direction is 1 or -1")
        if axis not in "xyz"[:d] or not 1 <= nseg <= SEGMENTS_MAX:
            P.fail(f"{what}: axis is one of {', '.join('xyz'[:d])}; segments is 1 to {SEGMENTS_MAX}")
        sel = facets[pick]
        coord = sign * points[sel].mean(axis=1)[:, "xyz".index(axis)]
        lo, span = float(coord.min()), float(np.ptp(coord))
        seg = np.minimum((((coord - lo) / span) * nseg).astype(int) if span > 0 else np.zeros(len(sel), int), nseg - 1)
        meas = facet_measure(points, sel)
        first = len(cols)
        for k in range(nseg):
            here = seg == k
            c = np.zeros(n)
            np.add.at(c, sel[here].ravel(), np.repeat(hc * meas[here] / m, m))
            cols.append(c)
        Hk = facet_mass(points, sel, hc, n)
        Hc = Hk if Hc is None else Hc + Hk
        streams.append({"first": first, "segments": nseg, "mcp": mdot * cp, "inlet": tin, "axis": axis,
                        "direction": int(sign), "area": float(meas.sum()), "h": hc,
                        "wetted": int(len(np.unique(seg)))})
    N = len(cols)
    C = csr_matrix(np.column_stack(cols))
    S = np.asarray(C.sum(axis=0)).ravel()
    rows, cidx, vals, rhs_c = [], [], [], np.zeros(N)
    for st in streams:
        for k in range(st["segments"]):
            i = st["first"] + k
            rows.append(i), cidx.append(i), vals.append(st["mcp"] + S[i])
            if k:
                rows.append(i), cidx.append(i - 1), vals.append(-st["mcp"])
            else:
                rhs_c[i] = st["mcp"] * st["inlet"]
    D = coo_matrix((vals, (rows, cidx)), shape=(N, N)).tocsr()
    Auu = (A + Hc).tocsr()
    big = bmat([[Auu, -C], [-C.T, D]], format="csr")
    b = np.r_[f, rhs_c]
    fix = np.r_[fixed, np.zeros(N, bool)]
    val = np.r_[value, np.zeros(N)]
    free = ~fix
    rhs = b[free] - big[free][:, fix] @ val[fix]
    Aff = big[free][:, free].tocsc()
    x = val.copy()
    x[free] = np.asarray(spsolve(Aff, rhs))
    res = float(np.linalg.norm(Aff @ x[free] - rhs) / max(np.linalg.norm(rhs), 1e-300))
    u, tb = x[:n], x[n:]
    reaction = Auu @ u - C @ tb - f
    applied, through_fixed = float(f.sum()), float(reaction[fixed].sum())
    convected = float((H @ u).sum())
    taken = C.T @ u - S * tb
    report = []
    for st in streams:
        sl = slice(st["first"], st["first"] + st["segments"])
        q = float(taken[sl].sum())
        outlet = float(tb[sl][-1])
        gain = st["mcp"] * (outlet - st["inlet"])
        bulk = tb[sl]
        shown = bulk if len(bulk) <= 64 else bulk[np.linspace(0, len(bulk) - 1, 64).round().astype(int)]
        report.append({"inlet": st["inlet"], "outlet": round(outlet, 9), "heat_taken_w": round(q, 9),
                       "stream_gain_w": round(gain, 9), "stream_balance": abs(gain - q) / max(abs(q), 1e-300),
                       "segments": st["segments"], "segments_wetted": st["wetted"], "axis": st["axis"], "direction": st["direction"],
                       "wetted_area": round(st["area"], 12), "h": st["h"], "mass_flow_cp": st["mcp"],
                       "bulk_profile": [round(float(t), 9) for t in shown]})
    q_cool = float(taken.sum())
    scale = max(float(np.abs(f).sum()), float(np.abs(reaction[fixed]).sum()), abs(convected), abs(q_cool), 1e-300)
    out.update(u=u, residual=res, balance=abs(applied + through_fixed - convected - q_cool) / scale,
               flux_out_fixed=-through_fixed, convected_out=convected - robin_total, applied=applied,
               coolant=report, coolant_heat_w=q_cool, neumann_total=float(neu_total[0]))
    return out


def solve_problem(points: np.ndarray, cells: np.ndarray, facets: np.ndarray, prob: Mapping[str, Any]) -> dict[str, Any]:
    kind = prob.get("kind")
    d = points.shape[1]
    out: dict[str, Any] = {"kind": kind, "dim": d, "nodes": len(points), "cells": len(cells)}
    if kind in ("poisson", "heat"):
        mat = prob.get("material", {})
        k = cell_values(points, cells, prob, "conductivity", 1.0)
        if not (k > 0).all():
            P.fail("problem conductivity is above 0 in every region")
        K, M, vol = scalar_matrices(points, cells, k)
        src = expression(prob.get("source", 0.0), "problem.source")
        A = K.copy()
        neu, neu_total = _facet_load(points, facets, prob.get("neumann"), 1, "neumann")
        robin_in = np.zeros(len(points))
        H = facet_mass(points, facets[:0], 0.0, len(points))
        for j, rule in enumerate(prob.get("convection") or []):
            pick = select(points, facets, rule.get("where"), f"problem.convection[{j}]")
            hc, tinf = float(rule.get("h", 0)), float(rule.get("ambient", 0))
            H = H + facet_mass(points, facets[pick], hc, len(points))
            meas = facet_measure(points, facets[pick])
            m = facets.shape[1]
            np.add.at(robin_in, facets[pick].ravel(), np.repeat(hc * tinf * meas / m, m))
        A = A + H
        fixed, value = _dirichlet(points, facets, prob.get("dirichlet", []), 1)
        transient = prob.get("transient")
        if transient and prob.get("coolant"):
            P.fail("problem.coolant is solved in steady heat only; drop transient or give the coolant as convection")
        if transient:
            rho_c = float(mat.get("density", 1.0)) * float(mat.get("specific_heat", 1.0))
            dt, steps = float(transient.get("dt", 0)), int(transient.get("steps", 0))
            if not dt > 0 or not 1 <= steps <= 100_000:
                P.fail("problem.transient is {dt above 0, steps 1 to 100000, initial}")
            u = expression(transient.get("initial", 0.0), "problem.transient.initial")(points)
            u[fixed] = value[fixed]
            history, times = [], []
            every = max(1, steps // 50)
            Mt = (rho_c / dt) * M
            res = 0.0
            for s in range(1, steps + 1):
                t = s * dt
                f = M @ src(points, t) + neu + robin_in
                fixed, value = _dirichlet(points, facets, prob.get("dirichlet", []), 1, t)
                u, r = _reduce(Mt + A, Mt @ u + f, fixed, value)
                res = max(res, r)
                if s % every == 0 or s == steps:
                    history.append(u.copy())
                    times.append(t)
            out.update(u=u, residual=res, history=np.array(history), times=np.array(times),
                       energy=float(rho_c * (M @ u).sum()), balance=0.0, balance_note="transient: see energy")
            return out
        f = M @ src(points, 0.0) + neu + robin_in
        if prob.get("coolant"):
            return coolant_solve(points, facets, A, H, f, fixed, value, prob["coolant"], neu_total, out, float(robin_in.sum()))
        u, res = _reduce(A, f, fixed, value)
        reaction = A @ u - f
        # what the sources, fluxes and ambient put in leaves through the fixed nodes and the convective faces
        applied = float(f.sum())
        through_fixed = float(reaction[fixed].sum())
        convected = float((H @ u).sum())
        # scaled by the largest flow anywhere, so heat that enters at one support and leaves at another still counts
        scale = max(float(np.abs(f).sum()), float(np.abs(reaction[fixed]).sum()), float(np.abs(H @ u).sum()), 1e-300)
        out.update(u=u, residual=res, balance=abs(applied + through_fixed - convected) / scale,
                   flux_out_fixed=-through_fixed, convected_out=convected - float(robin_in.sum()), applied=applied,
                   neumann_total=float(neu_total[0]))
        return out
    if kind in ("elasticity", "modes"):
        young = cell_values(points, cells, prob, "young", 0.0)
        nu = cell_values(points, cells, prob, "poisson", 0.3)
        rho = cell_values(points, cells, prob, "density", 1.0)
        field = prob.get("field", "elastic") if kind == "modes" else "elastic"
        if field == "scalar":
            K, M, _ = scalar_matrices(points, cells, np.ones(len(cells)))
            comps = 1
        else:
            if not ((young > 0).all() and (nu > -1).all() and (nu < 0.5).all() and (rho > 0).all()):
                P.fail("problem.material and regions give young above 0, poisson between -1 and 0.5, density above 0")
            K, M, B, D, vol = elastic_matrices(points, cells, young, nu, rho, prob.get("plane", "strain"))
            comps = d
            Ksum = None
            # elastic supports: a spring of stiffness per area on every axis of the facets a where picks
            for j, rule in enumerate(prob.get("springs") or []):
                pick = select(points, facets, rule.get("where"), f"problem.springs[{j}]")
                kn = float(rule.get("stiffness", 0))
                if not kn > 0:
                    P.fail(f"problem.springs[{j}].stiffness is a force per area per length above 0")
                Ks = facet_mass(points, facets[pick], kn, len(points))
                expand = Ks.tocoo()
                for a in range(d):
                    Ka = _coo(expand.row * d + a, expand.col * d + a, expand.data, len(points) * d)
                    K = K + Ka
                    Ksum = Ka if Ksum is None else Ksum + Ka
        if comps * len(points) > DOFS_MAX:
            P.fail(f"the problem has more than {DOFS_MAX:,} unknowns: coarsen the mesh", "TOO_LARGE")
        fixed, value = _dirichlet(points, facets, prob.get("dirichlet", []), comps)
        if kind == "modes":
            from scipy.sparse.linalg import eigsh  # noqa: PLC0415

            count = int(prob.get("count", 6))
            free = ~fixed
            Kf, Mf = K[free][:, free].tocsc(), M[free][:, free].tocsc()
            count = max(1, min(count, 50, Kf.shape[0] - 2))
            vals, vecs = eigsh(Kf, k=count, M=Mf, sigma=float(prob.get("shift", -1e-3 if fixed.any() else -1.0)), which="LM")
            order = np.argsort(vals)
            vals, vecs = vals[order], vecs[:, order]
            res = float(max(np.linalg.norm(Kf @ vecs[:, i] - vals[i] * (Mf @ vecs[:, i])) /
                            max(np.linalg.norm(Kf @ vecs[:, i]), 1e-300) for i in range(count)))
            modes = np.zeros((count, comps * len(points)))
            modes[:, free] = vecs.T
            speed = float(prob.get("wave_speed", 1.0))
            omega = np.sqrt(np.maximum(vals, 0)) * (speed if field == "scalar" else 1.0)
            out.update(eigenvalues=vals, frequencies_hz=omega / (2 * math.pi), modes=modes, residual=res, balance=0.0,
                       field=field, u=modes[0].reshape(len(points), comps) if comps > 1 else modes[0])
            return out
        g = prob.get("gravity", [0.0] * d)
        body = np.zeros(comps * len(points))
        if not isinstance(g, list) or len(g) != d:
            P.fail(f"problem.gravity lists {d} numbers (acceleration)")
        for a in range(d):
            if g[a]:
                ones = np.zeros(comps * len(points))
                ones[a::d] = float(g[a])
                body += M @ ones
        trac, trac_total = _facet_load(points, facets, prob.get("traction"), comps, "traction")
        f = body + trac
        if prob.get("material", {}).get("model") == "viscoelastic":
            return out | viscoelastic(points, cells, prob, young, nu, rho, f, fixed, value, K)
        if prob.get("material", {}).get("model", "linear") != "linear":
            return out | hyperelastic(points, cells, prob, young, nu, f, fixed, value, Ksum)
        u, res = _reduce(K, f, fixed, value)
        reaction = K @ u - f
        # a support's force is K u - f at its fixed dofs: support forces + applied load = 0 on every axis
        react = np.array([reaction[fixed][(np.where(fixed)[0] % d) == a].sum() for a in range(d)])
        # springs pull back with -Ks u (K holds them, so a fixed node's K u - f is still its support's force)
        if Ksum is not None:
            pull = Ksum @ u
            react = react - np.array([pull[a::d].sum() for a in range(d)])
        applied = np.array([f[a::d].sum() for a in range(d)])
        scale = max(float(np.abs(f).sum()), float(np.abs(reaction[fixed]).sum()),
                    float(np.abs(pull).sum()) if Ksum is not None else 0.0, 1e-300)
        disp = u.reshape(len(points), d)
        strain = np.einsum("eij,ej->ei", B, disp[cells].reshape(len(cells), -1))
        stress = np.einsum("ekl,el->ek", D, strain)
        if d == 2:
            sx, sy, txy = stress.T
            vm = np.sqrt(sx ** 2 - sx * sy + sy ** 2 + 3 * txy ** 2)
        else:
            sx, sy, sz, tyz, txz, txy = stress.T
            vm = np.sqrt(0.5 * ((sx - sy) ** 2 + (sy - sz) ** 2 + (sz - sx) ** 2) + 3 * (tyz ** 2 + txz ** 2 + txy ** 2))
        out.update(u=disp, residual=res, balance=float(np.abs(react + applied).sum() / scale),
                   reaction=react.tolist(), applied=applied.tolist(), von_mises=vm,
                   max_displacement=float(np.linalg.norm(disp, axis=1).max()), max_von_mises=float(vm.max()),
                   strain_energy=float(0.5 * u @ (K @ u)))
        return out
    if kind == "plate":
        return out | plate(points, cells, facets, prob)
    if kind == "helmholtz":
        wn = float(prob.get("wavenumber", 0))
        if not wn > 0:
            P.fail("problem.wavenumber is above 0 (2 pi frequency / wave speed)")
        K, M, _ = scalar_matrices(points, cells, np.ones(len(cells)))
        A = (K - wn * wn * M).astype(complex)
        for j, rule in enumerate(prob.get("absorbing") or []):
            pick = select(points, facets, rule.get("where"), f"problem.absorbing[{j}]")
            A = A - 1j * wn * facet_mass(points, facets[pick], 1.0, len(points))
        src = expression(prob.get("source", 0.0), "problem.source")
        neu, _ = _facet_load(points, facets, prob.get("neumann"), 1, "neumann")
        f = (M @ src(points, 0.0) + neu).astype(complex)
        fixed, value = _dirichlet(points, facets, prob.get("dirichlet", []), 1)
        u, res = _reduce(A, f, fixed, value.astype(complex))
        out.update(u=np.abs(u), u_real=u.real, u_imag=u.imag, residual=res, balance=0.0, wavenumber=wn,
                   points_per_wavelength=float(2 * math.pi / wn / max(_edge_mean(points, cells), 1e-300)))
        return out
    P.fail("problem.kind is poisson, heat, elasticity, modes, helmholtz or plate")


def _factors(spec: Any) -> list[float]:
    """problem.load_steps: a count n (factors 1/n ... 1) or a list of load factors in order (a ramp, a hold, an
    unloading: a boundary schedule); each scales the tractions, gravity and the fixed values together."""
    if spec is None:
        spec = 10
    if isinstance(spec, (int, float)) and not isinstance(spec, bool):
        if not float(spec).is_integer() or not 1 <= spec <= 200:
            P.fail("problem.load_steps is a count 1 to 200 or a list of up to 200 load factors")
        return [(k + 1) / int(spec) for k in range(int(spec))]
    if (not isinstance(spec, list) or not 1 <= len(spec) <= 200
            or not all(isinstance(v, (int, float)) and math.isfinite(v) and abs(v) <= 100 for v in spec)):
        P.fail("problem.load_steps is a count 1 to 200 or a list of up to 200 load factors (each at most 100 in size)")
    return [float(v) for v in spec]


def neo_hookean(grads: np.ndarray, vol: np.ndarray, cells: np.ndarray, disp: np.ndarray, lam: np.ndarray,
                mu: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Compressible neo-Hookean on linear simplices (one F a cell): W = mu/2 (I1 - d) - mu ln J + lam/2 (ln J)^2,
    P = mu (F - F^-T) + lam ln J F^-T. Returns per cell the force on its nodes (n, m, d), the tangent (n, m d, m d),
    J, the energy density and the Cauchy stress."""
    d = grads.shape[2]
    F = np.eye(d) + np.einsum("eai,eaj->eij", disp[cells], grads)
    J = np.linalg.det(F)
    if not (J > 0).all():
        return None, None, J, None, None
    Fi = np.linalg.inv(F)
    FiT = np.transpose(Fi, (0, 2, 1))
    lnJ = np.log(J)
    Pk = mu[:, None, None] * (F - FiT) + (lam * lnJ)[:, None, None] * FiT
    force = vol[:, None, None] * np.einsum("eiJ,eaJ->eai", Pk, grads)
    eye = np.eye(d)
    A = (mu[:, None, None, None, None] * np.einsum("ik,JL->iJkL", eye, eye)[None]
         + (mu - lam * lnJ)[:, None, None, None, None] * np.einsum("eLi,eJk->eiJkL", Fi, Fi)
         + lam[:, None, None, None, None] * np.einsum("eJi,eLk->eiJkL", Fi, Fi))
    m = cells.shape[1]
    ke = vol[:, None, None, None, None] * np.einsum("eaJ,eiJkL,ebL->eaibk", grads, A, grads)
    ke = ke.reshape(len(cells), m * d, m * d)
    energy = mu / 2 * (np.einsum("eij,eij->e", F, F) - d) - mu * lnJ + lam / 2 * lnJ ** 2
    cauchy = np.einsum("eiJ,ekJ->eik", Pk, F) / J[:, None, None]
    return force, ke, J, energy, cauchy


def prony(material: Mapping[str, Any]) -> tuple[np.ndarray, np.ndarray]:
    """material.prony: [{weight, tau}], each a share of the instantaneous modulus that relaxes with time constant tau
    (seconds); the shares sum below 1 and what is left is the long-term modulus."""
    terms = material.get("prony")
    if not isinstance(terms, list) or not 1 <= len(terms) <= 12:
        P.fail("problem.material.prony lists 1 to 12 terms {weight, tau} for a viscoelastic material")
    try:
        g = np.array([float(t["weight"]) for t in terms])
        tau = np.array([float(t["tau"]) for t in terms])
    except (KeyError, TypeError, ValueError):
        P.fail("each problem.material.prony term is {weight: a share of the modulus, tau: seconds above 0}")
    if not ((g > 0).all() and g.sum() < 1 and (tau > 0).all()):
        P.fail("problem.material.prony weights are above 0 and sum below 1; each tau is above 0")
    return g, tau


def viscoelastic(points: np.ndarray, cells: np.ndarray, prob: Mapping[str, Any], young: np.ndarray, nu: np.ndarray,
                 rho: np.ndarray, f_full: np.ndarray, fixed: np.ndarray, value_full: np.ndarray, K: Any) -> dict[str, Any]:
    """material.model viscoelastic: small strain, a generalised Maxwell (Prony) relaxation on the whole elastic
    stiffness (young is the instantaneous modulus, poisson held), stepped through time. Each load step lasts
    problem.dt seconds at its load factor (load_steps: a ramp, a hold for creep, an unload for recovery). Each Prony
    term carries a stress per cell updated exactly for a strain that changes linearly over the step
    (h <- e^(-dt/tau) h + g (1 - e^(-dt/tau)) / (dt/tau) D (strain - previous strain)), so a held load creeps from the
    instantaneous to the long-term displacement (1 / (1 - sum of weights) times it) and a held strain relaxes."""
    g, tau = prony(prob["material"])
    dt = float(prob.get("dt", 0) or 0)
    if not dt > 0:
        P.fail("a viscoelastic problem gives problem.dt, the seconds each load step lasts")
    d = points.shape[1]
    K0, _, B, D, vol = elastic_matrices(points, cells, young, nu, rho, prob.get("plane", "strain"))
    x = dt / tau
    decay, gamma = np.exp(-x), (1 - np.exp(-x)) / x
    c = float(1 - g.sum() + (g * gamma).sum())
    Keff = K + (c - 1) * K0
    n_e = len(cells)
    dofs = (cells[:, :, None] * d + np.arange(d)).reshape(n_e, -1)
    h = np.zeros((len(g), n_e, D.shape[1]))
    eps_old = np.zeros((n_e, D.shape[1]))
    u = np.zeros(len(points) * d)
    history, res = [], 0.0
    for k, factor in enumerate(_factors(prob.get("load_steps"))):
        f = factor * f_full
        # the part of each term's stress that does not depend on this step's strain, as nodal forces
        carry = np.einsum("i,ief->ef", decay, h) - (g * gamma).sum() * np.einsum("ekl,el->ek", D, eps_old)
        fh = np.zeros_like(u)
        np.add.at(fh, dofs, vol[:, None] * np.einsum("eki,ek->ei", B, carry))
        u, r = _reduce(Keff, f - fh, fixed, factor * value_full)
        res = max(res, r)
        disp = u.reshape(-1, d)
        eps = np.einsum("eij,ej->ei", B, disp[cells].reshape(n_e, -1))
        deps = np.einsum("ekl,el->ek", D, eps - eps_old)
        h = decay[:, None, None] * h + (g * gamma)[:, None, None] * deps[None]
        eps_old = eps
        reaction = Keff @ u + fh - f
        history.append({"time": round((k + 1) * dt, 12), "factor": factor,
                        "max_displacement": float(np.linalg.norm(disp, axis=1).max()),
                        "reaction": [float(reaction[fixed][(np.where(fixed)[0] % d) == a].sum()) for a in range(d)]})
    stress = (1 - g.sum()) * np.einsum("ekl,el->ek", D, eps_old) + h.sum(axis=0)
    if d == 2:
        sx, sy, txy = stress.T
        vm = np.sqrt(sx ** 2 - sx * sy + sy ** 2 + 3 * txy ** 2)
    else:
        sx, sy, sz, tyz, txz, txy = stress.T
        vm = np.sqrt(0.5 * ((sx - sy) ** 2 + (sy - sz) ** 2 + (sz - sx) ** 2) + 3 * (tyz ** 2 + txz ** 2 + txy ** 2))
    react = np.array(history[-1]["reaction"])
    applied = np.array([f[a::d].sum() for a in range(d)])
    scale = max(float(np.abs(f).sum()), float(np.abs(react).sum()), 1e-300)
    disp = u.reshape(len(points), d)
    return {"u": disp, "residual": res, "balance": float(np.abs(react + applied).sum() / scale),
            "reaction": react.tolist(), "applied": applied.tolist(), "von_mises": vm, "model": "viscoelastic",
            "max_displacement": float(np.linalg.norm(disp, axis=1).max()), "max_von_mises": float(vm.max()),
            "long_term_ratio": float(1 / (1 - g.sum())), "load_history": history}


def hyperelastic(points: np.ndarray, cells: np.ndarray, prob: Mapping[str, Any], young: np.ndarray, nu: np.ndarray,
                 f_full: np.ndarray, fixed: np.ndarray, value_full: np.ndarray, Ksum: Any) -> dict[str, Any]:
    """material.model neo_hookean: large deformation, total Lagrangian, Newton's method at each load factor (plane
    strain in 2D). Springs stay linear."""
    if prob["material"].get("model") != "neo_hookean":
        P.fail("problem.material.model is linear, viscoelastic or neo_hookean")
    d = points.shape[1]
    if d == 2 and prob.get("plane", "strain") != "strain":
        P.fail("a neo_hookean problem in 2D is plane strain")
    vol, grads = geometry(points, cells)
    vol = np.abs(vol)
    lam = young * nu / ((1 + nu) * (1 - 2 * nu))
    mu = young / (2 * (1 + nu))
    n_e, m = cells.shape
    dofs = (cells[:, :, None] * d + np.arange(d)).reshape(n_e, -1)
    rows = np.repeat(dofs[:, :, None], m * d, axis=2)
    cols = np.repeat(dofs[:, None, :], m * d, axis=1)
    n = len(points) * d
    free = ~fixed
    u = np.zeros(n)
    history, res, iters_max, peak = [], 0.0, 0, float(np.linalg.norm(f_full[free]))
    for factor in _factors(prob.get("load_steps")):
        u[fixed] = factor * value_full[fixed]
        f = factor * f_full
        for it in range(1, 41):
            force, ke, J, _, _ = neo_hookean(grads, vol, cells, u.reshape(-1, d), lam, mu)
            if force is None:
                P.fail(f"an element inverted (J at most 0) at load factor {factor:g}: use more load_steps",
                       "UNSTABLE")
            fint = np.zeros(n)
            np.add.at(fint, dofs.ravel(), force.reshape(-1))
            Kt = _coo(rows, cols, ke, n)
            if Ksum is not None:
                fint, Kt = fint + Ksum @ u, Kt + Ksum
            r = f - fint
            # relative to the largest force seen on this path, so a factor of zero (unloaded) converges too
            peak = max(peak, float(np.linalg.norm(f[free])), float(np.linalg.norm(fint)))
            norm = float(np.linalg.norm(r[free]) / max(peak, 1e-300))
            if norm <= 1e-11 or not free.any():
                break
            du = np.zeros(n)
            du[free] = solve_linear(Kt[free][:, free], r[free])
            step = 1.0
            # halve the step while it would invert an element
            while step > 1e-3 and neo_hookean(grads, vol, cells, (u + step * du).reshape(-1, d), lam, mu)[0] is None:
                step /= 2
            u += step * du
        else:
            P.fail(f"Newton's method did not converge at load factor {factor:g} in 40 iterations: use more "
                   "load_steps", "UNSTABLE")
        res, iters_max = max(res, norm), max(iters_max, it)
        reaction_now = (fint - f)
        history.append({"factor": factor, "iterations": it, "max_displacement":
                        float(np.linalg.norm(u.reshape(-1, d), axis=1).max()),
                        "reaction": [float(reaction_now[fixed][(np.where(fixed)[0] % d) == a].sum()) for a in range(d)]})
    force, _, J, energy, cauchy = neo_hookean(grads, vol, cells, u.reshape(-1, d), lam, mu)
    react = np.array(history[-1]["reaction"])
    if Ksum is not None:
        pull = Ksum @ u
        react = react - np.array([pull[a::d].sum() for a in range(d)])
    applied = np.array([f[a::d].sum() for a in range(d)])
    scale = max(float(np.abs(f).sum()), float(np.abs(react).sum()), 1e-300)
    if d == 2:
        # plane strain: sigma_zz = lam ln J / J
        szz = lam * np.log(J) / J
        sx, sy, txy = cauchy[:, 0, 0], cauchy[:, 1, 1], cauchy[:, 0, 1]
        vm = np.sqrt(0.5 * ((sx - sy) ** 2 + (sy - szz) ** 2 + (szz - sx) ** 2) + 3 * txy ** 2)
    else:
        c = cauchy
        vm = np.sqrt(0.5 * ((c[:, 0, 0] - c[:, 1, 1]) ** 2 + (c[:, 1, 1] - c[:, 2, 2]) ** 2 + (c[:, 2, 2] - c[:, 0, 0]) ** 2)
                     + 3 * (c[:, 1, 2] ** 2 + c[:, 0, 2] ** 2 + c[:, 0, 1] ** 2))
    disp = u.reshape(len(points), d)
    return {"u": disp, "residual": res, "balance": float(np.abs(react + applied).sum() / scale),
            "reaction": react.tolist(), "applied": applied.tolist(), "von_mises": vm, "model": "neo_hookean",
            "max_displacement": float(np.linalg.norm(disp, axis=1).max()), "max_von_mises": float(vm.max()),
            "strain_energy": float((vol * energy).sum()), "min_jacobian": float(J.min()),
            "newton_iterations_max": iters_max, "load_history": history}


def plate(points: np.ndarray, cells: np.ndarray, facets: np.ndarray, prob: Mapping[str, Any]) -> dict[str, Any]:
    """Kirchhoff plate bending on a 2D mid-surface mesh, in the Ciarlet-Raviart mixed form with linear elements:
    unknowns w (deflection) and s = laplacian of w; M s + K w = 0 for every s left free, K s = -M q / D inside.
    Every boundary facet is supported: clamped (w = 0, slope 0 comes naturally) or simple (w = 0 and s = 0,
    exact on straight edges). Free edges are refused: this form cannot hold their conditions."""
    import scipy.sparse as sp  # noqa: PLC0415
    import scipy.sparse.linalg as spla  # noqa: PLC0415

    if points.shape[1] != 2:
        P.fail("a plate problem needs a 2D mesh of its mid-surface")
    mat = prob.get("material", {})
    young, nu, thick = float(mat.get("young", 0)), float(mat.get("poisson", 0.3)), float(prob.get("thickness", 0))
    if not young > 0 or not thick > 0 or not -1 < nu < 0.5:
        P.fail("a plate problem has thickness above 0 and material {young above 0, poisson between -1 and 0.5}")
    rigidity = young * thick ** 3 / (12 * (1 - nu * nu))
    n = len(points)
    simple_at, covered = np.zeros(n, bool), np.zeros(len(facets), bool)
    clamped_at = np.zeros(n, bool)
    for j, rule in enumerate(prob.get("supports") or []):
        pick = select(points, facets, rule.get("where"), f"problem.supports[{j}]")
        kind = rule.get("type", "clamped")
        if kind not in ("clamped", "simple"):
            P.fail(f"problem.supports[{j}].type is clamped or simple")
        covered |= pick
        (clamped_at if kind == "clamped" else simple_at)[facets[pick].ravel()] = True
    if not covered.all():
        P.fail(f"{int((~covered).sum())} boundary facets have no support: every plate edge is clamped or simple "
               "(free edges are not held by this plate form)", "UNSUPPORTED")
    boundary = np.zeros(n, bool)
    boundary[facets.ravel()] = True
    # a corner shared with a clamped edge keeps its slope condition, so s is held at 0 only on simple nodes alone
    s_fixed = simple_at & ~clamped_at
    K, M, _ = scalar_matrices(points, cells, np.ones(len(cells)))
    q = expression(prob.get("load", 0.0), "problem.load")(points)
    s_free, w_free = np.where(~s_fixed)[0], np.where(~boundary)[0]
    A = sp.bmat([[M[s_free][:, s_free], K[s_free][:, w_free]], [K[w_free][:, s_free], None]], format="csc")
    rhs = np.concatenate([np.zeros(len(s_free)), -(M @ q)[w_free] / rigidity])
    x = spla.spsolve(A, rhs)
    res = float(np.linalg.norm(A @ x - rhs) / max(np.linalg.norm(rhs), 1e-300))
    s, w = np.zeros(n), np.zeros(n)
    s[s_free], w[w_free] = x[:len(s_free)], x[len(s_free):]
    tip = int(np.argmax(np.abs(w)))
    return {"u": w, "laplacian": s, "residual": res, "balance": 0.0, "rigidity": rigidity,
            "max_deflection": float(w[tip]), "max_deflection_at": points[tip].tolist(),
            "moment_sum_max": float(np.abs(rigidity * (1 + nu) * s).max()),
            "total_load": float((M @ q).sum())}


def _edge_mean(points: np.ndarray, cells: np.ndarray) -> float:
    return float(np.linalg.norm(points[cells[:, 1]] - points[cells[:, 0]], axis=1).mean())


def fem_report(sol: Mapping[str, Any], tolerance: float, inputs: Mapping[str, str]) -> dict[str, Any]:
    u = np.asarray(sol["u"])
    finite = bool(np.isfinite(u).all())
    res, bal = float(sol["residual"]), float(sol.get("balance", 0.0))
    checks = [rr.check("finite", "blocker", "pass" if finite else "fail", finite, True, tool=TOOL_FEM),
              rr.check("residual", "blocker", "pass" if res <= tolerance else "fail", float(f"{res:.4g}"), tolerance,
                       tool=TOOL_FEM)]
    if sol["kind"] in ("poisson", "heat", "elasticity") and "transient" not in str(sol.get("balance_note", "")):
        checks.append(rr.check("balance", "blocker", "pass" if bal <= 1e-6 else "fail", float(f"{bal:.4g}"), 1e-6,
                               tool=TOOL_FEM))
    if sol["kind"] == "helmholtz":
        ppw = float(sol["points_per_wavelength"])
        checks.append(rr.check("points_per_wavelength", "warning", "pass" if ppw >= 10 else "fail", round(ppw, 3), 10,
                               tool=TOOL_FEM))
    extra = {k: (v.tolist() if isinstance(v, np.ndarray) and v.size <= 64 else v) for k, v in sol.items()
             if not isinstance(v, np.ndarray) or v.size <= 64}
    out = rr.metrics_doc("fem.solve", inputs=inputs, thresholds={"tolerance": tolerance, "balance": 1e-6},
                         checks=checks, code_digest=code_digest(),
                         quality={"residual": 1.0 if res <= tolerance * 1e-3 else max(0.0, 1 - res / tolerance)},
                         extra={"solution": extra})
    problems = rr.metrics_problems(out)
    if problems:
        raise P.PhysicsFailure(f"the report breaks its rules: {problems[0]}")
    return out


def verb_solve(spec: Mapping[str, Any]) -> dict[str, Any]:
    params = spec["params"]
    tolerance = float(params.get("tolerance", 1e-8))
    mesh_path, prob_path = Path(params["mesh"]), Path(params["problem"])
    points, cells, facets = load_mesh(mesh_path)
    try:
        prob = json.loads(prob_path.read_text())
    except ValueError as e:
        P.fail(f"params.problem is not JSON: {str(e)[:200]}")
    if not isinstance(prob, dict):
        P.fail("params.problem is a JSON object with kind")
    sol = solve_problem(points, cells, facets, prob)
    out = fem_report(sol, tolerance, {mesh_path.name: P._sha(mesh_path), prob_path.name: P._sha(prob_path)})
    P.OUT.mkdir(exist_ok=True)
    arrays = {k: v for k, v in sol.items() if isinstance(v, np.ndarray)}
    np.savez_compressed(P.OUT / "solution.npz", points=points, cells=cells, **arrays)
    u = np.asarray(sol["u"])
    point_data = {"u": u}
    if "u_real" in sol:
        point_data["u_real"] = sol["u_real"]
    cell_data = {"von_mises": sol["von_mises"]} if "von_mises" in sol else None
    write_vtu(P.OUT / "solution.vtu", points, cells, point_data, cell_data)
    shown = np.linalg.norm(u, axis=1) if u.ndim == 2 else u
    label = {"elasticity": "displacement magnitude", "modes": "first mode", "helmholtz": "|u|",
             "plate": "deflection"}.get(sol["kind"], "u")
    out["solution"]["picture_range"] = field_png(P.OUT / "field.png", raster(points, cells, shown), label)
    (P.OUT / "probes.json").write_text(json.dumps(_probe(points, cells, u, prob.get("probes")), indent=1) + "\n")
    (P.OUT / "metrics.json").write_text(json.dumps(out, sort_keys=True, indent=1, default=float) + "\n")
    return out


def flex_xml(points: np.ndarray, cells: np.ndarray, p: Mapping[str, Any], mass: float, pinned: np.ndarray) -> str:
    """One MuJoCo model: the mesh as a flexcomp of type direct (3D tetrahedra or a 2D sheet in the z = 0 plane at
    pos), linear elasticity, pinned nodes, over a floor unless floor is false."""
    pts3 = points if points.shape[1] == 3 else np.c_[points, np.zeros(len(points))]
    name = p.get("name", "soft")
    dim = cells.shape[1] - 1
    el = p["elastic"]
    thick = f' thickness="{el["thickness"]!r}"' if dim == 2 else ""
    pin = ([f'      <pin id="{" ".join(str(int(i)) for i in np.where(pinned)[0])}"/>'] if pinned.any() else [])
    floor = ['    <geom name="floor" type="plane" size="0 0 0.05"/>'] if p.get("floor", True) else []
    body = [f'    <flexcomp name="{name}" type="direct" dim="{dim}" pos="{" ".join(repr(float(v)) for v in p["pos"])}" '
            f'mass="{mass!r}" radius="{p["radius"]!r}"',
            f'              point="{" ".join(f"{v:.6g}" for v in pts3.ravel())}"',
            f'              element="{" ".join(str(int(i)) for i in cells.ravel())}">',
            '      <contact condim="3" selfcollide="none"/>', '      <edge equality="false"/>',
            f'      <elasticity young="{el["young"]!r}" poisson="{el["poisson"]!r}" damping="{el["damping"]!r}"{thick}/>',
            *pin, "    </flexcomp>"]
    return "\n".join(['<mujoco model="flex">', '  <option timestep="0.001"/>', "  <worldbody>",
                      '    <light pos="0 0 3" dir="0 0 -1"/>', *floor, *body, "  </worldbody>", "</mujoco>"]) + "\n"


def verb_flex(spec: Mapping[str, Any]) -> dict[str, Any]:
    """mesh.volume's mesh as a MuJoCo deformable body (flexcomp) to drop into a scene beside rigid task objects."""
    params = spec["params"]
    mesh_path = Path(params["mesh"])
    points, cells, _ = load_mesh(mesh_path)
    young, nu = float(params.get("young", 0)), float(params.get("poisson", 0.3))
    damping, density = float(params.get("damping", 0.0)), float(params.get("density", 1000.0))
    if not young > 0 or not -1 < nu < 0.5 or damping < 0 or not density > 0:
        P.fail("params young and density are above 0, poisson between -1 and 0.5, damping at least 0")
    dim = points.shape[1]
    thickness = float(params.get("thickness", 0.0))
    if dim == 2 and not thickness > 0:
        P.fail("a 2D mesh becomes a sheet: params.thickness (metres) is above 0")
    det, _ = geometry(points, cells)
    measure = float(np.abs(det).sum())
    mass = density * measure * (thickness if dim == 2 else 1.0)
    pinned = np.zeros(len(points), bool)
    box = params.get("pin")
    if box is not None:
        lo_hi = np.asarray(box, float)
        if lo_hi.size != 2 * dim:
            P.fail(f"params.pin is a box of the nodes to hold: {dim} minimum then {dim} maximum coordinates")
        lo_hi = lo_hi.reshape(2, dim)
        pinned = ((points >= lo_hi[0] - 1e-9) & (points <= lo_hi[1] + 1e-9)).all(axis=1)
    edge = _edge_mean(points, cells)
    pos = params.get("pos", [0, 0, 0])
    if not isinstance(pos, list) or len(pos) != 3:
        P.fail("params.pos is [x, y, z]")
    setup = {"name": params.get("name", "soft"), "pos": pos, "floor": params.get("floor", True),
             "radius": float(params.get("radius", 0.1 * edge)),
             "elastic": {"young": young, "poisson": nu, "damping": damping, "thickness": thickness}}
    finite = bool(np.isfinite(points).all())
    inverted = int((det <= 0).sum())
    facts = {"dim": dim, "nodes": len(points), "elements": len(cells), "measure": measure, "mass": mass,
             "pinned": int(pinned.sum()), "edge_mean": edge, "radius": setup["radius"], "young": young,
             "poisson": nu, "damping": damping, "density": density, "thickness": thickness if dim == 2 else None}
    checks = [rr.check("finite", "blocker", "pass" if finite else "fail", finite, True, tool=TOOL_FEM),
              rr.check("inverted", "blocker", "pass" if inverted == 0 else "fail", inverted, 0, tool=TOOL_FEM),
              rr.check("mass", "blocker", "pass" if mass > 0 else "fail", mass, 0, tool=TOOL_FEM),
              rr.check("pinned", "warning", "pass" if box is None or pinned.any() else "fail", int(pinned.sum()),
                       ">= 1 when pin is given", tool=TOOL_FEM)]
    out = rr.metrics_doc("mesh.flex", inputs={mesh_path.name: P._sha(mesh_path)}, checks=checks,
                         code_digest=code_digest(), thresholds={}, extra={"flex": facts})
    P.OUT.mkdir(exist_ok=True)
    (P.OUT / "flex.xml").write_text(flex_xml(points, cells, setup, mass, pinned))
    try:
        import mujoco  # noqa: PLC0415 - where the image carries it, the model is compiled and judged
    except ImportError:
        mujoco = None
    if mujoco is not None:
        try:
            model = mujoco.MjModel.from_xml_path(str(P.OUT / "flex.xml"))
            compiled, reason = {"flexes": int(model.nflex), "mujoco": mujoco.__version__}, ""
        except Exception as error:  # noqa: BLE001 - the compiler's message is the check's reason
            compiled, reason = None, str(error)[:300]
        out["checks"].append(rr.check("compiled", "blocker", "pass" if compiled else "fail", compiled or reason, True,
                                      tool=TOOL_FEM))
        out = rr.metrics_doc("mesh.flex", inputs={mesh_path.name: P._sha(mesh_path)}, checks=out["checks"],
                             code_digest=code_digest(), thresholds={}, extra={"flex": {**facts, "compiled": compiled}})
    (P.OUT / "metrics.json").write_text(json.dumps(out, sort_keys=True, indent=1) + "\n")
    return out


VERBS = {"mesh": verb_mesh, "solve": verb_solve, "flex": verb_flex}


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] not in VERBS:
        print("usage: fem.py mesh|solve|flex <spec json>", file=sys.stderr)
        return 2
    spec = json.loads(argv[1])
    return P.run_verb(lambda: VERBS[argv[0]](spec))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
