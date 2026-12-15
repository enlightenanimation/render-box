"""Mechanisms, ground and actuators on CPU: assemblies with closed loops, track and wheel terramechanics, actuator
delay and gain fitted across logs, and inverse kinematics with coupled joints.

    python mech_sim.py assembly|terrain|actuator|ik <spec json>

Four ops share this file (NumPy only, one thread, so the same call repeats to the bit):

- ``assembly.mjcf``: a CAD assembly (parts at their assembled pose, joints between parts at world anchors) becomes
  an MJCF model. A spanning tree from the fixed part carries the bodies and their joints; every joint the tree does not
  use closes a loop and is written as equality constraints (a hinge as two ``connect`` points on its axis, a ball as
  one, a fixed joint as a ``weld``). Coupled joints become joint equalities and declared tendons fixed tendons. A sweep
  drives named joints and solves the loops by Gauss-Newton at each step, so a four-bar's output angle is measured.
- ``terrain.track``: Bekker pressure-sinkage and Janosi-Hanamoto shear for tracks or rigid wheels on a soil (a table
  of soils or the call's own constants): sinkage, compaction and grade resistance, thrust and drawbar pull against
  slip, with the shear integral checked against its closed form; and the ruts a pass leaves as a MuJoCo heightfield.
- ``fit.actuator``: a position servo or torque actuator with a command delay, gains, inertia, viscous and Coulomb
  friction and a torque limit, fitted to several logs at once by Nelder-Mead; held-out logs are scored apart. Joint
  couplings (a tendon-driven finger's distal joint following the middle one) are fitted by least squares.
- ``ik.coupled``: damped least-squares inverse kinematics on the same assembly form, solving only the independent
  joints (coupled joints follow their reference exactly), honouring joint ranges and closing loops, for one target or
  a path of targets a part point; writes joint references a controller can follow.
"""
from __future__ import annotations

import json
import math
import os
import sys
import time
import xml.etree.ElementTree as ET
from collections import deque
from typing import Any, Mapping, Sequence

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import physics as P  # noqa: E402
import media_sim as MS  # noqa: E402

ASSEMBLY = "render.assembly.v1"
LOGS = "render.actuator_logs.v1"
PARTS_MAX = 128
SWEEP_MAX = 2000
LOG_SAMPLES_MAX = 200_000
#: Soil constants after Wong's table of Bekker values (n, kc kN/m^(n+1), kphi kN/m^(n+2), c kPa, phi degrees) with a
#: shear deformation modulus K in metres; approximate values a call may override one by one.
SOILS = {"dry_sand": (1.1, 0.99, 1528.43, 1.04, 28.0, 0.025),
         "sandy_loam": (0.7, 5.27, 1515.04, 1.72, 29.0, 0.02),
         "clay": (0.5, 13.19, 692.15, 4.14, 13.0, 0.01),
         "snow": (1.6, 4.37, 196.72, 1.03, 19.7, 0.04)}

rnd = MS.rnd
verdict = MS.verdict
numbers = MS.numbers


# -- rigid transforms ---------------------------------------------------------------------------------------------

def quat_mat(q: Sequence[float]) -> np.ndarray:
    w, x, y, z = np.asarray(q, float) / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
                     [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
                     [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])


def mat_quat(r: np.ndarray) -> np.ndarray:
    t = np.trace(r)
    if t > 0:
        s = math.sqrt(t + 1.0) * 2
        q = [0.25 * s, (r[2, 1] - r[1, 2]) / s, (r[0, 2] - r[2, 0]) / s, (r[1, 0] - r[0, 1]) / s]
    else:
        i = int(np.argmax(np.diag(r)))
        j, k = (i + 1) % 3, (i + 2) % 3
        s = math.sqrt(1.0 + r[i, i] - r[j, j] - r[k, k]) * 2
        q = [0.0] * 4
        q[0] = (r[k, j] - r[j, k]) / s
        q[1 + i], q[1 + j], q[1 + k] = 0.25 * s, (r[j, i] + r[i, j]) / s, (r[k, i] + r[i, k]) / s
    q = np.asarray(q)
    return q if q[0] >= 0 else -q


def hom(r: np.ndarray, p: Sequence[float]) -> np.ndarray:
    t = np.eye(4)
    t[:3, :3], t[:3, 3] = r, p
    return t


def rot_axis(u: np.ndarray, a: float) -> np.ndarray:
    k = np.array([[0, -u[2], u[1]], [u[2], 0, -u[0]], [-u[1], u[0], 0]])
    return np.eye(3) + math.sin(a) * k + (1 - math.cos(a)) * (k @ k)


def fmt(v: Sequence[float]) -> str:
    return " ".join(f"{float(x):.6g}" for x in v)


# -- assemblies --------------------------------------------------------------------------------------------------

