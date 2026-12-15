"""``plan.motion``: plans a motion and checks it, NumPy only: grid paths for one or many robots (A* and prioritised
space-time A*, optionally through a current or wind), joint-space or SE(3) paths by RRT-Connect around obstacles,
inverse kinematics for one pose or a sequence of marker targets, minimum-snap flight trajectories with a thrust
check, and time-optimal retiming of a joint path under speed and acceleration limits.

    python planning.py plan <spec json>

The LLM writes ``problem.json`` (``render.plan.v1``) with a ``method``:

* ``grid``: ``{"area": [x0, y0, x1, y1], "resolution": 0.1, "obstacles": [{"box": [x0, y0, x1, y1]} |
  {"center": [x, y], "radius": r}], "robots": [{"id", "start": [x, y], "goal": [x, y], "radius", "speed"}],
  "flow": [vx, vy]}``. One robot: 8-connected A* on the grid inflated by its radius; with ``flow`` the cost is the
  time at ``speed`` through the water or air (a current-aware route). Several robots: prioritised planning, each in
  turn by space-time A* that keeps out of the cells and swaps earlier robots hold (multi-robot path finding).
* ``rrt_connect``: a kinematic tree ``chain`` (below), ``obstacles`` (``{"sphere": [x, y, z, r]}`` or ``{"box":
  {"center", "half", "rpy"}}``), ``start`` and ``goal`` joint vectors (or ``goal_site`` ``{"site", "pos"}`` solved
  by IK first), ``step`` (0.2), ``resolution`` (0.02: the edge check's joint step), ``max_iters`` (20,000),
  ``shortcut`` passes (200) and ``seed``. A ``free`` joint is an SE(3) body (x, y, z and a rotation vector), so the
  same planner moves a free object (the piano mover's case), an arm or two arms on one base (14 joints and more).
  With ``retime`` (``{"vel_max", "acc_max"}``) the path is also timed.
* ``ik``: ``chain``, ``targets`` ``[{"site", "pos", "axis"?}]`` (several sites at once: two hands, a marker set) or
  ``frames`` (a list of such target lists, solved in turn with a warm start: marker-to-skeleton IK and retargeting
  a captured motion onto a robot, with ``scale``), ``rest``, ``iters`` (200), ``tol`` (1e-4 m), ``damping`` (0.05)
  and ``workspace_samples`` (random reachable poses for the workspace box and the singular share).
* ``min_snap``: ``waypoints`` ``[[x, y, z], ...]``, ``times`` or ``speed``, ``mass``, ``thrust_max_total`` and
  ``tilt_max_deg``. Seventh-order pieces, rest at both ends, continuous to the sixth derivative at each waypoint:
  the square linear system whose solution is the minimum-snap trajectory (Mellinger and Kumar 2011). Checked at
  ``samples_hz`` for thrust and tilt.
* ``frenet``: a road vehicle's lattice in the lane's own frame (Werling et al. 2010): ``road`` (``vehicle.run``'s
  ``{"lanes": [{"id", "points", "width"}]}``), ``ego_lane``, ``start`` (``{"s", "d", "speed", "accel"}`` along that
  lane), ``target_speed``, ``horizons`` ([3, 4, 5] s), ``traffic`` (``[{"lane", "s", "speed"}]`` cars held at their
  speed along their lane), ``obstacles`` (``[{"center", "radius"}]``), ``ego`` (``{"length", "width"}``) and
  ``limits`` (``speed_max``, ``accel_max``, ``decel_max``, ``curvature_max``, ``lateral_accel_max``). Every end
  offset (each lane's centre and ``offsets``) by every horizon by three end speeds is a quintic in d and a quartic in s;
  the cheapest (jerk, time, offset, speed error) that keeps clear of every car and obstacle and within the limits is
  ``path`` for ``vehicle.run`` (``speed`` its mean), with ``t, p, v, yaw, kappa, s, d`` in out/trajectory.json.
* ``retime``: ``path`` (joint vectors), ``vel_max`` and ``acc_max`` (a number or one a joint). Every segment gets
  the fastest trapezoidal profile all joints can share, stopping at each waypoint (safe, not the time-optimal
  path-constrained profile); every joint moves together, so two arms in one vector stay synchronised.

A ``chain`` is ``{"base": [x, y, z], "joints": [{"name", "parent" (null or a joint name), "type": "revolute" |
"prismatic" | "free" | "fixed", "axis": [x, y, z], "origin": [x, y, z], "rpy": [r, p, y], "range": [lo, hi],
"spheres": [[x, y, z, r], ...]}], "sites": {"tool": {"joint", "pos"}}, "self_collision": true}``: each joint's
spheres sit in its child link's frame; parents come before children.

Outputs: ``out/plan.json`` (the result: paths, joint vectors, frames), ``out/trajectory.json``
(``render.trajectory.v1``: ``t`` and ``p``, ``v``, ``a`` or ``q``, ``qd``, ``qdd``) when the result is timed, and
``out/metrics.json`` with ``pass`` and the checks (collision-free at the stated resolution with the clearance,
residuals, limit ratios, thrust and tilt margins, conflicts). NumPy on one thread: a seed repeats to the bit.
"""
from __future__ import annotations

import heapq
import json
import math
import os
import sys
import time
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import physics as P  # noqa: E402

SCHEMA = "render.plan.v1"
METHODS = ("grid", "rrt_connect", "ik", "min_snap", "retime", "gait", "pattern", "excavate", "frenet")
JOINTS_MAX = 64
CELLS_MAX = 1_000_000
ROBOTS_MAX = 32
ITERS_MAX = 200_000
OBSTACLES_MAX = 4_000
FRAMES_MAX = 20_000
WAYPOINTS_MAX = 200
G = 9.81


def _arr(v: Any, what: str, shape: tuple | None = None) -> np.ndarray:
    try:
        a = np.asarray(v, dtype=np.float64)
    except (TypeError, ValueError):
        P.fail(f"{what} is numbers")
    if not np.isfinite(a).all() or (shape is not None and (a.ndim != len(shape) or any(
            s is not None and a.shape[i] != s for i, s in enumerate(shape)))):
        P.fail(f"{what} has the wrong shape or a non-finite number")
    return a


# -- rotations ------------------------------------------------------------------------------------------------------

def rot_rpy(r: float, p: float, y: float) -> np.ndarray:
    cr, sr, cp, sp, cy, sy = math.cos(r), math.sin(r), math.cos(p), math.sin(p), math.cos(y), math.sin(y)
    return np.array([[cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr],
                     [sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr],
                     [-sp, cp * sr, cp * cr]])


def rot_axis(axis: np.ndarray, th: float) -> np.ndarray:
    a = axis / max(np.linalg.norm(axis), 1e-12)
    k = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + math.sin(th) * k + (1 - math.cos(th)) * k @ k


def rot_vec(w: np.ndarray) -> np.ndarray:
    th = float(np.linalg.norm(w))
    return np.eye(3) if th < 1e-12 else rot_axis(w, th)


# -- the kinematic tree -------------------------------------------------------------------------------------------

class Chain:
    def __init__(self, doc: Mapping[str, Any]):
        if not isinstance(doc, dict) or not isinstance(doc.get("joints"), list) or not doc["joints"]:
            P.fail("a chain is {\"base\", \"joints\": [...], \"sites\": {...}}")
        self.base = _arr(doc.get("base", [0, 0, 0]), "chain.base", (3,))
        self.joints, self.index, lo, hi = [], {}, [], []
        for j in doc["joints"]:
            name, typ = j.get("name"), j.get("type", "revolute")
            if not isinstance(name, str) or name in self.index or typ not in ("revolute", "prismatic", "free", "fixed"):
                P.fail("each joint has a new name and a type: revolute, prismatic, free or fixed")
            parent = j.get("parent")
            if parent is not None and parent not in self.index:
                P.fail(f"joint {name}'s parent {parent!r} is not a joint listed before it")
            dof = {"revolute": 1, "prismatic": 1, "free": 6, "fixed": 0}[typ]
            rng = j.get("range")
            if typ == "free":
                r = _arr(rng if rng is not None else [[-1, 1]] * 3, f"joint {name} range", (3, 2))
                lo += list(r[:, 0]) + [-math.pi] * 3
                hi += list(r[:, 1]) + [math.pi] * 3
            elif dof:
                r = _arr(rng if rng is not None else [-math.pi, math.pi], f"joint {name} range", (2,))
                lo.append(r[0])
                hi.append(r[1])
            sph = _arr(j.get("spheres", []), f"joint {name} spheres").reshape(-1, 4)
            self.index[name] = len(self.joints)
            self.joints.append({"name": name, "type": typ, "parent": None if parent is None else self.index[parent],
                                "axis": _arr(j.get("axis", [0, 0, 1]), f"joint {name} axis", (3,)),
                                "origin": _arr(j.get("origin", [0, 0, 0]), f"joint {name} origin", (3,)),
                                "R0": rot_rpy(*_arr(j.get("rpy", [0, 0, 0]), f"joint {name} rpy", (3,))),
                                "dof": dof, "q0": len(lo) - dof, "spheres": sph})
        self.lo, self.hi = np.asarray(lo), np.asarray(hi)
        self.n = len(lo)
        # coupled joints (URDF mimic): follower = ratio x leader + offset, as linked finger joints or a tendon do
        self.mimic = []
        for j in doc["joints"]:
            m = j.get("mimic")
            if m is None:
                continue
            me = self.joints[self.index[j["name"]]]
            lead = self.joints[self.index[m["joint"]]] if isinstance(m, dict) and m.get("joint") in self.index else None
            if lead is None or me["dof"] != 1 or lead["dof"] != 1 or lead is me:
                P.fail(f"joint {j['name']}'s mimic is {{\"joint\", \"ratio\", \"offset\"}} naming another one-coordinate joint")
            self.mimic.append((me["q0"], lead["q0"], float(m.get("ratio", 1.0)), float(m.get("offset", 0.0))))
        if any(lead in {f for f, _, _, _ in self.mimic} for _, lead, _, _ in self.mimic):
            P.fail("a mimic leader is not itself a follower")
        if self.n > JOINTS_MAX:
            P.fail(f"at most {JOINTS_MAX} joint coordinates")
        self.sites = {}
        for k, s in (doc.get("sites") or {}).items():
            if s.get("joint") not in self.index:
                P.fail(f"site {k} names a joint of the chain")
            self.sites[k] = (self.index[s["joint"]], _arr(s.get("pos", [0, 0, 0]), f"site {k} pos", (3,)))
        self.self_collision = bool(doc.get("self_collision", False))
        owner = [i for i, j in enumerate(self.joints) for _ in range(len(j["spheres"]))]
        self.owner = np.asarray(owner, dtype=np.int64)
        near = np.zeros((len(self.joints), len(self.joints)), dtype=bool)
        for i, j in enumerate(self.joints):
            near[i, i] = True
            if j["parent"] is not None:
                near[i, j["parent"]] = near[j["parent"], i] = True
        self.skip = near[self.owner][:, self.owner] if len(owner) else np.zeros((0, 0), bool)

    def couple(self, q: np.ndarray) -> np.ndarray:
        """q with each mimic follower set from its leader."""
        if not self.mimic:
            return q
        q = np.array(q, dtype=float)
        for f, lead, ratio, offset in self.mimic:
            q[f] = ratio * q[lead] + offset
        return q

    def frames(self, q: np.ndarray) -> list[tuple[np.ndarray, np.ndarray]]:
        q = self.couple(q)
        out = []
        for j in self.joints:
            R, p = (np.eye(3), self.base) if j["parent"] is None else out[j["parent"]]
            p = p + R @ j["origin"]
            R = R @ j["R0"]
            qq = q[j["q0"]:j["q0"] + j["dof"]]
            if j["type"] == "revolute":
                R = R @ rot_axis(j["axis"], qq[0])
            elif j["type"] == "prismatic":
                p = p + R @ (j["axis"] / np.linalg.norm(j["axis"]) * qq[0])
            elif j["type"] == "free":
                p = p + R @ qq[:3]
                R = R @ rot_vec(qq[3:])
            out.append((R, p))
        return out

    def spheres(self, q: np.ndarray) -> np.ndarray:
        fr = self.frames(q)
        rows = [np.c_[(fr[i][0] @ j["spheres"][:, :3].T).T + fr[i][1], j["spheres"][:, 3]]
                for i, j in enumerate(self.joints) if len(j["spheres"])]
        return np.vstack(rows) if rows else np.zeros((0, 4))

    def site(self, name: str, q: np.ndarray, fr=None) -> tuple[np.ndarray, np.ndarray]:
        if name not in self.sites:
            P.fail(f"site {name!r} is not one of the chain's sites")
        ji, pos = self.sites[name]
        R, p = (fr or self.frames(q))[ji]
        return p + R @ pos, R


