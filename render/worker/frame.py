"""``structure.frame``: frames and trusses solved member by member, and the first member to fail (PyNite, MIT, on CPU).

``frame.py frame <spec json>`` reads ``model``, a ``.json`` in SI units with z up::

    {"nodes": {"A": [x, y, z], ...},
     "materials": {"steel": {"young": Pa, "poisson": 0.3, "density": kg/m3, "yield": Pa}},
     "sections": {"tube": {"shape": "pipe", "d": 0.1, "t": 0.005}, ...},   # round, pipe, rect, box, i, or raw figures
     "members": [{"name": "C1", "i": "A", "j": "B", "section": "tube", "material": "steel",
                  "ends": "fixed" | "pinned" | "pin-fixed" | "fixed-pin", "k": 1, "roll": 0, "mass_per_m": 0}],
     "supports": {"A": "fixed" | "pinned" | ["x", "z", "rx"]},
     "loads": [{"node": "B", "force": [N, N, N], "moment": [..]}, {"member": "C1", "per_m": [N/m, ..], "from", "to"},
               {"member": "C1", "at": m, "force": [..]}],               # each with an optional "case", default "load"
     "gravity": 9.81, "combos": {"service": {"load": 1, "self": 1}}, "masses": {"B": kg}}

PyNite solves the forces and deflections (linear, or P-delta). Every member is cut into ``divide`` segments, so its
own bow is seen. The buckling factors and natural frequencies come from this file's assembly over the same segments:
elastic, geometric and consistent-mass matrices, a pinned end condensed out of all three by the elastic one. PyNite's
axes have y up, so a point (x, y, z) goes in as (x, z, -y) and comes back; a member's local z is horizontal, so ``iz``
resists bending in the vertical plane. An upright member's ``h`` lies along x (``roll``, in degrees, turns it).

``out/failure.json`` (``structure.failure/1``) lists the members by the multiple of the loads at which each fails: the
smaller of yield (axial, bending and torsion stress at the worst station) and Euler buckling over ``k`` times the
length. It is linear: the loads scale together, and nothing is redistributed after the first member goes.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import sys
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cad_mesh as cm  # noqa: E402
import fem  # noqa: E402

P, rr = fem.P, fem.rr
TOOL = "render-box frame v1"
FAILURE_SCHEMA = "structure.failure/1"
MEMBERS_MAX, SEGMENTS_MAX = 2000, 6000
STATIONS = 9
AXES = {"x": "DX", "y": "DZ", "z": "DY", "rx": "RX", "ry": "RZ", "rz": "RY"}
SUPPORTS = {"fixed": tuple(AXES), "pinned": ("x", "y", "z")}
ENDS = {"fixed": (False, False), "pinned": (True, True), "pin-fixed": (True, False), "fixed-pin": (False, True)}
DOFS = ("DX", "DY", "DZ", "RX", "RY", "RZ")


def code_digest() -> str:
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def to_solver(v: Sequence[float]) -> tuple[float, float, float]:
    return float(v[0]), float(v[2]), -float(v[1])


def from_solver(v: Sequence[float]) -> list[float]:
    return [float(v[0]), -float(v[2]), float(v[1])]


def vector(value: Any, what: str) -> list[float]:
    if not isinstance(value, list) or len(value) != 3 or not all(
            isinstance(c, (int, float)) and not isinstance(c, bool) and math.isfinite(c) for c in value):
        P.fail(f"{what} is three finite numbers, [x, y, z]")
    return [float(c) for c in value]


def number(row: Mapping[str, Any], key: str, what: str, default: float | None = None, least: float = 0.0,
           strict: bool = True) -> float:
    value = row.get(key, default)
    if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value) \
            or (value <= least if strict else value < least):
        P.fail(f"{what}.{key} is a number {'above' if strict else 'at least'} {least:g}")
    return float(value)


def section(row: Any, what: str) -> dict[str, float]:
    """Area, second moments, torsion constant and the outer distances of one section, in metres."""
    if not isinstance(row, dict):
        P.fail(f"{what} is an object: a shape with its sizes, or area, iy, iz, j, cy and cz")
    shape = row.get("shape")
    if shape is None:
        return {k: number(row, k, what) for k in ("area", "iy", "iz", "j", "cy", "cz")}
    if shape in ("round", "pipe"):
        d = number(row, "d", what)
        t = number(row, "t", what) if shape == "pipe" else d / 2
        if t > d / 2:
            P.fail(f"{what}.t is at most half of d")
        inner = d - 2 * t
        i = math.pi * (d ** 4 - inner ** 4) / 64
        return {"area": math.pi * (d * d - inner * inner) / 4, "iy": i, "iz": i, "j": 2 * i, "cy": d / 2, "cz": d / 2}
    if shape not in ("rect", "box", "i"):
        P.fail(f"{what}.shape is round, pipe, rect, box or i; or leave it out and give area, iy, iz, j, cy and cz")
    b, h = number(row, "b", what), number(row, "h", what)
    out = {"cy": h / 2, "cz": b / 2}
    if shape == "rect":
        long, short = max(b, h), min(b, h)
        j = long * short ** 3 * (1 / 3 - 0.21 * short / long * (1 - (short / long) ** 4 / 12))
        return {"area": b * h, "iz": b * h ** 3 / 12, "iy": h * b ** 3 / 12, "j": j, **out}
    if shape == "box":
        t = number(row, "t", what)
        if t >= min(b, h) / 2:
            P.fail(f"{what}.t is less than half the smaller side")
        bi, hi = b - 2 * t, h - 2 * t
        bm, hm = b - t, h - t
        return {"area": b * h - bi * hi, "iz": (b * h ** 3 - bi * hi ** 3) / 12, "iy": (h * b ** 3 - hi * bi ** 3) / 12,
                "j": 2 * t * (bm * hm) ** 2 / (bm + hm), **out}
    tw, tf = number(row, "tw", what), number(row, "tf", what)
    if tw >= b or 2 * tf >= h:
        P.fail(f"{what}: the web is thinner than b and the two flanges thinner than h")
    web = h - 2 * tf
    return {"area": 2 * b * tf + web * tw, "iz": (b * h ** 3 - (b - tw) * web ** 3) / 12,
            "iy": (2 * tf * b ** 3 + web * tw ** 3) / 12, "j": (2 * b * tf ** 3 + (h - tf) * tw ** 3) / 3, **out}


def read_loads(loads: Any, nodes: Mapping[str, Any], members: Mapping[str, Mapping[str, Any]]) -> list[dict[str, Any]]:
    if not isinstance(loads, list):
        P.fail("model.loads is a list")
    clean = []
    for n, row in enumerate(loads):
        what = f"loads[{n}]"
        if not isinstance(row, dict) or (row.get("node") in nodes) == (row.get("member") in members):
            P.fail(f"{what} names one node or one member of the model")
        case = str(row.get("case", "load"))
        if row.get("node") in nodes:
            if "force" not in row and "moment" not in row:
                P.fail(f"{what} on a node has a force [N], a moment [N m] or both")
            clean.append({"case": case, "node": row["node"], "force": vector(row.get("force", [0, 0, 0]), f"{what}.force"),
                          "moment": vector(row.get("moment", [0, 0, 0]), f"{what}.moment")})
            continue
        length = members[row["member"]]["length"]
        if ("per_m" in row) == ("force" in row):
            P.fail(f"{what} on a member has per_m [N/m], or a force [N] with at (metres from end i)")
        if "per_m" in row:
            a, b = float(row.get("from", 0.0)), float(row.get("to", length))
            if not 0 <= a < b <= length * (1 + 1e-9):
                P.fail(f"{what}: from and to lie on the member, 0 to {length:.6g} m")
            clean.append({"case": case, "member": row["member"], "per_m": vector(row["per_m"], f"{what}.per_m"),
                          "from": a, "to": min(b, length)})
        else:
            at = number(row, "at", what, None, 0.0, strict=False)
            if at > length * (1 + 1e-9):
                P.fail(f"{what}.at lies on the member, 0 to {length:.6g} m")
            clean.append({"case": case, "member": row["member"], "force": vector(row["force"], f"{what}.force"),
                          "at": min(at, length)})
    return clean


def read_members(rows: Any, nodes: Mapping[str, Sequence[float]], sections: Mapping[str, Any],
                 materials: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
    if not isinstance(rows, list) or not rows or len(rows) > MEMBERS_MAX:
        P.fail(f"model.members is a list of 1 to {MEMBERS_MAX} members")
    members: dict[str, dict[str, Any]] = {}
    for n, row in enumerate(rows):
        if not isinstance(row, dict):
            P.fail(f"members[{n}] is an object with name, i, j, section and material")
        name = str(row.get("name", f"M{n + 1}"))
        what = f"member {name}"
        if name in members:
            P.fail(f"{what} is named twice: give each member its own name")
        for end in ("i", "j"):
            if row.get(end) not in nodes:
                P.fail(f"{what}.{end} names no node: {row.get(end)!r}")
        if row.get("section") not in sections or row.get("material") not in materials:
            P.fail(f"{what} names a section and a material the model declares")
        length = math.dist(nodes[row["i"]], nodes[row["j"]])
        if length <= 1e-9:
            P.fail(f"{what} has no length: its two nodes are at one place")
        ends = row.get("ends", "fixed")
        if ends not in ENDS:
            P.fail(f"{what}.ends is one of {', '.join(ENDS)}")
        members[name] = {"name": name, "i": row["i"], "j": row["j"], "section": row["section"],
                         "material": row["material"], "ends": ends, "length": length,
                         "k": number(row, "k", what, 1.0), "roll": float(row.get("roll", 0.0)),
                         "mass_per_m": number(row, "mass_per_m", what, 0.0, strict=False)}
    return members


def read_model(doc: Any) -> dict[str, Any]:
    """The model checked name by name; every refusal says which row and what to write there."""
    if not isinstance(doc, dict):
        P.fail("params.model is a JSON object with nodes, materials, sections, members, supports and loads")
    for key in ("nodes", "materials", "sections", "supports"):
        if not isinstance(doc.get(key), dict) or not doc[key]:
            P.fail(f"model.{key} is an object with at least one named row")
    nodes = {str(n): vector(p, f"nodes.{n}") for n, p in doc["nodes"].items()}
    sections = {str(n): section(s, f"sections.{n}") for n, s in doc["sections"].items()}
    materials = {}
    for name, row in doc["materials"].items():
        if not isinstance(row, dict):
            P.fail(f"materials.{name} is an object with young, poisson, density and yield")
        nu = number(row, "poisson", f"materials.{name}", 0.3, -1.0)
        if nu >= 0.5:
            P.fail(f"materials.{name}.poisson is below 0.5")
        young = number(row, "young", f"materials.{name}")
        materials[str(name)] = {"young": young, "poisson": nu, "shear": young / (2 * (1 + nu)),
                                "density": number(row, "density", f"materials.{name}", 0.0, strict=False),
                                "yield": None if row.get("yield") is None else number(row, "yield", f"materials.{name}")}
    members = read_members(doc.get("members"), nodes, sections, materials)
    supports = {}
    for node, held in doc["supports"].items():
        axes = SUPPORTS.get(held) if isinstance(held, str) else held
        if node not in nodes or not isinstance(axes, (list, tuple)) or not axes or any(a not in AXES for a in axes):
            P.fail(f"supports.{node} is a node's name with \"fixed\", \"pinned\" or a list from {', '.join(AXES)}")
        supports[node] = tuple(axes)
    loads = read_loads(doc.get("loads", []), nodes, members)
    gravity = number(doc, "gravity", "model", 9.81, 0.0, strict=False)
    cases = sorted({r["case"] for r in loads} | ({"self"} if gravity else set()))
    combos = doc.get("combos") or {"service": {c: 1.0 for c in cases}}
    if not isinstance(combos, dict) or not all(isinstance(f, dict) and f for f in combos.values()):
        P.fail("model.combos is {name: {case: factor}}, over at least one case: add a load, or leave gravity on")
    for name, factors in combos.items():
        for case, factor in factors.items():
            if case not in cases or isinstance(factor, bool) or not isinstance(factor, (int, float)):
                P.fail(f"combos.{name} weighs the cases {', '.join(cases)} by a number each; {case} is not one of them")
    masses = doc.get("masses", {})
    if not isinstance(masses, dict) or any(n not in nodes for n in masses):
        P.fail("model.masses is {node: kg}")
    return {"nodes": nodes, "materials": materials, "sections": sections, "members": members, "supports": supports,
            "loads": loads, "gravity": gravity, "combos": {str(k): dict(v) for k, v in combos.items()},
            "masses": {n: number(masses, n, "masses", None, 0.0, strict=False) for n in masses}}


# -- the PyNite model ----------------------------------------------------------------------------------------------------
def cuts(m: Mapping[str, Any], nodes: Mapping[str, Sequence[float]], others: np.ndarray, divide: int) -> int:
    """How many segments ``m`` is cut into: ``divide``, or a few more where a cut would land on another member
    (``others``, their two ends each), which PyNite would read as a joint: two braces that only cross stay apart."""
    a, b = np.asarray(nodes[m["i"]], float), np.asarray(nodes[m["j"]], float)
    for n in range(divide, divide + 8):
        if n == 1 or not len(others):
            return n
        inner = (a + (b - a) * (np.arange(1, n) / n)[:, None])[:, None]
        along = others[:, 1] - others[:, 0]
        t = np.clip(((inner - others[:, 0]) * along).sum(axis=2) / (along ** 2).sum(axis=1), 0, 1)
        if np.linalg.norm(inner - others[:, 0] - t[:, :, None] * along, axis=2).min() > 1e-4 * m["length"]:
            return n
    P.fail(f"member {m['name']} lies on another member: join them at shared nodes, or remove the double")


def build(model: Mapping[str, Any], divide: int) -> tuple[Any, dict[str, list[str]]]:
    """The PyNite model and each member's segment names in order from end i."""
    from Pynite import FEModel3D  # noqa: PLC0415

    fe = FEModel3D()
    nodes, members = model["nodes"], model["members"]
    for name, p in nodes.items():
        fe.add_node(name, *to_solver(p))
    for name, m in model["materials"].items():
        fe.add_material(name, m["young"], m["shear"], m["poisson"], m["density"])
    for name, s in model["sections"].items():
        fe.add_section(name, s["area"], s["iy"], s["iz"], s["j"])
    segments: dict[str, list[str]] = {}
    lines = np.asarray([[nodes[m["i"]], nodes[m["j"]]] for m in members.values()], float)
    for row, (name, m) in enumerate(members.items()):
        a, b = np.asarray(nodes[m["i"]], float), np.asarray(nodes[m["j"]], float)
        n = cuts(m, nodes, np.delete(lines, row, axis=0), divide)
        chain = [m["i"]]
        for k in range(1, n):
            p = a + (b - a) * k / n
            fe.add_node(f"{name}~{k}", *to_solver(p))
            chain.append(f"{name}~{k}")
        chain.append(m["j"])
        segments[name] = []
        pin_i, pin_j = ENDS[m["ends"]]
        for k in range(n):
            seg = f"{name}#{k}"
            fe.add_member(seg, chain[k], chain[k + 1], m["material"], m["section"], m["roll"])
            i, j = k == 0 and pin_i, k == n - 1 and pin_j
            if i or j:
                fe.def_releases(seg, Ryi=i, Rzi=i, Ryj=j, Rzj=j)
            segments[name].append(seg)
    if len(fe.members) > SEGMENTS_MAX:
        P.fail(f"{len(fe.members):,} segments are more than {SEGMENTS_MAX:,}: lower divide", "TOO_LARGE")
    stiff = {n for m in members.values() for n, pin in zip((m["i"], m["j"]), ENDS[m["ends"]]) if not pin}
    for name in nodes:
        held = {AXES[a] for a in model["supports"].get(name, ())}
        if name not in stiff:
            held |= {"RX", "RY", "RZ"}   # nothing at this joint resists a turn (a truss joint), so the joint does not turn
        if held:
            fe.def_support(name, *(d in held for d in DOFS))
    add_loads(fe, model, segments)
    for name, factors in model["combos"].items():
        fe.add_load_combo(name, factors)
    return fe, segments


