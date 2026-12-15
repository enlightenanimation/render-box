"""``procgen.room``, ``procgen.terrain`` and ``procgen.blocks``: generated geometry as GLB, in numpy and our own glTF writer.

``tool_run.py`` loads this file beside itself in the graphics interpreter and calls ``room``, ``terrain`` or ``blocks``
with the call's params. Each writes under ``out/`` and returns the notes the call answers with. ``Refusal`` is a call
that cannot be run as asked; ``Failure`` an input that gave no result worth using; ``Absent`` is never raised here.

Units are metres, Y up in the GLB (glTF's own axes; Blender's importer turns them to Z up). Each part is one node with
one mesh whose vertices carry a colour (``COLOR_0``), so a renderer or ``blender.render`` shows it without a material.

A room is walls along a closed floor outline, cut by door and window openings, with a floor, an optional ceiling and
box cabinets. A terrain is fractal noise worn by stream-power erosion (flow gathered downhill cell by cell) and talus
slumping, with trees and rocks scattered by Poisson-disc darts under slope and height rules. Blocks are a grid of stacked
cubes from rows of height digits, with only the faces that can be seen: isometric dioramas, buildings and icon kits.
"""
from __future__ import annotations

import json
import math
import struct
import zlib
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import numpy as np

OUT = Path("out")
#: The most terrain cells a side, scattered things, blocks a side and room walls a call takes.
TERRAIN_CELLS_MAX = 512
SCATTER_MAX = 5000
BLOCKS_SIDE_MAX = 128
WALLS_MAX = 64


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The input gave no result worth using."""


def _write_json(name: str, doc: Any) -> None:
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def colour(text: str) -> tuple[float, float, float]:
    text = str(text).lstrip("#")
    if len(text) != 6:
        raise Refusal(f"#{text} is not a colour #rrggbb")
    return tuple(int(text[i:i + 2], 16) / 255 for i in (0, 2, 4))


def write_glb(path: Path, parts: list[tuple[str, np.ndarray, np.ndarray, np.ndarray]]) -> dict[str, int]:
    """A GLB of ``(name, vertices (n, 3), triangles (m, 3), colours (n, 3))`` parts, one node and mesh each."""
    blob, views, accessors, meshes, nodes = bytearray(), [], [], [], []

    def add(array: np.ndarray, target: int, ctype: int, kind: str, bounds: bool = False) -> int:
        while len(blob) % 4:
            blob.append(0)
        data = array.tobytes()
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(data), "target": target})
        blob.extend(data)
        acc = {"bufferView": len(views) - 1, "componentType": ctype, "count": int(array.shape[0]), "type": kind}
        if bounds:
            acc["min"], acc["max"] = array.min(axis=0).tolist(), array.max(axis=0).tolist()
        accessors.append(acc)
        return len(accessors) - 1

    triangles = 0
    for name, verts, faces, cols in parts:
        if not len(faces):
            continue
        pos = add(np.asarray(verts, np.float32), 34962, 5126, "VEC3", bounds=True)
        col = add(np.asarray(cols, np.float32), 34962, 5126, "VEC3")
        idx = add(np.asarray(faces, np.uint32).reshape(-1), 34963, 5125, "SCALAR")
        meshes.append({"name": name, "primitives": [{"attributes": {"POSITION": pos, "COLOR_0": col}, "indices": idx}]})
        nodes.append({"name": name, "mesh": len(meshes) - 1})
        triangles += len(faces)
    doc = {"asset": {"version": "2.0", "generator": "Render Box procgen"}, "scene": 0,
           "scenes": [{"nodes": list(range(len(nodes)))}], "nodes": nodes, "meshes": meshes,
           "accessors": accessors, "bufferViews": views, "buffers": [{"byteLength": len(blob)}]}
    text = json.dumps(doc, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    while len(blob) % 4:
        blob.append(0)
    body = struct.pack("<I4s", len(text), b"JSON") + text + struct.pack("<I4s", len(blob), b"BIN\0") + bytes(blob)
    OUT.mkdir(exist_ok=True)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + len(body)) + body)
    return {"nodes": len(nodes), "triangles": triangles}


def read_glb(path: Path) -> dict[str, Any]:
    """The JSON chunk of a GLB (for checks)."""
    data = path.read_bytes()
    length = struct.unpack_from("<I", data, 12)[0]
    return json.loads(data[20:20 + length])


def box(center, size, yaw: float, rgb) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """A box (x, y, z centre with y up; size width, height, depth; turned ``yaw`` radians about y)."""
    sx, sy, sz = (s / 2 for s in size)
    corners = np.array([[x, y, z] for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)], np.float64)
    c, s = math.cos(yaw), math.sin(yaw)
    corners = corners @ np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]]) + np.asarray(center, np.float64)
    faces = np.array([[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1], [2, 3, 7], [2, 7, 6],
                      [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]])
    return corners, faces, np.tile(rgb, (8, 1))


def merge(pieces) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    verts, faces, cols, base = [], [], [], 0
    for v, f, c in pieces:
        verts.append(v)
        faces.append(np.asarray(f) + base)
        cols.append(c)
        base += len(v)
    if not verts:
        return np.zeros((0, 3)), np.zeros((0, 3), int), np.zeros((0, 3))
    return np.vstack(verts), np.vstack(faces), np.vstack(cols)


def polygon_area(points: np.ndarray) -> float:
    x, y = points[:, 0], points[:, 1]
    return float(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))) / 2


def ear_clip(points: np.ndarray) -> list[tuple[int, int, int]]:
    """Triangles of a simple polygon given counter-clockwise."""
    idx, tris = list(range(len(points))), []

    def inside(p, a, b, c):
        d = [(b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]),
             (c[0] - b[0]) * (p[1] - b[1]) - (c[1] - b[1]) * (p[0] - b[0]),
             (a[0] - c[0]) * (p[1] - c[1]) - (a[1] - c[1]) * (p[0] - c[0])]
        return min(d) >= 0
    guard = 0
    while len(idx) > 3 and guard < 10000:
        guard += 1
        for k in range(len(idx)):
            i, j, m = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            a, b, c = points[i], points[j], points[m]
            if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) <= 0:
                continue
            if any(inside(points[o], a, b, c) for o in idx if o not in (i, j, m)):
                continue
            tris.append((i, j, m))
            idx.pop(k)
            break
        else:
            raise Failure("the floor outline crosses itself")
    tris.append(tuple(idx))
    return tris


# -- procgen.room --------------------------------------------------------------------------------------------------

def room(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/room.glb`` and ``out/room.json`` from ``params.plan``."""
    try:
        plan = json.loads(Path(str(params["plan"])).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise Failure(f"{params['plan']} is not a JSON plan: {error}") from None
    outline = np.asarray(plan.get("outline") or [], np.float64)
    if outline.ndim != 2 or outline.shape[1] != 2 or not 3 <= len(outline) <= WALLS_MAX:
        raise Refusal(f"plan.outline is 3 to {WALLS_MAX} floor corners [x, z] in metres")
    if polygon_area(outline) < 0:
        outline = outline[::-1]
    height, thick = float(plan.get("height", 2.7)), float(plan.get("thickness", 0.15))
    wall_rgb, floor_rgb = colour(plan.get("wall_colour", "#e8e2d6")), colour(plan.get("floor_colour", "#9b7b5a"))
    by_wall: dict[int, list[dict[str, Any]]] = {}
    for o in plan.get("openings") or []:
        kind = o.get("kind", "door")
        bottom = float(o.get("bottom", 0 if kind == "door" else 0.9))
        top = float(o.get("top", 2.1 if kind == "door" else 2.1))
        opening = {"kind": kind, "at": float(o["at"]), "width": float(o["width"]), "bottom": bottom, "top": top}
        if not 0 <= bottom < top <= height:
            raise Refusal(f"an opening on wall {o['wall']} runs from {bottom} to {top} m: it lies inside 0 to {height}")
        by_wall.setdefault(int(o["wall"]), []).append(opening)
    walls, placed = [], 0
    for i in range(len(outline)):
        a, b = outline[i], outline[(i + 1) % len(outline)]
        length = float(np.hypot(*(b - a)))
        yaw = -math.atan2(b[1] - a[1], b[0] - a[0])
        spans, cursor = [], 0.0
        for o in sorted(by_wall.get(i, []), key=lambda o: o["at"]):
            lo, hi = o["at"] - o["width"] / 2, o["at"] + o["width"] / 2
            if lo < cursor - 1e-9 or hi > length + 1e-9:
                raise Refusal(f"a {o['kind']} on wall {i} at {o['at']} m does not fit: the wall is {length:.2f} m "
                              "and openings may not overlap")
            spans += [(cursor, lo, 0, height), (lo, hi, 0, o["bottom"]), (lo, hi, o["top"], height)]
            cursor, placed = hi, placed + 1
        spans.append((cursor, length, 0, height))
        for s0, s1, y0, y1 in spans:
            if s1 - s0 > 1e-6 and y1 - y0 > 1e-6:
                mid = a + (b - a) * ((s0 + s1) / 2 / length)
                walls.append(box((mid[0], (y0 + y1) / 2, mid[1]), (s1 - s0, y1 - y0, thick), yaw, wall_rgb))
    unknown = sorted(set(by_wall) - set(range(len(outline))))
    if unknown:
        raise Refusal(f"an opening names wall {unknown[0]}; walls are 0 to {len(outline) - 1}, corner i to i+1")
    tris = ear_clip(outline)
    floor_v = np.column_stack([outline[:, 0], np.zeros(len(outline)), outline[:, 1]])
    floor_f = np.array([(i, k, j) for i, j, k in tris])
    parts = [("walls", *merge(walls)), ("floor", floor_v, floor_f, np.tile(floor_rgb, (len(outline), 1)))]
    if plan.get("ceiling", True):
        parts.append(("ceiling", floor_v + [0, height, 0], np.array(tris), np.tile(wall_rgb, (len(outline), 1))))
    cabinets = [box((c["at"][0], c["size"][2] / 2, c["at"][1]), (c["size"][0], c["size"][2], c["size"][1]),
                    math.radians(float(c.get("yaw", 0))), colour(c.get("colour", "#6f5a46")))
                for c in plan.get("cabinets") or []]
    if cabinets:
        parts.append(("cabinets", *merge(cabinets)))
    facts = write_glb(OUT / "room.glb", parts)
    facts.update({"floor_area_m2": round(polygon_area(outline), 3), "walls": len(outline), "openings": placed,
                  "cabinets": len(cabinets), "height_m": height})
    _write_json("room.json", facts)
    return {"walls": len(outline), "openings": placed, "triangles": facts["triangles"]}


# -- procgen.terrain -----------------------------------------------------------------------------------------------

def fractal(n: int, octaves: int, rng: np.random.Generator) -> np.ndarray:
    """Value noise summed over octaves on an n x n grid, 0 to 1."""
    total, amp, norm = np.zeros((n, n)), 1.0, 0.0
    for o in range(octaves):
        cells = 2 ** (o + 2)
        grid = rng.random((cells + 1, cells + 1))
        t = np.linspace(0, cells, n, endpoint=False)
        i, f = t.astype(int), t - t.astype(int)
        f = f * f * (3 - 2 * f)
        g00, g10 = grid[np.ix_(i, i)], grid[np.ix_(i + 1, i)]
        g01, g11 = grid[np.ix_(i, i + 1)], grid[np.ix_(i + 1, i + 1)]
        fy, fx = f[:, None], f[None, :]
        total += amp * ((g00 * (1 - fx) + g01 * fx) * (1 - fy) + (g10 * (1 - fx) + g11 * fx) * fy)
        norm += amp
        amp *= 0.5
    return total / norm


def erode(h: np.ndarray, iterations: int, cell: float, talus: float) -> np.ndarray:
    """Stream-power incision (water gathered downhill, D8) and talus slumping, ``iterations`` rounds."""
    n = h.shape[0]
    offsets = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
    for _ in range(iterations):
        pad = np.pad(h, 1, mode="edge")
        drops = np.stack([h - pad[1 + dy:1 + dy + n, 1 + dx:1 + dx + n] for dy, dx in offsets])
        drops /= np.array([math.hypot(dy, dx) * cell for dy, dx in offsets])[:, None, None]
        best, slope = drops.argmax(axis=0), drops.max(axis=0).clip(min=0)
        area = np.ones(n * n)
        order = np.argsort(h, axis=None)[::-1]
        flat_best = best.reshape(-1)
        for index in order:
            y, x = divmod(int(index), n)
            dy, dx = offsets[flat_best[index]]
            ty, tx = y + dy, x + dx
            if 0 <= ty < n and 0 <= tx < n and slope.flat[index] > 0:
                area[ty * n + tx] += area[index]
        h = h - 0.0025 * np.sqrt(area.reshape(n, n)) * slope * cell
        pad = np.pad(h, 1, mode="edge")
        for dy, dx in offsets:
            diff = h - pad[1 + dy:1 + dy + n, 1 + dx:1 + dx + n]
            excess = (diff - talus * cell * math.hypot(dy, dx)).clip(min=0)
            h = h - 0.25 * excess / 8
    return h


def tree(base, size, rng) -> list:
    """A low-poly tree: a six-sided trunk and a cone of leaves."""
    x, y, z = base
    pieces, sides = [], 6
    ring = [(math.cos(2 * math.pi * k / sides), math.sin(2 * math.pi * k / sides)) for k in range(sides)]
    r, t = 0.12 * size, 0.6 * size
    v = [(x + r * c, y, z + r * s) for c, s in ring] + [(x + r * c, y + t, z + r * s) for c, s in ring]
    f = [(k, (k + 1) % sides, sides + (k + 1) % sides) for k in range(sides)] + \
        [(k, sides + (k + 1) % sides, sides + k) for k in range(sides)]
    pieces.append((np.array(v), np.array(f), np.tile((0.36, 0.25, 0.16), (len(v), 1))))
    R = 0.55 * size * (0.85 + 0.3 * rng.random())
    v = [(x + R * c, y + t, z + R * s) for c, s in ring] + [(x, y + t + 1.6 * size, z)]
    f = [(k, sides, (k + 1) % sides) for k in range(sides)]
    pieces.append((np.array(v), np.array(f), np.tile((0.18, 0.42, 0.2), (len(v), 1))))
    return pieces


def rock(base, size, rng) -> list:
    x, y, z = base
    v = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -0.3, 0], [0, 0, 1], [0, 0, -1]], float)
    v = v * size * (0.6 + 0.5 * rng.random((6, 1))) + [x, y + 0.2 * size, z]
    f = np.array([[0, 2, 4], [4, 2, 1], [1, 2, 5], [5, 2, 0], [0, 4, 3], [4, 1, 3], [1, 5, 3], [5, 0, 3]])
    return [(v, f, np.tile((0.48, 0.47, 0.45), (6, 1)))]