class Mech:
    """An assembly: parts at their CAD pose, a spanning tree of joints from the fixed part, the loop joints left over
    and the couplings that make some tree joints follow others."""

    def __init__(self, doc: Mapping[str, Any]):
        if doc.get("schema") != ASSEMBLY:
            P.fail(f"the assembly needs \"schema\": \"{ASSEMBLY}\"")
        parts = doc.get("parts") or []
        if not 1 <= len(parts) <= PARTS_MAX:
            P.fail(f"an assembly has 1 to {PARTS_MAX} parts")
        self.parts = {str(p["name"]): p for p in parts}
        self.cad = {n: hom(quat_mat(p.get("quat", [1, 0, 0, 0])), numbers(p.get("pos", [0, 0, 0]), 3, f"{n}'s pos"))
                    for n, p in self.parts.items()}
        fixed = [n for n, p in self.parts.items() if p.get("fixed")]
        if len(fixed) != 1:
            P.fail("fix exactly one part (\"fixed\": true); join other grounded parts to it with fixed joints")
        self.root = fixed[0]
        self.joints: dict[str, dict[str, Any]] = {}
        for j in doc.get("joints") or []:
            name, kind = str(j["name"]), j.get("type", "hinge")
            if kind not in ("hinge", "slide", "ball", "fixed"):
                P.fail(f"joint {name}'s type is hinge, slide, ball or fixed")
            if j.get("parent") not in self.parts or j.get("child") not in self.parts:
                P.fail(f"joint {name} joins parts the assembly does not list")
            axis = numbers(j.get("axis", [0, 0, 1]), 3, f"joint {name}'s axis")
            if np.linalg.norm(axis) == 0:
                P.fail(f"joint {name}'s axis is zero")
            self.joints[name] = {**j, "type": kind, "anchor": numbers(j.get("anchor", [0, 0, 0]), 3, f"joint {name}'s anchor"),
                                 "axis": axis / np.linalg.norm(axis)}
        self.span = float(doc.get("span_m", 0.05))
        # breadth-first spanning tree: body -> (joint, tree parent, sign)
        self.tree: dict[str, tuple[str | None, str | None, float]] = {self.root: (None, None, 1.0)}
        self.order = [self.root]
        queue, used = deque([self.root]), set()
        while queue:
            b = queue.popleft()
            for name, j in self.joints.items():
                if name in used:
                    continue
                other, sign = (j["child"], 1.0) if j["parent"] == b else ((j["parent"], -1.0) if j["child"] == b else (None, 0))
                if other is None or other in self.tree:
                    continue
                if j["type"] == "ball":
                    continue  # a ball in the tree would need three coordinates: it closes loops only
                used.add(name)
                self.tree[other] = (name, b, sign)
                self.order.append(other)
                queue.append(other)
        loose = sorted(set(self.parts) - set(self.tree))
        if loose:
            P.fail(f"parts {loose} join the fixed part by no hinge, slide or fixed joint")
        self.tree_joints = [self.tree[b][0] for b in self.order[1:]]
        self.loops = [n for n in self.joints if n not in used]
        for n in self.loops:
            if self.joints[n]["type"] == "slide":
                P.fail(f"joint {n} closes a loop as a slide: break the loop at a hinge, ball or fixed joint instead")
        self.coupled: dict[str, tuple[str, float, float]] = {}
        for c in doc.get("couplings") or []:
            dep, ref = str(c.get("joint")), str(c.get("follows"))
            if dep not in self.tree_joints or ref not in self.tree_joints or dep == ref:
                P.fail(f"coupling {dep} -> {ref} names joints outside the tree")
            self.coupled[dep] = (ref, float(c.get("ratio", 1.0)), float(c.get("offset", 0.0)))
        self.moving = [n for n in self.tree_joints if self.joints[n]["type"] != "fixed"]
        self.free = [n for n in self.moving if n not in self.coupled]

    def full(self, q: Mapping[str, float]) -> dict[str, float]:
        out = {n: float(q.get(n, 0.0)) for n in self.moving}
        for dep, (ref, ratio, off) in self.coupled.items():
            out[dep] = off + ratio * out[ref]
        return out

    def motion(self, name: str, q: float) -> np.ndarray:
        j = self.joints[name]
        if j["type"] == "hinge":
            a = j["anchor"]
            return hom(np.eye(3), a) @ hom(rot_axis(j["axis"], q), [0, 0, 0]) @ hom(np.eye(3), -a)
        if j["type"] == "slide":
            return hom(np.eye(3), j["axis"] * q)
        return np.eye(4)

    def fk(self, q: Mapping[str, float]) -> dict[str, np.ndarray]:
        qq = self.full(q)
        world = {self.root: self.cad[self.root]}
        for b in self.order[1:]:
            name, parent, sign = self.tree[b]
            world[b] = world[parent] @ np.linalg.inv(self.cad[parent]) @ self.motion(name, sign * qq.get(name, 0.0)) @ self.cad[b]
        return world

    def point(self, world: Mapping[str, np.ndarray], body: str, p_cad: np.ndarray) -> np.ndarray:
        return (world[body] @ np.linalg.inv(self.cad[body]) @ np.append(p_cad, 1.0))[:3]

    def loop_points(self, name: str) -> list[np.ndarray]:
        j = self.joints[name]
        a, s = j["anchor"], self.span
        if j["type"] == "hinge":
            return [a, a + j["axis"] * s]
        if j["type"] == "ball":
            return [a]
        return [a, a + np.array([s, 0, 0]), a + np.array([0, s, 0])]

    def closure(self, q: Mapping[str, float]) -> np.ndarray:
        world = self.fk(q)
        out = [self.point(world, self.joints[n]["parent"], p) - self.point(world, self.joints[n]["child"], p)
               for n in self.loops for p in self.loop_points(n)]
        return np.concatenate(out) if out else np.zeros(0)