def add_loads(fe: Any, model: Mapping[str, Any], segments: Mapping[str, list[str]]) -> None:
    members = model["members"]
    for row in model["loads"]:
        if "node" in row:
            for kind, prefix in (("force", "F"), ("moment", "M")):
                for axis, value in zip("XYZ", to_solver(row[kind])):
                    if value:
                        fe.add_node_load(row["node"], prefix + axis, value, row["case"])
            continue
        segs = segments[row["member"]]
        step = members[row["member"]]["length"] / len(segs)
        if "per_m" in row:
            for k, seg in enumerate(segs):
                lo, hi = max(row["from"], k * step) - k * step, min(row["to"], (k + 1) * step) - k * step
                for axis, w in zip("XYZ", to_solver(row["per_m"])):
                    if w and hi - lo > 1e-9 * step:
                        fe.add_member_dist_load(seg, "F" + axis, w, w, lo, hi, row["case"])
        else:
            k = min(int(row["at"] / step), len(segs) - 1)
            for axis, f in zip("XYZ", to_solver(row["force"])):
                if f:
                    fe.add_member_pt_load(segs[k], "F" + axis, f, row["at"] - k * step, row["case"])
    if model["gravity"]:
        for name, m in members.items():
            w = -weight_per_m(model, m) * model["gravity"]
            for seg in segments[name] if w else ():
                fe.add_member_dist_load(seg, "FY", w, w, case="self")
        for node, mass in model["masses"].items():
            fe.add_node_load(node, "FY", -mass * model["gravity"], "self")


