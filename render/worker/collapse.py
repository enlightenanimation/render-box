"""``structure.collapse``: a structure of rigid pieces held by elastic joints that break at a material's stress limits,
loaded until it fails, with the debris in MuJoCo's rigid contact.

    python collapse.py simulate <spec json>

The method is the lumped (applied-element) one of progressive-collapse studies, in our own code. Pieces are convex:
a ``frame`` or ``wall`` this file lays out, boxes listed in ``elements``, or ``mesh.fracture``'s ``piece_NNN.obj``. Where
two pieces share a face a joint is made with the shared area A, its principal second moments I and the length l between the
two centroids: axial stiffness EA/l, shear 5/6 GA/l, bending EI/l, torsion GJ/l. A joint's six forces give its
stresses, and it breaks, once, when the worst ratio reaches 1:

- ``tension``: (N/A) / tensile + (Mu/Su + Mv/Sv) / bend (N positive when pulled, so compression relieves it)
- ``compression``: (-N/A + Mu/Su + Mv/Sv) / compressive
- ``shear``: V/A / shear + T/Wt / shear

The structure starts in its solved static state under its own weight (one linear solve), so nothing rings at frame 1;
``rest_utilisation_max`` says how near failure it stood. Pieces are stepped by MuJoCo with an explicit spring step, so a
joint too stiff for the step is softened to the stable limit and the report says by how much
(``stiffness_kept_min``). Coordinates ride with the ground, so a ground motion is a body force and every displacement is
relative to the ground.

A material with ``bar_strain`` holds steel bars, and its joints do not snap at the tension limit: they yield there, carry the
limit on while they open, turn into hinges and hang as cables, and tear when the outer bars have opened by ``bar_strain``
times the joint's depth. ``tension`` is exact for a cracked section with two layers of bars (N/Np + M/Mp = 1), and the
plastic flow is normal to it. Shear and crushing stay brittle, as does every material without bars.

What stands on a frame's floors (``floor_load_kpa``) has weight and inertia but is no piece: it rides its slab panel, falls
and lands with it, and leaves the run when the panel tips past the friction angle or lies on the ground. The report
gives it apart from the structure's own mass.

A member cut into parts (``splinters`` along a sawn piece's grain, ``shards`` of a brittle panel, a frame's ``.k`` parts, one
cut mesh) is one element: ``connection`` gives the strengths between elements, so joints can go before members, and
``split_mpa`` pulls a grained element's strips apart.

Triggers, any mix: ``remove`` (elements gone at a time), ``impact`` (a ball, free or on a cable), ``blast`` (Kinney and
Graham's fit for a TNT charge, or a named pressure and duration, on the exposed faces that see it; no shielding by other
pieces) and ``ground`` (a sine, or a CSV of time and acceleration in g).
"""
from __future__ import annotations

import csv
import json
import math
import os
import shutil
import struct
import sys
import time
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fracture as F  # noqa: E402
import physics as P  # noqa: E402

G = 9.81
PIECES_MAX = 1500
P0 = 101_325.0
SOUND = 340.0
#: Nominal strengths in MPa, stiffness in GPa, density in kg/m^3: typical textbook values, not a design code's.
#: ``reinforced_concrete`` is lightly reinforced: its bend and tension values stand for the bars
#: (0.9 percent of steel over the section at 460 MPa), and ``bar_strain`` is the rupture strain NIST measured on Grade 60 bars.
MATERIALS: dict[str, dict[str, float]] = {
    "reinforced_concrete": dict(density=2400, E_gpa=25, compressive_mpa=30, tensile_mpa=4, shear_mpa=4, bend_mpa=8,
                                bar_strain=0.18),
    "concrete": dict(density=2400, E_gpa=25, compressive_mpa=30, tensile_mpa=3, shear_mpa=4, bend_mpa=4),
    "masonry": dict(density=1900, E_gpa=5, compressive_mpa=10, tensile_mpa=0.3, shear_mpa=0.4, bend_mpa=0.4),
    "steel": dict(density=7850, E_gpa=200, compressive_mpa=250, tensile_mpa=250, shear_mpa=145, bend_mpa=250),
    "wood": dict(density=600, E_gpa=11, compressive_mpa=40, tensile_mpa=40, shear_mpa=6, bend_mpa=50, split_mpa=2.5),
    "glass": dict(density=2500, E_gpa=70, compressive_mpa=500, tensile_mpa=40, shear_mpa=40, bend_mpa=40),
    # tension from a measured biscuit (0.42 MPa); the rest is chosen by eye
    "gingerbread": dict(density=600, E_gpa=0.03, compressive_mpa=1.5, tensile_mpa=0.4, shear_mpa=0.4, bend_mpa=0.6),
}
FIELDS = ("density", "E_gpa", "compressive_mpa", "tensile_mpa", "shear_mpa", "bend_mpa")
STRENGTHS = FIELDS[2:]
#: ``split_mpa``: what pulls a grained element's strips apart (``splinters``); without it the tensile strength does.
MATERIAL_KEYS = (*FIELDS, "split_mpa", "bar_strain")
#: What ``joint`` and ``connection`` set. Joints of one ``joint`` keep their bars; nails, mortar and icing have none unless named.
JOINT_KEYS = (*STRENGTHS, "bar_strain")
#: The outer bars sit this share of the half depth from a section's middle.
BAR_ARM = 0.75
#: Bars at rupture carry this much more than at yield (measured on Grade 60 bars: 648 over 476 and 641 over 462 MPa).
BAR_HARDENS = 0.37
#: A hinge's bars stretch over this many section depths: fitted to the drops at which NIST's two full-scale assemblies tore (TN 1720), four parts a beam.
HINGE_DEPTHS = 0.6
MODES = ("tension", "compression", "shear")
#: dt^2 times a piece's own stiffness over inertia stays under this (the explicit limit is 2; contact and damping need room).
STABLE = 1.0
DT_RANGE = (0.0001, 0.0004)
#: Contact time constant: under about five steps of the longest step it kicks instead of settling.
CONTACT_S = 0.002
#: Over this height in metres pieces land fast enough to sink into each other: the shortest step and a stiffer contact.
#: Not stiffer than 1.5 ms: slabs landing flat on slabs are thrown up again. Eight loads on a three-storey frame, 8 s each: at 0.5 ms
#: the energy rose by up to 13 %, at 1 ms by 0.7 % (one piece at 40 m/s), at 1.5 ms in none. A hard landing
#: still sinks 2 to 10 cm for up to 24 ms; at rest no two pieces overlap by 0.8 cm.
TALL_M, TALL_CONTACT_S = 6.0, 0.0015
REST_M_S = 0.05
#: `resting_contact_m` is the deepest overlap over this last stretch; `deepest_contact_m` the deepest at any step, a hard landing's.
RESTING_S = 0.5
SINK_M = 0.02
#: Over this many pieces the heap at the end is one large contact problem: conjugate gradients stay linear in its size, Newton's
#: factorisation does not (778 pieces, 8 s of film: 172 s against more than 440 s).
MANY = 300


# -- reading the spec --------------------------------------------------------------------------------------------

def _num(doc: Mapping[str, Any], key: str, default: float | None, lo: float, hi: float, where: str) -> float:
    v = doc.get(key, default)
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or not lo <= v <= hi:
        P.fail(f"{where}.{key} is a number from {lo:g} to {hi:g}")
    return float(v)


def _vec(doc: Mapping[str, Any], key: str, default: Any, n: int, where: str) -> list[float]:
    v = doc.get(key, default)
    if not (isinstance(v, list) and len(v) == n
            and all(isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) for x in v)):
        P.fail(f"{where}.{key} is a list of {n} finite numbers")
    return [float(x) for x in v]


def _known(doc: Any, keys: Sequence[str], where: str) -> Mapping[str, Any]:
    if not isinstance(doc, Mapping):
        P.fail(f"{where} is an object")
    odd = sorted(set(doc) - set(keys))
    if odd:
        P.fail(f"{where} does not know {', '.join(odd)}: it takes {', '.join(keys)}")
    return doc


def read_json(path: str) -> Any:
    try:
        return json.loads(Path(path).read_text())
    except (OSError, ValueError) as e:
        P.fail(f"{path} cannot be read as JSON: {str(e)[:200]}")


def frame_elements(doc: Mapping[str, Any]) -> list[dict[str, Any]]:
    """Columns ``column_<i>_<j>_<storey>``, beams ``beam_x|y_<i>_<j>_<storey>`` and slab panels ``slab_<i>_<j>_<storey>``
    of a building frame; each is cut into ``.k`` parts so it can break inside its length."""
    _known(doc, ("storeys", "bays", "bay_m", "storey_m", "column_m", "beam_m", "slab_m", "parts", "material", "floor_load_kpa"), "frame")
    storeys = int(_num(doc, "storeys", 4, 1, 40, "frame"))
    nx, ny = (int(v) for v in _vec(doc, "bays", [2, 2], 2, "frame"))
    if min(nx, ny) < 1:
        P.fail("frame.bays is two counts of 1 or more")
    bx, by = _vec(doc, "bay_m", [5, 5], 2, "frame")
    h, c = _num(doc, "storey_m", 3, 1, 20, "frame"), _num(doc, "column_m", 0.4, 0.05, 3, "frame")
    bw, bd = _vec(doc, "beam_m", [0.3, 0.5], 2, "frame")
    slab, parts = _num(doc, "slab_m", 0.15, 0, 1, "frame"), int(_num(doc, "parts", 2, 1, 8, "frame"))
    if not 0.02 <= bw <= c or not max(0.02, slab) <= bd < h or min(bx, by) <= 2 * c:
        P.fail("frame: a beam is no wider than its column, at least as deep as the slab and shallower than a storey, and "
               "a bay is wider than two columns")
    # what stands on the floors, as density over the slab's volume: it rides the panels and is no part of them
    extra = _num(doc, "floor_load_kpa", 0, 0, 100, "frame") * 1e3 / G / slab if slab else 0.0
    material, out = doc.get("material"), []

    def add(name: str, lo: Sequence[float], hi: Sequence[float], axis: int | None) -> None:
        cuts = np.linspace(lo[axis], hi[axis], parts + 1) if axis is not None else [0, 0]
        for k in range(parts if axis is not None else 1):
            a, b = list(lo), list(hi)
            if axis is not None:
                a[axis], b[axis] = float(cuts[k]), float(cuts[k + 1])
            out.append({"name": f"{name}.{k}", "box": [q - p for p, q in zip(a, b)],
                        "pos": [(p + q) / 2 for p, q in zip(a, b)], **({"material": material} if material else {})})

    for s in range(storeys):
        z0, z1 = s * h, (s + 1) * h
        for i in range(nx + 1):
            for j in range(ny + 1):
                x, y = i * bx, j * by
                add(f"column_{i}_{j}_{s}", (x - c / 2, y - c / 2, z0), (x + c / 2, y + c / 2, z1), 2)
                if i < nx:
                    add(f"beam_x_{i}_{j}_{s}", (x + c / 2, y - bw / 2, z1 - bd), (x + bx - c / 2, y + bw / 2, z1), 0)
                if j < ny:
                    add(f"beam_y_{i}_{j}_{s}", (x - bw / 2, y + c / 2, z1 - bd), (x + bw / 2, y + by - c / 2, z1), 1)
                if slab and i < nx and j < ny:
                    # the panel stops at the beams' faces; its corners clear the wider columns
                    e = c / 2
                    for a, (x0, x1) in enumerate(((x + e, x + bx / 2), (x + bx / 2, x + bx - e))):
                        for b, (y0, y1) in enumerate(((y + e, y + by / 2), (y + by / 2, y + by - e))):
                            grow = e - bw / 2
                            lo = [x0 - (grow if a == 0 else 0), y0 - (grow if b == 0 else 0), z1 - slab]
                            hi = [x1 + (grow if a == 1 else 0), y1 + (grow if b == 1 else 0), z1]
                            out.append({"name": f"slab_{i}_{j}_{s}.{a}{b}", "box": [q - p for p, q in zip(lo, hi)],
                                        "pos": [(p + q) / 2 for p, q in zip(lo, hi)], "corner": [a, b, grow], "extra": extra,
                                        **({"material": material} if material else {})})
    return out


