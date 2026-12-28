"""``fea.solve`` and ``fea.view``: a meshed part solved by CalculiX, then drawn in its own units and checked for
convergence.

CalculiX (GPL-2.0-or-later) runs as its own program: ``solve`` writes its input deck (``out/model.inp``), runs ``ccx``
and reads the text it writes back; nothing here links it. The mesh is ``mesh.from_cad``'s ``mesh.npz``. ``problem`` is a
``.json`` in SI units::

    {"kind": "static" | "modes" | "buckling",
     "material": {"young": Pa, "poisson": 0.3, "density": kg/m3, "yield": Pa, "plastic": [[Pa, strain], ...]},
     "solids": {"2": {...another material...}},
     "fixes": [{"where": W, "axes": "xyz", "value": 0}],
     "loads": [{"where": W, "force": [N, N, N]} | {"where": W, "pressure": Pa}], "gravity": [0, 0, -9.81],
     "contact": [{"a": W, "b": W, "friction": 0.2}], "large": false, "count": 6, "avoid": m}

A where ``W`` is ``{"face": 3}`` or ``{"face": [3, 4]}`` (``faces.json``'s numbers), ``{"solid": 1}``, or ``fem.solve``'s
rules (``"all"``, a plane, a box, a sphere); several keys must all hold. Every load reaches the deck as forces on nodes,
integrated here over the curved faces, so what was applied is known and the reactions can be held against it.

A peak at an inside corner or beside a clamped face grows with every refinement. ``peak`` is therefore read at least
``avoid`` away from those (2.5% of the part's diagonal by default), and ``peak_anywhere`` beside it says what was left out.

``view`` colours the surface with one field, unlit so that a colour maps back through the legend, and holds the peak
against a coarser mesh's result.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cad_mesh as cm  # noqa: E402
import fem  # noqa: E402

P, rr = fem.P, fem.rr
TOOL = "calculix"
VIEW_TOOL = "fea_view"
SCHEMA = "fea.result/1"
KINDS = ("static", "modes", "buckling")
NODES_MAX = 250_000
AVOID = 0.025
SHARP = 40.0


def code_digest() -> str:
    return hashlib.sha256(Path(__file__).read_bytes() + Path(cm.__file__).read_bytes()).hexdigest()


# -- the problem ---------------------------------------------------------------------------------------------------------
def load_mesh(path: Path) -> dict[str, np.ndarray]:
    with np.load(path) as z:
        names = ("points_2", "cells_2", "facets_2", "facet_face", "facet_cell", "facet_side", "cell_solid")
        if any(n not in z for n in names):
            P.fail("params.mesh is mesh.from_cad's mesh.npz; a mesh.volume mesh goes to fem.solve")
        mesh = {n: np.asarray(z[n]) for n in names}
    if len(mesh["points_2"]) > NODES_MAX:
        P.fail(f"{len(mesh['points_2']):,} nodes are more than {NODES_MAX:,}: raise mesh.from_cad's size", "TOO_LARGE")
    return mesh


def pick(mesh: Mapping[str, np.ndarray], where: Any, what: str) -> np.ndarray:
    """The boundary facets a rule names (module docstring); an empty answer is refused by name."""
    chosen = np.ones(len(mesh["facets_2"]), bool)
    rest = where
    if isinstance(where, dict):
        rest = {k: v for k, v in where.items() if k not in ("face", "solid")}
        for key, have in (("face", mesh["facet_face"]), ("solid", mesh["cell_solid"][mesh["facet_cell"]])):
            if key in where:
                wanted = where[key] if isinstance(where[key], list) else [where[key]]
                missing = [w for w in wanted if w not in have]
                if missing:
                    P.fail(f"{what}.where: no {key} {missing[0]} on this mesh; it has {sorted(set(have.tolist()))[:40]}",
                           "EMPTY_SELECTION")
                chosen &= np.isin(have, wanted)
    if rest != {}:
        chosen &= fem.select(mesh["points_2"], mesh["facets_2"][:, :3], rest, what)
    if not chosen.any():
        P.fail(f"{what}.where picks no boundary facet: its rules hold together nowhere", "EMPTY_SELECTION")
    return chosen


def read_material(row: Any, what: str, kind: str, gravity: bool) -> dict[str, Any]:
    if not isinstance(row, dict):
        P.fail(f"{what} is an object with young (Pa), poisson, density (kg/m3) and yield (Pa)")
    out: dict[str, Any] = {}
    for key in ("young", "density", "yield"):
        value = row.get(key)
        if value is not None and (isinstance(value, bool) or not isinstance(value, (int, float)) or not value > 0):
            P.fail(f"{what}.{key} is a number above 0")
        out[key] = None if value is None else float(value)
    out["poisson"] = float(row.get("poisson", 0.3))
    if out["young"] is None or not -1 < out["poisson"] < 0.5:
        P.fail(f"{what} has young (Pa) and a poisson between -1 and 0.5")
    if out["young"] < 1e6:
        P.fail(f"{what}.young is in pascals: steel is 200e9, not 200")
    if out["density"] is None and (kind == "modes" or gravity):
        P.fail(f"{what}.density (kg/m3) is needed for {'modes' if kind == 'modes' else 'gravity'}")
    curve = row.get("plastic")
    if curve is not None:
        curve = np.asarray(curve, float)
        if kind != "static" or curve.ndim != 2 or curve.shape[1] != 2 or curve[0, 1] != 0 \
                or (np.diff(curve[:, 1]) <= 0).any() or (curve[:, 0] <= 0).any():
            P.fail(f"{what}.plastic is a static problem's [[true stress in Pa, plastic strain], ...], from strain 0 up")
        out["yield"] = out["yield"] or float(curve[0, 0])
        out["plastic"] = curve.tolist()
    return out


def read_problem(doc: Any, mesh: Mapping[str, np.ndarray]) -> dict[str, Any]:
    if not isinstance(doc, dict) or doc.get("kind") not in KINDS:
        P.fail(f"params.problem is a JSON object whose kind is one of {', '.join(KINDS)}")
    kind = doc["kind"]
    known = {"kind", "material", "solids", "fixes", "loads", "gravity", "contact", "large", "count", "avoid"}
    if set(doc) - known:
        P.fail(f"problem.{sorted(set(doc) - known)[0]} is not a field; the fields are {', '.join(sorted(known))}")
    gravity = np.asarray(doc.get("gravity", [0, 0, 0]), float)
    if gravity.shape != (3,) or not np.isfinite(gravity).all():
        P.fail("problem.gravity is [x, y, z] in m/s2")
    solids = sorted(set(mesh["cell_solid"].tolist()))
    base = read_material(doc.get("material"), "problem.material", kind, bool(gravity.any()))
    materials = {s: base for s in solids}
    for name, row in (doc.get("solids") or {}).items():
        if not str(name).isdigit() or int(name) not in solids:
            P.fail(f"problem.solids.{name}: the mesh's solids are {solids}")
        materials[int(name)] = read_material(row, f"problem.solids.{name}", kind, bool(gravity.any()))
    fixes = []
    for n, row in enumerate(doc.get("fixes") or []):
        axes = row.get("axes", "xyz") if isinstance(row, dict) else ""
        if not axes or set(axes) - set("xyz"):
            P.fail(f"fixes[{n}] is an object with where and axes, some of \"xyz\"")
        fixes.append({"facets": pick(mesh, row.get("where"), f"fixes[{n}]"), "axes": ["xyz".index(a) for a in axes],
                      "value": float(row.get("value", 0.0))})
    if not fixes and kind != "modes":
        P.fail("problem.fixes holds nothing, so the part would fly away: fix at least one face", "UNSUPPORTED")
    contact = []
    for n, row in enumerate(doc.get("contact") or []):
        if kind != "static" or not isinstance(row, dict):
            P.fail("problem.contact is a static problem's list of {a, b, friction}")
        a, b = pick(mesh, row.get("a"), f"contact[{n}].a"), pick(mesh, row.get("b"), f"contact[{n}].b")
        if (a & b).any():
            P.fail(f"contact[{n}]: a and b share facets; name each side's own faces")
        contact.append({"a": a, "b": b, "friction": max(0.0, float(row.get("friction", 0.0)))})
    count = int(doc.get("count", 6))
    if not 1 <= count <= 50:
        P.fail("problem.count is 1 to 50 modes")
    loads = nodal_loads(doc.get("loads") or [], mesh, materials, gravity)
    if kind == "buckling" and not loads.any():
        P.fail("a buckling problem has a load: the answer is the multiple of it at which the part buckles")
    if kind == "static" and not loads.any() and not any(f["value"] for f in fixes):
        P.fail("problem.loads, gravity or a fix with a value: nothing loads the part")
    return {"kind": kind, "materials": materials, "fixes": fixes, "contact": contact, "count": count, "loads": loads,
            "large": bool(doc.get("large", False)), "avoid": doc.get("avoid")}


def nodal_loads(rows: Any, mesh: Mapping[str, np.ndarray], materials: Mapping[int, Mapping[str, Any]],
                gravity: np.ndarray) -> np.ndarray:
    """Every load as a force on each node (nodes x 3): shape functions integrated over the faces, and over the volume
    for gravity."""
    points, cells, facets = mesh["points_2"], mesh["cells_2"], mesh["facets_2"]
    out = np.zeros_like(points)
    for n, row in enumerate(rows):
        if not isinstance(row, dict) or ("force" in row) == ("pressure" in row):
            P.fail(f"loads[{n}] is where with a force [N, N, N] in all, or a pressure in Pa")
        chosen = facets[pick(mesh, row.get("where"), f"loads[{n}]")]
        area, push = cm.facet_loads(points, chosen)
        if "force" in row:
            force = np.asarray(row["force"], float)
            if force.shape != (3,) or not np.isfinite(force).all():
                P.fail(f"loads[{n}].force is three finite numbers in newtons")
            np.add.at(out, chosen, area[:, :, None] / area.sum() * force)
        else:
            np.add.at(out, chosen, -push * float(row["pressure"]))
    if gravity.any():
        volume, value = cm.tet_volumes(points, cells)
        density = np.array([materials[s]["density"] for s in mesh["cell_solid"].tolist()])
        share = np.einsum("cq,qn->cn", volume, value) / 4 * density[:, None]
        np.add.at(out, cells, share[:, :, None] * gravity)
    return out


# -- CalculiX ------------------------------------------------------------------------------------------------------------
def wrapped(name: str, numbers: Iterable[int]) -> list[str]:
    numbers = [str(n) for n in numbers]
    return [name, *[", ".join(numbers[k:k + 12]) for k in range(0, len(numbers), 12)]]


def deck(mesh: Mapping[str, np.ndarray], prob: Mapping[str, Any]) -> str:
    """CalculiX's input: nodes and elements count from 1; the 10-node tetrahedron's node order is ``cells_2``'s own."""
    points, cells = mesh["points_2"], mesh["cells_2"]
    lines = ["*NODE, NSET=NALL", *[f"{n}, {x:.12g}, {y:.12g}, {z:.12g}" for n, (x, y, z) in enumerate(points.tolist(), 1)]]
    for solid in prob["materials"]:
        lines.append(f"*ELEMENT, TYPE=C3D{cells.shape[1]}, ELSET=S{solid}")
        rows = np.flatnonzero(mesh["cell_solid"] == solid)
        lines += [", ".join(map(str, [e + 1, *(c + 1 for c in cells[e].tolist())])) for e in rows.tolist()]
    for solid, m in prob["materials"].items():
        lines += [f"*MATERIAL, NAME=M{solid}", "*ELASTIC", f"{m['young']:.12g}, {m['poisson']:.12g}"]
        if m["density"]:
            lines += ["*DENSITY", f"{m['density']:.12g}"]
        if m.get("plastic"):
            lines += ["*PLASTIC", *[f"{s:.12g}, {e:.12g}" for s, e in m["plastic"]]]
        lines.append(f"*SOLID SECTION, ELSET=S{solid}, MATERIAL=M{solid}")
    held = np.zeros(len(points), bool)
    boundary = []
    for f in prob["fixes"]:
        nodes = np.unique(mesh["facets_2"][f["facets"]])
        held[nodes] = True
        boundary += [f"{n + 1}, {a + 1}, {a + 1}, {f['value']:.12g}" for n in nodes.tolist() for a in f["axes"]]
    if held.any():
        lines += wrapped("*NSET, NSET=NHELD", (np.flatnonzero(held) + 1).tolist())
    fixed = [b for b in boundary if b.endswith(", 0")]
    if fixed:
        lines += ["*BOUNDARY", *fixed]
    edge = float(np.linalg.norm(points[cells[:, 0]] - points[cells[:, 1]], axis=1).mean())
    for n, c in enumerate(prob["contact"]):
        for side in "ab":
            rows = np.flatnonzero(c[side])
            lines += [f"*SURFACE, NAME=C{n}{side}, TYPE=ELEMENT",
                      *[f"{mesh['facet_cell'][r] + 1}, S{mesh['facet_side'][r] + 1}" for r in rows.tolist()]]
        spring = 10 * min(m["young"] for m in prob["materials"].values()) / edge
        lines += [f"*SURFACE INTERACTION, NAME=I{n}", "*SURFACE BEHAVIOR, PRESSURE-OVERCLOSURE=LINEAR", f"{spring:.12g}"]
        if c["friction"]:
            lines += ["*FRICTION", f"{c['friction']:.12g}, {spring / 10:.12g}"]
        lines += [f"*CONTACT PAIR, INTERACTION=I{n}, TYPE=SURFACE TO SURFACE", f"C{n}a, C{n}b"]
    kind = prob["kind"]
    curved = bool(prob["contact"]) or any(m.get("plastic") for m in prob["materials"].values()) or prob["large"]
    lines.append("*STEP" + (", INC=1000" if curved else "") + (", NLGEOM" if prob["large"] else ""))
    lines += {"static": ["*STATIC", *(["0.1, 1., 1e-6, 0.25"] if curved else [])],
              "modes": ["*FREQUENCY", str(prob["count"])], "buckling": ["*BUCKLE", str(prob["count"])]}[kind]
    moved = [b for b in boundary if not b.endswith(", 0")]
    if moved:
        lines += ["*BOUNDARY", *moved]
    if kind != "modes" and prob["loads"].any():
        at, axis = np.nonzero(prob["loads"])
        lines += ["*CLOAD", *[f"{n + 1}, {a + 1}, {prob['loads'][n, a]:.12g}" for n, a in zip(at.tolist(), axis.tolist())]]
    lines += ["*NODE FILE", "U", "*EL FILE", "S" + (", PEEQ" if curved and kind == "static" else "")]
    if held.any() and kind == "static":
        lines += ["*NODE PRINT, NSET=NHELD, FREQUENCY=1000", "RF"]
    return "\n".join([*lines, "*END STEP"]) + "\n"