class World:
    def __init__(self, obstacles: Sequence[Mapping[str, Any]]):
        if len(obstacles) > OBSTACLES_MAX:
            P.fail(f"at most {OBSTACLES_MAX} obstacles")
        self.sph = np.zeros((0, 4))
        self.boxes = []
        rows = []
        for o in obstacles:
            if "sphere" in o:
                rows.append(_arr(o["sphere"], "obstacle sphere", (4,)))
            elif "box" in o:
                b = o["box"]
                self.boxes.append((_arr(b.get("center"), "box center", (3,)), _arr(b.get("half"), "box half", (3,)),
                                   rot_rpy(*_arr(b.get("rpy", [0, 0, 0]), "box rpy", (3,)))))
            else:
                P.fail("each obstacle is {\"sphere\": [x, y, z, r]} or {\"box\": {\"center\", \"half\", \"rpy\"}}")
        if rows:
            self.sph = np.vstack(rows)

    def clearance(self, s: np.ndarray) -> float:
        """Smallest signed distance between the robot's spheres ``s`` and every obstacle (negative: overlap)."""
        best = math.inf
        if len(s) and len(self.sph):
            d = np.linalg.norm(s[:, None, :3] - self.sph[None, :, :3], axis=2) - s[:, None, 3] - self.sph[None, :, 3]
            best = min(best, float(d.min()))
        for c, h, R in self.boxes:
            if not len(s):
                break
            loc = (s[:, :3] - c) @ R
            outside = np.linalg.norm(np.maximum(np.abs(loc) - h, 0.0), axis=1)
            inside = np.minimum(np.max(np.abs(loc) - h, axis=1), 0.0)
            best = min(best, float((outside + inside - s[:, 3]).min()))
        return best


def config_clearance(chain: Chain, world: World, q: np.ndarray) -> float:
    s = chain.spheres(q)
    c = world.clearance(s)
    if chain.self_collision and len(s) > 1:
        d = np.linalg.norm(s[:, None, :3] - s[None, :, :3], axis=2) - s[:, None, 3] - s[None, :, 3]
        d[chain.skip] = math.inf
        c = min(c, float(d.min()))
    return c


def edge_clearance(chain: Chain, world: World, a: np.ndarray, b: np.ndarray, res: float) -> float:
    n = max(1, int(math.ceil(float(np.abs(b - a).max()) / res)))
    return min(config_clearance(chain, world, a + (b - a) * (i / n)) for i in range(n + 1))


# -- constraints: closed chains, linkage loops and motion along an object's joint ------------------------------------

CONSTRAINT_KINDS = ("coincide", "hold", "on_circle", "on_line")


def read_constraints(chain: Chain, cons: Any) -> list[dict]:
    """``coincide`` {a, b}: two sites meet (a linkage loop closed); ``hold`` {a, b, offset?, same_axis?}: site b keeps
    its offset from site a (both hands on one rigid object; default offset: the start pose's); ``on_circle`` {site,
    center, axis, radius}: a site stays on a circle (a door handle about its hinge); ``on_line`` {site, point, axis}:
    a site stays on a line (a drawer)."""
    out = []
    for c in cons or []:
        kind = c.get("kind") if isinstance(c, dict) else None
        if kind not in CONSTRAINT_KINDS:
            P.fail(f"each constraint has a kind: {', '.join(CONSTRAINT_KINDS)}")
        for key in ("a", "b") if kind in ("coincide", "hold") else ("site",):
            if c.get(key) not in chain.sites:
                P.fail(f"constraint {kind}'s {key} names one of the chain's sites")
        d = dict(c)
        for key in ("offset", "center", "axis", "point"):
            if d.get(key) is not None:
                d[key] = _arr(d[key], f"constraint {kind} {key}", (3,))
        out.append(d)
    return out


def constraint_residual(chain: Chain, cons: Sequence[dict], q: np.ndarray, fr=None) -> np.ndarray:
    if not cons:
        return np.zeros(0)
    fr = fr or chain.frames(q)
    out = []
    for c in cons:
        k = c["kind"]
        if k in ("coincide", "hold"):
            pa, Ra = chain.site(c["a"], q, fr)
            pb, _ = chain.site(c["b"], q, fr)
            off = c.get("offset") if k == "hold" else None
            out.append(pb - pa - (Ra @ off if off is not None else 0.0))
        elif k == "on_circle":
            ps, _ = chain.site(c["site"], q, fr)
            ax = c["axis"] / np.linalg.norm(c["axis"])
            d = ps - c["center"]
            along = float(d @ ax)
            radial = d - along * ax
            out.append(np.array([along, float(np.linalg.norm(radial)) - float(c["radius"]), 0.0]))
        else:
            ps, _ = chain.site(c["site"], q, fr)
            ax = c["axis"] / np.linalg.norm(c["axis"])
            d = ps - c["point"]
            out.append(d - float(d @ ax) * ax)
    return np.concatenate(out)


def bind_constraints(chain: Chain, cons: list[dict], q: np.ndarray) -> None:
    """A ``hold`` with no offset keeps the one the start pose has (in site a's frame), and its axes' relation."""
    fr = chain.frames(q)
    for c in cons:
        if c["kind"] == "hold":
            pa, Ra = chain.site(c["a"], q, fr)
            pb, Rb = chain.site(c["b"], q, fr)
            if c.get("offset") is None:
                c["offset"] = Ra.T @ (pb - pa)
            c["_axis_b_in_a"] = Ra.T @ Rb[:, 2]


def constraint_error(chain: Chain, cons: Sequence[dict], q: np.ndarray) -> float:
    if not cons:
        return 0.0
    fr = chain.frames(q)
    err = 0.0
    for c in cons:
        if c["kind"] == "hold":
            pa, Ra = chain.site(c["a"], q, fr)
            pb, Rb = chain.site(c["b"], q, fr)
            err = max(err, float(np.linalg.norm(pb - pa - Ra @ c["offset"])))
            if c.get("same_axis", True) and "_axis_b_in_a" in c:
                err = max(err, 0.3 * float(np.linalg.norm(Rb[:, 2] - Ra @ c["_axis_b_in_a"])))
        else:
            err = max(err, float(np.abs(constraint_residual(chain, [c], q, fr)).max()))
    return err


def hold_residual(chain: Chain, cons: Sequence[dict], q: np.ndarray) -> np.ndarray:
    fr = chain.frames(q)
    out = []
    for c in cons:
        if c["kind"] == "hold":
            pa, Ra = chain.site(c["a"], q, fr)
            pb, Rb = chain.site(c["b"], q, fr)
            out.append(pb - pa - Ra @ c["offset"])
            if c.get("same_axis", True) and "_axis_b_in_a" in c:
                out.append(0.3 * (Rb[:, 2] - Ra @ c["_axis_b_in_a"]))
        else:
            out.append(constraint_residual(chain, [c], q, fr))
    return np.concatenate(out) if out else np.zeros(0)


def project(chain: Chain, cons: Sequence[dict], q: np.ndarray, tol: float, iters: int = 50) -> np.ndarray | None:
    """Newton steps (damped least squares) onto the constraint manifold, inside the joint ranges: the projection of
    CBiRRT (Berenson, Srinivasa and Kuffner 2009). None when it does not converge."""
    q = q.copy()
    for _ in range(iters):
        r = hold_residual(chain, cons, q)
        if float(np.abs(r).max()) < tol:
            return q
        J = np.zeros((len(r), chain.n))
        for k in range(chain.n):
            dq = np.zeros(chain.n)
            dq[k] = 1e-6
            J[:, k] = (hold_residual(chain, cons, q + dq) - r) / 1e-6
        q = np.clip(q - J.T @ np.linalg.solve(J @ J.T + 1e-8 * np.eye(len(r)), r), chain.lo, chain.hi)
    return q if float(np.abs(hold_residual(chain, cons, q)).max()) < tol else None


# -- methods ----------------------------------------------------------------------------------------------------------