def wall_elements(doc: Mapping[str, Any]) -> list[dict[str, Any]]:
    """A running-bond brick wall in the xz plane, ``thick`` bricks through, its lowest course on z = 0."""
    _known(doc, ("length_m", "height_m", "brick_m", "thick", "material"), "wall")
    length, height = _num(doc, "length_m", 4, 0.1, 100, "wall"), _num(doc, "height_m", 2.5, 0.05, 50, "wall")
    bl, bt, bh = _vec(doc, "brick_m", [0.4, 0.2, 0.2], 3, "wall")
    thick = int(_num(doc, "thick", 1, 1, 6, "wall"))
    if min(bl, bt, bh) <= 0:
        P.fail("wall.brick_m is three positive lengths")
    out = []
    for r in range(max(1, round(height / bh))):
        x = -length / 2 - (bl / 2 if r % 2 else 0)
        c = 0
        while x < length / 2 - 1e-9:
            a, b = max(x, -length / 2), min(x + bl, length / 2)
            for t in range(thick):
                if b - a > 1e-6:
                    out.append({"name": f"brick_{r}_{c}_{t}", "box": [b - a, bt, bh],
                                "pos": [(a + b) / 2, (t - (thick - 1) / 2) * bt, (r + 0.5) * bh],
                                "material": doc.get("material", "masonry")})
            x, c = x + bl, c + 1
    return out


def notch(faces: list[F.Face], a: int, b: int, grow: float) -> list[F.Face]:
    """A slab panel's outer corner cut back to the column's corner, so the panel stays convex and clears the column."""
    if grow <= 1e-9:
        return faces
    v = F.vertices(faces)
    sx, sy = (-1 if a == 0 else 1), (-1 if b == 0 else 1)
    n = np.array([sx, sy, 0.0]) / math.sqrt(2)
    corner = np.array([v[:, 0].max() if sx > 0 else v[:, 0].min(), v[:, 1].max() if sy > 0 else v[:, 1].min(), 0.0])
    return F.clip(faces, n, float(n @ corner) - grow * math.sqrt(2))


def inertia(faces: list[F.Face], c: np.ndarray) -> np.ndarray:
    """The inertia tensor about ``c`` of a closed convex solid of unit density."""
    cov, canon = np.zeros((3, 3)), (np.ones((3, 3)) + np.eye(3)) / 120.0
    for f in faces:
        for i in range(1, len(f) - 1):
            t = np.array([f[0] - c, f[i] - c, f[i + 1] - c])
            cov += np.linalg.det(t) * t.T @ canon @ t
    return np.trace(cov) * np.eye(3) - cov


def splinters(size: Sequence[float], across: int, along: int) -> list[tuple[int, list[F.Face]]]:
    """A sawn piece's box as (strip, solid): ``across`` strips along its grain (the longest side), side by side on its
    widest one, each cut into about ``along`` lengths. The cuts slant steeply and neighbours' are staggered, so wood that
    breaks ends in points, not square; the piece's own two ends stay square."""
    grain, wide = (int(k) for k in np.argsort(-np.asarray(size), kind="stable")[:2])
    strip, out = size[wide] / across, []
    for i in range(across):
        shift = (i * 0.382) % 1.0
        cuts = [0.0, *[(k + shift) / along for k in range(0 if shift else 1, along)], 1.0]
        box, at = list(size), np.zeros(3)
        box[wide], at[wide] = strip, (i + 0.5) * strip - size[wide] / 2
        planes = []
        for k, x in enumerate(cuts[1:-1], start=1):
            room = min(x - cuts[k - 1], cuts[k + 1] - x) * size[grain]
            slope = min((2.5, 4.5, 3.5)[(i * 2 + k) % 3], 0.7 * room / strip) * (-1) ** (i + k)
            n = np.zeros(3)
            n[grain], n[wide] = 1, slope
            n /= np.linalg.norm(n)
            planes.append((n, float(n[grain] * (x - 0.5) * size[grain] + n[wide] * at[wide])))
        for k in range(len(cuts) - 1):
            solid = [f + at for f in F.box_faces(box)]
            if k:
                solid = F.clip(solid, -planes[k - 1][0], -planes[k - 1][1])
            if k < len(planes):
                solid = F.clip(solid, *planes[k])
            out.append((i, solid))
    return out


def shards(size: Sequence[float], count: int, name: str) -> list[list[F.Face]]:
    """A brittle panel's box as ``count`` Voronoi pieces, the same for the same name."""
    whole = F.box_faces(size)
    pts = F.seeds([whole], count, np.random.default_rng(list(name.encode())), None, 0.0)
    for _ in range(2):                 # each seed to its cell's middle: even pieces, no needles or chips
        pts = np.array([F.volume_centroid(c)[1] if c else p for p, c in zip(pts, F.cells(whole, pts))])
    return [c for c in F.cells(whole, pts) if c and F.volume_centroid(c)[0] > 1e-9 * float(np.prod(size))]


def load_pieces(doc: Mapping[str, Any], objs: Sequence[str]) -> tuple[list[dict[str, Any]], dict[str, dict[str, float]]]:
    materials = {k: dict(v) for k, v in MATERIALS.items()}
    for name, given in (_known(doc.get("materials", {}), tuple(doc.get("materials", {})), "materials")).items():
        _known(given, MATERIAL_KEYS, f"materials.{name}")
        # a new name starts from the concrete's figures, never from its bars: those are said, not guessed
        base = {**materials.get(name, {k: v for k, v in MATERIALS["reinforced_concrete"].items() if k != "bar_strain"}), **given}
        materials[name] = {k: _num(base, k, None, 0 if k == "bar_strain" else 1e-6, 1e6, f"materials.{name}") for k in MATERIAL_KEYS if k in base}
    default = doc.get("material", "reinforced_concrete")
    rows: list[dict[str, Any]] = []
    if "frame" in doc:
        rows += frame_elements(doc["frame"])
    if "wall" in doc:
        rows += wall_elements(doc["wall"])
    listed = doc.get("elements", [])
    if not isinstance(listed, list):
        P.fail("elements is a list of {name, box, pos, yaw_deg, material}")
    for k, e in enumerate(listed):
        rows.append(dict(_known(e, ("name", "box", "pos", "yaw_deg", "tilt_deg", "material", "splinters", "shards"), f"elements[{k}]")))
    pieces = []
    for k, e in enumerate(rows):
        where = f"elements[{k}]"
        size = _vec(e, "box", None, 3, where)
        if min(size) <= 0:
            P.fail(f"{where}.box is three positive lengths")
        yaw, tilt = (math.radians(_num(e, key, 0, -360, 360, where)) for key in ("yaw_deg", "tilt_deg"))
        rot = np.array([[math.cos(yaw), -math.sin(yaw), 0], [math.sin(yaw), math.cos(yaw), 0], [0, 0, 1]])
        if tilt:
            rot = rot @ np.array([[1, 0, 0], [0, math.cos(tilt), -math.sin(tilt)], [0, math.sin(tilt), math.cos(tilt)]])
        pos, name = np.array(_vec(e, "pos", None, 3, where)), str(e.get("name", f"element_{k}"))
        grain, parts = None, [(None, F.box_faces(size))]
        if "splinters" in e and "shards" in e:
            P.fail(f"{where} takes splinters (sawn wood) or shards (a brittle panel), not both")
        if "splinters" in e:
            across, along = (int(v) for v in _vec(e, "splinters", None, 2, where))
            if not (1 <= across <= 20 and 1 <= along <= 40):
                P.fail(f"{where}.splinters is [strips across, 1 to 20, lengths along, 1 to 40]")
            grain = rot[:, int(np.argmax(size))]
            parts = splinters(size, across, along)
        elif "shards" in e:
            parts = [(None, f) for f in shards(size, int(_num(e, "shards", None, 2, 300, where)), name)]
        for j, (strip, solid) in enumerate(parts):
            faces, plain = [f @ rot.T + pos for f in solid], len(parts) == 1 and not tilt
            if e.get("corner") and e["corner"][2] > 1e-9:
                faces, plain = notch(faces, *e["corner"]), False
            cut = grain is not None or "shards" in e
            pieces.append({"name": f"{name}.{j}" if cut else name, "element": name if cut else name.rsplit(".", 1)[0],
                           "faces": faces, "grain": grain, "material": e.get("material", default), "box": size if plain else None, "yaw": yaw, "strip": strip, "inner": set(),
                           "extra": float(e.get("extra", 0)), "cut": False})
    # pieces of several cut meshes carry their folder's name, so each mesh is one element
    folders = {Path(path).parts[:-1] for path in objs}
    solids = {path: F.read_obj(path) for path in objs}
    least = 1e-3 * float(np.median([F.volume_centroid(f)[0] for f in solids.values()])) if solids else 0.0
    for path, solid in solids.items():
        if F.volume_centroid(solid)[0] < least:        # a chip that light only shortens the step
            continue
        at = Path(path)
        element = next((x for x in reversed(at.parts[:-1]) if x not in ("pieces", "out", "in")), "")
        pieces.append({"name": f"{element}.{at.stem}" if len(folders) > 1 and element else at.stem, "faces": solid,
                       "material": default, "box": None, "yaw": 0.0, "extra": 0.0, "grain": None, "strip": None, "inner": set(),
                       "element": "/".join(at.parts[:-1]) or "mesh", "cut": True})
    if not pieces:
        P.fail("nothing to load: the structure names a frame, a wall or elements, or params.pieces names .obj pieces")
    if len(pieces) > PIECES_MAX:
        P.fail(f"{len(pieces)} pieces is more than {PIECES_MAX}: use fewer storeys, parts or bricks")
    seen: set[str] = set()
    for p in pieces:
        if p["name"] in seen:
            P.fail(f"two pieces are named {p['name']}")
        seen.add(p["name"])
        if p["material"] not in materials:
            P.fail(f"{p['name']} names material {p['material']}, which is not one of {', '.join(sorted(materials))}")
        p["volume"], p["c"] = F.volume_centroid(p["faces"])
        if p["volume"] <= 0:
            P.fail(f"{p['name']} has no volume: are its faces counter-clockwise seen from outside?")
        own = materials[p["material"]]["density"]
        p["own"], p["load"] = p["volume"] * own, p["volume"] * p["extra"]
        p["mass"], p["I"] = p["own"] + p["load"], inertia(p["faces"], p["c"]) * (own + p["extra"])
        p["planes"] = [F.plane(f) for f in p["faces"]]
        v = F.vertices(p["faces"])
        p["lo"], p["hi"], p["verts"] = v.min(axis=0), v.max(axis=0), v
    return pieces, materials