def read_frd(text: str, nodes: int) -> list[tuple[str, np.ndarray]]:
    """The nodal blocks of an ASCII ``.frd`` in order: (name, nodes x components)."""
    blocks: list[tuple[str, np.ndarray]] = []
    name, rows, ids = None, [], []
    for line in text.splitlines():
        mark = line[:3]
        if mark == " -4":
            name, rows, ids = line.split()[1], [], []
        elif name and mark == " -1":
            ids.append(int(line[3:13]))
            rows.append([float(line[k:k + 12]) for k in range(13, len(line.rstrip()), 12)])
        elif name and mark == " -3":
            table = np.zeros((nodes, len(rows[0]) if rows else 0))
            if rows:
                table[np.asarray(ids) - 1] = rows
            blocks.append((name, table))
            name = None
    return blocks


def read_table(text: str, title: str, column: int) -> list[float]:
    """One column of a mode table in CalculiX's ``.dat``, whose titles are spelt with spaces between the letters."""
    found = re.search(r"\s*".join(title), text)
    out: list[float] = []
    for line in text[found.end():].splitlines() if found else ():
        row = line.split()
        if row and row[0] == str(len(out) + 1) and len(row) > column:
            out.append(float(row[column]))
        elif out:
            break
    return out


def run_ccx(program: str, text: str) -> tuple[str, str, str]:
    """The ``.frd`` and ``.dat`` text and CalculiX's version; a failed solve is refused with its own words."""
    # One thread, always: on eight, SPOOLES as Ubuntu ships it gave one static solve in four a reaction 10 percent out and
    # three buckling runs in four false factors, with no word of it (hosted runs, 21 Dec 2026).
    env = {**os.environ, "OMP_NUM_THREADS": "1"}
    with tempfile.TemporaryDirectory(prefix="ccx-") as folder:
        work = Path(folder)
        (work / "model.inp").write_text(text)
        try:
            done = subprocess.run([program, "-i", "model"], cwd=work, capture_output=True, text=True, errors="replace",
                                  env=env, check=False)
        except OSError as error:
            P.fail(f"CalculiX does not start: {error}")
        log = done.stdout + done.stderr
        print(log[-4000:], file=sys.stderr)
        results = [(work / f"model.{end}").read_text(errors="replace") if (work / f"model.{end}").is_file() else ""
                   for end in ("frd", "dat")]
        wrong = re.search(r"\*ERROR[^\n]*(\n[^\n]+)?", log)
        if done.returncode or wrong or "Job finished" not in log:
            said = " ".join(wrong.group(0).split()) if wrong else f"exit {done.returncode}"
            hint = "Check that the fixes stop every rigid motion, and that plastic or contact loads are not past collapse"
            P.fail(f"CalculiX stopped: {said[:240]}. {hint}", "SOLVER_FAILED")
        version = re.search(r"[Vv]ersion\s+([0-9.]+[0-9])", log)
        return results[0], results[1], version.group(1) if version else "unknown"