def rrt_connect(chain: Chain, world: World, start: np.ndarray, goal: np.ndarray, doc: Mapping[str, Any],
                rng: np.random.Generator, cons: Sequence[dict] = (), ctol: float = 1e-4) -> tuple[list[np.ndarray] | None, int]:
    step, res = float(doc.get("step", 0.2)), float(doc.get("resolution", 0.02))
    iters = int(doc.get("max_iters", 20_000))
    if not 0 < res <= step or not 1 <= iters <= ITERS_MAX:
        P.fail(f"resolution is above 0 and at most step; max_iters 1 to {ITERS_MAX:,}")
    for name, q in (("start", start), ("goal", goal)):
        if config_clearance(chain, world, q) < 0:
            P.fail(f"the {name} configuration collides", "PLAN_ENDPOINT_IN_COLLISION")
    for name, q in (("start", start), ("goal", goal)):
        if cons and constraint_error(chain, cons, q) > ctol * 10:
            P.fail(f"the {name} configuration breaks a constraint", "PLAN_ENDPOINT_OFF_CONSTRAINT")
    trees = [([start], [-1]), ([goal], [-1])]

    def extend(tree, target):
        nodes, par = tree
        arr = np.asarray(nodes)
        i = int(np.argmin(np.abs(arr - target).max(axis=1)))
        d = target - nodes[i]
        dist = float(np.abs(d).max())
        new = target if dist <= step else nodes[i] + d * (step / dist)
        if cons:
            new = project(chain, cons, new, ctol)
            if new is None or float(np.abs(new - nodes[i]).max()) > 2 * step:
                return None
        if edge_ok(chain, world, nodes[i], new, res, cons, ctol) < 0:
            return None
        nodes.append(new)
        par.append(i)
        return len(nodes) - 1

    def trace(tree, i):
        out = []
        while i != -1:
            out.append(tree[0][i])
            i = tree[1][i]
        return out

    for it in range(iters):
        sample = chain.lo + rng.random(chain.n) * (chain.hi - chain.lo)
        a, b = trees[it % 2], trees[(it + 1) % 2]
        ia = extend(a, sample)
        if ia is None:
            continue
        target = a[0][ia]
        while True:
            ib = extend(b, target)
            if ib is None:
                break
            if np.abs(b[0][ib] - target).max() < (1e-12 if not cons else 10 * res):
                pa, pb = trace(a, ia), trace(b, ib)
                path = pa[::-1] + pb[1:]
                if it % 2:
                    path = path[::-1]
                return path, it + 1
    return None, iters


def edge_ok(chain: Chain, world: World, a: np.ndarray, b: np.ndarray, res: float, cons: Sequence[dict] = (),
            ctol: float = 1e-4) -> float:
    """The edge's clearance; on a constraint manifold every interpolated pose is projected first and the edge fails
    (minus infinity) when a projection is lost or jumps."""
    if not cons:
        return edge_clearance(chain, world, a, b, res)
    n = max(1, int(math.ceil(float(np.abs(b - a).max()) / res)))
    best, prev = math.inf, a
    for i in range(n + 1):
        q = project(chain, cons, a + (b - a) * (i / n), ctol)
        if q is None or float(np.abs(q - prev).max()) > 4 * res:
            return -math.inf
        best = min(best, config_clearance(chain, world, q))
        prev = q
    return best


def shortcut(chain: Chain, world: World, path: list[np.ndarray], passes: int, res: float,
             rng: np.random.Generator, cons: Sequence[dict] = (), ctol: float = 1e-4) -> list[np.ndarray]:
    path = list(path)
    for _ in range(passes):
        if len(path) < 3:
            break
        i, j = sorted(rng.choice(len(path), 2, replace=False))
        if j - i > 1 and edge_ok(chain, world, path[i], path[j], res, cons, ctol) >= 0:
            path = path[:i + 1] + path[j:]
    return path


def ik_solve(chain: Chain, targets: Sequence[Mapping[str, Any]], q0: np.ndarray, rest: np.ndarray, iters: int,
             tol: float, damping: float, scale: float = 1.0, cons: Sequence[dict] = ()) -> tuple[np.ndarray, float]:
    q = q0.copy()
    goals = [(t["site"], _arr(t["pos"], "target pos", (3,)) * scale,
              None if t.get("axis") is None else _arr(t["axis"], "target axis", (3,))) for t in targets]

    def resid(qq):
        fr = chain.frames(qq)
        out = []
        for site, p, ax in goals:
            sp, R = chain.site(site, qq, fr)
            out.append(p - sp)
            if ax is not None:
                out.append(0.3 * (ax / np.linalg.norm(ax) - R[:, 2]))
        if cons:
            out.append(-hold_residual(chain, cons, qq))
        return np.concatenate(out)

    err = resid(q)
    for _ in range(iters):
        if float(np.abs(err).max()) < tol:
            break
        J = np.zeros((len(err), chain.n))
        h = 1e-6
        for k in range(chain.n):
            dq = np.zeros(chain.n)
            dq[k] = h
            J[:, k] = -(resid(q + dq) - err) / h
        JJ = J @ J.T + damping ** 2 * np.eye(len(err))
        step = J.T @ np.linalg.solve(JJ, err)
        null = np.eye(chain.n) - J.T @ np.linalg.solve(JJ, J)
        q = np.clip(q + step + 0.05 * null @ (rest - q), chain.lo, chain.hi)
        err = resid(q)
    q = chain.couple(q)
    return q, float(np.linalg.norm(err.reshape(-1, 3), axis=1).max()) if len(err) % 3 == 0 else float(np.abs(err).max())


def manipulability(chain: Chain, site: str, q: np.ndarray) -> tuple[float, float]:
    p0, _ = chain.site(site, q)
    J = np.zeros((3, chain.n))
    for k in range(chain.n):
        dq = np.zeros(chain.n)
        dq[k] = 1e-6
        J[:, k] = (chain.site(site, q + dq)[0] - p0) / 1e-6
    sv = np.linalg.svd(J, compute_uv=False)
    return float(np.sqrt(max(np.linalg.det(J @ J.T), 0.0))), float(sv[-1] if len(sv) >= 3 else 0.0)


def min_snap(wp: np.ndarray, times: np.ndarray) -> list[np.ndarray]:
    """Per axis, seventh-order pieces in local time: rest (velocity, acceleration, jerk zero) at both ends, positions at
    every waypoint and derivatives 1 to 6 continuous at the inner ones: 8 unknowns a piece, 8 equations a piece."""
    m = len(wp) - 1
    n = 8

    def row(t: float, d: int) -> np.ndarray:
        r = np.zeros(n)
        for k in range(d, n):
            r[k] = math.factorial(k) / math.factorial(k - d) * t ** (k - d)
        return r

    coefs = []
    for ax in range(wp.shape[1]):
        A = np.zeros((n * m, n * m))
        b = np.zeros(n * m)
        e = 0
        for i in range(m):
            A[e, n * i:n * i + n] = row(0, 0); b[e] = wp[i, ax]; e += 1
            A[e, n * i:n * i + n] = row(times[i], 0); b[e] = wp[i + 1, ax]; e += 1
        for d in (1, 2, 3):
            A[e, 0:n] = row(0, d); e += 1
            A[e, n * (m - 1):n * m] = row(times[-1], d); e += 1
        for i in range(m - 1):
            for d in range(1, 7):
                A[e, n * i:n * i + n] = row(times[i], d)
                A[e, n * (i + 1):n * (i + 1) + n] = -row(0, d)
                e += 1
        coefs.append(np.linalg.solve(A, b).reshape(m, n))
    return coefs


def poly_eval(coefs: list[np.ndarray], times: np.ndarray, t: float, d: int) -> np.ndarray:
    edges = np.r_[0.0, np.cumsum(times)]
    i = int(np.clip(np.searchsorted(edges, t, side="right") - 1, 0, len(times) - 1))
    tl = t - edges[i]
    out = []
    for c in coefs:
        v = 0.0
        for k in range(d, 8):
            v += c[i, k] * math.factorial(k) / math.factorial(k - d) * tl ** (k - d)
        out.append(v)
    return np.asarray(out)


def retime(path: np.ndarray, vmax: np.ndarray, amax: np.ndarray, hz: float) -> dict[str, np.ndarray]:
    ts, qs, qds, qdds = [], [], [], []
    t0 = 0.0
    for i in range(len(path) - 1):
        d = path[i + 1] - path[i]
        # the time each joint needs with a trapezoid, then every joint shares the slowest
        dist = np.abs(d)
        tri = dist < vmax * vmax / amax
        tj = np.where(tri, 2 * np.sqrt(dist / amax), dist / vmax + vmax / amax)
        T = float(tj.max())
        if T <= 0:
            continue
        # one normalised profile s(t) in [0, 1] whose peak speed and acceleration fit every joint
        L = 1.0
        vs, as_ = np.inf, np.inf
        for j in range(len(d)):
            if dist[j] > 1e-12:
                vs, as_ = min(vs, vmax[j] / dist[j]), min(as_, amax[j] / dist[j])
        if vs * vs / as_ >= L:
            ta, vpk, T = math.sqrt(L / as_), math.sqrt(L * as_), 2 * math.sqrt(L / as_)
        else:
            ta, vpk, T = vs / as_, vs, L / vs + vs / as_
        nstep = max(2, int(math.ceil(T * hz)))
        for k in range(nstep + (1 if i == len(path) - 2 else 0)):
            t = k * T / nstep
            if t < ta:
                s, sd, sdd = 0.5 * as_ * t * t, as_ * t, as_
            elif t <= T - ta:
                s, sd, sdd = 0.5 * as_ * ta * ta + vpk * (t - ta), vpk, 0.0
            else:
                r = T - t
                s, sd, sdd = 1.0 - 0.5 * as_ * r * r, as_ * r, -as_
            ts.append(t0 + t)
            qs.append(path[i] + d * s)
            qds.append(d * sd)
            qdds.append(d * sdd)
        t0 += T
    return {"t": np.asarray(ts), "q": np.asarray(qs), "qd": np.asarray(qds), "qdd": np.asarray(qdds)}


