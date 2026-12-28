"""``mesh.from_cad``: a STEP part filled with tetrahedra by Gmsh, in metres, its CAD faces kept by number.

Gmsh (GPL-2.0-or-later) runs as its own program: this file writes a ``.geo`` script and reads the ``.msh`` text Gmsh
writes back; nothing here imports it. Gmsh 5 is declared AGPL-3.0-or-later, so the pin stays on the 4.x line.

``cad_mesh.py mesh <spec json>`` writes ``out/mesh.npz``:

- ``points``, ``cells``: the corner nodes and linear tetrahedra, which ``fem.solve`` and ``mesh.flex`` read.
- ``points_2``, ``cells_2``, ``facets_2``: what ``fea.solve`` reads: every node (corners first), the 10-node tetrahedra
  (4-node at order 1; mid nodes on edges 01, 12, 02, 03, 13, 23) and the boundary triangles, turned outwards.
- ``facet_face``, ``facet_cell``, ``facet_side``: each boundary triangle's CAD face number, its tetrahedron and which of
  that tetrahedron's four sides it is (``SIDES``); ``cell_solid``: each tetrahedron's solid number.

``out/faces.json`` lists each CAD face's kind (plane, cylinder with its axis, radius and whether it is a hole, or other),
centre, area and normal, and ``out/faces.png`` draws the numbers on the part, so a load or a fixing can name a face.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fem  # noqa: E402

P, rr = fem.P, fem.rr
TOOL = "gmsh"
FACES_SCHEMA = "mesh.faces/1"
UNITS = {"mm": "M", "as_is": ""}
#: A tetrahedron's sides as corner triples facing outwards, in CalculiX's order S1 to S4.
SIDES = np.array([[0, 2, 1], [0, 1, 3], [1, 2, 3], [0, 3, 2]])
#: The mid nodes of ``cells_2`` by edge (VTK's and CalculiX's order), and Gmsh's tet10 columns put into it.
EDGES = ((0, 1), (1, 2), (0, 2), (0, 3), (1, 3), (2, 3))
FROM_GMSH = [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]
#: Four-point rule over a tetrahedron (exact to degree 2) and six-point rule over a triangle (degree 4).
_A, _B = 0.5854101966249685, 0.1381966011250105
TET_POINTS = np.full((4, 4), _B) + np.eye(4) * (_A - _B)
_P, _Q = 0.445948490915965, 0.091576213509771
TRI_POINTS = np.array([[1 - 2 * _P, _P, _P], [_P, 1 - 2 * _P, _P], [_P, _P, 1 - 2 * _P],
                       [1 - 2 * _Q, _Q, _Q], [_Q, 1 - 2 * _Q, _Q], [_Q, _Q, 1 - 2 * _Q]])
TRI_WEIGHTS = np.array([0.223381589678011] * 3 + [0.109951743655322] * 3)
VIEWS = {"iso": (1.0, -1.3, 0.8), "back": (-1.0, 1.3, 0.8), "below": (1.0, -1.3, -0.8), "front": (0.0, -1.0, 0.0),
         "side": (1.0, 0.0, 0.0), "top": (0.0, 0.0, 1.0)}


def code_digest() -> str:
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


# -- shape functions -----------------------------------------------------------------------------------------------------
def shapes(bary: np.ndarray, edges: Sequence[tuple[int, int]], quadratic: bool) -> tuple[np.ndarray, np.ndarray]:
    """Values and barycentric derivatives of a simplex's shape functions at ``bary`` (points x corners)."""
    n, corners = bary.shape
    if not quadratic:
        return bary.copy(), np.repeat(np.eye(corners)[None], n, axis=0)
    value = np.hstack([bary * (2 * bary - 1), *[4 * bary[:, [a]] * bary[:, [b]] for a, b in edges]])
    slope = np.zeros((n, corners + len(edges), corners))
    for c in range(corners):
        slope[:, c, c] = 4 * bary[:, c] - 1
    for e, (a, b) in enumerate(edges):
        slope[:, corners + e, a], slope[:, corners + e, b] = 4 * bary[:, b], 4 * bary[:, a]
    return value, slope