def von_mises(s: np.ndarray) -> np.ndarray:
    xx, yy, zz, xy, yz, zx = s[:, :6].T
    return np.sqrt(((xx - yy) ** 2 + (yy - zz) ** 2 + (zz - xx) ** 2) / 2 + 3 * (xy ** 2 + yz ** 2 + zx ** 2))


# -- where a peak means something ----------------------------------------------------------------------------------------
def away(mesh: Mapping[str, np.ndarray], prob: Mapping[str, Any]) -> tuple[np.ndarray, float, int]:
    """Nodes at least ``avoid`` from every sharp inside edge and every fully clamped face; the distance, and how many
    such edges there are."""
    from scipy.spatial import cKDTree  # noqa: PLC0415

    points, corners = mesh["points_2"], mesh["facets_2"][:, :3]
    diagonal = float(np.linalg.norm(np.ptp(points, axis=0)))
    distance = AVOID * diagonal if prob["avoid"] is None else float(prob["avoid"])
    edges, inside = cm.feature_edges(points, corners, SHARP)
    a, b = points[edges[inside][:, 0]], points[edges[inside][:, 1]]
    marks = [a + (b - a) * t for t in np.linspace(0, 1, 9)] if inside.any() else []
    marks += [points[np.unique(mesh["facets_2"][f["facets"]])] for f in prob["fixes"] if len(set(f["axes"])) == 3]
    if not marks or distance <= 0:
        return np.ones(len(points), bool), distance, int(inside.sum())
    near, _ = cKDTree(np.vstack(marks)).query(points)
    return near >= distance, distance, int(inside.sum())