def solve(residual, x0: np.ndarray, lo: np.ndarray, hi: np.ndarray, damping: float = 1e-6, iters: int = 60,
          tol: float = 1e-22) -> tuple[np.ndarray, float]:
    """Damped Gauss-Newton with central-difference Jacobians, clamped to the joint ranges; returns x and |r|."""
    x = np.clip(x0.astype(float), lo, hi)
    r = residual(x)
    for _ in range(iters):
        if not len(x) or float(r @ r) < tol:
            break
        jac = np.empty((len(r), len(x)))
        for k in range(len(x)):
            e = np.zeros(len(x))
            e[k] = 1e-7
            jac[:, k] = (residual(x + e) - residual(x - e)) / 2e-7
        step = np.linalg.solve(jac.T @ jac + damping * np.eye(len(x)), -jac.T @ r)
        x_new = np.clip(x + step, lo, hi)
        r_new = residual(x_new)
        if float(r_new @ r_new) > float(r @ r):
            damping *= 10
            if damping > 1e6:
                break
            continue
        x, r, damping = x_new, r_new, max(damping / 3, 1e-12)
    return x, float(np.sqrt(r @ r)) if len(r) else 0.0


def ranges(mech: Mech, names: Sequence[str]) -> tuple[np.ndarray, np.ndarray]:
    lo, hi = [], []
    for n in names:
        rg = mech.joints[n].get("range")
        lo.append(float(rg[0]) if rg else -1e9)
        hi.append(float(rg[1]) if rg else 1e9)
    return np.array(lo), np.array(hi)


def mjcf(mech: Mech, doc: Mapping[str, Any], solref: Sequence[float]) -> str:
    root = ET.Element("mujoco", model=str(doc.get("name", "assembly")))
    ET.SubElement(root, "compiler", angle="radian")
    meshes = sorted({str(p["geom"]["mesh"]) for p in mech.parts.values() if (p.get("geom") or {}).get("type") == "mesh"})
    if meshes:
        asset = ET.SubElement(root, "asset")
        for m in meshes:
            ET.SubElement(asset, "mesh", name=os.path.splitext(os.path.basename(m))[0], file=m)
    elements = {"world": ET.SubElement(root, "worldbody")}
    for b in mech.order:
        name, parent, sign = mech.tree[b]
        cad = mech.cad[b]
        rel = cad if parent is None else np.linalg.inv(mech.cad[parent]) @ cad
        body = ET.SubElement(elements["world" if parent is None else parent], "body", name=b, pos=fmt(rel[:3, 3]),
                             quat=fmt(mat_quat(rel[:3, :3])))
        elements[b] = body
        if name is not None and mech.joints[name]["type"] != "fixed":
            j = mech.joints[name]
            attrs = {"name": name, "type": j["type"], "axis": fmt(cad[:3, :3].T @ (sign * j["axis"]))}
            if j["type"] == "hinge":
                attrs["pos"] = fmt((np.linalg.inv(cad) @ np.append(j["anchor"], 1.0))[:3])
            if j.get("range"):
                lo, hi = sorted(sign * float(v) for v in j["range"])
                attrs.update(range=f"{lo:.6g} {hi:.6g}", limited="true")
            for key in ("damping", "armature", "frictionloss"):
                if j.get(key) is not None:
                    attrs[key] = f"{float(j[key]):.6g}"
            ET.SubElement(body, "joint", **attrs)
        part = mech.parts[b]
        g = dict(part.get("geom") or {"type": "sphere", "size": [0.01]})
        attrs = {"name": f"{b}_geom", "type": str(g.get("type", "box"))}
        if attrs["type"] == "mesh":
            attrs["mesh"] = os.path.splitext(os.path.basename(str(g["mesh"])))[0]
        else:
            attrs["size"] = fmt(g.get("size", [0.01]))
        for key in ("pos", "quat", "fromto", "rgba"):
            if g.get(key) is not None:
                attrs[key] = fmt(g[key])
        if part.get("mass") is not None:
            attrs["mass"] = f"{float(part['mass']):.6g}"
        ET.SubElement(body, "geom", **attrs)
    if mech.loops or mech.coupled:
        eq = ET.SubElement(root, "equality")
        for n in mech.loops:
            j = mech.joints[n]
            a_body = j["parent"]
            if j["type"] == "fixed":
                ET.SubElement(eq, "weld", name=n, body1=a_body, body2=j["child"], solref=fmt(solref))
                continue
            for k, p in enumerate(mech.loop_points(n)):
                local = (np.linalg.inv(mech.cad[a_body]) @ np.append(p, 1.0))[:3]
                ET.SubElement(eq, "connect", name=f"{n}_{k}", body1=a_body, body2=j["child"], anchor=fmt(local),
                              solref=fmt(solref))
        for dep, (ref, ratio, off) in mech.coupled.items():
            ET.SubElement(eq, "joint", name=f"{dep}_follows_{ref}", joint1=dep, joint2=ref, polycoef=fmt([off, ratio, 0, 0, 0]))
    tendons = doc.get("tendons") or []
    if tendons:
        ten = ET.SubElement(root, "tendon")
        for t in tendons:
            fx = ET.SubElement(ten, "fixed", name=str(t["name"]))
            for item in t.get("joints") or []:
                if item.get("joint") not in mech.moving:
                    P.fail(f"tendon {t['name']} names {item.get('joint')}, not a moving tree joint")
                ET.SubElement(fx, "joint", joint=str(item["joint"]), coef=f"{float(item.get('coef', 1.0)):.6g}")
    if mech.loops:
        contact = ET.SubElement(root, "contact")
        for n in mech.loops:
            ET.SubElement(contact, "exclude", body1=mech.joints[n]["parent"], body2=mech.joints[n]["child"])
    acts = doc.get("actuators") or []
    if acts:
        act = ET.SubElement(root, "actuator")
        for a in acts:
            target = str(a.get("joint") or a.get("tendon"))
            kind = a.get("kind", "position")
            attrs = {"name": str(a.get("name", f"{target}_{kind}")), ("joint" if a.get("joint") else "tendon"): target}
            if kind == "position":
                attrs["kp"] = f"{float(a.get('kp', 10.0)):.6g}"
            else:
                attrs["gear"] = f"{float(a.get('gear', 1.0)):.6g}"
            if a.get("ctrlrange"):
                attrs.update(ctrlrange=fmt(a["ctrlrange"]), ctrllimited="true")
            ET.SubElement(act, "position" if kind == "position" else "motor", **attrs)
    ET.indent(root)
    return ET.tostring(root, encoding="unicode") + "\n"