def terrain(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/terrain.glb``, ``out/height.png``, ``out/scatter.json`` and ``out/terrain.json``; with ``dem``, the
    supplied elevation instead of noise (``terrain_from_dem``)."""
    if params.get("dem"):
        return terrain_from_dem(params)
    from PIL import Image  # noqa: PLC0415 - the gfx interpreter's

    n = int(params.get("cells") or 128)
    size, relief = float(params.get("size_m") or 200), float(params.get("height_m") or 40)
    rng = np.random.default_rng(int(params.get("seed") or 1))
    cell = size / (n - 1)
    h = fractal(n, int(params.get("octaves") or 6), rng) * relief
    before = float(h.std())
    h = erode(h, int(params.get("erosion", 20)), cell, talus=float(params.get("talus", 0.8)))
    gy, gx = np.gradient(h, cell)
    slope = np.degrees(np.arctan(np.hypot(gx, gy)))
    xs = np.linspace(-size / 2, size / 2, n)
    X, Z = np.meshgrid(xs, xs)
    verts = np.column_stack([X.ravel(), h.ravel(), Z.ravel()])
    q = np.arange(n * n).reshape(n, n)[:-1, :-1].ravel()
    faces = np.vstack([np.column_stack([q, q + n, q + 1]), np.column_stack([q + 1, q + n, q + n + 1])])
    t = ((h - h.min()) / max(np.ptp(h), 1e-9)).ravel()[:, None]
    steep = (slope.ravel() > 35)[:, None]
    cols = np.where(steep, (0.45, 0.42, 0.38), (0.30, 0.48, 0.24) * (1 - t) + (0.85, 0.85, 0.85) * t * (t > 0.85))
    parts = [("ground", verts, faces, cols)]
    rules = {kind: {"count": int(params.get(kind, default)), "spacing_m": float(params.get("spacing_m", 4.0)),
                    "max_slope_deg": float(params.get("max_slope_deg", 30 if kind == "trees" else 60))}
             for kind, default in (("trees", 200), ("rocks", 60))}
    placed: dict[str, list[list[float]]] = {}
    pieces = []
    for kind, maker in (("trees", tree), ("rocks", rock)):
        rule = rules.get(kind) or {}
        count = int(rule["count"])
        gap, max_slope = float(rule.get("spacing_m", 4.0)), float(rule.get("max_slope_deg", 30 if kind == "trees" else 60))
        lo, hi = rule.get("height_band", [0.0, 0.8])
        points: list[list[float]] = []
        for _ in range(min(count, SCATTER_MAX) * 30):
            if len(points) >= count:
                break
            iy, ix = rng.integers(0, n, 2)
            band = (h[iy, ix] - h.min()) / max(np.ptp(h), 1e-9)
            if slope[iy, ix] > max_slope or not lo <= band <= hi:
                continue
            p = [float(xs[ix]), float(h[iy, ix]), float(xs[iy])]
            if all((p[0] - o[0]) ** 2 + (p[2] - o[2]) ** 2 >= gap * gap for o in points):
                points.append(p)
        placed[kind] = [[round(v, 3) for v in p] for p in points]
        for p in points:
            pieces += maker(p, float(rule.get("size_m", 3.0 if kind == "trees" else 0.8)), rng)
    if pieces:
        parts.append(("scatter", *merge(pieces)))
    facts = write_glb(OUT / "terrain.glb", parts)
    sixteen = ((h - h.min()) / max(np.ptp(h), 1e-9) * 65535).astype(np.uint16)
    Image.fromarray(sixteen).save(OUT / "height.png")
    _write_json("scatter.json", placed)
    facts.update({"cells": n, "size_m": size, "height_range_m": [round(float(h.min()), 3), round(float(h.max()), 3)],
                  "relief_std_before_m": round(before, 3), "relief_std_after_m": round(float(h.std()), 3),
                  "steep_share": round(float((slope > 35).mean()), 4),
                  "scattered": {k: len(v) for k, v in placed.items()}})
    _write_json("terrain.json", facts)
    return {"cells": n, "trees": len(placed.get("trees", [])), "rocks": len(placed.get("rocks", []))}


def _georead() -> Any:
    """``georead.py`` beside this file, loaded by path once (``-I`` keeps this folder off ``sys.path``)."""
    import importlib.util  # noqa: PLC0415
    import sys  # noqa: PLC0415

    if "georead" not in sys.modules:
        spec = importlib.util.spec_from_file_location("georead", Path(__file__).with_name("georead.py"))
        module = importlib.util.module_from_spec(spec)
        sys.modules["georead"] = module
        spec.loader.exec_module(module)
    return sys.modules["georead"]


def _supplied(params: Mapping[str, Any], key: str, geo: Any, bbox: list[float] | None, encoding: str | None):
    name = str(params[key])
    try:
        return geo.read_raster(Path(name), encoding=encoding, zoom=params.get("zoom"), bbox=bbox)
    except geo.GeoError as error:
        raise Refusal(f"params.{key} ({name}): {error}") from None
    except (OSError, ValueError, KeyError, IndexError, zlib.error, struct.error) as error:
        raise Failure(f"params.{key} ({name}) could not be read: {type(error).__name__}: {error}") from None


def terrain_from_dem(params: Mapping[str, Any]) -> dict[str, Any]:
    """A terrain GLB of supplied elevation: a GeoTIFF or elevation tiles (``dem``), cropped to ``bbox``, resampled to
    ``cells`` on its longer side, at true ground scale times ``exaggeration``; ``imagery`` drapes its colours;
    ``points`` (pins and a route, in longitude and latitude or the file's own x and y) are set on the ground."""
    from PIL import Image  # noqa: PLC0415 - the gfx interpreter's

    geo = _georead()
    bbox = params.get("bbox")
    if bbox is not None and (len(bbox) != 4 or bbox[0] >= bbox[2] or bbox[1] >= bbox[3]):
        raise Refusal("params.bbox is [west, south, east, north] with west < east and south < north")
    encoding = params.get("encoding")
    data, info = _supplied(params, "dem", geo, bbox, encoding or None)
    if info.get("encoding") == "image":
        raise Refusal("params.dem holds image tiles, not elevation: say encoding terrarium or terrain-rgb")
    z = data[..., 0].astype(np.float64)
    bad = ~np.isfinite(z) | ((z == info["nodata"]) if info.get("nodata") is not None else False) | (z < -12000)
    nodata_share = float(bad.mean())
    if nodata_share > 0.5:
        raise Failure(f"{nodata_share:.0%} of the elevation is no-data: crop to where the file holds values (bbox)")
    if bad.any():
        z[bad] = float(z[~bad].min())
    exaggeration = float(params.get("exaggeration") or 1.0)
    rows, cols = z.shape
    n = int(params.get("cells") or 256)
    nx, ny = (n, max(2, round(n * rows / cols))) if cols >= rows else (max(2, round(n * cols / rows)), n)
    pc, pr = np.linspace(0, cols - 1, nx), np.linspace(0, rows - 1, ny)
    PC, PR = np.meshgrid(pc, pr)
    tr = info["transform"]
    NX, NY = geo.pixel_to_native(tr, PC + 0.5, PR + 0.5)
    lonlat = geo.lonlat_convertible(info["crs"])
    x0, y0 = float(NX.mean()), float(NY.mean())
    if lonlat:
        lon0, lat0 = (float(v) for v in geo.to_lonlat(info["crs"], x0, y0))
    code = (info["crs"] or "").removeprefix("EPSG:")
    if lonlat and int(code) in geo.GEOGRAPHIC_EPSG:
        kx, kz = geo.METRES_PER_DEGREE * math.cos(math.radians(lat0)), geo.METRES_PER_DEGREE
    elif lonlat and int(code) in geo.MERCATOR_EPSG:
        kx = kz = math.cos(math.radians(lat0))
    else:
        kx = kz = float(info.get("linear_unit_m") or 1.0)

    def scene(nx_, ny_):
        return (np.asarray(nx_) - x0) * kx, -(np.asarray(ny_) - y0) * kz

    h = geo.sample(z, PR, PC) * exaggeration
    SX, SZ = scene(NX, NY)
    verts = np.column_stack([SX.ravel(), h.ravel(), SZ.ravel()])
    q = np.arange(nx * ny).reshape(ny, nx)[:-1, :-1].ravel()
    faces = np.vstack([np.column_stack([q, q + nx, q + 1]), np.column_stack([q + 1, q + nx, q + nx + 1])])
    span_x, span_z = float(np.ptp(SX)), float(np.ptp(SZ))
    cell_x, cell_z = span_x / max(nx - 1, 1), span_z / max(ny - 1, 1)
    gy, gx = np.gradient(h / exaggeration, max(cell_z, 1e-9), max(cell_x, 1e-9))
    slope = np.degrees(np.arctan(np.hypot(gx, gy)))
    t = ((h - h.min()) / max(np.ptp(h), 1e-9)).ravel()[:, None]
    cols_rgb = np.where((slope.ravel() > 35)[:, None], (0.45, 0.42, 0.38),
                        (0.30, 0.48, 0.24) * (1 - t) + (0.85, 0.85, 0.85) * t * (t > 0.85))
    drape = None
    if params.get("imagery"):
        image, image_info = _supplied(params, "imagery", geo, None, "image")
        if image_info["crs"] == info["crs"]:
            IX, IY = NX, NY
        elif lonlat and geo.lonlat_convertible(image_info["crs"]):
            IX, IY = geo.from_lonlat(image_info["crs"], *geo.to_lonlat(info["crs"], NX, NY))
        else:
            raise Refusal(f"imagery in {image_info['crs']} cannot be laid on elevation in {info['crs']}: give both in "
                          "one CRS, or both in geographic, Web Mercator or UTM coordinates")
        ic, ir = geo.native_to_pixel(image_info["transform"], IX, IY)
        inside = (ic >= 0) & (ir >= 0) & (ic <= image_info["width"]) & (ir <= image_info["height"])
        rgb = image[..., :3].astype(np.float64)
        if rgb.max() > 255:
            rgb = rgb / rgb.max() * 255
        if image.shape[2] == 1:
            rgb = np.repeat(image[..., :1].astype(np.float64), 3, axis=2)
        picked = geo.sample(rgb, ir - 0.5, ic - 0.5)
        picked[~inside] = 128
        cols_rgb = (picked / 255).reshape(-1, 3)
        drape = {"crs": image_info["crs"], "coverage": round(float(inside.mean()), 4), "source_px": [image_info["width"], image_info["height"]]}
        if image_info.get("zoom") is not None:
            drape["zoom"] = image_info["zoom"]
        OUT.mkdir(exist_ok=True)
        Image.fromarray(np.clip(picked, 0, 255).astype(np.uint8)).save(OUT / "drape.png")
    parts = [("ground", verts, faces, cols_rgb)]
    placed: dict[str, Any] = {}
    if params.get("points"):
        placed = _place_points(params, geo, info, z, exaggeration, lonlat, scene)
        pins = [p["scene"] for p in placed.get("pins", [])]
        if pins:
            parts.append(("pins", *merge([piece for p in pins for piece in rock(p, max(span_x, span_z) / 200, np.random.default_rng(0))])))
    facts = write_glb(OUT / "terrain.glb", parts)
    sixteen = ((h - h.min()) / max(np.ptp(h), 1e-9) * 65535).astype(np.uint16)
    Image.fromarray(sixteen).save(OUT / "height.png")
    _write_json("scatter.json", placed)
    west, south, east, north = geo.bounds(tr, cols, rows)
    lonlat_bounds = None
    if lonlat:
        lx, ly = geo.to_lonlat(info["crs"], np.array([west, east, west, east]), np.array([south, south, north, north]))
        lonlat_bounds = [round(float(lx.min()), 7), round(float(ly.min()), 7), round(float(lx.max()), 7), round(float(ly.max()), 7)]
    facts.update({"cells": [nx, ny], "size_m": [round(span_x, 3), round(span_z, 3)],
                  "height_range_m": [round(float(h.min()), 3), round(float(h.max()), 3)],
                  "steep_share": round(float((slope > 35).mean()), 4),
                  "geo": {"source": "tiles" if info.get("zoom") is not None else "geotiff", "crs": info["crs"],
                          "raster_px": [cols, rows], "transform": info["transform"],
                          "bounds_native": [west, south, east, north], "bounds_lonlat": lonlat_bounds,
                          "elevation_range_m": [round(float(z.min()), 3), round(float(z.max()), 3)],
                          "nodata_share": round(nodata_share, 4), "exaggeration": exaggeration,
                          "scene": {"origin_native": [x0, y0], "metres_per_unit": [kx, kz], "north": "-Z", "east": "+X",
                                    "y": "elevation x exaggeration (metres)"},
                          **({k: info[k] for k in ("zoom", "tiles", "encoding") if k in info}),
                          **({"window": info["window"]} if "window" in info else {}),
                          **({"drape": drape} if drape else {})}})
    _write_json("terrain.json", facts)
    return {"cells": [nx, ny], "crs": info["crs"], "pins": len(placed.get("pins", [])),
            "route_points": len(placed.get("route", []))}


def _point_native(point: Any, geo: Any, crs: str | None, lonlat: bool, what: str) -> tuple[float, float]:
    if isinstance(point, (list, tuple)) and len(point) == 2:
        point = {"lon": point[0], "lat": point[1]} if lonlat else {"x": point[0], "y": point[1]}
    if not isinstance(point, dict):
        raise Refusal(f"{what} is {{lon, lat}}, {{x, y}} or [lon, lat]")
    if "x" in point and "y" in point:
        return float(point["x"]), float(point["y"])
    if "lon" in point and "lat" in point:
        try:
            x, y = geo.from_lonlat(crs, float(point["lon"]), float(point["lat"]))
        except geo.GeoError as error:
            raise Refusal(f"{what}: {error}") from None
        return float(x), float(y)
    raise Refusal(f"{what} is {{lon, lat}}, {{x, y}} or [lon, lat]")


def _place_points(params, geo, info, z, exaggeration, lonlat, scene) -> dict[str, Any]:
    """``points`` (``{pins: [{name, lon, lat} or {name, x, y}], route: [[lon, lat], ...]}``) on the ground: each pin
    at its sampled elevation, the route densified to one point a raster pixel so it lies on the relief."""
    try:
        doc = json.loads(Path(str(params["points"])).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise Failure(f"{params['points']} is not a JSON points file: {error}") from None
    rows, cols = z.shape
    tr = info["transform"]

    def ground(x, y, what):
        c, r = geo.native_to_pixel(tr, x, y)
        if not (0 <= c <= cols and 0 <= r <= rows):
            raise Refusal(f"{what} lies outside the elevation ({geo.bounds(tr, cols, rows)})")
        e = float(geo.sample(z, r - 0.5, c - 0.5))
        sx, sz = scene(x, y)
        return [round(float(sx), 3), round(e * exaggeration, 3), round(float(sz), 3)], e

    out: dict[str, Any] = {"pins": [], "route": []}
    for k, pin in enumerate(doc.get("pins") or []):
        x, y = _point_native(pin, geo, info["crs"], lonlat, f"pins[{k}]")
        where, e = ground(x, y, f"pins[{k}]")
        out["pins"].append({"name": str(pin.get("name", f"pin {k + 1}")) if isinstance(pin, dict) else f"pin {k + 1}",
                            "native": [x, y], "scene": where, "elevation_m": round(e, 3)})
    route = [_point_native(p, geo, info["crs"], lonlat, f"route[{k}]") for k, p in enumerate(doc.get("route") or [])]
    pixel = math.hypot(tr[0], tr[3]) or 1.0
    for (xa, ya), (xb, yb) in zip(route, route[1:]):
        steps = max(1, min(2000, int(math.hypot(xb - xa, yb - ya) / pixel)))
        for s in range(steps):
            out["route"].append(ground(xa + (xb - xa) * s / steps, ya + (yb - ya) * s / steps, "route")[0])
    if route:
        out["route"].append(ground(*route[-1], "route")[0])
    return out


# -- procgen.blocks ------------------------------------------------------------------------------------------------

FACES = {(1, 0, 0): [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)], (-1, 0, 0): [(0, 0, 1), (0, 1, 1), (0, 1, 0), (0, 0, 0)],
         (0, 1, 0): [(0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)], (0, -1, 0): [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)],
         (0, 0, 1): [(1, 0, 1), (1, 1, 1), (0, 1, 1), (0, 0, 1)], (0, 0, -1): [(0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)]}
SHADE = {(0, 1, 0): 1.0, (0, -1, 0): 0.5, (1, 0, 0): 0.8, (-1, 0, 0): 0.7, (0, 0, 1): 0.75, (0, 0, -1): 0.65}


def cube_faces(filled: np.ndarray, rgb: np.ndarray, cell: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The visible faces of a filled (x, y, z) grid of cubes, y up, each coloured ``rgb[x, y, z]`` and shaded by side."""
    verts, faces, cols = [], [], []
    padded = np.pad(filled, 1)
    for normal, quad in FACES.items():
        dx, dy, dz = normal
        neighbour = padded[1 + dx:1 + dx + filled.shape[0], 1 + dy:1 + dy + filled.shape[1], 1 + dz:1 + dz + filled.shape[2]]
        for x, y, z in np.argwhere(filled & ~neighbour):
            base = len(verts)
            verts += [((x + a) * cell, (y + b) * cell, (z + c) * cell) for a, b, c in quad]
            faces += [(base, base + 1, base + 2), (base, base + 2, base + 3)]
            cols += [tuple(rgb[x, y, z] * SHADE[normal])] * 4
    return np.array(verts, float).reshape(-1, 3), np.array(faces, int).reshape(-1, 3), np.array(cols, float).reshape(-1, 3)


def blocks(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/blocks.glb`` and ``out/blocks.json`` from ``params.grid``: rows of height digits (0 to 9, or a to z for
    10 to 35), a side colour, a top colour and an optional palette by height."""
    try:
        grid = json.loads(Path(str(params["grid"])).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise Failure(f"{params['grid']} is not a JSON grid: {error}") from None
    rows = [str(r) for r in grid.get("rows") or []]
    width = max(map(len, rows), default=0)
    if not rows or width > BLOCKS_SIDE_MAX or len(rows) > BLOCKS_SIDE_MAX:
        raise Refusal(f"grid.rows is 1 to {BLOCKS_SIDE_MAX} strings of height digits")
    heights = np.zeros((width, len(rows)), int)
    for z, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in ". ":
                continue
            if not ch.isdigit() and not ("a" <= ch <= "z"):
                raise Refusal(f"row {z + 1} column {x + 1} is {ch!r}: a height is 0 to 9 or a to z")
            heights[x, z] = int(ch, 36)
    top = int(heights.max())
    if not top:
        raise Failure("every height is 0: there are no blocks")
    cell = float(grid.get("cell", 1.0))
    side, roof = np.array(colour(grid.get("colour", "#c8a26b"))), np.array(colour(grid.get("top_colour", "#b04a3a")))
    by_level = {int(k): np.array(colour(v)) for k, v in (grid.get("palette") or {}).items()}
    filled = np.zeros((width, top, len(rows)), bool)
    rgb = np.zeros((width, top, len(rows), 3))
    for (x, z), hgt in np.ndenumerate(heights):
        for y in range(hgt):
            filled[x, y, z] = True
            rgb[x, y, z] = roof if y == hgt - 1 else by_level.get(y, side)
    verts, faces, cols = cube_faces(filled, rgb, cell)
    facts = write_glb(OUT / "blocks.glb", [("blocks", verts, faces, cols)])
    facts.update({"blocks": int(filled.sum()), "footprint": [width, len(rows)], "top": top, "cell_m": cell,
                  "faces_kept": int(len(faces) // 2)})
    _write_json("blocks.json", facts)
    return {"blocks": int(filled.sum()), "triangles": facts["triangles"]}