def grid_plan(doc: Mapping[str, Any]) -> tuple[dict, dict, dict | None]:
    area = _arr(doc.get("area"), "area", (4,))
    res = float(doc.get("resolution", 0.1))
    nx, ny = int(math.ceil((area[2] - area[0]) / res)), int(math.ceil((area[3] - area[1]) / res))
    if res <= 0 or nx < 2 or ny < 2 or nx * ny > CELLS_MAX:
        P.fail(f"area over resolution makes 2 to {CELLS_MAX:,} cells")
    xs = area[0] + (np.arange(nx) + 0.5) * res
    ys = area[1] + (np.arange(ny) + 0.5) * res
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    dist = np.full((nx, ny), np.inf)
    for o in doc.get("obstacles") or []:
        if "box" in o:
            b = _arr(o["box"], "obstacle box", (4,))
            dx = np.maximum(np.maximum(b[0] - X, X - b[2]), 0.0)
            dy = np.maximum(np.maximum(b[1] - Y, Y - b[3]), 0.0)
            inside = np.minimum(np.maximum(np.maximum(b[0] - X, X - b[2]), np.maximum(b[1] - Y, Y - b[3])), 0.0)
            dist = np.minimum(dist, np.hypot(dx, dy) + inside)
        else:
            c = _arr(o.get("center"), "obstacle center", (2,))
            dist = np.minimum(dist, np.hypot(X - c[0], Y - c[1]) - float(o.get("radius", 0.0)))
    robots = doc.get("robots") or []
    if not 1 <= len(robots) <= ROBOTS_MAX:
        P.fail(f"grid lists 1 to {ROBOTS_MAX} robots")
    flow = _arr(doc.get("flow", [0.0, 0.0]), "flow", (2,))
    moves = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
    reserved: dict[tuple[int, int, int], str] = {}
    edges: set[tuple] = set()
    held: dict[tuple[int, int], tuple[int, str]] = {}
    paths, timed, metrics = {}, {}, []

    def cell(p):
        return (int(np.clip((p[0] - area[0]) / res, 0, nx - 1)), int(np.clip((p[1] - area[1]) / res, 0, ny - 1)))

    many = len(robots) > 1
    for rb in robots:
        rid, rad, spd = str(rb.get("id")), float(rb.get("radius", 0.0)), float(rb.get("speed", 1.0))
        free = dist >= rad
        s, g = cell(_arr(rb.get("start"), "robot start", (2,))), cell(_arr(rb.get("goal"), "robot goal", (2,)))
        if not free[s] or not free[g]:
            P.fail(f"robot {rid}'s start or goal is inside an obstacle inflated by its radius", "PLAN_ENDPOINT_IN_COLLISION")

        def cost(a, b):
            d = np.array([b[0] - a[0], b[1] - a[1]], dtype=np.float64) * res
            ln = float(np.linalg.norm(d))
            if not flow.any():
                return ln / spd
            gs = spd + float(flow @ d) / ln
            return math.inf if gs < 0.1 * spd else ln / gs

        h_speed = spd + float(np.linalg.norm(flow))
        hfun = lambda c: math.hypot(c[0] - g[0], c[1] - g[1]) * res / h_speed  # noqa: E731
        if not many:
            openq = [(hfun(s), 0.0, s)]
            came, best = {s: None}, {s: 0.0}
            while openq:
                _, gc, c = heapq.heappop(openq)
                if c == g:
                    break
                if gc > best.get(c, math.inf):
                    continue
                for dx, dy in moves:
                    n2 = (c[0] + dx, c[1] + dy)
                    if not (0 <= n2[0] < nx and 0 <= n2[1] < ny) or not free[n2]:
                        continue
                    if dx and dy and not (free[c[0] + dx, c[1]] and free[c[0], c[1] + dy]):
                        continue
                    ng = gc + cost(c, n2)
                    if ng < best.get(n2, math.inf):
                        best[n2], came[n2] = ng, c
                        heapq.heappush(openq, (ng + hfun(n2), ng, n2))
            if g not in came:
                paths[rid] = None
                metrics.append({"id": rid, "reached": False})
                continue
            cells, c = [], g
            while c is not None:
                cells.append(c)
                c = came[c]
            cells = cells[::-1]
            times = [0.0]
            for a, b in zip(cells, cells[1:]):
                times.append(times[-1] + cost(a, b))
        else:
            # space-time A*: unit steps of one cell (a diagonal counts one), waiting allowed, earlier robots' cells,
            # swaps and parked goals kept out of
            horizon = 4 * (nx + ny)
            openq = [(hfun(s) * spd / res, 0, s, 0)]
            came = {(s, 0): None}
            end = None
            while openq:
                _, gc, c, t = heapq.heappop(openq)
                if c == g and all((g[0], g[1], tt) not in reserved for tt in range(t, t + horizon // 4)):
                    end = (c, t)
                    break
                if t >= horizon:
                    continue
                for dx, dy in moves + [(0, 0)]:
                    n2 = (c[0] + dx, c[1] + dy)
                    if not (0 <= n2[0] < nx and 0 <= n2[1] < ny) or not free[n2] or (n2, t + 1) in came:
                        continue
                    if (n2[0], n2[1], t + 1) in reserved or (n2, c, t) in edges:
                        continue
                    if n2 in held and held[n2][0] <= t + 1:
                        continue
                    came[(n2, t + 1)] = (c, t)
                    heapq.heappush(openq, (gc + 1 + hfun(n2) * spd / res, gc + 1, n2, t + 1))
            if end is None:
                paths[rid] = None
                metrics.append({"id": rid, "reached": False})
                continue
            cells, k = [], end
            while k is not None:
                cells.append(k[0])
                k = came[k]
            cells = cells[::-1]
            for t, c in enumerate(cells):
                reserved[(c[0], c[1], t)] = rid
                if t:
                    edges.add((cells[t - 1], c, t - 1))
            held[cells[-1]] = (len(cells) - 1, rid)
            times = [t * res / spd for t in range(len(cells))]
        pts = np.c_[xs[[c[0] for c in cells]], ys[[c[1] for c in cells]]]
        pts[0], pts[-1] = _arr(rb["start"], "start", (2,)), _arr(rb["goal"], "goal", (2,))
        clear = float(min(dist[c] for c in cells) - rad)
        paths[rid] = pts.round(6).tolist()
        timed[rid] = {"t": list(np.round(times, 6)), "p": pts.round(6).tolist()}
        metrics.append({"id": rid, "reached": True, "length_m": P._f(float(np.linalg.norm(np.diff(pts, axis=0), axis=1).sum())),
                        "time_s": P._f(times[-1]), "clearance_min_m": P._f(clear), "cells": len(cells)})
    conflicts = 0
    if many:
        ids = [m["id"] for m in metrics if m.get("reached")]
        T = max(len(timed[i]["p"]) for i in ids) if ids else 0
        pos = {i: np.asarray(timed[i]["p"]) for i in ids}
        for t in range(T):
            for a in range(len(ids)):
                for b in range(a + 1, len(ids)):
                    pa = pos[ids[a]][min(t, len(pos[ids[a]]) - 1)]
                    pb = pos[ids[b]][min(t, len(pos[ids[b]]) - 1)]
                    if np.linalg.norm(pa - pb) < 1e-9:
                        conflicts += 1
    reached = all(m.get("reached") for m in metrics)
    checks = {"robots": metrics, "conflicts": conflicts, "reached_all": reached,
              "pass": bool(reached and conflicts == 0 and all(m.get("clearance_min_m", 0) >= -1e-9 for m in metrics))}
    traj = {"schema": "render.trajectory.v1", "robots": timed} if timed else None
    return {"method": "grid", "paths": paths, "cells": [nx, ny], "resolution": res}, checks, traj


# -- legged gaits: footsteps, footholds, a ZMP preview controller and joint targets ----------------------------------

def preview_gains(dt: float, zc: float, n: int, qe: float = 1.0, r: float = 1e-6) -> tuple[np.ndarray, ...]:
    """Kajita's ZMP preview control on the cart-table model (Kajita et al. 2003): integral gain, state gain and the
    preview gains over ``n`` future samples, from the discrete Riccati equation of the error-augmented system."""
    A = np.array([[1, dt, dt * dt / 2], [0, 1, dt], [0, 0, 1]])
    B = np.array([[dt ** 3 / 6], [dt * dt / 2], [dt]])
    C = np.array([[1, 0, -zc / G]])
    At = np.block([[np.eye(1), C @ A], [np.zeros((3, 1)), A]])
    Bt = np.vstack([C @ B, B])
    It = np.array([[1.0], [0], [0], [0]])
    Ft = np.vstack([C @ A, A])
    Q = np.diag([qe, 0, 0, 0])
    Pm = Q.copy()
    for _ in range(5000):
        S = r + Bt.T @ Pm @ Bt
        nxt = Q + At.T @ Pm @ At - At.T @ Pm @ Bt @ np.linalg.solve(S, Bt.T @ Pm @ At)
        if np.abs(nxt - Pm).max() < 1e-12 * max(1.0, np.abs(Pm).max()):
            Pm = nxt
            break
        Pm = nxt
    S = r + Bt.T @ Pm @ Bt
    gi = float(np.linalg.solve(S, Bt.T @ Pm @ It)[0, 0])
    gx = np.linalg.solve(S, Bt.T @ Pm @ Ft).ravel()
    Ac = At - Bt @ np.linalg.solve(S, Bt.T @ Pm @ At)
    X = -Ac.T @ Pm @ It
    gd = np.zeros(n)
    gd[0] = -gi
    for j in range(1, n):
        gd[j] = float(np.linalg.solve(S, Bt.T @ X)[0, 0])
        X = Ac.T @ X
    return A, B, C, gi, gx, gd


def height_at(terrain: Mapping[str, Any] | None, x: float, y: float) -> float:
    if not terrain:
        return 0.0
    h, o, cell = terrain["h"], terrain["origin"], terrain["cell"]
    i = int(np.clip(round((x - o[0]) / cell), 0, h.shape[0] - 1))
    j = int(np.clip(round((y - o[1]) / cell), 0, h.shape[1] - 1))
    return float(h[i, j])


def foothold(terrain: Mapping[str, Any] | None, nominal: np.ndarray, prev_z: float, doc: Mapping[str, Any]) -> tuple[np.ndarray, float]:
    """The cell nearest the nominal foot point within ``search`` metres whose local slope and step from the last
    foothold stay under ``slope_max`` and ``step_height_max``; refused PLAN_NO_FOOTHOLD when none does."""
    if not terrain:
        return np.array([nominal[0], nominal[1], 0.0]), 0.0
    h, o, cell = terrain["h"], terrain["origin"], terrain["cell"]
    gx, gy = np.gradient(h, cell)
    slope = np.degrees(np.arctan(np.hypot(gx, gy)))
    search = float(doc.get("search", 0.15))
    rad = int(math.ceil(search / cell))
    ci, cj = int(round((nominal[0] - o[0]) / cell)), int(round((nominal[1] - o[1]) / cell))
    best, best_d = None, math.inf
    for i in range(max(0, ci - rad), min(h.shape[0], ci + rad + 1)):
        for j in range(max(0, cj - rad), min(h.shape[1], cj + rad + 1)):
            d = math.hypot((i - ci) * cell, (j - cj) * cell)
            if d > search or slope[i, j] > float(doc.get("slope_max", 20.0)):
                continue
            if abs(h[i, j] - prev_z) > float(doc.get("step_height_max", 0.15)):
                continue
            if d < best_d:
                best, best_d = (i, j), d
    if best is None:
        P.fail(f"no foothold within {search} m of ({nominal[0]:.2f}, {nominal[1]:.2f}) meets slope_max and "
               "step_height_max", "PLAN_NO_FOOTHOLD")
    i, j = best
    return np.array([o[0] + i * cell, o[1] + j * cell, float(h[i, j])]), float(slope[i, j])


def body_poses(doc: Mapping[str, Any], n_steps: int, step_time: float) -> list[np.ndarray]:
    """Body poses (x, y, yaw) at each step: integrated from a velocity command, or along a path at the step length."""
    if doc.get("path") is not None:
        pts = _arr(doc["path"], "gait path", (None, 2))
        seg = np.diff(pts, axis=0)
        s = np.r_[0.0, np.cumsum(np.linalg.norm(seg, axis=1))]
        ln = float(doc.get("step_length_max", 0.25))
        out = []
        for k in range(int(math.ceil(s[-1] / ln)) + 1):
            sk = min(k * ln, s[-1])
            i = int(np.clip(np.searchsorted(s, sk, side="right") - 1, 0, len(seg) - 1))
            p = pts[i] + (sk - s[i]) / max(np.linalg.norm(seg[i]), 1e-12) * seg[i]
            out.append(np.array([p[0], p[1], math.atan2(seg[i, 1], seg[i, 0])]))
        return out
    cmd = doc.get("command") or {}
    vx, vy, wz = (float(cmd.get(k, 0.0)) for k in ("vx", "vy", "wz"))
    ln = float(doc.get("step_length_max", 0.25))
    sp = math.hypot(vx, vy) * step_time
    if sp > ln:
        vx, vy = vx * ln / sp, vy * ln / sp
    pose = np.array(_arr(doc.get("start", [0, 0, 0]), "gait start", (3,)))
    out = [pose.copy()]
    for _ in range(n_steps):
        c, s_ = math.cos(pose[2]), math.sin(pose[2])
        pose = pose + np.array([(c * vx - s_ * vy) * step_time, (s_ * vx + c * vy) * step_time, wz * step_time])
        out.append(pose.copy())
    return out


def support_margin(p: np.ndarray, feet: Sequence[np.ndarray], yaw: float, half: tuple[float, float]) -> float:
    """Signed distance of the ZMP inside the convex hull of the stance feet's sole rectangles (negative: outside)."""
    c, s = math.cos(yaw), math.sin(yaw)
    pts = []
    for f in feet:
        for dx, dy in ((half[0], half[1]), (half[0], -half[1]), (-half[0], half[1]), (-half[0], -half[1])):
            pts.append((f[0] + c * dx - s * dy, f[1] + s * dx + c * dy))
    pts = sorted(set(pts))
    if len(pts) < 3:
        return -math.inf

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for q in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], q) <= 0:
            lower.pop()
        lower.append(q)
    for q in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], q) <= 0:
            upper.pop()
        upper.append(q)
    hull = lower[:-1] + upper[:-1]
    best = math.inf
    for a, b in zip(hull, hull[1:] + hull[:1]):
        e = np.array(b) - np.array(a)
        nrm = np.array([-e[1], e[0]]) / max(np.linalg.norm(e), 1e-12)
        best = min(best, float(nrm @ (p[:2] - np.array(a))))
    return best