def read_json(path: str, what: str) -> dict[str, Any]:
    try:
        return json.loads(open(path, encoding="utf-8").read())
    except (OSError, ValueError) as exc:
        P.fail(f"{what} does not read as JSON: {exc}")
        raise


def write_common(op: str, engine: str, arrays: dict[str, np.ndarray], m: dict[str, Any], started: float,
                 extra: Mapping[str, Any] | None = None) -> dict[str, Any]:
    doc = P.measures_bytes([op], ["r0"], [m])
    arrays = {"row_id": np.asarray(["r0"]), **arrays}
    P.write_trace(arrays, P.OUT / "rows.npz")
    (P.OUT / "measures.json").write_bytes(doc)
    output = P.arrays_hash(arrays)
    output.update(doc)
    report = {"op": op, "engine": engine, "versions": {"numpy": np.__version__}, "rows": 1, "verdicts": [m["verdict"]],
              "s_call": round(time.perf_counter() - started, 4), "output_hash": output.hexdigest(), **(extra or {})}
    (P.OUT / "report.json").write_text(json.dumps(report, sort_keys=True, indent=1))
    return report


def assembly_simulate(spec: Mapping[str, Any]) -> dict[str, Any]:
    started = time.perf_counter()
    p = spec["params"]
    doc = read_json(p["assembly"], "params.assembly")
    mech = Mech(doc)
    P.OUT.mkdir(exist_ok=True)
    tol = float(p.get("tolerance_m", 1e-6))
    xml = mjcf(mech, doc, p.get("solref") or [0.004, 1.0])
    (P.OUT / "model.xml").write_text(xml)
    cad_closure = float(np.max(np.abs(mech.closure({})))) if mech.loops else 0.0
    # mobility: free tree coordinates minus the rank of the loop constraints at the CAD pose
    if mech.loops and mech.free:
        x0 = np.zeros(len(mech.free))
        jac = np.empty((len(mech.closure({})), len(mech.free)))
        for k in range(len(mech.free)):
            e = np.zeros(len(mech.free))
            e[k] = 1e-6
            plus = mech.closure(dict(zip(mech.free, x0 + e)))
            minus = mech.closure(dict(zip(mech.free, x0 - e)))
            jac[:, k] = (plus - minus) / 2e-6
        rank = int(np.linalg.matrix_rank(jac, tol=1e-6))
    else:
        rank = 0
    m: dict[str, Any] = {"parts": len(mech.parts), "joints": len(mech.joints), "tree_joints": len(mech.tree_joints),
                         "loops": len(mech.loops), "couplings": len(mech.coupled), "mobility": len(mech.free) - rank,
                         "cad_closure_m": rnd(cad_closure, 9)}
    arrays: dict[str, np.ndarray] = {}
    checks = {"closed_at_cad": cad_closure <= tol, "movable": m["mobility"] >= 0}
    drive = p.get("drive")
    if drive is not None:
        sweep = read_sweep(p, mech)
        names = list(sweep)
        steps = len(next(iter(sweep.values())))
        unknown = [n for n in mech.free if n not in names]
        lo, hi = ranges(mech, unknown)
        x = np.zeros(len(unknown))
        q_all = np.zeros((steps, len(mech.moving)))
        worst, failed = 0.0, 0
        for s in range(steps):
            fixed = {n: float(sweep[n][s]) for n in names}

            def res(v: np.ndarray, fixed: Mapping[str, float] = fixed) -> np.ndarray:
                return mech.closure({**fixed, **dict(zip(unknown, v))})
            x, err = solve(res, x, lo, hi)
            worst = max(worst, err)
            failed += err > tol
            full = mech.full({**fixed, **dict(zip(unknown, x))})
            q_all[s] = [full[n] for n in mech.moving]
        arrays = {"joint_names": np.asarray(mech.moving), "q": q_all}
        for k, n in enumerate(mech.moving):
            m[f"q_range_{n}"] = [rnd(q_all[:, k].min()), rnd(q_all[:, k].max())]
        m.update({"sweep_steps": steps, "max_closure_m": rnd(worst, 9), "unsolved_steps": int(failed)})
        checks["closed_on_sweep"] = failed == 0
        (P.OUT / "sweep.json").write_text(json.dumps({"joints": mech.moving, "q": q_all.round(9).tolist()}))
    checks["finite"] = all(isinstance(v, (int, list)) or (v is not None and math.isfinite(v)) for v in m.values())
    m.update(verdict(checks))
    return write_common("assembly.mjcf", "numpy kinematics, ElementTree MJCF", arrays, m, started,
                        {"tree": {b: mech.tree[b][0] for b in mech.order[1:]}, "loop_joints": mech.loops})