def peak_row(points: np.ndarray, field: np.ndarray, among: np.ndarray) -> dict[str, Any] | None:
    if not among.any():
        return None
    n = int(np.flatnonzero(among)[np.argmax(field[among])])
    return {"value": float(field[n]), "at_m": points[n].tolist(), "node": n}


# -- fea.solve -----------------------------------------------------------------------------------------------------------
def write_vtu(path: Path, points: np.ndarray, cells: np.ndarray, fields: Mapping[str, np.ndarray]) -> None:
    """``fem.write_vtu`` with the 10-node tetrahedron (VTK cell type 24) named as what it is."""
    fem.write_vtu(path, points, cells, fields)
    if cells.shape[1] == 10:
        text = path.read_text()
        ten = " ".join(["10"] * len(cells))
        path.write_text(text.replace(f'Name="types" format="ascii">{ten}<',
                                     'Name="types" format="ascii">' + " ".join(["24"] * len(cells)) + "<"))


def static_facts(mesh: Mapping[str, np.ndarray], prob: Mapping[str, Any], u: np.ndarray, stress: np.ndarray,
                 dat: str) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    points, loads = mesh["points_2"], prob["loads"]
    mises, moved = von_mises(stress), np.linalg.norm(u, axis=1)
    among, distance, corners = away(mesh, prob)
    anywhere = peak_row(points, mises, np.ones(len(points), bool))
    peak = peak_row(points, mises, among) or anywhere
    diagonal = float(np.linalg.norm(np.ptp(points, axis=0)))
    if moved.max() > 10 * diagonal:
        P.fail(f"the part moves {moved.max():.3g} m, more than ten times its own size: the fixes leave it free to slide or "
               "turn. Hold x, y and z somewhere", "UNSUPPORTED")
    rows = np.array([line.split() for line in dat.rpartition("forces (fx,fy,fz)")[2].splitlines()[1:]
                     if len(line.split()) == 4], float)
    applied = loads.sum(axis=0)
    # CalculiX's RF at a held node is the reaction plus what was loaded onto that node
    held = rows[:, 0].astype(int) - 1 if len(rows) else np.zeros(0, int)
    each = rows[:, 1:] - loads[held] if len(rows) else np.full((1, 3), np.nan)
    reaction = each.sum(axis=0)
    # a stretched part's two ends pull against each other, so the size of the forces is theirs, not their sum's
    size = max(float(np.abs(loads).sum(axis=0).max()), float(np.abs(np.nan_to_num(each)).sum(axis=0).max()), 1e-12)
    gap = float(np.abs(reaction + applied).max()) / size if len(rows) else math.inf
    yields = [m["yield"] for m in prob["materials"].values()]
    factor = min(yields) / peak["value"] if all(yields) and peak["value"] > 0 else None
    singular = anywhere["value"] > 1.05 * peak["value"]
    facts = {"peak_von_mises_pa": peak, "peak_anywhere_pa": anywhere, "avoid_m": distance, "inside_edges": corners,
             "largest_displacement": {**peak_row(points, moved, np.ones(len(points), bool)), "unit": "m"},
             "applied_n": applied.tolist(), "reaction_n": reaction.tolist() if len(rows) else None, "safety_factor": factor}
    checks = [rr.check("balance", "blocker", "pass" if gap <= 2e-3 else "fail",
                       float(f"{gap:.4g}") if len(rows) else rr.NOT_MEASURED, 2e-3, tool=TOOL),
              rr.check("corner_peak", "warning", "fail" if singular else "pass", float(f"{anywhere['value']:.6g}"),
                       float(f"{1.05 * peak['value']:.6g}"), tool=TOOL, reason=None if not singular else
                       "the highest stress sits at an inside corner or a clamped face, where it grows with every "
                       "refinement: quote peak_von_mises_pa, or model the fillet"),
              rr.check("holds", "warning", "pass" if factor is None or factor >= 1 else "fail",
                       factor and float(f"{factor:.4g}"), 1, tool=TOOL, reason=None if factor is None or factor >= 1 else
                       "the peak stress passes the yield stress" + ("" if any(m.get("plastic") for m in
                                                                              prob["materials"].values())
                                                                    else ": add material.plastic for what happens next"))]
    return facts, checks