# -- joints ------------------------------------------------------------------------------------------------------

def clip_polygon(subject: np.ndarray, window: np.ndarray) -> np.ndarray:
    """Two convex counter-clockwise polygons' overlap (Sutherland and Hodgman)."""
    out = subject
    for i in range(len(window)):
        a, b = window[i], window[(i + 1) % len(window)]
        if len(out) < 3:
            break
        side = (b[0] - a[0]) * (out[:, 1] - a[1]) - (b[1] - a[1]) * (out[:, 0] - a[0])
        nxt = np.roll(side, -1)
        got = []
        for k in range(len(out)):
            if side[k] >= 0:
                got.append(out[k])
            if (side[k] > 0 > nxt[k]) or (side[k] < 0 < nxt[k]):
                q = out[(k + 1) % len(out)]
                got.append(out[k] + (q - out[k]) * (side[k] / (side[k] - nxt[k])))
        out = np.asarray(got) if got else np.zeros((0, 2))
    return out


def moments(poly: np.ndarray) -> tuple[float, np.ndarray, np.ndarray]:
    """A polygon's area, first moment and second-moment matrix about the origin."""
    x, y = poly[:, 0], poly[:, 1]
    x1, y1 = np.roll(x, -1), np.roll(y, -1)
    w = x * y1 - x1 * y
    s = np.array([((x + x1) * w).sum(), ((y + y1) * w).sum()]) / 6
    xx = ((x * x + x * x1 + x1 * x1) * w).sum() / 12
    yy = ((y * y + y * y1 + y1 * y1) * w).sum() / 12
    xy = ((x * y1 + 2 * x * y + 2 * x1 * y1 + x1 * y) * w).sum() / 24
    return float(w.sum() / 2), s, np.array([[xx, xy], [xy, yy]])


def section(patches: list[np.ndarray], u: np.ndarray, v: np.ndarray) -> dict[str, Any] | None:
    """The joint section of coplanar patches given in the (u, v) plane: area, centroid, principal axes and moduli."""
    area, s, m = 0.0, np.zeros(2), np.zeros((2, 2))
    for p in patches:
        a, s1, m1 = moments(p)
        area, s, m = area + a, s + s1, m + m1
    if area <= 0:
        return None
    c = s / area
    m = m - area * np.outer(c, c)
    val, vec = np.linalg.eigh(m)
    # bending about axis e1 strains along e2: I_about_e1 is the second moment along e2
    e1, e2 = vec[:, 0], vec[:, 1]
    pts = np.concatenate(patches) - c
    r1, r2 = np.abs(pts @ e1).max(), np.abs(pts @ e2).max()
    i1, i2 = float(val[1]), float(val[0])            # about e1 (extent along e2), about e2 (extent along e1)
    long, short = math.sqrt(max(12 * val[1] / area, 1e-18)), math.sqrt(max(12 * val[0] / area, 1e-18))
    j = long * short ** 3 * (1 / 3 - 0.21 * short / long * (1 - short ** 4 / (12 * long ** 4)))
    return {"area": area, "c": c, "e1": e1[0] * u + e1[1] * v, "e2": e2[0] * u + e2[1] * v, "I1": i1, "I2": i2,
            "S1": i1 / r2, "S2": i2 / r1, "r1": r2, "r2": r1, "J": j, "Wt": j / short}


def find_joints(pieces: list[dict[str, Any]], materials: Mapping[str, Mapping[str, float]], override: Mapping[str, float],
                base_z: float | None, tol: float, connection: Mapping[str, float] | None = None) -> list[dict[str, Any]]:
    """``override`` sets strengths for every joint; ``connection`` for those between two elements, or an element and the
    ground (nails, mortar, icing), so a joint can let go before the member does."""
    lo, hi = np.array([p["lo"] for p in pieces]), np.array([p["hi"] for p in pieces])
    n, joints = len(pieces), []
    mat = [materials[p["material"]] for p in pieces]

    def strengths(a: int, b: int, normal: np.ndarray) -> dict[str, float]:
        rows = [dict(m) for m in ([mat[a], mat[b]] if b < n else [mat[a]])]
        same = b < n and pieces[a]["element"] == pieces[b]["element"]
        if same and pieces[a]["grain"] is not None:
            c = abs(float(normal @ pieces[a]["grain"]))
            for m in rows:
                if pieces[a]["strip"] != pieces[b]["strip"]:
                    m["tensile_mpa"] = m["bend_mpa"] = m.get("split_mpa", m["tensile_mpa"])
                else:       # a slanted cut in whole wood: its limits resolved so it fails at the wood's own stress along the grain
                    m["shear_mpa"] = max(m["shear_mpa"], m["tensile_mpa"] * c * math.sqrt(max(1 - c * c, 0)))
                    for k in ("tensile_mpa", "bend_mpa", "compressive_mpa"):
                        m[k] *= c * c
        own = override if same else {**override, **(connection or {})}
        bars = min(m.get("bar_strain", 0.0) for m in rows) if same or not connection else 0.0
        return {**{k: float(own.get(k, min(m[k] for m in rows))) * 1e6 for k in STRENGTHS}, "bar_strain": float(own.get("bar_strain", bars))}

    def add(a: int, b: int, patches: list[np.ndarray], normal: np.ndarray, d: float, u: np.ndarray, v: np.ndarray) -> None:
        sec = section(patches, u, v)
        if sec is None:
            return
        size = min(pieces[a]["volume"], pieces[b]["volume"] if b < n else math.inf) ** (2 / 3)
        if sec["area"] < 1e-4 * size:
            return
        p = sec["c"][0] * u + sec["c"][1] * v + normal * d
        flex = abs((p - pieces[a]["c"]) @ normal) / (mat[a]["E_gpa"] * 1e9)
        if b < n:
            flex += abs((pieces[b]["c"] - p) @ normal) / (mat[b]["E_gpa"] * 1e9)
            if pieces[a]["grain"] is not None and pieces[a]["element"] == pieces[b]["element"] and pieces[a]["strip"] == pieces[b]["strip"]:
                g = pieces[a]["grain"]          # stretched along the grain, a slanted cut gives what the wood between the middles would
                c = abs(float(normal @ g))
                span = abs((p - pieces[a]["c"]) @ g) + abs((pieces[b]["c"] - p) @ g)
                flex = span / (mat[a]["E_gpa"] * 1e9) / (c * (c * c + 2.4 / (5 / 6) * (1 - c * c)))
        joints.append({"a": a, "b": b, "p": p, "n": normal, "flex": flex, **sec,
                       **strengths(a, b, normal)})

    for a in range(n):
        near = np.nonzero(np.all((lo <= hi[a] + tol) & (hi >= lo[a] - tol), axis=1))[0]
        for b in near[near > a]:
            best: dict[int, list[Any]] = {}
            for ia, (na, da) in enumerate(pieces[a]["planes"]):
                for ib, (nb, db) in enumerate(pieces[b]["planes"]):
                    if na @ nb > -0.9999 or abs(da + db) > tol:
                        continue
                    sides = np.roll(pieces[a]["faces"][ia], -1, axis=0) - pieces[a]["faces"][ia]
                    u = sides[np.argmax((sides ** 2).sum(axis=1))]
                    u = u / np.linalg.norm(u)
                    v = np.cross(na, u)
                    fa = pieces[a]["faces"][ia] @ np.array([u, v]).T
                    fb = (pieces[b]["faces"][ib] @ np.array([u, v]).T)[::-1]
                    poly = clip_polygon(fa, fb)
                    if len(poly) >= 3 and moments(poly)[0] > 0:
                        if pieces[a]["element"] == pieces[b]["element"]:
                            pieces[a]["inner"].add(ia), pieces[b]["inner"].add(ib)
                        best.setdefault(ia, [na, da, u, v, []])[4].append(poly)
            for na, da, u, v, patches in best.values():
                add(a, int(b), patches, na, da, u, v)
    if base_z is not None:
        for a in range(n):
            for ia, (na, da) in enumerate(pieces[a]["planes"]):
                if na[2] < -0.9999 and abs(-da - base_z) <= tol:
                    u = np.array([1.0, 0, 0])
                    v = np.cross(na, u)
                    add(a, n, [pieces[a]["faces"][ia] @ np.array([u, v]).T], na, da, u, v)
    return joints


# -- quaternions (w, x, y, z), one a row ---------------------------------------------------------------------------

def turn(q: np.ndarray, v: np.ndarray) -> np.ndarray:
    t = 2 * _cross(q[:, 1:], v)
    return v + q[:, :1] * t + _cross(q[:, 1:], t)


def back(q: np.ndarray, v: np.ndarray) -> np.ndarray:
    t = 2 * _cross(v, q[:, 1:])
    return v + q[:, :1] * t + _cross(t, q[:, 1:])