def weight_per_m(model: Mapping[str, Any], m: Mapping[str, Any]) -> float:
    """A member's mass per metre: its own steel and what it carries, in kg/m."""
    return model["materials"][m["material"]]["density"] * model["sections"][m["section"]]["area"] + m["mass_per_m"]


def total_load(model: Mapping[str, Any], factors: Mapping[str, float]) -> np.ndarray:
    """The applied force of one combination, summed from the model itself (never from the solver)."""
    out = np.zeros(3)
    for row in model["loads"]:
        f = factors.get(row["case"], 0.0)
        out += f * np.asarray(row["per_m"]) * (row["to"] - row["from"]) if "per_m" in row else f * np.asarray(row["force"])
    mass = sum(weight_per_m(model, m) * m["length"] for m in model["members"].values()) + sum(model["masses"].values())
    out[2] -= factors.get("self", 0.0) * model["gravity"] * mass
    return out


# -- buckling and natural frequencies over the same segments -------------------------------------------------------------
def local_matrices(E: float, G: float, s: Mapping[str, float], L: float,
                   mass_m: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The 12 x 12 elastic stiffness, geometric stiffness for a unit tension and consistent mass of one segment
    (Euler-Bernoulli; local axes: x along it, y up, z sideways)."""
    k, g, m = np.zeros((12, 12)), np.zeros((12, 12)), np.zeros((12, 12))
    bar = np.array([[1.0, -1.0], [-1.0, 1.0]])
    pair = np.array([[2.0, 1.0], [1.0, 2.0]]) / 6
    gyration = (s["iy"] + s["iz"]) / s["area"]
    for dofs, stiff in (((0, 6), E * s["area"] / L), ((3, 9), G * s["j"] / L)):
        k[np.ix_(dofs, dofs)] += stiff * bar
    m[np.ix_((0, 6), (0, 6))] += mass_m * L * pair
    m[np.ix_((3, 9), (3, 9))] += mass_m * L * gyration * pair
    g[np.ix_((3, 9), (3, 9))] += gyration / L * bar
    bend = np.array([[12, 6 * L, -12, 6 * L], [6 * L, 4 * L * L, -6 * L, 2 * L * L], [-12, -6 * L, 12, -6 * L],
                     [6 * L, 2 * L * L, -6 * L, 4 * L * L]]) / L ** 3
    geo = np.array([[36, 3 * L, -36, 3 * L], [3 * L, 4 * L * L, -3 * L, -L * L], [-36, -3 * L, 36, -3 * L],
                    [3 * L, -L * L, -3 * L, 4 * L * L]]) / (30 * L)
    inertia = np.array([[156, 22 * L, 54, -13 * L], [22 * L, 4 * L * L, 13 * L, -3 * L * L],
                        [54, 13 * L, 156, -22 * L], [-13 * L, -3 * L * L, -22 * L, 4 * L * L]]) * mass_m * L / 420
    for dofs, i, sign in (((1, 5, 7, 11), s["iz"], 1.0), ((2, 4, 8, 10), s["iy"], -1.0)):
        turn = np.array([1.0, sign, 1.0, sign])
        flip, at = np.outer(turn, turn), np.ix_(dofs, dofs)
        k[at] += E * i * bend * flip
        g[at] += geo * flip
        m[at] += inertia * flip
    return k, g, m


def condense(loose: Sequence[int], k: np.ndarray, *others: np.ndarray) -> list[np.ndarray]:
    """``k`` and ``others`` with the ``loose`` end rotations (a pin) eliminated by the elastic stiffness."""
    keep = [d for d in range(12) if d not in loose]
    shape = np.zeros((12, 12))
    shape[keep, keep] = 1.0
    shape[np.ix_(loose, keep)] = -np.linalg.solve(k[np.ix_(loose, loose)], k[np.ix_(loose, keep)])
    return [shape.T @ a @ shape for a in (k, *others)]


def matrices(fe: Any, model: Mapping[str, Any], segments: Mapping[str, list[str]],
             tension: Mapping[str, float]) -> tuple[Any, Any, Any]:
    """K, Kg (from each segment's axial tension) and M over the free degrees of freedom."""
    from scipy.sparse import coo_matrix, diags  # noqa: PLC0415

    index = {name: i for i, name in enumerate(fe.nodes)}
    n = 6 * len(index)
    rows, cols = [], []
    vals: tuple[list, list, list] = ([], [], [])
    for name, m in model["members"].items():
        mat, sec = model["materials"][m["material"]], model["sections"][m["section"]]
        pins, last = ENDS[m["ends"]], len(segments[name]) - 1
        for at, seg in enumerate(segments[name]):
            row = fe.members[seg]
            turn = np.asarray(row.T(), float)
            k, g, mass = local_matrices(mat["young"], mat["shear"], sec, float(row.L()), weight_per_m(model, m))
            loose = [4, 5] * (at == 0 and pins[0]) + [10, 11] * (at == last and pins[1])
            if loose:
                k, g, mass = condense(loose, k, g, mass)
            dofs = np.concatenate([6 * index[e.name] + np.arange(6) for e in (row.i_node, row.j_node)])
            rows.append(np.repeat(dofs, 12))
            cols.append(np.tile(dofs, 12))
            for out, a in zip(vals, (k, g * tension.get(seg, 0.0), mass)):
                out.append((turn.T @ a @ turn).ravel())
    r, c = np.concatenate(rows), np.concatenate(cols)
    K, Kg, M = (coo_matrix((np.concatenate(v), (r, c)), shape=(n, n)).tocsr() for v in vals)
    lumped = np.zeros(n)
    for node, mass in model["masses"].items():
        lumped[6 * index[node]:6 * index[node] + 3] += mass
    M = (M + diags(lumped)).tocsr()
    held = np.array([bool(getattr(node, f"support_{d}")) for node in fe.nodes.values() for d in DOFS])
    free = np.flatnonzero(~held)
    return K[free][:, free], Kg[free][:, free], M[free][:, free]


def largest(A: Any, B: Any, count: int) -> np.ndarray:
    """The largest eigenvalues mu of A x = mu B x, B positive definite: dense up to 1,500 unknowns, Lanczos above."""
    n = A.shape[0]
    count = min(count, n)
    if n <= 1500 or count >= n - 1:
        from scipy.linalg import eigh  # noqa: PLC0415
        values = eigh(A.toarray(), B.toarray(), subset_by_index=[n - count, n - 1], eigvals_only=True)
    else:
        from scipy.sparse.linalg import LinearOperator, eigsh, splu  # noqa: PLC0415
        values = eigsh(A, k=count, M=B, Minv=LinearOperator((n, n), splu(B.tocsc()).solve), which="LA", v0=np.ones(n),
                       return_eigenvectors=False)
    return np.sort(values)[::-1]


# -- the verb ------------------------------------------------------------------------------------------------------------
def member_row(fe: Any, m: Mapping[str, Any], segs: Sequence[str], sec: Mapping[str, float], mat: Mapping[str, Any],
               nodes: Mapping[str, Sequence[float]], combo: str) -> dict[str, Any]:
    """One member's extreme forces under ``combo``, its worst stress, and its share of yield and of the Euler load."""
    step = m["length"] / len(segs)
    axial, mz, my, tq, x = [], [], [], [], []
    for k, seg in enumerate(segs):
        row = fe.members[seg]
        axial.append(-row.axial_array(STATIONS, combo)[1])      # PyNite's axial is positive in compression
        mz.append(row.moment_array("Mz", STATIONS, combo)[1])
        my.append(row.moment_array("My", STATIONS, combo)[1])
        tq.append(row.torque_array(STATIONS, combo)[1])
        x.append(k * step + np.linspace(0, step, STATIONS))
    axial, mz, my, tq, x = (np.asarray(np.concatenate(v), float) for v in (axial, mz, my, tq, x))
    normal = np.abs(axial) / sec["area"] + np.abs(mz) * sec["cy"] / sec["iz"] + np.abs(my) * sec["cz"] / sec["iy"]
    stress = np.sqrt(normal ** 2 + 3 * (np.abs(tq) * max(sec["cy"], sec["cz"]) / sec["j"]) ** 2)
    worst = int(np.argmax(stress))
    euler = math.pi ** 2 * mat["young"] * min(sec["iy"], sec["iz"]) / (m["k"] * m["length"]) ** 2
    shares = {"buckling": max(0.0, float(-axial.min())) / euler}
    if mat["yield"]:
        shares["yield"] = float(stress[worst]) / mat["yield"]
    mode = max(shares, key=shares.__getitem__)
    a, b = np.asarray(nodes[m["i"]], float), np.asarray(nodes[m["j"]], float)
    at = a + (b - a) * (0.5 if mode == "buckling" else x[worst] / m["length"])
    return {"axial_min_n": float(axial.min()), "axial_max_n": float(axial.max()),
            "moment_z_max_nm": float(np.abs(mz).max()), "moment_y_max_nm": float(np.abs(my).max()),
            "torque_max_nm": float(np.abs(tq).max()), "stress_max_pa": float(stress[worst]), "euler_load_n": euler,
            "share": shares, "utilisation": float(shares[mode]), "mode": mode,
            "at_m": [float(v) for v in at], "combo": combo}


def failure_doc(model: Mapping[str, Any], members: Mapping[str, Mapping[str, Any]]) -> dict[str, Any]:
    """``structure.failure/1``: what ``structure.collapse`` reads. A member that carries nothing never fails and has a
    null ``load_factor``; it sorts last."""
    rows = []
    for name, r in members.items():
        m, share = model["members"][name], r["utilisation"]
        rows.append({"name": name, "start_m": list(model["nodes"][m["i"]]), "end_m": list(model["nodes"][m["j"]]),
                     "area_m2": model["sections"][m["section"]]["area"], "material": m["material"],
                     "utilisation": share, "mode": r["mode"], "load_factor": 1 / share if share > 1e-9 else None})
    rows.sort(key=lambda r: (r["load_factor"] is None, r["load_factor"] or 0.0, r["name"]))
    first = None
    if rows and rows[0]["load_factor"] is not None:
        top = rows[0]
        first = {"member": top["name"], **{k: top[k] for k in ("mode", "utilisation", "load_factor")},
                 "at_m": members[top["name"]]["at_m"], "combo": members[top["name"]]["combo"]}
    return {"schema": FAILURE_SCHEMA, "units": {"length": "m", "force": "N", "stress": "Pa"}, "first_failure": first,
            "members": rows}


def draw(path: Path, model: Mapping[str, Any], members: Mapping[str, Mapping[str, Any]], first: str | None) -> None:
    """The frame with each member coloured by the share of its capacity in use, the first to fail drawn thick: seen
    square on when it is flat, else from a corner."""
    from PIL import Image, ImageDraw, ImageFont  # noqa: PLC0415

    wide, tall, bar = 1600, 1000, 230
    names = list(model["nodes"])
    pts = np.asarray(list(model["nodes"].values()), float)
    span = np.ptp(pts, axis=0)
    flat = [view for axis, view in enumerate(("side", "front", "top")) if span[axis] < 0.02 * span.max()]
    at, _ = cm.camera(pts, flat[0] if flat else "iso", (wide - bar, tall - 80))
    where = {n: (float(x), float(y) + 50) for n, (x, y, _) in zip(names, at)}
    top = max(1.0, *(r["utilisation"] for r in members.values()))
    sheet = Image.new("RGB", (wide, tall), "white")
    pen, font, small = ImageDraw.Draw(sheet), ImageFont.load_default(size=24), ImageFont.load_default(size=16)
    for name, r in sorted(members.items(), key=lambda kv: kv[0] == first):
        a, b = (where[model["members"][name][e]] for e in "ij")
        pen.line([a, b], fill=tuple(fem._ramp(np.array(r["utilisation"] / top)).tolist()), width=14 if name == first else 7)
    for n, held in model["supports"].items():
        if flat and set(held) <= {"x", "y", "z"} - {"xyz"[a] for a in range(3) if span[a] >= 0.02 * span.max()}:
            continue   # held only out of the picture's plane
        x, y = where[n]
        pen.polygon([(x, y), (x - 10, y + 17), (x + 10, y + 17)], outline="black", fill="white")
    for name, r in members.items():
        (xa, ya), (xb, yb) = (where[model["members"][name][e]] for e in "ij")
        if name == first or len(members) <= 60:
            text = f"{name}: {r['mode']}, {r['utilisation']:.2f}" if name == first else name
            pen.text(((xa + xb) / 2, (ya + yb) / 2 - 26 * (name == first)), text, fill="black", font=font if name == first else small, anchor="mm",
                     stroke_width=3, stroke_fill="white")
    pen.text((16, 12), "share of capacity in use; 1 fails" + (f"; {first} is the first to fail" if first else ""),
             fill="black", font=font)
    left, high, low = wide - bar + 20, 110, tall - 90
    sheet.paste(Image.fromarray(fem._ramp(np.linspace(1, 0, low - high))[:, None, :].repeat(36, axis=1)), (left, high))
    pen.rectangle([left, high, left + 36, low], outline="black")
    for t in np.linspace(0, 1, 6):
        pen.text((left + 48, low - t * (low - high)), f"{t * top:.3g}", fill="black", font=font, anchor="lm")
    sheet.save(path)


def solve(model: Mapping[str, Any], divide: int, second_order: bool, modes: int) -> dict[str, Any]:
    fe, segments = build(model, divide)
    try:
        (fe.analyze_PDelta if second_order else fe.analyze_linear)()
    except Exception as error:  # noqa: BLE001 - PyNite raises a plain Exception for a singular or diverging model
        P.fail("the frame does not stand: " + str(error)[:200] + " Check that the supports stop every rigid motion "
               "(a flat frame needs y held), and that a joint of pinned members is braced", "UNSTABLE")
    combos, results = {}, {}
    for combo, factors in model["combos"].items():
        moved = {n: from_solver([getattr(fe.nodes[n], d)[combo] for d in DOFS[:3]]) for n in fe.nodes}
        push = {n: from_solver([getattr(fe.nodes[n], f"RxnF{a}")[combo] for a in "XYZ"]) for n in model["supports"]}
        applied = total_load(model, factors)
        size = max(1e-9, float(np.abs(applied).max()), float(np.abs(list(push.values())).max()))
        gap = float(np.abs(np.sum(list(push.values()), axis=0) + applied).max()) / size
        for name, m in model["members"].items():
            row = member_row(fe, m, segments[name], model["sections"][m["section"]], model["materials"][m["material"]],
                             model["nodes"], combo)
            if name not in results or row["utilisation"] > results[name]["utilisation"]:
                results[name] = row
        worst = max(moved, key=lambda n: float(np.linalg.norm(moved[n])))
        pull = {seg: -float(np.mean(fe.members[seg].axial_array(3, combo)[1])) for segs in segments.values() for seg in segs}
        K, Kg, _ = matrices(fe, model, segments, pull)
        mu = largest(-Kg, K, max(1, min(modes, 5)))
        combos[combo] = {"applied_n": applied.tolist(), "reactions_n": push, "balance": gap,
                         "displacements_m": {n: moved[n] for n in model["nodes"]},
                         "largest_displacement": {"node": worst, "metres": float(np.linalg.norm(moved[worst]))},
                         "buckling_factors": [float(1 / v) for v in mu if v > 1e-9]}
    frequencies = []
    if modes and any(weight_per_m(model, m) for m in model["members"].values()):
        K, _, M = matrices(fe, model, segments, {})
        frequencies = [float(1 / (2 * math.pi * math.sqrt(v))) for v in largest(M, K, modes) if v > 0]
    return {"analysis": "p-delta" if second_order else "linear", "segments": len(fe.members), "combos": combos,
            "members": results, "frequencies_hz": frequencies}


def verb_frame(spec: Mapping[str, Any]) -> dict[str, Any]:
    params = spec["params"]
    path = Path(params["model"])
    try:
        doc = json.loads(path.read_text())
    except ValueError as error:
        P.fail(f"params.model is not JSON: {str(error)[:200]}")
    model = read_model(doc)
    found = solve(model, int(params.get("divide", 8)), bool(params.get("second_order", False)), int(params.get("modes", 6)))
    failure = failure_doc(model, found["members"])
    first = failure["first_failure"]
    finite = bool(np.isfinite([d for c in found["combos"].values() for d in c["displacements_m"].values()]).all())
    gap = max(c["balance"] for c in found["combos"].values())
    lowest = min((c["buckling_factors"][0] for c in found["combos"].values() if c["buckling_factors"]), default=None)
    no_yield = sorted(n for n, m in model["materials"].items() if m["yield"] is None)
    holds = first is None or first["load_factor"] > 1
    checks = [rr.check("finite", "blocker", "pass" if finite else "fail", finite, True, tool=TOOL),
              rr.check("balance", "blocker", "pass" if gap <= 1e-3 else "fail", float(f"{gap:.4g}"), 1e-3, tool=TOOL),
              rr.check("members_hold", "warning", "pass" if holds else "fail", first and round(first["utilisation"], 4),
                       1, tool=TOOL, reason=None if holds else
                       f"{first['member']} fails first, by {first['mode']}, at {first['load_factor']:.3g} of the loads"),
              rr.check("frame_stable", "warning", "pass" if lowest is None or lowest > 1 else "fail",
                       lowest and round(lowest, 4), "> 1", tool=TOOL),
              rr.check("yield_known", "warning", "fail" if no_yield else "pass", len(no_yield), 0, tool=TOOL,
                       reason=f"no yield for {', '.join(no_yield)}: only buckling is judged" if no_yield else None)]
    out = rr.metrics_doc("structure.frame", inputs={path.name: P._sha(path)}, thresholds={"balance": 1e-3}, checks=checks,
                         code_digest=code_digest(),
                         extra={"frame": {"first_failure": first, "frequencies_hz": found["frequencies_hz"],
                                          "buckling_factor": lowest, "segments": found["segments"],
                                          "analysis": found["analysis"]}})
    problems = rr.metrics_problems(out)
    if problems:
        raise P.PhysicsFailure(f"the report breaks its rules: {problems[0]}")
    P.OUT.mkdir(exist_ok=True)
    (P.OUT / "results.json").write_text(json.dumps({"schema": "structure.frame/1", **found}, indent=1) + "\n")
    (P.OUT / "failure.json").write_text(json.dumps(failure, indent=1) + "\n")
    draw(P.OUT / "frame.png", model, found["members"], first and first["member"])
    (P.OUT / "metrics.json").write_text(json.dumps(out, sort_keys=True, indent=1) + "\n")
    return out


VERBS = {"frame": verb_frame}


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] not in VERBS:
        print("usage: frame.py frame <spec json>", file=sys.stderr)
        return 2
    spec = json.loads(argv[1])
    return P.run_verb(lambda: VERBS[argv[0]](spec))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