def tet_volumes(points: np.ndarray, cells: np.ndarray, at: np.ndarray = TET_POINTS) -> tuple[np.ndarray, np.ndarray]:
    """Each tetrahedron's Jacobian determinant over 6 at ``at`` (cells x points), and the shape values there."""
    value, slope = shapes(at, EDGES, cells.shape[1] == 10)
    out = np.empty((len(cells), len(at)))
    for q in range(len(at)):
        d = slope[q][:, 1:] - slope[q][:, :1]
        out[:, q] = np.linalg.det(np.einsum("cni,nj->cij", points[cells], d)) / 6
    return out, value


def facet_loads(points: np.ndarray, facets: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """For each boundary triangle, the integral of each of its shape functions over the area (facets x nodes) and the
    same times the outward unit normal (facets x nodes x 3): what spreads a force or a pressure onto its nodes."""
    value, slope = shapes(TRI_POINTS, ((0, 1), (1, 2), (0, 2)), facets.shape[1] == 6)
    area, push = np.zeros(facets.shape), np.zeros((*facets.shape, 3))
    for q, weight in enumerate(TRI_WEIGHTS):
        d = slope[q][:, 1:] - slope[q][:, :1]
        tangent = np.einsum("fni,nj->fij", points[facets], d)
        normal = np.cross(tangent[:, :, 0], tangent[:, :, 1]) / 2 * weight
        area += np.linalg.norm(normal, axis=1)[:, None] * value[q]
        push += normal[:, None, :] * value[q][None, :, None]
    return area, push


def boundary(cells: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The boundary triangles (3 or 6 nodes, outward), each with its tetrahedron and side."""
    corners = cells[:, SIDES].reshape(-1, 3)
    key = np.sort(corners, axis=1)
    _, first, count = np.unique(key, axis=0, return_index=True, return_counts=True)
    pick = np.sort(first[count == 1])
    cell, side = pick // 4, pick % 4
    if cells.shape[1] == 4:
        return corners[pick], cell, side
    mid = {e: 4 + n for n, e in enumerate(EDGES)}
    columns = np.array([[*s, *(mid[tuple(sorted((s[a], s[b])))] for a, b in ((0, 1), (1, 2), (0, 2)))]
                        for s in SIDES.tolist()])
    return np.take_along_axis(cells[cell], columns[side], axis=1), cell, side


# -- Gmsh ----------------------------------------------------------------------------------------------------------------
def geo_script(step: Path, facts: Path, params: Mapping[str, Any]) -> str:
    size = float(params["size"])
    order, around = int(params.get("order", 2)), int(params.get("around", 16))
    refine = np.asarray(params.get("refine", []), float)
    if len(refine) % 5:
        P.fail("params.refine is five numbers a ball: x, y, z, radius and the element size inside it, in metres")
    lines = ['SetFactory("OpenCASCADE");', "General.Terminal = 1;"]
    unit = UNITS[params.get("unit", "mm")]
    if unit:
        lines.append(f'Geometry.OCCTargetUnit = "{unit}";')   # Gmsh reads the unit the STEP file declares
    lines += [f'Merge "{step}";', 'v() = Volume "*";',
              f'Printf("solids %g", #v()) > "{facts}";']
    if params.get("glue", True):
        lines += ["If (#v() > 1)", "  BooleanFragments{ Volume{v()}; Delete; }{}", '  v() = Volume "*";', "EndIf"]
    for kind, name in (("Volume", "v"), ("Surface", "s")):
        if name == "s":
            lines.append('s() = Surface "*";')
        lines += [f"For i In {{0:#{name}()-1}}", f"  m = Mass {kind}{{{name}(i)}};",
                  f'  Printf("{kind.lower()} %g %.12g", {name}(i), m) >> "{facts}";', "EndFor"]
    lines += [f"Mesh.MeshSizeMax = {size!r};", f"Mesh.MeshSizeMin = {float(params.get('size_min', size / 20))!r};",
              f"Mesh.MeshSizeFromCurvature = {around};", "Mesh.MeshSizeFromPoints = 0;",
              "Mesh.Optimize = 1;", "Mesh.OptimizeNetgen = 1;", f"Mesh.ElementOrder = {order};",
              "Mesh.HighOrderOptimize = 1;", "Mesh.SaveAll = 1;", "Mesh.MshFileVersion = 2.2;", "Mesh.Binary = 0;"]
    balls = refine.reshape(-1, 5)
    for n, (x, y, z, radius, inside) in enumerate(balls.tolist(), 1):
        if radius <= 0 or inside <= 0:
            P.fail("params.refine: a ball's radius and element size are above 0")
        lines += [f"Field[{n}] = Ball;", f"Field[{n}].XCenter = {x!r};", f"Field[{n}].YCenter = {y!r};",
                  f"Field[{n}].ZCenter = {z!r};", f"Field[{n}].Radius = {radius!r};",
                  f"Field[{n}].Thickness = {radius!r};", f"Field[{n}].VIn = {inside!r};", f"Field[{n}].VOut = {size!r};"]
        lines.append(f"Mesh.MeshSizeMin = {min(inside, float(params.get('size_min', size / 20)))!r};")
    if len(balls):
        n = len(balls) + 1
        lines += [f"Field[{n}] = Min;", f"Field[{n}].FieldsList = {{{', '.join(map(str, range(1, n)))}}};",
                  f"Background Field = {n};"]
    return "\n".join(lines) + "\n"


def run_gmsh(program: str, step: Path, params: Mapping[str, Any]) -> tuple[str, dict[str, Any], str]:
    """The ``.msh`` text, the CAD's own solids, volumes and areas, and Gmsh's version."""
    env = {**os.environ, "HOME": tempfile.gettempdir()}
    try:
        version = subprocess.run([program, "--version"], capture_output=True, text=True, timeout=60, env=env)
    except OSError as error:
        P.fail(f"Gmsh does not start: {error}")
    with tempfile.TemporaryDirectory(prefix="gmsh-") as folder:
        work = Path(folder)
        (work / "part.step").write_bytes(step.read_bytes())
        script, mesh, facts = work / "part.geo", work / "part.msh", work / "facts.txt"
        script.write_text(geo_script(work / "part.step", facts, params))
        done = subprocess.run([program, str(script), "-3", "-nt", str(os.cpu_count() or 1), "-o", str(mesh)],
                              capture_output=True, text=True, check=False, env=env)
        log = done.stdout + done.stderr
        print(log[-6000:], file=sys.stderr)
        errors = [line for line in log.splitlines() if line.startswith("Error")]
        rows = [line.split() for line in facts.read_text().splitlines()] if facts.is_file() else []
        cad = {"solids": int(float(rows[0][1])) if rows else 0,
               **{kind: {int(float(r[1])): float(r[2]) for r in rows if r[0] == kind} for kind in ("volume", "surface")}}
        if not cad["solids"]:
            P.fail("params.part holds no solid that Gmsh can read: check it with cad.build's facts.json (solids, valid)",
                   "NO_SOLID")
        if done.returncode or errors or not mesh.is_file():
            P.fail("Gmsh could not mesh the part: " + (errors[0] if errors else f"exit {done.returncode}")[:200]
                   + ". Try a smaller size, or remove slivers and tiny edges from the CAD", "MESH_FAILED")
        return mesh.read_text(), cad, (version.stdout + version.stderr).strip().splitlines()[-1]


def read_msh(text: str) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Points, tetrahedra, each one's solid, boundary triangles' corners and each one's CAD face, from MSH 2.2 text."""
    lines = text.splitlines()
    at = lines.index("$Nodes")
    count = int(lines[at + 1])
    table = np.array(" ".join(lines[at + 2:at + 2 + count]).split(), float).reshape(-1, 4)
    ids = table[:, 0].astype(np.int64)
    lookup = np.full(ids.max() + 1, -1, np.int64)
    lookup[ids] = np.arange(count)
    at = lines.index("$Elements")
    rows: dict[str, list[list[str]]] = {}
    for line in lines[at + 2:at + 2 + int(lines[at + 1])]:
        row = line.split()
        rows.setdefault(row[1], []).append(row)

    def of(kinds: Sequence[str]) -> tuple[np.ndarray, np.ndarray]:
        for kind in kinds:
            if kind in rows:
                a = np.array(rows[kind], np.int64)
                return lookup[a[:, 3 + a[0, 2]:]], a[:, 4]
        P.fail("Gmsh wrote no tetrahedra: lower params.size", "MESH_FAILED")
    cells, solid = of(("11", "4"))
    tris, face = of(("9", "2"))
    if cells.shape[1] == 10:
        cells = cells[:, FROM_GMSH]
    return table[:, 1:], cells, solid, tris[:, :3], face


def corners_first(points: np.ndarray, cells: np.ndarray, tris: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, int]:
    """Nodes renumbered so the corners come first and unused ones go; also how many corners there are."""
    corner = np.unique(cells[:, :4])
    mid = np.setdiff1d(np.unique(cells), corner)
    order = np.concatenate([corner, mid])
    lookup = np.full(len(points), -1, np.int64)
    lookup[order] = np.arange(len(order))
    return points[order], lookup[cells], lookup[tris], len(corner)


# -- facts ---------------------------------------------------------------------------------------------------------------
def dihedral_min(points: np.ndarray, cells: np.ndarray) -> np.ndarray:
    """Each tetrahedron's smallest dihedral angle in degrees, over its corners."""
    p = points[cells[:, :4]]
    normals = np.stack([np.cross(p[:, s[1]] - p[:, s[0]], p[:, s[2]] - p[:, s[0]]) for s in SIDES.tolist()], axis=1)
    normals /= np.maximum(np.linalg.norm(normals, axis=2, keepdims=True), 1e-300)
    pairs = [(a, b) for a in range(4) for b in range(a + 1, 4)]
    cosines = np.stack([-(normals[:, a] * normals[:, b]).sum(1) for a, b in pairs], axis=1)
    return np.degrees(np.arccos(np.clip(cosines, -1, 1))).min(axis=1)


def face_row(points: np.ndarray, facets: np.ndarray, number: int) -> dict[str, Any]:
    """One CAD face read from its triangles: a plane, a cylinder (a hole when its wall faces the axis and turns past 170 degrees),
    or other."""
    area, push = facet_loads(points, facets)
    whole, total = float(area.sum()), push.sum(axis=(0, 1))
    centre = np.einsum("fn,fni->i", area, points[facets]) / whole
    p = points[facets[:, :3]]
    normal = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-300)
    row: dict[str, Any] = {"face": number, "kind": "other", "area_m2": whole, "centre_m": centre.tolist(),
                           "min_m": points[facets].min(axis=(0, 1)).tolist(), "max_m": points[facets].max(axis=(0, 1)).tolist()}
    if np.linalg.norm(total) > whole * (1 - 1e-6):
        return {**row, "kind": "plane", "normal": (total / np.linalg.norm(total)).tolist()}
    _, spread, axes = np.linalg.svd(normal, full_matrices=False)
    if spread[-1] > 0.3 * spread[0]:
        return row   # a triangle's own normal tilts off a cylinder's, so this only sorts out balls and the like
    from scipy.optimize import least_squares  # noqa: PLC0415

    nodes = points[np.unique(facets)]
    middle, reach = nodes.mean(axis=0), float(np.ptp(nodes, axis=0).max())
    u, w, start = axes[0], np.cross(axes[-1], axes[0]), axes[-1]

    def apart(x: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        axis = start + x[0] * u + x[1] * w
        axis = axis / np.linalg.norm(axis)
        foot = middle + reach * (x[2] * u + x[3] * w)
        off = nodes - foot
        return np.linalg.norm(off - (off @ axis)[:, None] * axis, axis=1), axis, foot

    flat = (nodes - middle) @ np.stack([u, w], axis=1)
    (ca, cb, c), *_ = np.linalg.lstsq(np.column_stack([2 * flat, np.ones(len(flat))]), (flat ** 2).sum(axis=1), rcond=None)
    guess = math.sqrt(max(c + ca * ca + cb * cb, 0.0))
    fit = least_squares(lambda x: (apart(x)[0] - x[4] * reach) / reach, [0, 0, ca / reach, cb / reach, guess / reach],
                        xtol=1e-14, ftol=1e-14, gtol=1e-14)
    gap, axis, foot = apart(fit.x)
    radius = float(fit.x[4] * reach)
    if not 0 < radius < 1e3 * reach or np.abs(gap - radius).max() > 2e-3 * radius:
        return row
    axis = axis * (1.0 if axis[np.argmax(np.abs(axis))] > 0 else -1.0)
    on_axis = foot + ((centre - foot) @ axis) * axis
    out = p.mean(axis=1) - on_axis
    outwards = float(((out - (out @ axis)[:, None] * axis) * normal).sum(axis=1).mean())
    side = np.linalg.svd(axis[None])[2][1:]   # two directions square to the axis: the turn the face makes round it
    turn = np.sort(np.arctan2(*((nodes - on_axis) @ side.T).T))
    sweep = 360.0 - math.degrees(max(np.diff(turn).max(initial=0.0), turn[0] + 2 * math.pi - turn[-1]))
    # a CAD program may cut a hole's wall in two halves; a fillet is hollow too, but turns through far less
    return {**row, "kind": "cylinder", "radius_m": radius, "axis": axis.tolist(), "axis_point_m": on_axis.tolist(),
            "sweep_deg": sweep, "hole": outwards < 0 and sweep > 170}


# -- the picture ---------------------------------------------------------------------------------------------------------
def camera(points: np.ndarray, view: str, size: tuple[int, int]) -> tuple[np.ndarray, np.ndarray]:
    """Every point in pixels with its depth (smaller is nearer), an orthographic view fitted to ``size``; and the
    pixels per metre, as a one-item array."""
    back = np.asarray(VIEWS[view], float)
    back /= np.linalg.norm(back)
    right = np.cross([0.0, 1.0, 0.0] if view == "top" else [0.0, 0.0, 1.0], back)
    right /= np.linalg.norm(right)
    flat = np.stack([points @ right, -(points @ np.cross(back, right)), -(points @ back)], axis=1)
    low, high = flat[:, :2].min(axis=0), flat[:, :2].max(axis=0)
    scale = 0.86 * float(np.min(np.asarray(size) / np.maximum(high - low, 1e-12)))
    flat[:, :2] = (flat[:, :2] - (low + high) / 2) * scale + np.asarray(size) / 2
    flat[:, 2] *= scale
    return flat, np.array([scale])


def rasterise(flat: np.ndarray, triangles: np.ndarray, size: tuple[int, int]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Which triangle each pixel shows (-1 for none), its barycentric place there, and its depth."""
    wide, high = size
    shown = np.full((high, wide), -1, np.int64)
    depth = np.full((high, wide), np.inf)
    place = np.zeros((high, wide, 3))
    p = flat[triangles]
    turn = (p[:, 1, 0] - p[:, 0, 0]) * (p[:, 2, 1] - p[:, 0, 1]) - (p[:, 2, 0] - p[:, 0, 0]) * (p[:, 1, 1] - p[:, 0, 1])
    low = np.maximum(np.floor(p[:, :, :2].min(axis=1)).astype(int), 0)
    top = np.minimum(np.ceil(p[:, :, :2].max(axis=1)).astype(int), [wide - 1, high - 1])
    for t in np.flatnonzero((np.abs(turn) > 1e-9) & (low <= top).all(axis=1)):
        a, b, c = p[t]
        x = np.arange(low[t, 0], top[t, 0] + 1) + 0.5
        y = (np.arange(low[t, 1], top[t, 1] + 1) + 0.5)[:, None]
        v = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / turn[t]
        w = ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / turn[t]
        u = 1 - v - w
        z = u * a[2] + v * b[2] + w * c[2]
        rows, cols = slice(low[t, 1], top[t, 1] + 1), slice(low[t, 0], top[t, 0] + 1)
        near = (u >= -1e-9) & (v >= -1e-9) & (w >= -1e-9) & (z < depth[rows, cols])
        if near.any():
            depth[rows, cols][near] = z[near]
            shown[rows, cols][near] = t
            place[rows, cols][near] = np.stack([u, v, w], axis=2)[near]
    return shown, place, depth


def feature_edges(points: np.ndarray, corners: np.ndarray, degrees: float) -> tuple[np.ndarray, np.ndarray]:
    """The surface's edges where two triangles meet at more than ``degrees``, and whether each is re-entrant (an inside
    corner, where linear-elastic stress never converges)."""
    p = points[corners]
    normal = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-300)
    edges = np.sort(corners[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), axis=1)
    owner = np.repeat(np.arange(len(corners)), 3)
    order = np.lexsort((edges[:, 1], edges[:, 0]))
    edges, owner = edges[order], owner[order]
    pair = np.flatnonzero((edges[1:] == edges[:-1]).all(axis=1))
    a, b = owner[pair], owner[pair + 1]
    sharp = (normal[a] * normal[b]).sum(axis=1) < math.cos(math.radians(degrees))
    inside = (normal[a] * (p[b].mean(axis=1) - p[a].mean(axis=1))).sum(axis=1) > 0
    return edges[pair][sharp], inside[sharp]


def draw_edges(pixels: np.ndarray, depth: np.ndarray, flat: np.ndarray, edges: np.ndarray) -> None:
    """Feature edges drawn dark where nothing nearer hides them."""
    high, wide = depth.shape
    for a, b in flat[edges]:
        steps = max(2, int(np.abs(b[:2] - a[:2]).max()) * 2)
        line = a + (b - a) * np.linspace(0, 1, steps)[:, None]
        x, y = np.floor(line[:, 0]).astype(int), np.floor(line[:, 1]).astype(int)
        inside = (x >= 0) & (y >= 0) & (x < wide) & (y < high)
        x, y, z = x[inside], y[inside], line[inside, 2]
        seen = z <= depth[y, x] + 3.0
        pixels[y[seen], x[seen]] = (30, 30, 34)


def draw_faces(path: Path, points: np.ndarray, corners: np.ndarray, face: np.ndarray, rows: Sequence[Mapping[str, Any]]) -> None:
    """The part from two opposite corners, each CAD face in its own tint with its number on it."""
    from PIL import Image, ImageDraw, ImageFont  # noqa: PLC0415

    size = (900, 900)
    font = ImageFont.load_default(size=22)
    numbers = np.array([r["face"] for r in rows])
    tints = np.random.default_rng(7).integers(150, 245, (len(rows), 3))
    index = np.searchsorted(numbers, face)
    edges, _ = feature_edges(points, corners, 30)
    sheet = Image.new("RGB", (2 * size[0], size[1]), "white")
    for n, view in enumerate(("iso", "back")):
        flat, _ = camera(points, view, size)
        shown, _, depth = rasterise(flat, corners, size)
        pixels = np.full((*shown.shape, 3), 255, np.uint8)
        pixels[shown >= 0] = tints[index[shown[shown >= 0]]]
        draw_edges(pixels, depth, flat, edges)
        picture = Image.fromarray(pixels)
        pen = ImageDraw.Draw(picture)
        for k, number in enumerate(numbers.tolist()):
            y, x = np.nonzero((shown >= 0) & (index[np.maximum(shown, 0)] == k))
            if len(x) >= 40:
                middle = np.argmin((x - x.mean()) ** 2 + (y - y.mean()) ** 2)   # a pixel that is on the face
                pen.text((int(x[middle]), int(y[middle])), str(number), fill="black", font=font, anchor="mm",
                         stroke_width=3, stroke_fill="white")
        pen.text((14, 10), f"CAD face numbers, seen from the {'front' if view == 'iso' else 'back'} right corner"
                 if view == "iso" else "CAD face numbers, seen from the opposite corner", fill="black", font=font)
        sheet.paste(picture, (n * size[0], 0))
    sheet.save(path)


# -- the verb ------------------------------------------------------------------------------------------------------------
def verb_mesh(spec: Mapping[str, Any]) -> dict[str, Any]:
    params = spec["params"]
    part = Path(params["part"])
    text, cad, version = run_gmsh(spec["gmsh"], part, params)
    points, cells, solid, tris, tri_face = read_msh(text)
    if len(points) > fem.NODES_MAX:
        P.fail(f"{len(points):,} nodes are more than {fem.NODES_MAX:,}: raise params.size", "TOO_LARGE")
    points, cells, tris, corner_count = corners_first(points, cells, tris)
    facets, facet_cell, facet_side = boundary(cells)
    faces = {tuple(k): int(f) for k, f in zip(np.sort(tris, axis=1).tolist(), tri_face.tolist())}
    facet_face = np.array([faces.get(tuple(k), 0) for k in np.sort(facets[:, :3], axis=1).tolist()], np.int64)
    rows = [face_row(points, facets[facet_face == n], int(n)) for n in np.unique(facet_face)]

    jacobian, _ = tet_volumes(points, cells)
    folded, _ = tet_volumes(points, cells, np.eye(4))
    volume, exact = float(jacobian.mean(axis=1).sum()), float(sum(cad["volume"].values()))
    inverted = int((np.minimum(jacobian.min(axis=1), folded.min(axis=1)) <= 0).sum())
    error = abs(volume - exact) / exact if exact > 0 else math.inf
    angle = dihedral_min(points, cells)
    span = np.ptp(points, axis=0)
    limit, least = float(params.get("tolerance", 0.005)), float(params.get("dihedral", 10.0))
    checks = [rr.check("inverted", "blocker", "pass" if inverted == 0 else "fail", inverted, 0, tool=TOOL,
                       reason=None if inverted == 0 else "elements fold over: lower size, or raise around at small curves"),
              rr.check("volume", "blocker", "pass" if error <= limit else "fail", float(f"{error:.4g}"), limit, tool=TOOL,
                       reason=None if error <= limit else "the mesh does not fill the CAD solid: lower size or raise around"),
              rr.check("faces", "blocker", "pass" if (facet_face > 0).all() else "fail", int((facet_face == 0).sum()), 0,
                       tool=TOOL),
              rr.check("dihedral", "warning", "pass" if angle.min() >= least else "fail", round(float(angle.min()), 3),
                       least, tool=TOOL, reason=None if angle.min() >= least else
                       "flat elements: lower size near thin features, or remove slivers from the CAD"),
              rr.check("size_in_metres", "warning", "pass" if 1e-3 <= span.max() <= 100 else "fail",
                       float(f"{span.max():.4g}"), "0.001 to 100 m", tool=TOOL,
                       reason=None if 1e-3 <= span.max() <= 100 else "check the STEP file's length unit")]
    mesh = {"nodes": len(points), "corner_nodes": corner_count, "cells": len(cells), "order": 2 if cells.shape[1] == 10 else 1,
            "solids": cad["solids"], "cad_faces": len(rows), "volume_m3": volume, "cad_volume_m3": exact,
            "volume_error": error, "area_m2": float(sum(r["area_m2"] for r in rows)), "size_m": span.tolist(),
            "dihedral_min_deg": float(angle.min()), "dihedral_p01_deg": float(np.percentile(angle, 1)),
            "inverted": inverted, "gmsh": version}
    out = rr.metrics_doc("mesh.from_cad", inputs={part.name: P._sha(part)}, checks=checks, code_digest=code_digest(),
                         thresholds={"tolerance": limit, "dihedral": least}, extra={"mesh": mesh})
    problems = rr.metrics_problems(out)
    if problems:
        raise P.PhysicsFailure(f"the report breaks its rules: {problems[0]}")
    P.OUT.mkdir(exist_ok=True)
    np.savez_compressed(P.OUT / "mesh.npz", points=points[:corner_count], cells=cells[:, :4], facets=facets[:, :3],
                        points_2=points, cells_2=cells, facets_2=facets, facet_face=facet_face, facet_cell=facet_cell,
                        facet_side=facet_side, cell_solid=solid)
    fem.write_vtu(P.OUT / "mesh.vtu", points[:corner_count], cells[:, :4], None, {"solid": solid, "dihedral": angle})
    (P.OUT / "faces.json").write_text(json.dumps({"schema": FACES_SCHEMA, "units": "m", "faces": rows}, indent=1) + "\n")
    draw_faces(P.OUT / "faces.png", points, facets[:, :3], facet_face, rows)
    (P.OUT / "metrics.json").write_text(json.dumps(out, sort_keys=True, indent=1) + "\n")
    return out


VERBS = {"mesh": verb_mesh}


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] not in VERBS:
        print("usage: cad_mesh.py mesh <spec json>", file=sys.stderr)
        return 2
    spec = json.loads(argv[1])
    return P.run_verb(lambda: VERBS[argv[0]](spec))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