def verb_solve(spec: Mapping[str, Any]) -> dict[str, Any]:
    params = spec["params"]
    mesh_path, prob_path = Path(params["mesh"]), Path(params["problem"])
    mesh = load_mesh(mesh_path)
    try:
        doc = json.loads(prob_path.read_text())
    except ValueError as error:
        P.fail(f"params.problem is not JSON: {str(error)[:200]}")
    prob = read_problem(doc, mesh)
    points, cells, kind = mesh["points_2"], mesh["cells_2"], prob["kind"]
    text = deck(mesh, prob)
    P.OUT.mkdir(exist_ok=True)
    (P.OUT / "model.inp").write_text(text)
    frd, dat, version = run_ccx(spec["ccx"], text)
    blocks = read_frd(frd, len(points))
    moved = [t[:, :3] for n, t in blocks if n == "DISP"]
    strained = [t for n, t in blocks if n == "STRESS"]
    if not moved:
        P.fail("CalculiX wrote no displacements", "SOLVER_FAILED")
    arrays: dict[str, np.ndarray] = {}
    if kind == "static":
        u, stress = moved[-1], strained[-1]
        arrays = {"u": u, "stress": stress, "von_mises": von_mises(stress)}
        plastic = [t for n, t in blocks if n == "PE"]
        if plastic:
            arrays["plastic_strain"] = plastic[-1][:, 0]
        facts, checks = static_facts(mesh, prob, u, stress, dat)
        if plastic:
            facts["plastic_strain_max"] = float(arrays["plastic_strain"].max())
    else:
        shapes = np.stack(moved[-prob["count"]:])
        found = read_table(dat, *(("EIGENVALUEOUTPUT", 3) if kind == "modes" else ("BUCKLINGFACTOROUTPUT", 1)))
        arrays = {"u": shapes[0], "mode_shapes": shapes, "mode_values": np.asarray(found)}
        name = "frequencies_hz" if kind == "modes" else "buckling_factors"
        facts = {name: found}
        checks = [rr.check("modes_found", "blocker", "pass" if len(found) >= 1 else "fail", len(found), ">= 1", tool=TOOL)]
        if kind == "buckling" and found:
            low = min((v for v in found if v > 0), default=None)
            checks.append(rr.check("stable", "warning", "pass" if low is None or low > 1 else "fail",
                                   low and float(f"{low:.4g}"), "> 1", tool=TOOL))
    finite = all(np.isfinite(a).all() for a in arrays.values())
    linear = cells.shape[1] == 4
    checks = [rr.check("finite", "blocker", "pass" if finite else "fail", finite, True, tool=TOOL), *checks,
              rr.check("element_order", "warning", "fail" if linear else "pass", 1 if linear else 2, 2, tool=TOOL,
                       reason="4-node tetrahedra are too stiff in bending: mesh with order 2" if linear else None)]
    facts = {"schema": SCHEMA, "kind": kind, "nodes": len(points), "cells": len(cells), "calculix": version, **facts}
    out = rr.metrics_doc("fea.solve", inputs={p.name: P._sha(p) for p in (mesh_path, prob_path)}, checks=checks,
                         code_digest=code_digest(), thresholds={"balance": 2e-3}, extra={"solution": facts})
    problems = rr.metrics_problems(out)
    if problems:
        raise P.PhysicsFailure(f"the report breaks its rules: {problems[0]}")
    np.savez_compressed(P.OUT / "result.npz", points=points, cells=cells, facets=mesh["facets_2"],
                        facet_face=mesh["facet_face"], facts=np.array(json.dumps(facts)), **arrays)
    write_vtu(P.OUT / "result.vtu", points, cells, {k: v for k, v in arrays.items() if v.shape[0] == len(points)})
    (P.OUT / "metrics.json").write_text(json.dumps(out, sort_keys=True, indent=1) + "\n")
    return out