def _cross(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    out = np.empty(np.broadcast_shapes(a.shape, b.shape))
    out[:, 0] = a[:, 1] * b[:, 2] - a[:, 2] * b[:, 1]
    out[:, 1] = a[:, 2] * b[:, 0] - a[:, 0] * b[:, 2]
    out[:, 2] = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
    return out


class Joints:
    """The joints still whole, as arrays, and their forces on the pieces (the ground is the row after the last piece)."""

    def __init__(self, rows: list[dict[str, Any]], pieces: list[dict[str, Any]], dt: float | None, zeta: float) -> None:
        self.n = len(pieces)
        c = np.array([p["c"] for p in pieces] + [[0, 0, 0]], dtype=float)
        self.mass = np.array([p["mass"] for p in pieces])
        self.bare = np.array([p["own"] / p["mass"] for p in pieces])     # the step stays stable once the floor load has gone
        tensor = np.array([p["I"] for p in pieces])
        soft = np.linalg.eigvalsh(tensor)[:, 0]
        get = lambda k: np.array([r[k] for r in rows], dtype=float)  # noqa: E731
        self.id = np.arange(len(rows))
        self.a, self.b = (np.array([r[k] for r in rows], dtype=int).reshape(-1) for k in ("a", "b"))
        p = get("p").reshape(-1, 3)
        self.ra, self.rb = p - c[self.a], p - c[self.b]
        self.B = np.stack([get("n").reshape(-1, 3), get("e1").reshape(-1, 3), get("e2").reshape(-1, 3)], axis=1)
        flex, shear = 1 / np.maximum(get("flex"), 1e-15), 1 / 2.4
        area = get("area")
        kl = np.stack([area, 5 / 6 * shear * area, 5 / 6 * shear * area], axis=1) * flex[:, None]
        kr = np.stack([shear * get("J"), get("I1"), get("I2")], axis=1) * flex[:, None]
        i = np.append(soft, np.inf)
        m = np.append(self.mass, np.inf)
        self.tensor, self.kl, self.kr = tensor, kl, kr
        # Explicit stability: K is at most twice its diagonal blocks, so the largest squared frequency is at most twice the
        # largest eigenvalue of any piece's own block over its inertia. ``dt`` None takes the step that needs no softening,
        # within DT_RANGE; past it the shares of bending and of axial and shear are cut to fit.
        whole_l, whole_r = self.stiffest(True, False), self.stiffest(False, True)
        if dt is None:
            dt = self.step(whole_l + whole_r)
        self.dt = dt
        room = STABLE / dt ** 2
        of = lambda x: np.maximum(np.append(x, 0)[self.a], np.append(x, 0)[self.b])  # noqa: E731
        keep_r = np.minimum(1, 0.5 * room / np.maximum(of(whole_r), 1e-30))
        keep_l = np.minimum(1, 0.5 * room / np.maximum(of(whole_l), 1e-30))
        both = of(whole_l + whole_r) <= room
        keep_r, keep_l = np.where(both, 1, keep_r), np.where(both, 1, keep_l)
        self.kept = {"bending": float(keep_r.min(initial=1)), "axial_and_shear": float(keep_l.min(initial=1))}
        self.kl, self.kr = kl * keep_l[:, None], kr * keep_r[:, None]
        pair = lambda x: 1 / (1 / x[self.a] + 1 / x[self.b])  # noqa: E731
        self.cl = 2 * zeta * np.sqrt(self.kl * pair(m)[:, None]) if len(rows) else self.kl
        self.cr = 2 * zeta * np.sqrt(self.kr * pair(i)[:, None]) if len(rows) else self.kr
        self.area, self.s1, self.s2, self.wt = area, get("S1"), get("S2"), get("Wt")
        self.lim = np.stack([get(k) for k in FIELDS[2:]], axis=1).reshape(-1, 4)
        # bars: how far axial opening (x) and the two hinge turns may go before the outer layer tears, and what has flowed so far
        self.arm = BAR_ARM * np.stack([get("r1"), get("r2")], axis=1).reshape(-1, 2)
        self.tear = get("bar_strain") * HINGE_DEPTHS * 2 * np.minimum(get("r1"), get("r2"))
        self.flow = np.zeros((len(rows), 3))

    def step(self, load: np.ndarray | None = None) -> float:
        """The longest step these joints are stable at, within DT_RANGE."""
        load = self.stiffest(True, True) if load is None else load
        return float(np.clip(math.sqrt(STABLE / max(load.max(initial=0), 1e-9)), *DT_RANGE))

    ARRAYS = ("id", "a", "b", "ra", "rb", "B", "kl", "kr", "cl", "cr", "area", "s1", "s2", "wt", "lim", "arm", "tear", "flow")

    def keep(self, mask: np.ndarray) -> None:
        for name in self.ARRAYS:
            setattr(self, name, getattr(self, name)[mask])

    def strain(self, x: np.ndarray, q: np.ndarray) -> tuple[np.ndarray, ...]:
        qa, qb = q[self.a], q[self.b]
        ra, rb = turn(qa, self.ra), turn(qb, self.rb)
        slip = back(qa, x[self.b] + rb - x[self.a] - ra)
        vec = qa[:, :1] * qb[:, 1:] - qb[:, :1] * qa[:, 1:] - _cross(qa[:, 1:], qb[:, 1:])
        w = (qa * qb).sum(axis=1, keepdims=True)
        return qa, ra, rb, np.einsum("nij,nj->ni", self.B, slip), np.einsum("nij,nj->ni", self.B, 2 * np.sign(w) * vec)

    def bars(self, fl: np.ndarray, mr: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Lets the joints with bars that are past the tension limit flow back to it (N/Np + |M1|/Mp1 + |M2|/Mp2 = 1, normal
        flow), in place. Returns (how near its first yield or tearing each joint is, which joints have yielded)."""
        held = np.nonzero(self.tear > 0)[0]
        near, open_ = np.zeros(len(self.id)), self.flow.any(axis=1)
        self.stress = 0.0                       # the worst share of the tension limit asked for, before any flow
        if not len(held):
            return near, open_
        k = np.stack([self.kl[held, 0], self.kr[held, 1], self.kr[held, 2]], axis=1)
        flow = self.flow[held]
        f = np.stack([fl[held, 0], mr[held, 1], mr[held, 2]], axis=1) - k * flow
        opening = lambda e: np.maximum(e[:, 0], 0) + (np.abs(e[:, 1:]) * self.arm[held]).sum(axis=1)  # noqa: E731
        cap = np.stack([self.area[held] * self.lim[held, 1], self.s1[held] * self.lim[held, 3], self.s2[held] * self.lim[held, 3]], axis=1)
        cap = cap * (1 + BAR_HARDENS * np.minimum(opening(flow) / self.tear[held], 1))[:, None]
        way = np.where(np.arange(3) == 0, 1.0, np.sign(f)) / cap
        first = (f * way).sum(axis=1)
        self.stress = float(first.max())
        for _ in range(3):                      # a moment that would change sign stops at zero and the others go on
            over = (f * way).sum(axis=1) - 1
            if not (over > 0).any():
                break
            step = np.maximum(over, 0) / (k * way ** 2).sum(axis=1)
            new = f - step[:, None] * k * way
            crossed = (new[:, 1:] * f[:, 1:] < 0) & (over > 0)[:, None]
            new[:, 1:] = np.where(crossed, 0, new[:, 1:])
            flow = flow + (f - new) / k
            f = new
            way[:, 1:] = np.where(crossed, 0, way[:, 1:])
        self.flow[held] = flow
        fl[held, 0], mr[held, 1], mr[held, 2] = f.T
        opened = opening(flow)
        near[held] = np.where(opened > 0, opened / self.tear[held], np.minimum(first, 1 - 1e-9))
        return near, self.flow.any(axis=1)

    def forces(self, x: np.ndarray, q: np.ndarray, v: np.ndarray, w: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray,
                                                                                         np.ndarray, float]:
        """(force [n, 3], torque [n, 3], utilisation [m], mode [m], elastic energy) at a state in world axes. A joint with
        bars yields at its tension limit, and its tension utilisation is then its opening over the one that tears it."""
        qa, ra, rb, slip, twist = self.strain(x, q)
        fl, mr = self.kl * slip, self.kr * twist
        near, yielded = self.bars(fl, mr)
        energy = 0.5 * float((fl ** 2 / np.maximum(self.kl, 1e-30)).sum() + (mr ** 2 / np.maximum(self.kr, 1e-30)).sum())
        bend = np.abs(mr[:, 1]) / self.s1 + np.abs(mr[:, 2]) / self.s2
        axial = fl[:, 0] / self.area
        tors = np.abs(mr[:, 0]) / self.wt
        ratio = np.stack([axial / self.lim[:, 1] + bend / self.lim[:, 3], (bend - axial) / self.lim[:, 0],
                          (np.hypot(fl[:, 1], fl[:, 2]) / self.area + tors) / self.lim[:, 2]], axis=1)
        self.yielded = self.id[yielded]
        ratio[:, 0] = np.where(self.tear > 0, near, ratio[:, 0])
        rate = v[self.b] + _cross(w[self.b], rb) - v[self.a] - _cross(w[self.a], ra)
        fl = fl + self.cl * np.einsum("nij,nj->ni", self.B, back(qa, rate))
        mr = mr + self.cr * np.einsum("nij,nj->ni", self.B, back(qa, w[self.b] - w[self.a]))
        fw = turn(qa, np.einsum("nji,nj->ni", self.B, fl))
        mw = turn(qa, np.einsum("nji,nj->ni", self.B, mr))
        ends = np.concatenate([self.a, self.b])
        f = np.concatenate([fw, -fw])
        t = np.concatenate([_cross(ra, fw) + mw, -_cross(rb, fw) - mw])
        add = lambda arr: np.stack([np.bincount(ends, arr[:, k], self.n + 1) for k in range(3)], axis=1)[:-1]  # noqa: E731
        return add(f), add(t), ratio.max(axis=1), ratio.argmax(axis=1), energy

    def strain_matrix(self) -> np.ndarray:
        """[joint, 6 strains, 12]: each end's displacement then small rotation (a, then b) to the joint's strains at rest."""
        m = len(self.a)
        skew = lambda r: np.stack([np.stack([0 * r[:, 0], -r[:, 2], r[:, 1]], 1), np.stack([r[:, 2], 0 * r[:, 0], -r[:, 0]], 1),  # noqa: E731
                                   np.stack([-r[:, 1], r[:, 0], 0 * r[:, 0]], 1)], axis=1)
        strain = np.zeros((m, 6, 12))
        strain[:, :3, 0:3], strain[:, :3, 6:9] = -self.B, self.B
        strain[:, :3, 3:6], strain[:, :3, 9:12] = self.B @ skew(self.ra), -self.B @ skew(self.rb)
        strain[:, 3:, 3:6], strain[:, 3:, 9:12] = -self.B, self.B
        return strain

    def stiffest(self, linear: bool, angular: bool) -> np.ndarray:
        """Each piece's largest own stiffness over inertia (rad^2/s^2) from the joints that touch it."""
        strain, k = self.strain_matrix(), np.concatenate([self.kl * linear, self.kr * angular], axis=1)
        own = np.zeros((self.n + 1, 6, 6))
        for end, part in ((self.a, strain[:, :, :6]), (self.b, strain[:, :, 6:])):
            np.add.at(own, end, np.einsum("nki,nk,nkj->nij", part, k, part))
        val, vec = np.linalg.eigh(self.tensor)
        root = np.zeros((self.n, 6, 6))
        root[:, range(3), range(3)] = self.mass[:, None] ** -0.5
        root[:, 3:, 3:] = np.einsum("nij,nj,nkj->nik", vec, val ** -0.5, vec)
        return np.linalg.eigvalsh(root @ own[:-1] @ root)[:, -1] / self.bare

    def matrix(self) -> np.ndarray:
        """The linear stiffness [6n, 6n] at rest."""
        strain = self.strain_matrix()
        k = np.concatenate([self.kl, self.kr], axis=1)
        block = np.einsum("nki,nk,nkj->nij", strain, k, strain)
        dof = np.concatenate([self.a[:, None] * 6 + np.arange(6), self.b[:, None] * 6 + np.arange(6)], axis=1)
        out = np.zeros((6 * (self.n + 1),) * 2)
        np.add.at(out, (dof[:, :, None], dof[:, None, :]), block)
        return out[:-6, :-6]

    def grounded(self) -> np.ndarray:
        """Which pieces a chain of whole joints ties to the ground."""
        tied = np.zeros(self.n + 1, dtype=bool)
        tied[-1] = True
        while True:
            more = tied.copy()
            np.logical_or.at(more, self.a, tied[self.b])
            np.logical_or.at(more, self.b, tied[self.a])
            if (more == tied).all():
                return tied[:-1]
            tied = more


def rest_state(joints: Joints) -> tuple[np.ndarray, np.ndarray, list[float]]:
    """The tied pieces' static displacement and rotation under gravity, and the first six natural frequencies (Hz)."""
    n = joints.n
    move, spin = np.zeros((n, 3)), np.zeros((n, 3))
    tied = np.nonzero(joints.grounded())[0]
    if not len(tied):
        return move, spin, []
    dof = (tied[:, None] * 6 + np.arange(6)).ravel()
    k = joints.matrix()[np.ix_(dof, dof)]
    load = np.zeros((len(tied), 6))
    load[:, 2] = -joints.mass[tied] * G
    inverse = np.linalg.inv(k)
    u = (inverse @ load.ravel()).reshape(-1, 6)
    move[tied], spin[tied] = u[:, :3], u[:, 3:]
    mass = np.zeros((len(tied), 6, 6))
    mass[:, range(3), range(3)] = joints.mass[tied][:, None]
    mass[:, 3:, 3:] = joints.tensor[tied]
    rng, basis = np.random.default_rng(0), None
    basis = np.linalg.qr(rng.standard_normal((len(dof), min(12, len(dof)))))[0]
    times = lambda y: np.einsum("nij,njk->nik", mass, y.reshape(len(tied), 6, -1)).reshape(len(dof), -1)  # noqa: E731
    val = np.ones(1)
    for _ in range(30):                       # subspace iteration on the inverse: the lowest frequencies
        y = inverse @ times(basis)
        ky, my = y.T @ k @ y, y.T @ times(y)
        root = np.linalg.cholesky((my + my.T) / 2 + 1e-14 * np.trace(my) * np.eye(len(my)))
        inv = np.linalg.inv(root)
        val, vec = np.linalg.eigh(inv @ (ky + ky.T) / 2 @ inv.T)
        basis = y @ inv.T @ vec
    return move, spin, [float(math.sqrt(max(x, 0)) / (2 * math.pi)) for x in val[:6]]


# -- triggers ----------------------------------------------------------------------------------------------------

def blast_wave(charge: float, r: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(peak overpressure Pa, positive duration s, arrival s) of ``charge`` kg of TNT at ranges ``r`` (Kinney and
    Graham 1985, the pressure as printed in arXiv 2102.06574 eq. 11; the arrival integrates the shock's speed)."""
    root = charge ** (1 / 3)

    def peak(z: np.ndarray) -> np.ndarray:
        return P0 * 808 * (1 + (z / 4.5) ** 2) / np.sqrt((1 + (z / 0.048) ** 2) * (1 + (z / 0.32) ** 2) * (1 + (z / 1.35) ** 2))

    z = np.maximum(np.asarray(r, dtype=float) / root, 0.05)
    hold = 0.98 * root * (1 + (z / 0.54) ** 10) / ((1 + (z / 0.02) ** 3) * (1 + (z / 0.74) ** 6) * np.sqrt(1 + (z / 6.9) ** 2))
    grid = np.linspace(0, float(z.max()), 2000)
    slow = 1 / (SOUND * np.sqrt(1 + 6 * peak(np.maximum(grid, 0.05)) / (7 * P0)))
    arrive = np.concatenate([[0], np.cumsum((slow[1:] + slow[:-1]) / 2 * np.diff(grid))]) * root
    return peak(z), hold, np.interp(z, grid, arrive)


class Blast:
    def __init__(self, doc: Mapping[str, Any], pieces: list[dict[str, Any]], joints: list[dict[str, Any]]) -> None:
        _known(doc, ("pos", "charge_kg", "surface", "pressure_kpa", "duration_ms", "direction", "at_s"), "triggers.blast")
        self.at = _num(doc, "at_s", 0, 0, 1e4, "triggers.blast")
        body, normal, centre, area = [], [], [], []
        for i, p in enumerate(pieces):
            for k, f in enumerate(p["faces"]):
                nrm, d = p["planes"][k]
                a = sum(float(np.linalg.norm(np.cross(f[j] - f[0], f[j + 1] - f[0]))) / 2 for j in range(1, len(f) - 1))
                for j in joints:
                    if i in (j["a"], j["b"]) and abs(abs(j["n"] @ nrm) - 1) < 1e-4 and abs(j["p"] @ nrm - d) < 1e-3:
                        a -= j["area"]
                if a > 1e-6:
                    body.append(i), normal.append(nrm), centre.append(f.mean(axis=0)), area.append(a)
        self.body, self.normal, self.area = np.array(body), np.array(normal), np.array(area)
        centre = np.array(centre)
        self.arm = centre - np.array([p["c"] for p in pieces])[self.body]
        if "charge_kg" in doc:
            src = np.array(_vec(doc, "pos", None, 3, "triggers.blast"))
            away = centre - src
            r = np.linalg.norm(away, axis=1)
            cos = -(away * self.normal).sum(axis=1) / np.maximum(r, 1e-9)
            charge = _num(doc, "charge_kg", None, 1e-3, 1e6, "triggers.blast") * (1.8 if doc.get("surface", True) else 1.0)
            side, self.hold, self.arrive = blast_wave(charge, r)
            reflected = 2 * side * (7 * P0 + 4 * side) / (7 * P0 + side)
            self.peak = np.where(cos > 0, reflected * cos ** 2 + side * (1 + cos ** 2 - 2 * cos), 0.0)
        else:
            way = np.array(_vec(doc, "direction", None, 3, "triggers.blast"))
            way /= max(np.linalg.norm(way), 1e-12)
            cos = -(self.normal @ way)
            self.peak = np.where(cos > 1e-6, _num(doc, "pressure_kpa", None, 0, 1e6, "triggers.blast") * 1e3 * cos ** 2, 0.0)
            self.hold = np.full(len(cos), _num(doc, "duration_ms", None, 1e-3, 1e5, "triggers.blast") / 1e3)
            self.arrive = np.zeros(len(cos))
        on = self.peak > 0
        for k in ("body", "normal", "area", "arm", "peak", "hold", "arrive"):
            setattr(self, k, getattr(self, k)[on])
        self.end = self.at + float((self.arrive + self.hold).max()) if len(self.peak) else 0.0

    def forces(self, t: float, q: np.ndarray, n: int) -> tuple[np.ndarray, np.ndarray]:
        s = (t - self.at - self.arrive) / self.hold
        push = np.where((s >= 0) & (s < 1), self.peak * (1 - s) * np.exp(-np.clip(s, 0, 1)), 0.0) * self.area
        qb = q[self.body]
        f = -turn(qb, self.normal) * push[:, None]
        t3 = _cross(turn(qb, self.arm), f)
        add = lambda a: np.stack([np.bincount(self.body, a[:, k], n) for k in range(3)], axis=1)  # noqa: E731
        return add(f), add(t3)


def ground_motion(doc: Mapping[str, Any], path: str | None) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(times, acceleration in m/s^2, unit axis) of the base."""
    _known(doc, ("axis", "freq_hz", "amp_g", "duration_s", "at_s", "scale"), "triggers.ground")
    axis = doc.get("axis", "x")
    if axis not in ("x", "y", "z"):
        P.fail("triggers.ground.axis is x, y or z")
    way = np.eye(3)["xyz".index(axis)]
    at = _num(doc, "at_s", 0, 0, 1e4, "triggers.ground")
    if path:
        rows = []
        with open(path, newline="") as handle:
            for row in csv.reader(handle):
                try:
                    rows.append((float(row[0]), float(row[1])))
                except (ValueError, IndexError):
                    if rows:
                        P.fail(f"{path} line {len(rows) + 1}: two numbers a line, time in s and acceleration in g")
        t, a = np.array(rows).reshape(-1, 2).T
        if len(t) < 2 or np.any(np.diff(t) <= 0):
            P.fail(f"{path} is a CSV of rising times (s) and accelerations (g), at least two lines")
        return t - t[0] + at, a * G * _num(doc, "scale", 1, -1e3, 1e3, "triggers.ground"), way
    freq = _num(doc, "freq_hz", None, 0.01, 100, "triggers.ground")
    long = _num(doc, "duration_s", None, 0.01, 1e4, "triggers.ground")
    t = np.arange(0, long, 1 / (freq * 200))
    return t + at, _num(doc, "amp_g", None, 0, 20, "triggers.ground") * G * np.sin(2 * math.pi * freq * t), way


def named(pieces: list[dict[str, Any]], names: Sequence[str], where: str) -> list[int]:
    out = []
    for name in names:
        hit = [i for i, p in enumerate(pieces) if p["name"] == name or p["name"].startswith(f"{name}.")]
        if not hit:
            some = sorted({p["name"].rsplit(".", 1)[0] for p in pieces})[:12]
            P.fail(f"{where} names {name}, which is no element: they are {', '.join(some)} ...")
        out += hit
    return sorted(set(out))


def failed_member(doc: Any, pieces: list[dict[str, Any]]) -> list[int]:
    """The elements a ``structure.failure/1`` document (``structure.frame``) says fail first: by name, else the piece
    nearest its place."""
    if not isinstance(doc, Mapping) or doc.get("schema") != "structure.failure/1":
        P.fail("params.failure is structure.frame's failure.json (schema structure.failure/1)")
    first = doc.get("first_failure")
    if not first:
        P.fail("the failure file names no member that can fail: name triggers.remove yourself")
    hit = [i for i, p in enumerate(pieces) if p["name"] == first["member"] or p["name"].startswith(f"{first['member']}.")]
    if hit:
        return hit
    at = np.array(_vec(first, "at_m", None, 3, "failure.first_failure"))
    gap = [float(np.linalg.norm(np.maximum(np.maximum(p["lo"] - at, at - p["hi"]), 0))) for p in pieces]
    stem = pieces[int(np.argmin(gap))]["name"].rsplit(".", 1)[0]
    return named(pieces, [stem], "failure")


# -- the run -----------------------------------------------------------------------------------------------------

def model_xml(pieces: list[dict[str, Any]], floor_z: float, gap: float, dt: float, friction: float, impact: Mapping[str, Any] | None,
              contact: float = CONTACT_S) -> str:
    assets, bodies = [], []
    nums = lambda a: " ".join(f"{x:.9g}" for x in np.ravel(a))  # noqa: E731
    for i, p in enumerate(pieces):
        ten = p["I"]
        inertial = (f'<inertial pos="0 0 0" mass="{p["mass"]:.9g}" fullinertia="'
                    f'{nums([ten[0, 0], ten[1, 1], ten[2, 2], ten[0, 1], ten[0, 2], ten[1, 2]])}"/>')
        if p["box"]:
            half = [max(s / 2 - gap, s / 4) for s in p["box"]]
            geom = f'<geom type="box" size="{nums(half)}" quat="{math.cos(p["yaw"] / 2):.9g} 0 0 {math.sin(p["yaw"] / 2):.9g}"/>'
        else:
            size = p["hi"] - p["lo"]
            assets.append(f'<mesh name="m{i}" vertex="{nums((p["verts"] - p["c"]) * np.maximum(1 - 2 * gap / size, 0.5))}"/>')
            geom = f'<geom type="mesh" mesh="m{i}"/>'
        bodies.append(f'<body name="{p["name"]}" pos="{nums(p["c"])}"><freejoint/>{inertial}{geom}</body>')
    tendon = ""
    if impact:
        bodies.append(f'<body name="impactor" pos="{nums(impact["pos"])}"><freejoint/><geom type="sphere" '
                      f'size="{impact["radius_m"]:g}" mass="{impact["mass_kg"]:g}"/><site name="hook"/></body>')
        if impact.get("anchor"):
            long = float(np.linalg.norm(np.subtract(impact["anchor"], impact["pos"])))
            bodies.append(f'<site name="anchor" pos="{nums(impact["anchor"])}"/>')
            tendon = (f'<tendon><spatial limited="true" range="0 {long:.9g}" solreflimit="{4 * dt:g} 1"><site site="anchor"/>'
                      '<site site="hook"/></spatial></tendon>')
    solver = 'solver="CG" iterations="40"' if len(pieces) > MANY else 'iterations="20"'
    return "\n".join([
        '<mujoco model="collapse">', '<compiler balanceinertia="true"/>', '<size memory="2G"/>',
        f'<option timestep="{dt:g}" gravity="0 0 -{G}" {solver} tolerance="1e-7"/>',
        f'<default><geom friction="{friction:g} 0.005 0.0001" solref="{max(contact, 4 * dt):g} 1.2"/></default>',
        "<asset>", *assets, "</asset>", "<worldbody>",
        f'<geom name="floor" type="plane" size="0 0 1" pos="0 0 {floor_z:.9g}"/>', *bodies, "</worldbody>", tendon, "</mujoco>", ""])


def simulate(spec: Mapping[str, Any], params: Mapping[str, Any]) -> dict[str, Any]:
    import mujoco  # noqa: PLC0415 - the graphics interpreter's

    doc = _known(spec, ("frame", "wall", "elements", "material", "materials", "joint", "connection", "fixed_base", "gap_m", "friction", "dt_s",
                        "damping", "triggers"), "structure")
    pieces, materials = load_pieces(doc, params.get("pieces") or [])
    n = len(pieces)
    floor_z = min(float(p["lo"][2]) for p in pieces)
    top_z = max(float(p["hi"][2]) for p in pieces)
    size = max(float(np.ptp(np.array([q for p in pieces for q in (p["lo"], p["hi"])]), axis=0).max()), 1e-9)
    # small models get a small gap: 5 percent of the smallest piece's cube root, 2 mm at most
    gap = _num(doc, "gap_m", min(0.002, 0.05 * min(p["volume"] for p in pieces) ** (1 / 3)), 0, 0.05, "structure")
    dt = _num(doc, "dt_s", None, 0.00002, 0.002, "structure") if "dt_s" in doc else None
    tall = top_z - floor_z > TALL_M
    if tall and dt is None:
        dt = DT_RANGE[0]
    fixed = dt is not None
    zeta = _num(doc, "damping", 0.05, 0, 1, "structure")
    override, connection = ({k: _num(doc[key], k, None, 0, 1e6, key) for k in _known(doc.get(key, {}), JOINT_KEYS, key)}
                            for key in ("joint", "connection"))
    rows = find_joints(pieces, materials, override, floor_z if doc.get("fixed_base", True) else None, 1e-5 * size, connection)
    rows = [r for r in rows if min(r[k] for k in STRENGTHS) > 0]     # a zero strength is a dry joint: contact only
    joints = Joints(rows, pieces, dt, 0.1)
    dt = joints.dt
    trig = _known(doc.get("triggers", {}), ("remove", "impact", "blast", "ground"), "triggers")
    gone_at: dict[int, float] = {}               # when each removed piece goes: a demolition takes its lines in turn
    if "remove" in trig:
        for r in trig["remove"] if isinstance(trig["remove"], list) else [trig["remove"]]:
            r = _known(r, ("names", "at_s"), "triggers.remove")
            if not isinstance(r.get("names"), list):
                P.fail("triggers.remove.names is a list of element names")
            at = _num(r, "at_s", 0, 0, 1e4, "triggers.remove")
            for i in named(pieces, r["names"], "triggers.remove"):
                gone_at[i] = min(at, gone_at.get(i, at))
    if params.get("failure"):
        first = min(gone_at.values(), default=0.0)
        for i in failed_member(read_json(params["failure"]), pieces):
            gone_at.setdefault(i, first)
    waiting = sorted(gone_at, key=lambda i: gone_at[i])
    impact = None
    if "impact" in trig:
        i = _known(trig["impact"], ("radius_m", "mass_kg", "pos", "vel", "anchor"), "triggers.impact")
        impact = {"radius_m": _num(i, "radius_m", None, 1e-3, 100, "triggers.impact"),
                  "mass_kg": _num(i, "mass_kg", None, 1e-3, 1e9, "triggers.impact"),
                  "pos": _vec(i, "pos", None, 3, "triggers.impact"), "vel": _vec(i, "vel", [0, 0, 0], 3, "triggers.impact"),
                  "anchor": _vec(i, "anchor", None, 3, "triggers.impact") if "anchor" in i else None}
    blast = Blast(trig["blast"], pieces, rows) if "blast" in trig else None
    ground = ground_motion(trig.get("ground", {}), params.get("ground")) if ("ground" in trig or params.get("ground")) else None

    move, spin, hz = rest_state(joints)
    # a threaded solver's last bits differ from run to run, and a collapse is chaotic: start from rounded numbers
    move, spin = np.round(move, 9), np.round(spin, 9)
    friction = _num(doc, "friction", 0.6, 0, 5, "structure")
    model = mujoco.MjModel.from_xml_string(model_xml(pieces, floor_z, gap, dt, friction, impact,
                                                      TALL_CONTACT_S if tall else CONTACT_S))
    data = mujoco.MjData(model)
    bodies = n + (impact is not None)
    qpos, qvel = data.qpos.reshape(bodies, 7), data.qvel.reshape(bodies, 6)
    centre = np.array([p["c"] for p in pieces])
    qpos[:n, :3] = centre + move
    half = np.concatenate([np.ones((n, 1)), spin / 2], axis=1)
    qpos[:n, 3:] = half / np.linalg.norm(half, axis=1, keepdims=True)
    if impact:
        qvel[n, :3] = impact["vel"]
    frames, fps = int(params.get("frames", 96)), int(params.get("fps", 24))
    first_dt = dt
    mass = np.append(joints.mass, impact["mass_kg"]) if impact else joints.mass.copy()
    xs, qs = np.zeros((n + 1, 3)), np.tile([1.0, 0, 0, 0], (n + 1, 1))
    vs, ws = np.zeros((n + 1, 3)), np.zeros((n + 1, 3))
    vert_body = np.concatenate([np.full(len(p["verts"]), i) for i, p in enumerate(pieces)])
    vert = np.concatenate([p["verts"] - p["c"] for p in pieces])
    drag = 2 * zeta * 2 * math.pi * hz[0] if ground is not None and hz else 0.0
    if ground is not None:
        g_t, g_a, g_axis = ground
    pushed = blast is not None or ground is not None
    track = np.empty((frames, bodies, 7), dtype=np.float64)
    speed_log = np.empty((frames, bodies, 6), dtype=np.float64)
    touch = np.zeros((frames, n), dtype=bool)
    breaks: list[dict[str, Any]] = []
    energy, work, deepest, resting, rest_use, drift, lowest = [], 0.0, 0.0, 0.0, None, 0.0, float("inf")
    lost = np.full(n, np.inf)
    high = np.array([p["hi"][2] for p in pieces]) >= top_z - 1e-6 * size
    parked = np.zeros(n, dtype=bool)
    loaded = np.array([i for i, p in enumerate(pieces) if p["load"] > 0], dtype=int)      # panels whose floor load still rides
    slides, shed, hinges = 1 / math.sqrt(1 + friction ** 2), 0.0, {}
    diverged = [int(getattr(mujoco.mjtWarning, f"mjWARN_BADQ{k}")) for k in ("POS", "VEL", "ACC")]
    clock = time.perf_counter()
    # until a removal, a blast or a shake begins, a structure that holds in its solved static state only stands: no step is spent on it
    begins = [*gone_at.values(), *([blast.at] if blast is not None else []), *([float(g_t[0])] if ground is not None else [])]
    held = min(frames - 1, math.floor(min(begins) * fps + 1e-9)) if begins and impact is None and joints.grounded().all() else 0
    if held:
        asked = joints.forces(np.vstack([qpos[:, :3], np.zeros(3)]), np.vstack([qpos[:, 3:], [1.0, 0, 0, 0]]), vs, ws)[2]
        held = held if max(float(asked.max(initial=0)), joints.stress) < 1 else 0

    def state() -> None:
        xs[:n], qs[:n] = qpos[:n, :3], qpos[:n, 3:]
        vs[:n] = qvel[:n, :3]
        ws[:n] = turn(qs[:n], qvel[:n, 3:])

    def steps() -> Any:
        """(frame, step in it, steps a frame): the step grows as the stiff joints go, unless dt_s or the height fixed it."""
        whole, each = -1, 1
        for frame in range(frames):
            if frame < held:
                yield frame, 0, max(1, math.ceil(1 / (fps * first_dt) - 1e-6))
                continue
            if len(joints.id) != whole:
                whole = len(joints.id)
                each = max(1, math.ceil(1 / (fps * (first_dt if fixed else joints.step())) - 1e-6))
            for sub in range(each if frame < frames - 1 else 1):
                yield frame, sub, each

    for frame, sub, each in steps():
        if sub == 0:
            dt = 1 / (fps * each)
            model.opt.timestep = dt
        t = frame / fps + sub * dt
        # MuJoCo puts a diverged state back to its start and goes on: its counters are the only sign
        if sub == 0 and (any(data.warning[k].number for k in diverged) or not np.isfinite(qpos).all()):
            P.fail(f"the run diverged before {t:.3f} s: lower dt_s, or make the hit softer", "PHYSICS_DIVERGED")
        if sub == 0:
            leaving = loaded[:0]
        if sub == 0 and len(loaded):
            down = np.zeros(n + 1, dtype=bool)
            if data.ncon:
                pair = model.geom_bodyid[data.contact.geom]
                on = pair[(pair == 0).any(axis=1) & (data.contact.dist < 0.001)].max(axis=1, initial=0) - 1
                down[on[(on >= 0) & (on < n)]] = True
            q = qpos[loaded, 3:]
            off = loaded[(1 - 2 * (q[:, 1] ** 2 + q[:, 2] ** 2) < slides) | down[loaded]]
            loaded = np.setdiff1d(loaded, off)
            leaving, rate = off, joints.bare[off] ** (1 / each)
            joints.bare[off] = 1
        if len(leaving):                        # it slides off over one frame: a panel lightened in one step is kicked by its contacts
            speed, spin_w = qvel[leaving, :3], qvel[leaving, 3:]
            here = joints.mass[leaving] * (0.5 * (speed ** 2).sum(axis=1) + G * (qpos[leaving, 2] - floor_z))
            shed += float(((1 - rate) * (here + 0.5 * np.einsum("ni,nij,nj->n", spin_w, joints.tensor[leaving], spin_w))).sum())
            joints.mass[leaving] *= rate
            joints.tensor[leaving] *= rate[:, None, None]
            mass[leaving] = joints.mass[leaving]
            model.body_subtreemass[0] += float((model.body_mass[leaving + 1] * (rate - 1)).sum())
            for name, power in (("body_mass", 1), ("body_subtreemass", 1), ("body_inertia", 1), ("body_invweight0", -1)):
                field = getattr(model, name)
                field[leaving + 1] *= rate.reshape(-1, *[1] * (field.ndim - 1)) ** power
            dofs = (leaving[:, None] * 6 + np.arange(6)).ravel()       # every body before the ball is a free one
            model.dof_invweight0[dofs] /= np.repeat(rate, 6)
            model.dof_M0[dofs] *= np.repeat(rate, 6)
        if waiting and t >= gone_at[waiting[0]] - 1e-9:
            now = [i for i in waiting if t >= gone_at[i] - 1e-9]
            waiting = waiting[len(now):]
            parked[now] = True
            loaded = np.setdiff1d(loaded, now)
            qpos[now, 0] += 1000.0 * max(1.0, size / 100)       # out of the scene at its own height: no energy change
            qvel[now] = 0
            joints.keep(~(parked[joints.a] | np.append(parked, False)[joints.b]))
        state()
        f, tq, use, mode, elastic = joints.forces(xs, qs, vs, ws)
        if rest_use is None:
            rest_use = max(float(use.max(initial=0)), joints.stress)
        for k in joints.yielded:
            hinges.setdefault(int(k), round(t, 5))
        snap = use >= 1
        if snap.any():
            for k in np.nonzero(snap)[0]:
                a, b = int(joints.a[k]), int(joints.b[k])
                breaks.append({"t_s": round(t, 5), "a": pieces[a]["name"], "b": pieces[b]["name"] if b < n else "ground",
                               "mode": MODES[mode[k]], "utilisation": P._f(use[k]), "area_m2": P._f(joints.area[k]),
                               "at_m": [P._f(v) for v in xs[a] + turn(qs[a:a + 1], joints.ra[k:k + 1])[0]]})
                lost[a] = min(lost[a], t) if np.isinf(lost[a]) else lost[a]
                if b < n:
                    lost[b] = min(lost[b], t) if np.isinf(lost[b]) else lost[b]
            joints.keep(~snap)
            f, tq, _, _, elastic = joints.forces(xs, qs, vs, ws)
        outer = np.zeros((n, 3))
        if ground is not None:
            outer -= joints.mass[:, None] * np.interp(t, g_t, g_a, left=0, right=0) * g_axis
            if not breaks:
                outer -= drag * joints.mass[:, None] * vs[:n]
                drift = max(drift, float(np.linalg.norm(xs[:n][high, :2] - (centre + move)[high, :2], axis=1).max()))
        if blast is not None and blast.at <= t <= blast.end:
            bf, bt = blast.forces(t, qs, n)
            outer += bf
            tq = tq + bt
        f = f + outer
        if parked.any():
            f[parked], tq[parked] = [0, 0, 0], 0
            f[parked, 2] = joints.mass[parked] * G
        if data.ncon:
            sunk = float(data.contact.dist.min())
            deepest = min(deepest, sunk)
            if t >= (frames - 1) / fps - RESTING_S:
                resting = min(resting, sunk)
        if sub == 0:
            i = frame
            track[i], speed_log[i] = qpos, qvel
            z = xs[vert_body, 2] + turn(qs[vert_body], vert)[:, 2]
            lowest = min(lowest, float(z.min()))
            if data.ncon:
                on = data.contact.geom[data.contact.dist < 0.001].ravel()
                on = model.geom_bodyid[on] - 1
                touch[i, on[(on >= 0) & (on < n)]] = True
            local = qvel[:n, 3:]
            kinetic = 0.5 * float((mass * (qvel[:, :3] ** 2).sum(axis=1)).sum()
                                  + np.einsum("ni,nij,nj->", local, joints.tensor, local))
            energy.append((t, kinetic, float((mass * G * (qpos[:, 2] - floor_z)).sum()), elastic, work, shed))
        if frame == frames - 1:
            break
        if frame < held:
            continue
        data.xfrc_applied[1:n + 1, :3], data.xfrc_applied[1:n + 1, 3:] = f, tq
        mujoco.mj_step(model, data)
        if parked.any():
            qvel[:n][parked] = 0
        if pushed:
            work += float((outer * (vs[:n] + qvel[:n, :3]) / 2).sum() * dt)
    ran = time.perf_counter() - clock
    return {"pieces": pieces, "track": track, "speed": speed_log, "touch": touch, "breaks": breaks, "energy": np.array(energy),
            "deepest": deepest, "resting": resting, "lowest": lowest - floor_z, "rest_use": rest_use or 0.0, "hz": hz, "rows": rows, "joints": joints,
            "drift": drift, "height": top_z - floor_z, "gone_at": gone_at, "lost": lost, "dt": first_dt, "fps": fps,
            "ran": ran, "model": model, "impact": impact, "floor_z": floor_z,
            "held": held, "load_left": float(sum(pieces[i]["load"] for i in loaded)), "hinges": hinges, "mujoco": mujoco.__version__, "ground": ground}


# -- outputs -----------------------------------------------------------------------------------------------------

def dust_rows(speed: np.ndarray, touch: np.ndarray, lost: np.ndarray, volume: np.ndarray, fps: int, above: float,
              after_break_s: float = 0.2) -> np.ndarray:
    """[frame, piece] emission, 0 to 1: only while a piece moves faster than ``above`` m/s and either touches something or
    broke a joint in the last ``after_break_s``; it grows with speed over the threshold and with the piece's face size."""
    t = np.arange(len(speed))[:, None] / fps
    fresh = (t >= lost - 0.5 / fps) & (t <= lost + after_break_s + 0.5 / fps)
    share = np.clip((speed - above) / (3 * above), 0, 1) * (volume / volume.max()) ** (2 / 3)
    return np.where((speed > above) & (touch | fresh), share, 0.0)


def crumb_rows(breaks: Sequence[Mapping[str, Any]], pieces: list[dict[str, Any]], track: np.ndarray, speed: np.ndarray, fps: int,
               floor: float, count: int) -> list[dict[str, Any]]:
    """Up to ``count`` crumbs (12 a break at most) thrown from the broken joints, the larger joints throwing more: each flies free from its joint with
    its piece's speed and a little scatter, and stops on the floor. They touch no debris. Sizes follow a power law (many
    small, few large) up to a fifth of the median piece's cube root."""
    if not breaks or not count:
        return []
    rng, index = np.random.default_rng(0), {p["name"]: i for i, p in enumerate(pieces)}
    area = np.array([b["area_m2"] for b in breaks])
    big = float(np.median([p["volume"] for p in pieces])) ** (1 / 3) / 5
    out = []
    for k in np.sort(rng.choice(len(breaks), min(count, 12 * len(breaks)), p=area / area.sum())):
        b = breaks[k]
        i, first = index[b["a"]], math.ceil(b["t_s"] * fps - 1e-6)
        if first >= len(track):
            continue
        size = big / 6 * (1 - rng.random() * (1 - 6 ** -2.0)) ** -0.5
        v = speed[min(first + 1, len(speed) - 1), i, :3]
        v = v + rng.standard_normal(3) * (0.25 * float(np.linalg.norm(v)) + 0.5 * math.sqrt(G * big))
        x = np.array(b["at_m"]) + rng.uniform(-0.4, 0.4, 3) * math.sqrt(area[k])
        rest = floor + size / 2
        x[2] = max(x[2], rest)
        land = (v[2] + math.sqrt(v[2] ** 2 + 2 * G * (x[2] - rest))) / G
        t = np.arange(first, len(track)) / fps - b["t_s"]
        t = np.minimum(t[: int(np.searchsorted(t, land)) + 1], land)
        path = x + v * t[:, None] - np.array([0, 0, G / 2]) * t[:, None] ** 2
        out.append({"frame": first + 1, "size_m": round(size, 6), "material": pieces[i]["material"], "sliver": pieces[i].get("grain") is not None,
                    "path": np.round(path, 5).tolist()})
    return out


def glb(pieces: list[dict[str, Any]], track: np.ndarray, fps: int, gone_at: Mapping[int, float]) -> bytes:
    """An animated binary glTF: one mesh and node a piece, y up as the format wants, nothing shared but the clock."""
    blob, views, accessors, meshes, nodes, samplers, channels = bytearray(), [], [], [], [], [], []

    def put(a: np.ndarray, kind: str, bounds: bool = False) -> int:
        raw = np.ascontiguousarray(a, dtype="<f4").tobytes()
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(raw)})
        blob.extend(raw)
        accessors.append({"bufferView": len(views) - 1, "componentType": 5126, "count": len(a), "type": kind,
                          **({"min": np.atleast_1d(np.float32(a).min(axis=0)).tolist(),
                              "max": np.atleast_1d(np.float32(a).max(axis=0)).tolist()} if bounds else {})})
        return len(accessors) - 1

    up = lambda v: np.stack([v[..., 0], v[..., 2], -v[..., 1]], axis=-1)  # noqa: E731
    names = sorted({p["material"] for p in pieces})
    clock = put(np.arange(len(track)) / fps, "SCALAR", True)
    for i, p in enumerate(pieces):
        parts = []
        for inside in (False, True):                 # the faces a break bares get their own material
            pos, nrm = [], []
            for k0, (f, (normal, _)) in enumerate(zip(p["faces"], p["planes"])):
                if (k0 in p["inner"]) is inside:
                    for k in range(1, len(f) - 1):
                        pos += [f[0] - p["c"], f[k] - p["c"], f[k + 1] - p["c"]]
                        nrm += [normal] * 3
            if pos:
                parts.append({"attributes": {"POSITION": put(up(np.array(pos)), "VEC3", True), "NORMAL": put(up(np.array(nrm)), "VEC3")},
                              "material": 2 * names.index(p["material"]) + inside})
        meshes.append({"name": p["name"], "primitives": parts})
        x, q = up(track[:, i, :3]), track[:, i, 3:].copy()
        flip = np.cumprod(np.where((q[1:] * q[:-1]).sum(axis=1) < 0, -1, 1))
        q[1:] *= flip[:, None]
        turned = np.concatenate([up(q[:, 1:]), q[:, :1]], axis=1)
        nodes.append({"name": p["name"], "mesh": i, "translation": np.float32(x[0]).tolist(), "rotation": np.float32(turned[0]).tolist()})
        put_channels = [("translation", x, "VEC3", "LINEAR"), ("rotation", turned, "VEC4", "LINEAR")]
        if i in gone_at:
            shown = (np.arange(len(track)) / fps < gone_at[i] - 1e-9).astype(float)
            put_channels = [("scale", np.repeat(shown[:, None], 3, axis=1), "VEC3", "STEP")]
        for path, arr, kind, how in put_channels:
            samplers.append({"input": clock, "output": put(arr, kind), "interpolation": how})
            channels.append({"sampler": len(samplers) - 1, "target": {"node": i, "path": path}})
    shades = {"steel": [0.25] * 3, "masonry": [0.42, 0.2, 0.13], "wood": [0.42, 0.27, 0.15], "glass": [0.7] * 3,
              "gingerbread": [0.36, 0.16, 0.06]}
    doc = {"asset": {"version": "2.0", "generator": "Render Box structure.collapse"}, "scene": 0,
           "scenes": [{"nodes": list(range(len(nodes)))}], "nodes": nodes, "meshes": meshes, "accessors": accessors,
           "bufferViews": views, "buffers": [{"byteLength": len(blob)}],
           "materials": [{"name": m + inside, "pbrMetallicRoughness": {"baseColorFactor": [
                              *(min(1.0, (1.6 if inside else 1.0) * v) for v in shades.get(m, [0.55] * 3)), 1.0],
                                                               "metallicFactor": 1.0 if m == "steel" else 0.0,
                                                               "roughnessFactor": 0.85}} for m in names for inside in ("", " inside")],
           "animations": [{"name": "collapse", "samplers": samplers, "channels": channels}]}
    text = json.dumps(doc, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    return (struct.pack("<III", 0x46546C67, 2, 28 + len(text) + len(blob)) + struct.pack("<II", len(text), 0x4E4F534A) + text
            + struct.pack("<II", len(blob), 0x004E4942) + bytes(blob))


def run(spec: Mapping[str, Any]) -> dict[str, Any]:
    import mujoco  # noqa: PLC0415

    started = time.perf_counter()
    params = spec["params"]
    r = simulate(read_json(params["structure"]), params)
    pieces, track, fps, n = r["pieces"], r["track"], r["fps"], len(r["pieces"])
    frames, live = len(track), np.array([i not in r["gone_at"] for i in range(n)])
    out = P.OUT
    out.mkdir(exist_ok=True)
    (out / "collapse.glb").write_bytes(glb(pieces, track[:, :n], fps, r["gone_at"]))
    mujoco.mj_saveLastXML(str(out / "model.xml"), r["model"])
    clock = np.arange(frames) / fps
    qpos, qvel = track.reshape(1, frames, -1), r["speed"].reshape(1, frames, -1)
    P.write_trace({"row_id": np.array(["collapse"]), "t": clock, "qpos": qpos, "qvel": qvel, "final_qpos": qpos[:, -1],
                   "final_qvel": qvel[:, -1]}, out / "rows.npz")
    fast = np.linalg.norm(r["speed"][:, :n, :3], axis=2)
    volume = np.array([p["volume"] for p in pieces])
    above = float(params.get("dust_speed", 1.0))
    dust = dust_rows(fast * live, r["touch"], r["lost"], volume, fps, above)
    columns = ["x", "y", "z", "qw", "qx", "qy", "qz"]
    ball = {"radius_m": r["impact"]["radius_m"], "track": np.round(track[:, n], 5).tolist()} if r["impact"] else None
    (out / "tracks.json").write_text(json.dumps({
        "fps": fps, "frames": frames, "columns": columns, "floor_z": r["floor_z"], "impactor": ball,
        "removed": {"names": [pieces[i]["name"] for i in r["gone_at"]], "at_s": list(r["gone_at"].values())},
        "pieces": [{"name": p["name"], "material": p["material"], "volume_m3": P._f(p["volume"]), "mass_kg": P._f(p["own"]), "load_kg": P._f(p["load"]),
                    "grain": None if p["grain"] is None else np.round(p["grain"], 6).tolist(),
                    "track": np.round(track[:, i], 5).tolist()} for i, p in enumerate(pieces)]}))
    (out / "dust.json").write_text(json.dumps({
        "schema": "render.debris_dust.v1", "fps": fps, "frames": frames, "speed_above_m_s": above, "wind_m_s": params.get("wind", [0.0, 0.0]),
        "total": [P._f(x) for x in dust.sum(axis=1)],
        "pieces": {pieces[i]["name"]: [round(float(x), 3) for x in dust[:, i]] for i in np.nonzero(dust.any(axis=0))[0]},
        "crumbs": crumb_rows(r["breaks"], pieces, track, r["speed"], fps, r["floor_z"], int(params.get("crumbs", 0)))}))
    shutil.copyfile(Path(__file__).with_name("blender_collapse_scene.py"), out / "scene.py")
    breaks = r["breaks"]
    when, yielded = np.array([b["t_s"] for b in breaks]), np.array(sorted(r["hinges"].values()))
    (out / "breaks.json").write_text(json.dumps({
        "joints": len(r["rows"]), "broken": len(breaks), "yielded": len(r["hinges"]),
        "yielded_by_frame": [int((yielded <= t + 1e-9).sum()) for t in clock], "by_mode": {m: sum(b["mode"] == m for b in breaks) for m in MODES},
        "broken_by_frame": [int((when <= t + 1e-9).sum()) for t in clock], "breaks": breaks}, indent=1))
    e = r["energy"]
    total = e[:, 1:4].sum(axis=1) - e[:, 4] + e[:, 5]
    # the largest climb of the ledger (kinetic, potential and elastic, less work put in, and what the floor load took with it)
    # as a share of its start
    rise = float((total - np.minimum.accumulate(total)).max() / max(e[0, 1:4].sum(), 1e-9))
    fell = (track[0, :n, 2] - track[:, :n, 2]) * live
    down = np.nonzero((fell > min(0.2, 0.1 * r["height"])).any(axis=1))[0]
    moving = fast[-1] * live
    centre = np.array([p["c"] for p in pieces])[:, :2].mean(axis=0)
    reach = np.linalg.norm(track[-1, :n, :2][live] - centre, axis=1)
    settled = bool(moving.max() < REST_M_S)
    report = {
        "op": "structure.collapse", "engine": "MuJoCo contact, own elastic joints", "versions": {"mujoco": r["mujoco"], "numpy": np.__version__},
        "pieces": n, "chips_dropped": len(params.get("pieces") or []) - sum(p["cut"] for p in pieces), "joints": len(r["rows"]), "frames": frames, "fps": fps, "dt_s": P._f(r["dt"]), "stood_still_s": P._f(r["held"] / fps),
        "mass_kg": P._f(sum(p["own"] for p in pieces)), "floor_load_kg": P._f(sum(p["load"] for p in pieces)),
        "floor_load_still_riding_kg": P._f(r["load_left"]), "natural_hz": [P._f(x) for x in r["hz"]],
        "rest_utilisation_max": P._f(r["rest_use"]), "stands_at_rest": r["rest_use"] < 1,
        "stiffness_kept_min": {k: P._f(v) for k, v in r["joints"].kept.items()},
        "yielded": len(r["hinges"]), "first_yield_s": min(r["hinges"].values(), default=None), "broken": len(breaks), "first_break_s": breaks[0]["t_s"] if breaks else None,
        "last_break_s": breaks[-1]["t_s"] if breaks else None, "first_break": breaks[0] if breaks else None,
        "collapse_start_s": P._f(clock[down[0]]) if len(down) else None,
        "pieces_fallen_half_m": int((fell[-1] > 0.5).sum()), "debris_radius_m": P._f(reach.max()),
        "peak_drift_ratio": P._f(r["drift"] / r["height"]) if r["ground"] is not None else None,
        "energy_rise_rel": P._f(rise), "energy_by_frame_j": {
            k: [P._f(x) for x in e[:, c]] for c, k in enumerate(("t_s", "kinetic", "potential", "elastic", "work_in", "left_with_floor_load")) if c}, "deepest_contact_m": P._f(r["deepest"]), "resting_contact_m": P._f(r["resting"]), "lowest_point_m": P._f(r["lowest"]),
        "final_speed_max_m_s": P._f(moving.max()), "pieces_still_moving": int((moving >= REST_M_S).sum()), "settled": settled,
        "warnings": [w for w, on in (
            ("a joint is past its limit under the structure's own weight: raise its section or strength", r["rest_use"] >= 1),
            ("energy rose more than 2 percent: lower dt_s", rise > 0.02),
            ("a piece went under the floor: lower dt_s", r["lowest"] < -min(SINK_M, 0.05 * r["height"])),
            ("pieces still move on the last frame: ask for more frames", not settled),
            ("joints were softened below a tenth to keep the step stable: lower dt_s", min(r["joints"].kept.values()) < 0.1)) if on],
        "determinism": "the same inputs on one machine class give the same run"}
    (out / "report.json").write_text(json.dumps(report, sort_keys=True, indent=1))
    print(f"COLLAPSE pieces {n} joints {len(r['rows'])} broken {len(breaks)} stepped {r['ran']:.1f} s, "
          f"call {time.perf_counter() - started:.1f} s", flush=True)
    return report


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] != "simulate":
        print("usage: collapse.py simulate <spec json>", file=sys.stderr)
        return 2
    spec = json.loads(argv[1])
    return P.run_verb(lambda: run(spec))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