def read_sweep(p: Mapping[str, Any], mech: Mech) -> dict[str, np.ndarray]:
    """``drive`` names one free joint; ``drive_range`` [start, stop] and ``steps`` sample it evenly."""
    name = str(p["drive"])
    if name not in mech.free:
        P.fail(f"params.drive {name} is not a free joint of the tree (free: {mech.free})")
    rg = numbers(p.get("drive_range", [0.0, 1.0]), 2, "params.drive_range")
    steps = int(p.get("steps", 50))
    if not 2 <= steps <= SWEEP_MAX:
        P.fail(f"params.steps is 2 to {SWEEP_MAX}")
    return {name: np.linspace(rg[0], rg[1], steps)}


# -- terramechanics ----------------------------------------------------------------------------------------------

def soil_of(p: Mapping[str, Any]) -> dict[str, float]:
    name = p.get("soil", "dry_sand")
    if name not in SOILS:
        P.fail(f"params.soil is one of {sorted(SOILS)}")
    n, kc, kphi, c, phi, k = SOILS[name]
    out = {"n": n, "kc": kc * 1000, "kphi": kphi * 1000, "c": c * 1000, "phi": math.radians(phi), "K": k}
    for key, scale, field in (("n", 1, "n"), ("kc", 1000, "kc"), ("kphi", 1000, "kphi"), ("c_kpa", 1000, "c"),
                              ("k_m", 1, "K")):
        if p.get(key) is not None:
            out[field] = float(p[key]) * scale
    if p.get("phi_deg") is not None:
        out["phi"] = math.radians(float(p["phi_deg"]))
    return out


def shear_closed(area: float, load: float, s: Mapping[str, float], slip: float, length: float) -> float:
    """Janosi-Hanamoto thrust of a track of uniform pressure: (A c + W tan phi)(1 - K/(i l)(1 - exp(-i l / K)))."""
    if slip <= 0:
        return 0.0
    il = slip * length
    return (area * s["c"] + load * math.tan(s["phi"])) * (1 - s["K"] / il * (1 - math.exp(-il / s["K"])))


def shear_integral(width: float, length: float, pressure: np.ndarray, s: Mapping[str, float], slip: float) -> float:
    """The same thrust summed along the contact: shear displacement j = i x, tau = (c + p tan phi)(1 - exp(-j/K))."""
    x = (np.arange(len(pressure)) + 0.5) * length / len(pressure)
    tau = (s["c"] + pressure * math.tan(s["phi"])) * (1 - np.exp(-slip * x / s["K"]))
    return float(width * tau.sum() * length / len(pressure))


def terrain_simulate(spec: Mapping[str, Any]) -> dict[str, Any]:
    started = time.perf_counter()
    p = spec["params"]
    s = soil_of(p)
    kind = p.get("kind", "track")
    mass, g = float(p.get("mass_kg", 1000.0)), 9.81
    slope = math.radians(float(p.get("slope_deg", 0.0)))
    weight = mass * g
    normal, grade = weight * math.cos(slope), weight * math.sin(slope)
    width = float(p.get("width_m", 0.3))
    k_eq = s["kc"] / width + s["kphi"]
    if kind == "track":
        count, length = int(p.get("tracks", 2)), float(p.get("length_m", 1.5))
        load = normal / count
        pressure = load / (width * length)
        sinkage = (pressure / k_eq) ** (1 / s["n"])
        resistance = count * width * k_eq * sinkage ** (s["n"] + 1) / (s["n"] + 1)
    elif kind == "wheel":
        count, dia = int(p.get("wheels", 4)), float(p.get("diameter_m", 0.6))
        load = normal / count
        sinkage = (3 * load / ((3 - s["n"]) * (s["kc"] + width * s["kphi"]) * math.sqrt(dia))) ** (2 / (2 * s["n"] + 1))
        length = math.sqrt(max(dia * sinkage - sinkage ** 2, 1e-12))  # chord of the sunk arc, front half
        pressure = load / (width * length)
        resistance = count * width * k_eq * sinkage ** (s["n"] + 1) / (s["n"] + 1)
    else:
        P.fail("params.kind is track or wheel")
        raise AssertionError
    slips = numbers(p.get("slips", [0.02, 0.05, 0.1, 0.2, 0.3, 0.5, 0.8]), None, "params.slips")
    if not ((slips > 0) & (slips <= 1)).all() or len(slips) > 64:
        P.fail("params.slips are up to 64 values above 0 and at most 1")
    samples = int(p.get("samples", 400))
    thrust, closed, pull = [], [], []
    for i in slips:
        t_num = count * shear_integral(width, length, np.full(samples, pressure), s, float(i))
        t_cf = count * shear_closed(width * length, load, s, float(i), length)
        thrust.append(t_num)
        closed.append(t_cf)
        pull.append(t_num - resistance - grade)
    thrust, closed, pull = np.array(thrust), np.array(closed), np.array(pull)
    agreement = float(np.max(np.abs(thrust - closed) / np.maximum(np.abs(closed), 1e-9)))
    best = int(np.argmax(pull))
    m: dict[str, Any] = {"kind": kind, "contact_pressure_kpa": rnd(pressure / 1000), "sinkage_m": rnd(sinkage, 9),
                         "compaction_resistance_n": rnd(resistance), "grade_resistance_n": rnd(grade),
                         "contact_length_m": rnd(length), "thrust_n": [rnd(v, 3) for v in thrust],
                         "drawbar_pull_n": [rnd(v, 3) for v in pull], "slips": [rnd(v) for v in slips],
                         "peak_pull_n": rnd(pull[best], 3), "peak_pull_slip": rnd(slips[best]),
                         "pull_coefficient": rnd(pull[best] / weight), "mobile": bool(pull[best] > 0),
                         "closed_form_error": rnd(agreement, 8)}
    clearance = float(p.get("clearance_m", 0.3))
    checks = {"finite": bool(np.isfinite(pull).all() and math.isfinite(sinkage)),
              "closed_form": agreement <= float(p.get("tolerance", 0.01)), "clears_belly": sinkage < clearance}
    arrays = {"slips": slips, "thrust_n": thrust, "drawbar_pull_n": pull}
    path = p.get("path")
    if path is not None:
        P.OUT.mkdir(exist_ok=True)
        seg = numbers(path, 4, "params.path")
        cell = float(p.get("cell_m", 0.05))
        gauge = float(p.get("gauge_m", 3 * width))
        margin = gauge + width
        lo = np.minimum(seg[:2], seg[2:]) - margin
        hi = np.maximum(seg[:2], seg[2:]) + margin
        nx, ny = (np.round((hi - lo) / cell).astype(int) + 1)
        if nx * ny > MS.GRID_MAX:
            P.fail("the rut grid is too large: raise params.cell_m")
        xs, ys = lo[0] + np.arange(nx) * cell, lo[1] + np.arange(ny) * cell
        gx, gy = np.meshgrid(xs, ys)
        d = seg[2:] - seg[:2]
        span = float(np.linalg.norm(d)) or 1e-9
        u = d / span
        along = (gx - seg[0]) * u[0] + (gy - seg[1]) * u[1]
        across = -(gx - seg[0]) * u[1] + (gy - seg[1]) * u[0]
        on = (along >= 0) & (along <= span)
        rut = np.zeros_like(gx)
        for off in (-gauge / 2, gauge / 2):
            rut = np.where(on & (np.abs(across - off) <= width / 2), -sinkage, rut)
        rut = rut.astype(np.float64)
        base, zmax = MS.write_hfield(rut, lo, cell)
        m.update({"rut_cells": int((rut < 0).sum()), "rut_depth_m": rnd(-base, 9)})
        arrays["rut"] = rut.astype(np.float32)
    else:
        P.OUT.mkdir(exist_ok=True)
    m.update(verdict(checks))
    return write_common("terrain.track", "numpy Bekker and Janosi-Hanamoto", arrays, m, started,
                        {"soil": {k: rnd(v) for k, v in s.items()}, "units": {"force": "N", "length": "m"}})