# -- fea.view ------------------------------------------------------------------------------------------------------------
def load_result(path: Path, what: str) -> dict[str, Any]:
    with np.load(path) as z:
        if "facts" not in z:
            P.fail(f"params.{what} is fea.solve's result.npz")
        return {**{k: np.asarray(z[k]) for k in z.files if k != "facts"}, "facts": json.loads(str(z["facts"]))}


def headline(facts: Mapping[str, Any]) -> tuple[str, float]:
    """The one figure a refinement must not move: the peak stress, the first frequency or the first buckling factor."""
    if facts["kind"] == "static":
        return "peak von Mises stress", facts["peak_von_mises_pa"]["value"]
    values = facts["frequencies_hz"] if facts["kind"] == "modes" else [v for v in facts["buckling_factors"] if v > 0]
    if not values:
        P.fail("the result holds no mode to compare")
    return ("first natural frequency" if facts["kind"] == "modes" else "first buckling factor"), float(values[0])


FIELDS = {"stress": ("von_mises", 1e-6, "von Mises stress (MPa)"), "displacement": (None, 1e3, "displacement (mm)"),
          "plastic": ("plastic_strain", 100.0, "plastic strain (%)")}


def label_place(pen: Any, font: Any, text: str, mark: tuple[float, float], size: tuple[int, int]) -> tuple[tuple[float, float], str]:
    """Where a mark's label starts (its top left) so that it stays inside the drawing, which ends where the colour scale
    begins, and off the mark's ring: to its right, else to its left, else under or over it. A label wider than the
    drawing is broken into lines."""
    room, gap, edge = size[0] - 16, 16, 8
    lines: list[str] = []
    for word in text.split():
        longer = f"{lines[-1]} {word}" if lines else word
        if lines and pen.textlength(longer, font=font) <= room:
            lines[-1] = longer
        else:
            lines.append(word)
    text, (x, y) = "\n".join(lines), mark
    box = pen.multiline_textbbox((0, 0), text, font=font)
    wide, tall = box[2], box[3]
    if x + gap + wide <= size[0] - edge:
        left, top = x + gap, y - tall / 2
    elif x - gap - wide >= edge:
        left, top = x - gap - wide, y - tall / 2
    else:
        left = min(max(x - wide / 2, edge), size[0] - edge - wide)
        top = y + gap if y + gap + tall <= size[1] - edge else y - gap - tall
    return (left, min(max(top, edge), size[1] - edge - tall)), text