def gait_plan(doc: Mapping[str, Any]) -> tuple[dict, dict, dict, dict | None]:
    robot = doc.get("robot", "biped")
    if robot not in ("biped", "quadruped"):
        P.fail("gait robot is biped or quadruped")
    dt = float(doc.get("dt", 0.01))
    step_time = float(doc.get("step_time", 0.6 if robot == "biped" else 0.4))
    ds = float(doc.get("double_support", 0.2))
    zc = float(doc.get("com_height", 0.8 if robot == "biped" else 0.35))
    swing_h = float(doc.get("swing_height", 0.08))
    n_steps = int(doc.get("steps", 8))
    if not 0 < dt <= 0.05 or not 0.1 <= step_time <= 3 or not 0 <= ds < 0.9 or zc <= 0 or not 1 <= n_steps <= 400:
        P.fail("gait: dt 0 to 0.05 s, step_time 0.1 to 3 s, double_support 0 to 0.9, com_height above 0, steps 1 to 400")
    terrain = None
    if doc.get("terrain"):
        tr = doc["terrain"]
        terrain = {"h": _arr(tr.get("heightmap"), "terrain heightmap", (None, None)),
                   "origin": _arr(tr.get("origin", [0, 0]), "terrain origin", (2,)), "cell": float(tr.get("cell", 0.05))}
    poses = body_poses(doc, n_steps, step_time)
    if robot == "biped":
        w = float(doc.get("foot_spacing", 0.2)) / 2
        legs = {"left": np.array([0.0, w]), "right": np.array([0.0, -w])}
        groups = [["right"], ["left"]]
        sole = tuple(_arr(doc.get("sole", [0.22, 0.1]), "sole", (2,)) / 2)
    else:
        st = _arr(doc.get("stance", [[0.2, 0.12], [0.2, -0.12], [-0.2, 0.12], [-0.2, -0.12]]), "stance", (4, 2))
        legs = {"fl": st[0], "fr": st[1], "hl": st[2], "hr": st[3]}
        groups = [["fl", "hr"], ["fr", "hl"]]
        sole = tuple(_arr(doc.get("sole", [0.04, 0.04]), "sole", (2,)) / 2)

    def place(name, pose, prev_z):
        c, s = math.cos(pose[2]), math.sin(pose[2])
        off = legs[name]
        nominal = np.array([pose[0] + c * off[0] - s * off[1], pose[1] + s * off[0] + c * off[1]])
        return foothold(terrain, nominal, prev_z, doc)
    feet, slopes = {}, []
    for name in legs:
        feet[name], sl = place(name, poses[0], height_at(terrain, *poses[0][:2]))
        slopes.append(sl)
    footsteps = [{"t": 0.0, "feet": {k: v.round(6).tolist() for k, v in feet.items()}}]
    # phases: each step lifts one group, which lands at the next body pose; the support centre moves with it
    timeline = []   # (t0, t1, swinging group or None, start positions, end positions)
    t = 0.0
    step_heights = []
    for k in range(1, len(poses)):
        grp = groups[(k - 1) % 2]
        start = {g: feet[g].copy() for g in grp}
        end = {}
        for g in grp:
            end[g], sl = place(g, poses[k], feet[g][2])
            slopes.append(sl)
            step_heights.append(abs(end[g][2] - feet[g][2]))
        timeline.append((t, t + step_time * ds, None, None, None))
        timeline.append((t + step_time * ds, t + step_time, grp, start, end))
        for g in grp:
            feet[g] = end[g]
        footsteps.append({"t": round(t + step_time, 6), "feet": {g: end[g].round(6).tolist() for g in grp}})
        t += step_time
    timeline.append((t, t + step_time, None, None, None))
    T = t + step_time
    ns = int(round(T / dt)) + 1
    ts = np.arange(ns) * dt
    # replay the timeline for foot positions, the stance set and the ZMP reference
    feet = {k: np.asarray(v) for k, v in footsteps[0]["feet"].items()}
    foot_traj = {k: np.zeros((ns, 3)) for k in legs}
    zref = np.zeros((ns, 2))
    stance_sets, yaws = [], []
    ph = 0
    last_ref = np.mean([feet[g][:2] for g in legs], axis=0)
    for i, tt in enumerate(ts):
        while ph < len(timeline) - 1 and tt >= timeline[ph][1] - 1e-12:
            if timeline[ph][2] is not None:
                for g in timeline[ph][2]:
                    feet[g] = timeline[ph][4][g]
            ph += 1
        t0, t1, grp, start, end = timeline[ph]
        u = min(1.0, max(0.0, (tt - t0) / max(t1 - t0, 1e-12)))
        stance = [g for g in legs if not grp or g not in grp]
        for g in legs:
            if grp and g in grp:
                s_ = 0.5 - 0.5 * math.cos(math.pi * u)
                p = start[g] + (end[g] - start[g]) * s_
                p = p.copy()
                p[2] += swing_h * math.sin(math.pi * u)
                foot_traj[g][i] = p
            else:
                foot_traj[g][i] = feet[g]
        if grp is None:
            # double support: the reference slides from where the last single support left it to the next stance
            nxt = timeline[ph + 1] if ph + 1 < len(timeline) else None
            after = (np.mean([feet[g][:2] for g in legs if g not in nxt[2]], axis=0) if nxt is not None and nxt[2]
                     else np.mean([feet[g][:2] for g in legs], axis=0))
            zref[i] = last_ref + (after - last_ref) * (0.5 - 0.5 * math.cos(math.pi * u))
        else:
            zref[i] = np.mean([feet[g][:2] for g in stance], axis=0)
            last_ref = zref[i].copy()
        stance_sets.append(stance)
        k_pose = min(len(poses) - 1, int(tt // step_time))
        yaws.append(poses[k_pose][2])
    # the preview controller tracks the reference with the cart-table model
    n_prev = int(round(float(doc.get("preview_s", 1.6)) / dt))
    A, Bm, C, gi, gx, gd = preview_gains(dt, zc, n_prev)
    pad = np.vstack([zref, np.repeat(zref[-1:], n_prev, axis=0)])
    com = np.zeros((ns, 2))
    zmp = np.zeros((ns, 2))
    for ax in range(2):
        x = np.array([zref[0, ax], 0.0, 0.0])
        esum = 0.0
        for i in range(ns):
            p = float((C @ x)[0])
            zmp[i, ax] = p
            com[i, ax] = x[0]
            esum += p - zref[i, ax]
            u = -gi * esum - float(gx @ x) - float(gd @ pad[i + 1:i + 1 + n_prev, ax])
            x = A @ x + Bm.ravel() * u
    margin = [support_margin(zmp[i], [foot_traj[g][i] for g in stance_sets[i]], yaws[i], sole) for i in range(ns)]
    settle = int(round(step_time / dt))
    zerr = np.linalg.norm(zmp - zref, axis=1)
    com_z = np.array([np.mean([foot_traj[g][i][2] for g in stance_sets[i]]) for i in range(ns)]) + zc
    traj = {"schema": "render.trajectory.v1", "t": ts.round(6).tolist(),
            "com": np.c_[com, com_z].round(6).tolist(), "zmp": zmp.round(6).tolist(), "zmp_ref": zref.round(6).tolist(),
            "feet": {g: v.round(6).tolist() for g, v in foot_traj.items()}, "yaw": np.round(yaws, 6).tolist()}
    checks = {"robot": robot, "steps": len(poses) - 1, "duration_s": P._f(T),
              "zmp_error_max_m": P._f(float(zerr[settle:-settle].max()) if ns > 2 * settle else float(zerr.max())),
              "zmp_margin_min_m": P._f(float(min(margin[settle:-settle] or margin))),
              "foothold_slope_max_deg": P._f(max(slopes)), "step_height_max_m": P._f(max(step_heights) if step_heights else 0.0),
              "com_travel_m": P._f(float(np.linalg.norm(com[-1] - com[0])))}
    policy = None
    if doc.get("chain") is not None:
        chain = Chain(doc["chain"])
        sites = doc.get("feet_sites") or {}
        if set(sites) != set(legs) or any(s not in chain.sites for s in sites.values()):
            P.fail(f"gait feet_sites maps every leg ({', '.join(legs)}) to a site of the chain")
        hz = float(doc.get("targets_hz", 50))
        every = max(1, int(round(1 / (hz * dt))))
        rest = _arr(doc.get("rest", (chain.lo + chain.hi) / 2), "rest", (chain.n,))
        q = rest.copy()
        qs, tq, worst = [], [], 0.0
        for i in range(0, ns, every):
            c, s = math.cos(yaws[i]), math.sin(yaws[i])
            Rz = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
            pelvis = np.array([com[i, 0], com[i, 1], com_z[i]])
            targets = [{"site": sites[g], "pos": (Rz.T @ (foot_traj[g][i] - pelvis)).tolist()} for g in legs]
            q, r = ik_solve(chain, targets, q, rest, int(doc.get("iters", 60)), float(doc.get("tol", 1e-4)),
                            float(doc.get("damping", 0.05)))
            worst = max(worst, r)
            qs.append(np.round(q, 6).tolist())
            tq.append(round(float(ts[i]), 6))
        names = [j["name"] for j in chain.joints if j["dof"] == 1]
        policy = {"kind": "pd_targets", "obs": [], "act_dim": chain.n, "joints": names,
                  "targets": {"t": tq, "q": qs}, "act_scale": [1.0] * chain.n,
                  "frame": "pelvis: x forward along the body yaw, origin at the CoM height above the stance feet"}
        checks["ik_residual_max_m"] = P._f(worst)
    checks["pass"] = bool(checks["zmp_margin_min_m"] >= 0 and checks.get("ik_residual_max_m", 0.0) <= 1e-3)
    return {"method": "gait", "footsteps": footsteps, "robot": robot}, checks, traj, policy


# -- pattern generator: coupled phase oscillators --------------------------------------------------------------------

def pattern_plan(doc: Mapping[str, Any]) -> tuple[dict, dict, dict, dict]:
    """Central pattern generator (coupled phase oscillators, Ijspeert 2008): each channel follows its phase,
    the phases lock to the declared offsets from any start, and the output is a pd_targets policy."""
    chans = doc.get("channels")
    if not isinstance(chans, list) or not 1 <= len(chans) <= 64:
        P.fail("pattern takes 1 to 64 channels")
    n = len(chans)
    names = [str(c.get("name", f"c{i}")) for i, c in enumerate(chans)]
    amp = np.array([float(c.get("amplitude", 1.0)) for c in chans])
    off = np.array([float(c.get("offset", 0.0)) for c in chans])
    want = np.radians([float(c.get("phase_deg", 0.0)) for c in chans])
    lo = np.array([float(c.get("min", -math.inf)) for c in chans])
    hi = np.array([float(c.get("max", math.inf)) for c in chans])
    f = float(doc.get("frequency_hz", 1.0))
    duty = float(doc.get("duty", 0.5))
    k = float(doc.get("coupling", 4.0))
    shape = doc.get("shape", "sine")
    if shape not in ("sine", "square", "stance_swing") or not 0.05 <= duty <= 0.95 or f <= 0 or k < 0:
        P.fail("pattern: shape is sine, square or stance_swing; duty 0.05 to 0.95; frequency positive; coupling >= 0")
    dur, hz = float(doc.get("duration_s", 5.0)), float(doc.get("samples_hz", 100.0))
    if not 0 < dur * hz <= 200000:
        P.fail("pattern: duration_s times samples_hz is at most 200,000")
    rng = np.random.default_rng(int(doc.get("seed", 0)))
    phi = rng.uniform(0, 2 * math.pi, n) if doc.get("random_start", True) else want.copy()
    dt = 1.0 / hz
    ts = np.arange(0, dur + dt / 2, dt)
    out, lock = np.zeros((len(ts), n)), np.zeros(len(ts))
    for i in range(len(ts)):
        rel = (phi - phi[0]) - (want - want[0])
        lock[i] = float(np.degrees(np.abs(np.angle(np.exp(1j * rel))).max()))
        ph = np.mod(phi, 2 * math.pi) / (2 * math.pi)
        if shape == "sine":
            w = np.sin(2 * math.pi * ph)
        elif shape == "square":
            w = np.where(ph < duty, 1.0, -1.0)
        else:  # a slow stance sweep from +1 to -1 then a fast swing back
            w = np.where(ph < duty, 1 - 2 * ph / duty, -1 + 2 * (ph - duty) / (1 - duty))
        out[i] = off + amp * w
        d = want[None, :] - want[:, None]
        dphi = 2 * math.pi * f + k * np.sin(phi[None, :] - phi[:, None] - d).sum(1) / max(n - 1, 1)
        phi = phi + dt * dphi
    tol = float(doc.get("lock_tol_deg", 2.0))
    locked = np.nonzero(lock > tol)[0]
    t_lock = float(ts[locked[-1] + 1]) if len(locked) and locked[-1] + 1 < len(ts) else (0.0 if not len(locked) else math.inf)
    clipped = bool(((out < lo - 1e-9) | (out > hi + 1e-9)).any())
    out = np.clip(out, lo, hi)
    every = max(1, int(round(hz / float(doc.get("policy_hz", hz)))))
    policy = {"kind": "pd_targets", "obs": [], "act_dim": n, "joints": names,
              "targets": {"t": np.round(ts[::every], 6).tolist(), "q": np.round(out[::every], 6).tolist()},
              "act_scale": [1.0] * n, "frame": "the channels as declared: joint targets, tendon lengths, muscle excitations or chamber pressures"}
    checks = {"phase_lock_error_final_deg": P._f(float(lock[-1])), "lock_time_s": P._f(t_lock) if math.isfinite(t_lock) else None,
              "output_clipped": clipped, "frequency_hz": P._f(f),
              "pass": bool(lock[-1] <= tol and math.isfinite(t_lock) and not clipped)}
    traj = {"schema": "render.trajectory.v1", "t": np.round(ts, 6).tolist(), "q": np.round(out, 6).tolist(),
            "phase_lock_error_deg": np.round(lock, 4).tolist()}
    return {"method": "pattern", "channels": names, "shape": shape}, checks, traj, policy


# -- excavation: bucket passes over a heightmap ---------------------------------------------------------------------

def slump(h: np.ndarray, cell: float, repose_deg: float, iters: int = 200) -> np.ndarray:
    """Mass-conserving relaxation of slopes steeper than the angle of repose (a talus rule)."""
    lim = math.tan(math.radians(repose_deg)) * cell
    h = h.copy()
    for _ in range(iters):
        moved = 0.0
        for ax in (0, 1):
            d = np.diff(h, axis=ax)
            ex = np.where(np.abs(d) > lim, (np.abs(d) - lim) / 2 * np.sign(d), 0.0)
            if not ex.any():
                continue
            moved = max(moved, float(np.abs(ex).max()))
            if ax == 0:
                h[:-1] += ex
                h[1:] -= ex
            else:
                h[:, :-1] += ex
                h[:, 1:] -= ex
        if moved < 1e-6:
            break
    return h


def excavate_plan(doc: Mapping[str, Any]) -> tuple[dict, dict, dict, None]:
    """Greedy dig planner: each pass drags the bucket toward the machine along the strip with the most material above
    the target, at the depth that fills the bucket; the walls then slump to the angle of repose."""
    ter = doc.get("terrain") or {}
    h = _arr(ter.get("heightmap"), "terrain heightmap", (None, None))
    cell, (ox, oy) = float(ter.get("cell", 0.1)), [float(v) for v in ter.get("origin", (0.0, 0.0))]
    if h.size > 250000 or cell <= 0:
        P.fail("excavate: heightmap at most 250,000 cells and a positive cell size")
    tgt = doc.get("target", {})
    target = (_arr(tgt["heightmap"], "target heightmap", h.shape) if "heightmap" in tgt
              else np.full(h.shape, float(tgt.get("level", h.min()))))
    b = doc.get("bucket") or {}
    width, cap = float(b.get("width", 1.0)), float(b.get("capacity_m3", 0.5))
    dmax, base = float(b.get("depth_max", 0.5)), np.array([float(v) for v in b.get("base", (ox - 2.0, oy))])
    rmin, rmax = float(b.get("reach_min", 1.0)), float(b.get("reach_max", 8.0))
    dump = [float(v) for v in doc.get("dump", (base[0], base[1] - 3.0, 2.0))]
    repose, passes_max = float(doc.get("repose_deg", 35.0)), int(doc.get("passes_max", 200))
    ys, xs = np.mgrid[0:h.shape[0], 0:h.shape[1]]
    X, Y = ox + xs * cell, oy + ys * cell
    R = np.hypot(X - base[0], Y - base[1])
    A = np.arctan2(Y - base[1], X - base[0])
    reach = (R >= rmin) & (R <= rmax)
    excess0 = float(np.clip(h - target, 0, None)[reach].sum() * cell ** 2)
    total_reach0 = float(np.clip(h - target, 0, None).sum() * cell ** 2)
    passes, path_t, path_p, t = [], [], [], 0.0
    speed = float(doc.get("speed", 0.5))
    removed, overcut = 0.0, 0.0
    for _ in range(passes_max):
        ex = np.clip(h - target, 0, None) * reach
        if ex.sum() * cell ** 2 <= float(doc.get("tolerance_m3", 0.01)):
            break
        # the heading whose strip holds the most excess
        heads = np.linspace(-math.pi, math.pi, 180, endpoint=False)
        score = [float(ex[np.abs(np.angle(np.exp(1j * (A - a)))) * R <= width / 2].sum()) for a in heads]
        a = float(heads[int(np.argmax(score))])
        strip = (np.abs(np.angle(np.exp(1j * (A - a)))) * R <= width / 2) & reach
        if ex[strip].sum() <= 0:
            break
        # depth below the surface that fills the bucket (bisection), never below the target
        def vol(d: float) -> float:
            return float(np.clip(np.minimum(h - target, d), 0, None)[strip].sum() * cell ** 2)
        lo_d, hi_d = 0.0, dmax
        if vol(dmax) > cap:
            for _ in range(40):
                mid = (lo_d + hi_d) / 2
                lo_d, hi_d = (mid, hi_d) if vol(mid) < cap else (lo_d, mid)
            d = hi_d
        else:
            d = dmax
        # cut from the far end inward until the bucket is full
        order = np.argsort(-R[strip])
        idx = np.argwhere(strip)[order]
        got, cut_cells = 0.0, []
        for (iy, ix) in idx:
            take = float(np.clip(min(h[iy, ix] - target[iy, ix], d), 0, None)) * cell ** 2
            if got + take > cap + 1e-12 and got > 0:
                break
            got += take
            cut_cells.append((iy, ix))
        if got <= 1e-12:
            break
        for (iy, ix) in cut_cells:
            h[iy, ix] -= min(max(h[iy, ix] - target[iy, ix], 0.0), d)
        overcut = max(overcut, float((target - h).max()))
        h = slump(h, cell, repose)
        removed += got
        r_far, r_near = float(R[tuple(np.array(cut_cells[0]))]), float(R[tuple(np.array(cut_cells[-1]))])
        c, s = math.cos(a), math.sin(a)
        far = [base[0] + r_far * c, base[1] + r_far * s]
        near = [base[0] + r_near * c, base[1] + r_near * s]
        zf, zn = float(h[cut_cells[0]]), float(h[cut_cells[-1]])
        pts = [[far[0], far[1], zf + 0.3], [far[0], far[1], zf], [near[0], near[1], zn], [near[0], near[1], zn + 0.5], dump]
        for p in pts:
            if path_p:
                t += float(np.linalg.norm(np.subtract(p, path_p[-1]))) / speed
            path_t.append(round(t, 4))
            path_p.append([round(v, 5) for v in p])
        passes.append({"heading_deg": round(math.degrees(a), 2), "depth_m": round(d, 4), "volume_m3": round(got, 5),
                       "fill": round(got / cap, 4), "tip": [[round(v, 4) for v in p] for p in pts[:4]]})
    remaining = float(np.clip(h - target, 0, None)[reach].sum() * cell ** 2)
    fills = [p["fill"] for p in passes]
    checks = {"passes": len(passes), "removed_m3": P._f(removed), "excess_in_reach_start_m3": P._f(excess0),
              "excess_out_of_reach_m3": P._f(total_reach0 - excess0), "remaining_in_reach_m3": P._f(remaining),
              "fill_mean": P._f(float(np.mean(fills))) if fills else None, "overcut_max_m": P._f(max(overcut, 0.0)),
              "duration_s": P._f(t),
              "pass": bool(remaining <= max(float(doc.get("tolerance_m3", 0.01)), 0.02 * excess0) and overcut <= 1e-9)}
    P.OUT.mkdir(exist_ok=True)
    np.savez_compressed(P.OUT / "terrain.npz", heightmap=h, target=target, origin=np.array([ox, oy]), cell=cell)
    traj = {"schema": "render.trajectory.v1", "t": path_t, "p": path_p}
    return {"method": "excavate", "passes": passes, "bucket_capacity_m3": cap}, checks, traj, None


def _quintic(x0: float, v0: float, a0: float, x1: float, v1: float, a1: float, T: float) -> np.ndarray:
    """Coefficients (lowest first) of the quintic from (x0, v0, a0) to (x1, v1, a1) in T seconds."""
    A = np.array([[T ** 3, T ** 4, T ** 5], [3 * T ** 2, 4 * T ** 3, 5 * T ** 4], [6 * T, 12 * T ** 2, 20 * T ** 3]])
    b = np.array([x1 - x0 - v0 * T - a0 * T ** 2 / 2, v1 - v0 - a0 * T, a1 - a0])
    return np.r_[x0, v0, a0 / 2, np.linalg.solve(A, b)]


def _quartic(x0: float, v0: float, a0: float, v1: float, a1: float, T: float) -> np.ndarray:
    """Coefficients of the quartic from (x0, v0, a0) to speed v1 and acceleration a1 in T seconds (speed keeping)."""
    A = np.array([[3 * T ** 2, 4 * T ** 3], [6 * T, 12 * T ** 2]])
    b = np.array([v1 - v0 - a0 * T, a1 - a0])
    return np.r_[x0, v0, a0 / 2, np.linalg.solve(A, b), 0.0]


def _poly(c: np.ndarray, t: np.ndarray, d: int) -> np.ndarray:
    return np.polyval(np.polyder(c[::-1], d) if d else c[::-1], t)


def frenet_plan(doc: Mapping[str, Any]) -> tuple[dict, dict, dict]:
    import vehicle as V  # noqa: PLC0415 - beside this file: its lane polyline is vehicle.run's own

    lanes = {}
    for ln in (doc.get("road") or {}).get("lanes") or []:
        if not isinstance(ln, dict) or not isinstance(ln.get("id"), str):
            P.fail("frenet road.lanes are vehicle.run's {\"id\", \"points\", \"width\"}")
        lanes[ln["id"]] = V.Polyline(_arr(ln.get("points"), f"lane {ln['id']} points", (None, 2)))
    if doc.get("ego_lane") not in lanes:
        P.fail("frenet ego_lane names one of road.lanes")
    ref = lanes[doc["ego_lane"]]
    st = doc.get("start") or {}
    s0, d0 = float(st.get("s", 0.0)), float(st.get("d", 0.0))
    v0, a0 = float(st.get("speed", 0.0)), float(st.get("accel", 0.0))
    lim = {"speed_max": 40.0, "accel_max": 3.0, "decel_max": 6.0, "curvature_max": 0.2, "lateral_accel_max": 4.0,
           **(doc.get("limits") or {})}
    target = float(doc.get("target_speed", v0))
    horizons = [float(h) for h in doc.get("horizons", (3.0, 4.0, 5.0))]
    dt = float(doc.get("dt", 0.1))
    if not horizons or min(horizons) <= 0 or not 0 < dt <= 0.5 or not 0 <= target <= lim["speed_max"]:
        P.fail("frenet horizons are positive seconds, dt 0 to 0.5 s and target_speed 0 to limits.speed_max")
    ego = {"length": 4.5, "width": 1.8, **(doc.get("ego") or {})}
    half, rad = ego["length"] / 4, math.hypot(ego["length"] / 4, ego["width"] / 2)
    # each lane's centre as an offset from the ego lane (the mean of its points' offsets), and any asked offsets
    ends = sorted({round(float(np.mean([ref.project(q)[1] for q in ln.p])), 3) for ln in lanes.values()}
                  | {float(x) for x in doc.get("offsets", ())})
    Tmax = max(horizons)
    ts_all = np.arange(0.0, Tmax + 1e-9, dt)

    def car_xy(t: np.ndarray) -> np.ndarray:   # every car's two circle centres at each time: [time, circle, xy]
        pts = []
        for car in doc.get("traffic") or []:
            if car.get("lane") not in lanes:
                P.fail("each frenet traffic car names a lane of road.lanes")
            line = lanes[car["lane"]]
            for off in (-half, half):
                pts.append([line.at(float(car.get("s", 0)) + float(car.get("speed", 0)) * tt + off) for tt in t])
        return np.asarray(pts).transpose(1, 0, 2) if pts else np.zeros((len(t), 0, 2))

    cars = car_xy(ts_all)
    obs = [(np.asarray(o["center"], dtype=float), float(o["radius"])) for o in doc.get("obstacles") or []]
    w = {"jerk": 0.1, "time": 1.0, "offset": 1.0, "speed": 1.0, **(doc.get("weights") or {})}
    best, rejected, n = None, {"limits": 0, "collision": 0}, 0
    for T in horizons:
        t = ts_all[ts_all <= T + 1e-9]
        hold = ts_all[len(t):] - T
        for df in ends:
            cd = _quintic(d0, 0.0, 0.0, df, 0.0, 0.0, T)
            for vT in sorted({max(0.0, min(lim["speed_max"], target + dv)) for dv in (-2.0, 0.0, 2.0)}):
                n += 1
                cs = _quartic(s0, v0, a0, vT, 0.0, T)
                s = np.r_[_poly(cs, t, 0), _poly(cs, np.array([T]), 0)[0] + vT * hold]
                sv = np.r_[_poly(cs, t, 1), np.full(len(hold), vT)]
                sa = np.r_[_poly(cs, t, 2), np.zeros(len(hold))]
                d = np.r_[_poly(cd, t, 0), np.full(len(hold), df)]
                xy = np.array([ref.at(si) + di * np.array([-math.sin(ref.heading(si)), math.cos(ref.heading(si))])
                               for si, di in zip(s, d)])
                dx, ddx = np.gradient(xy, dt, axis=0), np.gradient(np.gradient(xy, dt, axis=0), dt, axis=0)
                speed = np.linalg.norm(dx, axis=1)
                kappa = (dx[:, 0] * ddx[:, 1] - dx[:, 1] * ddx[:, 0]) / np.maximum(speed, 0.5) ** 3
                yaw = np.unwrap(np.arctan2(dx[:, 1], dx[:, 0]))
                if (sv < -1e-6).any() or sv.max() > lim["speed_max"] + 1e-6 or sa.max() > lim["accel_max"] + 1e-6 \
                        or -sa.min() > lim["decel_max"] + 1e-6 or np.abs(kappa).max() > lim["curvature_max"] \
                        or (speed ** 2 * np.abs(kappa)).max() > lim["lateral_accel_max"]:
                    rejected["limits"] += 1
                    continue
                body = np.stack([xy + half * np.c_[np.cos(yaw), np.sin(yaw)] * k for k in (-1, 1)], axis=1)
                gap = np.inf
                if cars.shape[1]:
                    gap = float((np.linalg.norm(body[:, :, None] - cars[:, None], axis=3) - 2 * rad).min())
                for c, r in obs:
                    gap = min(gap, float((np.linalg.norm(body - c, axis=2) - rad - r).min()))
                if gap <= 0:
                    rejected["collision"] += 1
                    continue
                jerk = float(((_poly(cd, t, 3) ** 2).sum() + (_poly(cs, t, 3) ** 2).sum()) * dt)
                cost = w["jerk"] * jerk + w["time"] / T + w["offset"] * (df - 0.0) ** 2 + w["speed"] * (target - vT) ** 2
                if best is None or cost < best["cost"]:
                    best = {"cost": cost, "T": T, "d_end": df, "v_end": vT, "s": s, "d": d, "v": sv, "a": sa, "xy": xy,
                            "yaw": yaw, "kappa": kappa, "clearance": gap, "jerk": jerk}
    if best is None:
        result = {"method": "frenet", "path": None, "candidates": n, "rejected": rejected}
        return result, {"candidates": n, "feasible": 0, "pass": False}, None
    path = np.round(best["xy"], 4).tolist()
    result = {"method": "frenet", "path": path, "speed": P._f(float(best["v"].mean())), "candidates": n,
              "rejected": rejected, "chosen": {"horizon_s": best["T"], "d_end_m": best["d_end"], "speed_end": best["v_end"],
                                               "cost": P._f(best["cost"])}, "lane_offsets_m": ends}
    traj = {"schema": "render.trajectory.v1", "t": np.round(ts_all, 6).tolist(), "p": path,
            "v": np.round(best["v"], 6).tolist(), "yaw": np.round(best["yaw"], 6).tolist(),
            "kappa": np.round(best["kappa"], 6).tolist(), "s": np.round(best["s"], 6).tolist(),
            "d": np.round(best["d"], 6).tolist()}
    checks = {"candidates": n, "feasible": n - sum(rejected.values()), "clearance_min_m": P._f(best["clearance"]),
              "accel_max": P._f(float(best["a"].max())), "decel_max": P._f(float(-best["a"].min())),
              "curvature_max": P._f(float(np.abs(best["kappa"]).max())),
              "lateral_accel_max": P._f(float((best["v"] ** 2 * np.abs(best["kappa"])).max())),
              "lane_change": bool(abs(best["d_end"] - d0) > 0.5), "pass": True}
    return result, checks, traj


def plan(spec: Mapping[str, Any]) -> dict[str, Any]:
    started = time.perf_counter()
    params = spec["params"]
    try:
        doc = json.loads(Path(params["problem"]).read_text())
    except (OSError, ValueError) as e:
        P.fail(f"params.problem is not a readable .json: {e}")
    if not isinstance(doc, dict) or doc.get("schema") != SCHEMA or doc.get("method") not in METHODS:
        P.fail(f"params.problem says \"schema\": \"{SCHEMA}\" and a method: {', '.join(METHODS)}")
    method = doc["method"]
    rng = np.random.default_rng(int(params.get("seed", doc.get("seed", 0))))
    traj = None
    if method == "grid":
        result, checks, traj = grid_plan(doc)
    elif method == "frenet":
        result, checks, traj = frenet_plan(doc)
    elif method in ("rrt_connect", "ik"):
        chain = Chain(doc.get("chain"))
        world = World(doc.get("obstacles") or [])
        rest = _arr(doc.get("rest", (chain.lo + chain.hi) / 2), "rest", (chain.n,))
        iters, tol, damp = int(doc.get("iters", 200)), float(doc.get("tol", 1e-4)), float(doc.get("damping", 0.05))
        cons = read_constraints(chain, doc.get("constraints"))
        if method == "ik":
            frames = doc.get("frames") or ([doc["targets"]] if doc.get("targets") else None)
            if not frames or len(frames) > FRAMES_MAX:
                P.fail(f"ik needs targets or 1 to {FRAMES_MAX:,} frames of targets")
            q = _arr(doc.get("start", rest), "start", (chain.n,))
            bind_constraints(chain, cons, q)
            qs, res_, man = [], [], []
            sites = sorted({t["site"] for f in frames for t in f})
            for f in frames:
                q, r = ik_solve(chain, f, q, rest, iters, tol, damp, float(doc.get("scale", 1.0)), cons)
                qs.append(q.copy())
                res_.append(r)
                man.append(min(manipulability(chain, s, q)[1] for s in sites))
            ws = {}
            nws = int(doc.get("workspace_samples", 0))
            if nws:
                pts, sing = [], 0
                for _ in range(min(nws, 20_000)):
                    qq = chain.lo + rng.random(chain.n) * (chain.hi - chain.lo)
                    pts.append(chain.site(sites[0], qq)[0])
                    sing += int(manipulability(chain, sites[0], qq)[1] < 1e-3)
                pts = np.asarray(pts)
                ws = {"site": sites[0], "samples": len(pts), "box_min": pts.min(0).round(6).tolist(),
                      "box_max": pts.max(0).round(6).tolist(), "reach_max_m": P._f(float(np.linalg.norm(pts - chain.base, axis=1).max())),
                      "singular_share": P._f(sing / len(pts))}
            clear = [config_clearance(chain, world, q) for q in qs] if (len(world.sph) or world.boxes or chain.self_collision) else []
            result = {"method": "ik", "q": [list(np.round(q, 8)) for q in qs], "sites": sites}
            checks = {"frames": len(qs), "residual_max_m": P._f(max(res_)), "tol": tol,
                      "min_singular_value": P._f(min(man)), "workspace": ws,
                      "clearance_min_m": P._f(min(clear)) if clear else None,
                      "constraint_error_max": P._f(max(constraint_error(chain, cons, q) for q in qs)) if cons else None,
                      "pass": bool(max(res_) <= tol * 10 and (not clear or min(clear) >= 0))}
        else:
            start = _arr(doc.get("start"), "start", (chain.n,))
            bind_constraints(chain, cons, start)
            if doc.get("goal_site"):
                gs = doc["goal_site"]
                goal, r = ik_solve(chain, [gs], start, rest, iters, tol, damp, cons=cons)
                if r > tol * 10:
                    P.fail(f"goal_site is out of reach: the closest pose misses by {r:.4f} m", "PLAN_GOAL_UNREACHABLE")
            else:
                goal = _arr(doc.get("goal"), "goal", (chain.n,))
            ctol = float(doc.get("constraint_tol", 1e-4))
            path, used = rrt_connect(chain, world, start, goal, doc, rng, cons, ctol)
            res = float(doc.get("resolution", 0.02))
            if path is not None:
                path = shortcut(chain, world, path, int(doc.get("shortcut", 200)), res, rng, cons, ctol)
                clear = min(edge_ok(chain, world, a, b, res, cons, ctol) for a, b in zip(path, path[1:]))
            result = {"method": "rrt_connect", "path": None if path is None else [list(np.round(q, 8)) for q in path],
                      "iterations": used}
            checks = {"found": path is not None, "waypoints": 0 if path is None else len(path), "resolution": res,
                      "constraints": len(cons), "constraint_error_max": (P._f(max(constraint_error(chain, cons, q) for q in path))
                                                                          if cons and path is not None else None),
                      "clearance_min_m": None if path is None else P._f(clear),
                      "pass": bool(path is not None and clear >= 0)}
            if path is not None and doc.get("retime"):
                rt = doc["retime"]
                vm = np.broadcast_to(_arr(rt.get("vel_max"), "retime vel_max"), (chain.n,)).astype(float)
                am = np.broadcast_to(_arr(rt.get("acc_max"), "retime acc_max"), (chain.n,)).astype(float)
                tr = retime(np.asarray(path), vm, am, float(rt.get("samples_hz", 100)))
                traj = {"schema": "render.trajectory.v1", **{k: np.round(v, 8).tolist() for k, v in tr.items()}}
                checks["duration_s"] = P._f(float(tr["t"][-1]))
    elif method in ("gait", "pattern", "excavate"):
        result, checks, traj, policy = {"gait": gait_plan, "pattern": pattern_plan, "excavate": excavate_plan}[method](doc)
        if policy is not None:
            P.OUT.mkdir(exist_ok=True)
            (P.OUT / "policy.json").write_text(json.dumps(policy, sort_keys=True))
    elif method == "min_snap":
        wp = _arr(doc.get("waypoints"), "waypoints", (None, 3))
        if not 2 <= len(wp) <= WAYPOINTS_MAX:
            P.fail(f"min_snap takes 2 to {WAYPOINTS_MAX} waypoints")
        if doc.get("times") is not None:
            times = _arr(doc["times"], "times", (len(wp) - 1,))
        else:
            spd = float(doc.get("speed", 1.0))
            times = np.maximum(np.linalg.norm(np.diff(wp, axis=0), axis=1) / spd * 1.5, 0.2)
        if (times <= 0).any():
            P.fail("min_snap times are positive seconds a segment")
        coefs = min_snap(wp, times)
        hz = float(doc.get("samples_hz", 100))
        T = float(times.sum())
        ts = np.linspace(0, T, max(2, int(T * hz) + 1))
        p = np.asarray([poly_eval(coefs, times, t, 0) for t in ts])
        v = np.asarray([poly_eval(coefs, times, t, 1) for t in ts])
        a = np.asarray([poly_eval(coefs, times, t, 2) for t in ts])
        f = a + np.array([0, 0, G])
        mass = float(doc.get("mass", 1.0))
        thrust = mass * np.linalg.norm(f, axis=1)
        tilt = np.degrees(np.arccos(np.clip(f[:, 2] / np.linalg.norm(f, axis=1), -1, 1)))
        tmax, tilt_max = float(doc.get("thrust_max_total", math.inf)), float(doc.get("tilt_max_deg", 90.0))
        wp_err = max(float(np.linalg.norm(poly_eval(coefs, times, float(np.r_[0, np.cumsum(times)][i]), 0) - wp[i])) for i in range(len(wp)))
        result = {"method": "min_snap", "times": times.round(6).tolist(), "coefficients": [c.tolist() for c in coefs]}
        traj = {"schema": "render.trajectory.v1", "t": ts.round(6).tolist(), "p": p.round(6).tolist(),
                "v": v.round(6).tolist(), "a": a.round(6).tolist()}
        checks = {"duration_s": P._f(T), "waypoint_error_max_m": P._f(wp_err), "thrust_max_n": P._f(float(thrust.max())),
                  "thrust_margin": P._f(1 - float(thrust.max()) / tmax) if math.isfinite(tmax) else None,
                  "thrust_min_n": P._f(float(thrust.min())), "tilt_max_deg": P._f(float(tilt.max())),
                  "speed_max": P._f(float(np.linalg.norm(v, axis=1).max())),
                  "pass": bool(wp_err < 1e-6 and thrust.max() <= tmax and tilt.max() <= tilt_max and thrust.min() > 0)}
    else:
        path = _arr(doc.get("path"), "path", (None, None))
        if len(path) < 2:
            P.fail("retime needs a path of at least two joint vectors")
        nj = path.shape[1]
        vm = np.broadcast_to(_arr(doc.get("vel_max"), "vel_max"), (nj,)).astype(float)
        am = np.broadcast_to(_arr(doc.get("acc_max"), "acc_max"), (nj,)).astype(float)
        if (vm <= 0).any() or (am <= 0).any():
            P.fail("vel_max and acc_max are positive")
        tr = retime(path, vm, am, float(doc.get("samples_hz", 100)))
        ratio_v = float((np.abs(tr["qd"]) / vm).max())
        ratio_a = float((np.abs(tr["qdd"]) / am).max())
        result = {"method": "retime", "segments": len(path) - 1}
        traj = {"schema": "render.trajectory.v1", **{k: np.round(v, 8).tolist() for k, v in tr.items()}}
        checks = {"duration_s": P._f(float(tr["t"][-1])), "velocity_ratio_max": P._f(ratio_v),
                  "acceleration_ratio_max": P._f(ratio_a), "end_error": P._f(float(np.abs(tr["q"][-1] - path[-1]).max())),
                  "pass": bool(ratio_v <= 1 + 1e-6 and ratio_a <= 1 + 1e-6)}
    P.OUT.mkdir(exist_ok=True)
    (P.OUT / "plan.json").write_text(json.dumps(result, sort_keys=True))
    files = ["out/plan.json"] + [f"out/{n}" for n in ("policy.json", "terrain.npz") if (P.OUT / n).exists()]
    if traj is not None:
        (P.OUT / "trajectory.json").write_text(json.dumps(traj, sort_keys=True))
        files.append("out/trajectory.json")
    metrics = {"op": "plan.motion", "method": method, **checks, "s_call": round(time.perf_counter() - started, 4),
               "files": files, "engine": "numpy", "versions": {"numpy": np.__version__}}
    (P.OUT / "metrics.json").write_text(json.dumps(metrics, sort_keys=True, indent=1, default=str))
    return {"engine": "numpy planner", **metrics}


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] != "plan":
        print("usage: planning.py plan <spec json>", file=sys.stderr)
        return 2
    spec = json.loads(argv[1])
    return P.run_verb(lambda: plan(spec))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