# -- actuator fitting --------------------------------------------------------------------------------------------

MODEL_KEYS = ("gain", "kp", "kd", "delay_s", "inertia", "damping", "friction", "limit")
MODEL_DEFAULTS = {"gain": 1.0, "kp": 20.0, "kd": 1.0, "delay_s": 0.0, "inertia": 1.0, "damping": 0.0, "friction": 0.0,
                  "limit": 1e9}


def read_logs(path: str) -> dict[str, Any]:
    doc = read_json(path, "params.logs")
    if doc.get("schema") != LOGS:
        P.fail(f"the logs need \"schema\": \"{LOGS}\"")
    logs = doc.get("logs") or []
    if not logs:
        P.fail("the logs file holds no log")
    total = 0
    for k, lg in enumerate(logs):
        for key in ("t", "u", "q"):
            if key not in lg and not (key in ("u", "q") and "joints" in lg):
                P.fail(f"log {k} needs t, u and q")
        total += len(lg["t"])
    if total > LOG_SAMPLES_MAX:
        P.fail(f"the logs hold {total} samples, past {LOG_SAMPLES_MAX:,}")
    return doc


def simulate_log(lg: Mapping[str, Any], par: Mapping[str, float], kind: str, sub: int) -> np.ndarray:
    t = np.asarray(lg["t"], float)
    u = np.asarray(lg["u"], float)
    q_meas = np.asarray(lg["q"], float)
    dt = np.diff(t)
    h_all = np.repeat(dt / sub, sub)
    t_sub = t[0] + np.concatenate([[0.0], np.cumsum(h_all)])[:-1]
    u_del = np.interp(t_sub - par["delay_s"], t, u)  # held at the first command before the log starts
    q, v = float(q_meas[0]), float(lg.get("v0", 0.0))
    out = np.empty(len(t))
    out[0] = q
    gain, kp, kd, inertia = par["gain"], par["kp"], par["kd"], par["inertia"]
    damping, friction, limit = par["damping"], par["friction"], par["limit"]
    servo = kind == "servo"
    for k in range(len(h_all)):
        cmd = u_del[k]
        tau = kp * (cmd - q) - kd * v if servo else gain * cmd
        tau = limit if tau > limit else (-limit if tau < -limit else tau)
        acc = (tau - damping * v - friction * math.tanh(v / 1e-3)) / inertia
        v += acc * h_all[k]
        q += v * h_all[k]
        if (k + 1) % sub == 0:
            out[(k + 1) // sub] = q
    return out


def nelder_mead(f, k: int, evals: int, start: np.ndarray) -> tuple[np.ndarray, float, int]:
    """Nelder-Mead on the unit cube (points clamped to it)."""
    pts = [np.clip(start, 0, 1)]
    for i in range(k):
        e = start.copy()
        e[i] = e[i] + 0.25 if e[i] < 0.75 else e[i] - 0.25
        pts.append(np.clip(e, 0, 1))
    vals = [f(x) for x in pts]
    used = len(pts)
    while used < evals:
        order = np.argsort(vals)
        pts, vals = [pts[i] for i in order], [vals[i] for i in order]
        if abs(vals[-1] - vals[0]) <= 1e-14 * (abs(vals[0]) + 1e-30) and np.ptp(np.array(pts), axis=0).max() < 1e-9:
            break
        centre = np.mean(pts[:-1], axis=0)
        xr = np.clip(centre + (centre - pts[-1]), 0, 1)
        fr = f(xr)
        used += 1
        if fr < vals[0]:
            xe = np.clip(centre + 2 * (centre - pts[-1]), 0, 1)
            fe = f(xe)
            used += 1
            pts[-1], vals[-1] = (xe, fe) if fe < fr else (xr, fr)
        elif fr < vals[-2]:
            pts[-1], vals[-1] = xr, fr
        else:
            xc = np.clip(centre + 0.5 * (pts[-1] - centre), 0, 1)
            fc = f(xc)
            used += 1
            if fc < vals[-1]:
                pts[-1], vals[-1] = xc, fc
            else:
                for i in range(1, len(pts)):
                    pts[i] = pts[0] + 0.5 * (pts[i] - pts[0])
                    vals[i] = f(pts[i])
                    used += 1
    i = int(np.argmin(vals))
    return pts[i], float(vals[i]), used


def actuator_simulate(spec: Mapping[str, Any]) -> dict[str, Any]:
    started = time.perf_counter()
    p = spec["params"]
    doc = read_logs(p["logs"])
    logs = doc["logs"]
    P.OUT.mkdir(exist_ok=True)
    m: dict[str, Any] = {"logs": len(logs)}
    arrays: dict[str, np.ndarray] = {}
    checks: dict[str, bool] = {}
    fit_doc: dict[str, Any] = {}
    model = doc.get("model") or {}
    timed = [lg for lg in logs if "u" in lg and "q" in lg]
    if model and timed:
        kind = model.get("kind", "servo")
        if kind not in ("servo", "torque"):
            P.fail("the model's kind is servo or torque")
        fixed, free, bounds = dict(MODEL_DEFAULTS), [], []
        for key in MODEL_KEYS:
            val = model.get(key)
            if isinstance(val, Mapping):
                lo, hi = (float(v) for v in val["bounds"])
                if not 0 <= lo < hi:
                    P.fail(f"the model's {key} bounds are 0 <= low < high")
                free.append(key)
                bounds.append((lo, hi))
            elif val is not None:
                fixed[key] = float(val)
        if not free:
            P.fail("the model names no parameter to fit: give one {\"bounds\": [low, high]}")
        holdout = {int(v) for v in (p.get("holdout") or [])}
        if holdout and not holdout < set(range(len(timed))):
            P.fail("params.holdout names log indices the file does not hold, or every log")
        train = [k for k in range(len(timed)) if k not in holdout]
        sub = int(p.get("substeps", 2))
        scale = [np.var(np.asarray(timed[k]["q"], float)) + 1e-12 for k in range(len(timed))]

        def params_of(x: np.ndarray) -> dict[str, float]:
            out = dict(fixed)
            for (lo, hi), key, xi in zip(bounds, free, x):
                out[key] = lo * (hi / lo) ** xi if lo > 0 and hi / lo >= 100 else lo + (hi - lo) * xi
            return out

        def loss(x: np.ndarray, which: Sequence[int] = train) -> float:
            par = params_of(x)
            total = 0.0
            for k in which:
                sim = simulate_log(timed[k], par, kind, sub)
                if not np.isfinite(sim).all():
                    return 1e30
                total += float(np.mean((sim - np.asarray(timed[k]["q"], float)) ** 2)) / scale[k]
            return total / len(which)

        evals = int(p.get("max_evals", 400))
        best_x, best_f, used = None, math.inf, 0
        for start in (np.full(len(free), 0.5), np.full(len(free), 0.25), np.full(len(free), 0.75)):
            if used >= evals:
                break
            x, fx, n = nelder_mead(loss, len(free), max(evals - used, len(free) + 2), start)
            used += n
            if fx < best_f:
                best_x, best_f = x, fx
        par = params_of(best_x)
        rms = []
        for k, lg in enumerate(timed):
            sim = simulate_log(lg, par, kind, sub)
            rms.append(float(np.sqrt(np.mean((sim - np.asarray(lg["q"], float)) ** 2))))
            arrays[f"q_model_{k}"] = sim
            arrays[f"q_log_{k}"] = np.asarray(lg["q"], float)
        tol = float(p.get("tolerance", 0.02))
        train_rms = max(rms[k] for k in train)
        held = [rms[k] for k in sorted(holdout)]
        m.update({"model": kind, "evals": used, "fitted": {k: rnd(par[k], 8) for k in free},
                  "train_rms": rnd(train_rms, 8), "holdout_rms": rnd(max(held), 8) if held else None,
                  "log_rms": [rnd(v, 8) for v in rms]})
        checks.update({"train_fit": train_rms <= tol, "holdout_fit": (max(held) <= 2 * tol) if held else True})
        fit_doc["model"] = {"kind": kind, **{k: rnd(par[k], 10) for k in MODEL_KEYS}}
        if kind == "servo" and "inertia" not in free and "kp" in free:
            fit_doc["note"] = "kp, kd, damping and friction are read per unit of the inertia held fixed"
    couplings = doc.get("couplings") or []
    if couplings:
        fits = []
        for c in couplings:
            dep, ref = str(c["joint"]), str(c["follows"])
            xs, ys = [], []
            for lg in logs:
                joints = lg.get("joints") or {}
                if dep in joints and ref in joints:
                    xs.append(np.asarray(joints[ref], float))
                    ys.append(np.asarray(joints[dep], float))
            if not xs:
                P.fail(f"no log carries joints {dep} and {ref}")
            x, y = np.concatenate(xs), np.concatenate(ys)
            a = np.vstack([np.ones_like(x), x]).T
            (off, ratio), *_ = np.linalg.lstsq(a, y, rcond=None)
            res = float(np.sqrt(np.mean((a @ np.array([off, ratio]) - y) ** 2)))
            fits.append({"joint": dep, "follows": ref, "ratio": rnd(ratio, 8), "offset": rnd(off, 8), "rms": rnd(res, 8)})
        m["couplings"] = fits
        checks["couplings_fit"] = all(f["rms"] <= float(p.get("tolerance", 0.02)) for f in fits)
        fit_doc["couplings"] = fits
    if not checks:
        P.fail("the logs file has neither a model with t, u and q logs nor couplings to fit")
    checks["finite"] = all(np.isfinite(v).all() for v in arrays.values() if v.dtype.kind == "f")
    m.update(verdict(checks))
    (P.OUT / "fit.json").write_text(json.dumps(fit_doc, sort_keys=True, indent=1))
    return write_common("fit.actuator", "numpy servo model, Nelder-Mead", arrays, m, started)


# -- inverse kinematics ------------------------------------------------------------------------------------------

def ik_simulate(spec: Mapping[str, Any]) -> dict[str, Any]:
    started = time.perf_counter()
    p = spec["params"]
    doc = read_json(p["assembly"], "params.assembly")
    mech = Mech(doc)
    goals = doc.get("targets") or []
    if not goals:
        P.fail("the assembly lists no targets: [{\"part\", \"point\" (world, CAD pose), \"target\" or \"path\"}]")
    times: list[float] = []
    for g in goals:
        if g.get("part") not in mech.parts:
            P.fail(f"target part {g.get('part')} is not in the assembly")
        if g.get("path"):
            times += [float(row[0]) for row in g["path"]]
    times = sorted(set(times)) or [0.0]
    if len(times) > SWEEP_MAX:
        P.fail(f"the paths hold {len(times)} times, past {SWEEP_MAX}")
    hold = {str(n) for n in p.get("hold") or []} if isinstance(p.get("hold"), list) else set()
    unknown = [n for n in mech.free if n not in hold]
    lo, hi = ranges(mech, unknown)
    loop_w = float(p.get("loop_weight", 30.0))
    x = np.zeros(len(unknown))
    q_all = np.zeros((len(times), len(mech.moving)))
    errors = np.zeros(len(times))
    for s, t in enumerate(times):
        aims = []
        for g in goals:
            if g.get("path"):
                arr = np.asarray(g["path"], float)
                aims.append(np.array([np.interp(t, arr[:, 0], arr[:, k]) for k in (1, 2, 3)]))
            else:
                aims.append(numbers(g["target"], 3, "a target"))

        def res(v: np.ndarray, aims: list[np.ndarray] = aims) -> np.ndarray:
            q = dict(zip(unknown, v))
            world = mech.fk(q)
            parts = [mech.point(world, g["part"], numbers(g["point"], 3, "a target point")) - a
                     for g, a in zip(goals, aims)]
            if mech.loops:
                parts.append(loop_w * mech.closure(q))
            return np.concatenate(parts)
        x, _ = solve(res, x, lo, hi, damping=float(p.get("damping", 1e-4)), iters=int(p.get("iterations", 100)))
        q = dict(zip(unknown, x))
        world = mech.fk(q)
        errors[s] = max(float(np.linalg.norm(mech.point(world, g["part"], numbers(g["point"], 3, "a target point")) - a))
                        for g, a in zip(goals, aims))
        full = mech.full(q)
        q_all[s] = [full[n] for n in mech.moving]
    tol = float(p.get("tolerance_m", 0.001))
    coupling_err = 0.0
    for dep, (ref, ratio, off) in mech.coupled.items():
        i, j = mech.moving.index(dep), mech.moving.index(ref)
        coupling_err = max(coupling_err, float(np.max(np.abs(q_all[:, i] - (off + ratio * q_all[:, j])))))
    at_limit = int(sum(np.isclose(x[k], lo[k]) or np.isclose(x[k], hi[k]) for k in range(len(x))))
    P.OUT.mkdir(exist_ok=True)
    refs = {"schema": "render.joint_refs.v1", "times": times,
            "joints": {n: q_all[:, k].round(9).tolist() for k, n in enumerate(mech.moving)}}
    (P.OUT / "references.json").write_text(json.dumps(refs, sort_keys=True))
    m = {"targets": len(goals), "samples": len(times), "max_error_m": rnd(errors.max(), 9),
         "reached_share": rnd(float((errors <= tol).mean())), "coupling_error": rnd(coupling_err, 12),
         "free_joints": len(unknown), "at_limit_end": at_limit}
    checks = {"finite": bool(np.isfinite(q_all).all()), "reached": bool((errors <= tol).all()),
              "coupled": coupling_err <= 1e-9}
    m.update(verdict(checks))
    return write_common("ik.coupled", "numpy damped least squares", {"joint_names": np.asarray(mech.moving),
                        "times": np.asarray(times), "q": q_all, "error_m": errors}, m, started)


VERBS = {"assembly": assembly_simulate, "terrain": terrain_simulate, "actuator": actuator_simulate, "ik": ik_simulate}


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] not in VERBS:
        print(f"usage: mech_sim.py {'|'.join(VERBS)} <spec json>", file=sys.stderr)
        return 2
    spec = json.loads(argv[1])
    return P.run_verb(lambda: VERBS[argv[0]](spec))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