def picture(result: Mapping[str, Any], params: Mapping[str, Any], path: Path) -> dict[str, Any]:
    from PIL import Image, ImageDraw, ImageFont  # noqa: PLC0415

    facts, points, facets = result["facts"], result["points"], result["facets"]
    field = params.get("field", "stress" if facts["kind"] == "static" else "displacement")
    key, scale, label = FIELDS[field]
    u = result["u"]
    if facts["kind"] != "static":
        mode = int(params.get("mode", 1))
        if mode > len(result["mode_shapes"]):
            P.fail(f"params.mode: the result holds {len(result['mode_shapes'])} modes")
        u = result["mode_shapes"][mode - 1]
        u, scale = u / max(np.linalg.norm(u, axis=1).max(), 1e-300), 1.0
        label = f"mode {mode} shape, relative (no unit)"
    if field != "displacement" and key not in result:
        P.fail(f"params.field {field}: this result holds no {key}; solve a static problem"
               + (" with material.plastic" if field == "plastic" else ""))
    values = (np.linalg.norm(u, axis=1) if key is None else result[key]) * scale
    diagonal = float(np.linalg.norm(np.ptp(points, axis=0)))
    largest = float(np.linalg.norm(u, axis=1).max())
    grow = float(params["exaggerate"]) if "exaggerate" in params else 0.06 * diagonal / largest if largest > 0 else 0.0
    # each 6-node triangle is drawn as four, so the field between corner and mid nodes shows
    split = [[0, 3, 5], [3, 1, 4], [5, 4, 2], [3, 4, 5]] if facets.shape[1] == 6 else [[0, 1, 2]]
    triangles = facets[:, split].reshape(-1, 3)
    surface = np.unique(facets)
    low, high = 0.0, float(params.get("max") or values[surface].max())
    if not high > low:
        P.fail("the field is zero everywhere on the surface: there is nothing to draw")
    wide, tall = int(params.get("width", 1600)), int(params.get("height", 1000))
    bar = 230
    size = (wide - bar, tall)
    flat, _ = cm.camera(points + u * grow, params.get("view", "iso"), size)
    shown, place, depth = cm.rasterise(flat, triangles, size)
    pixels = np.full((*shown.shape, 3), 255, np.uint8)
    on = shown >= 0
    pixels[on] = fem._ramp(((values[triangles[shown[on]]] * place[on]).sum(axis=1) - low) / (high - low))
    cm.draw_edges(pixels, depth, flat, cm.feature_edges(points, facets[:, :3], 30)[0])
    sheet = Image.new("RGB", (wide, tall), "white")
    sheet.paste(Image.fromarray(pixels), (0, 0))
    pen, font, small = ImageDraw.Draw(sheet), ImageFont.load_default(size=24), ImageFont.load_default(size=18)
    top, bottom, left = 110, tall - 90, wide - bar + 20
    ramp = fem._ramp(np.linspace(1, 0, bottom - top))[:, None, :].repeat(36, axis=1)
    sheet.paste(Image.fromarray(ramp), (left, top))
    pen.rectangle([left, top, left + 36, bottom], outline="black")
    for t in np.linspace(0, 1, 6):
        y = bottom - t * (bottom - top)
        pen.line([left + 36, y, left + 44, y], fill="black")
        pen.text((left + 50, y), f"{low + t * (high - low):.4g}", fill="black", font=font, anchor="lm")
    over = values[surface].max() > high * (1 + 1e-9)
    name, unit = label.rsplit(" (", 1)
    pen.text((left, top - 66), name.replace("von Mises stress", "von Mises"), fill="black", font=small)
    pen.text((left, top - 40), unit.rstrip(")") + (", clipped" if over else ""), fill="black", font=font)
    pen.text((16, 12), label + ("; shape as built" if grow == 0 else "" if "mode" in label else f"; movement drawn {grow:.3g} times"), fill="black", font=font)
    mark = None
    if field == "stress":
        peak = facts["peak_von_mises_pa"]
        x, y, z = flat[peak["node"]]
        column, row = min(max(int(x), 0), size[0] - 1), min(max(int(y), 0), size[1] - 1)
        mark = {"pixel": [column, row], "seen": bool(z <= depth[row, column] + 4.0), "value": peak["value"] * scale}
        aside = facts["peak_anywhere_pa"]["value"] > 1.02 * peak["value"]   # a higher one at a clamp or a sharp corner
        text = f"peak {mark['value']:.4g} MPa" + (" away from clamps and corners" if aside else "") \
            + ("" if mark["seen"] else " (on a hidden side)")
        pen.ellipse([x - 9, y - 9, x + 9, y + 9], outline="black", width=3)
        at, text = label_place(pen, font, text, (x, y), size)
        pen.multiline_text(at, text, fill="black", font=font, stroke_width=3, stroke_fill="white")
    sheet.save(path)
    return {"field": field, "label": label, "legend": {"min": low, "max": high, "clipped": bool(over)},
            "surface_max": float(values[surface].max()), "exaggerate": grow, "view": params.get("view", "iso"),
            "peak": mark, "covered": float(on.mean())}


def verb_view(spec: Mapping[str, Any]) -> dict[str, Any]:
    params = spec["params"]
    path = Path(params["result"])
    result = load_result(path, "result")
    facts, inputs = result["facts"], {path.name: P._sha(path)}
    limit = float(params.get("tolerance", 0.05))
    name, value = headline(facts)
    converged: dict[str, Any] | None = None
    if "coarser" in params:
        other_path = Path(params["coarser"])
        other = load_result(other_path, "coarser")["facts"]
        inputs[other_path.name] = P._sha(other_path)
        if other["kind"] != facts["kind"]:
            P.fail(f"params.coarser is a {other['kind']} result and params.result a {facts['kind']} one")
        if other["nodes"] * 1.5 > facts["nodes"]:
            P.fail(f"params.coarser has {other['nodes']:,} nodes and params.result {facts['nodes']:,}: result is the finer "
                   "mesh, with at least half as many nodes again; mesh it at about 0.6 of the size", "NOT_REFINED")
        before = headline(other)[1]
        change = abs(value - before) / abs(value) if value else math.inf
        converged = {"figure": name, "coarser": before, "finer": value, "change": change, "nodes": [other["nodes"], facts["nodes"]]}
        check = rr.check("converged", "blocker", "pass" if change <= limit else "fail", float(f"{change:.4g}"), limit,
                         tool=VIEW_TOOL, reason=None if change <= limit else
                         f"the {name} moved {change:.1%} when the mesh was refined: refine again near the peak")
    else:
        check = rr.not_measured("converged", "warning", limit, tool=VIEW_TOOL,
                                reason="solve once more on a finer mesh and pass this result as coarser")
    P.OUT.mkdir(exist_ok=True)
    drawn = picture(result, params, P.OUT / "view.png")
    checks = [check, rr.check("drawn", "blocker", "pass" if drawn["covered"] > 0.01 else "fail",
                              round(drawn["covered"], 4), 0.01, tool=VIEW_TOOL),
              rr.check("legend_whole", "warning", "fail" if drawn["legend"]["clipped"] else "pass", drawn["surface_max"],
                       drawn["legend"]["max"], tool=VIEW_TOOL)]
    out = rr.metrics_doc("fea.view", inputs=inputs, checks=checks, code_digest=code_digest(),
                         thresholds={"tolerance": limit}, extra={"view": drawn, "convergence": converged})
    problems = rr.metrics_problems(out)
    if problems:
        raise P.PhysicsFailure(f"the report breaks its rules: {problems[0]}")
    (P.OUT / "metrics.json").write_text(json.dumps(out, sort_keys=True, indent=1) + "\n")
    return out


VERBS = {"solve": verb_solve, "view": verb_view}


def main(argv: Sequence[str]) -> int:
    if len(argv) != 2 or argv[0] not in VERBS:
        print("usage: fea.py solve|view <spec json>", file=sys.stderr)
        return 2
    spec = json.loads(argv[1])
    return P.run_verb(lambda: VERBS[argv[0]](spec))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
