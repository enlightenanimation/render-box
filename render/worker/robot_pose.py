"""``robot.pose``: a person's captured pose put on a Unitree G1, and whether the robot can hold it. MuJoCo C, NumPy and SciPy.

Three questions, in this order, and each answers alone. **What does the pose look like on this robot?** A G1 has other
proportions than a person, so no position is copied: the directions of the limbs, the chest, the hips and the soles are fitted by
least squares inside the joints' ranges, then the body is moved as little as it takes until its centre of mass is over what
carries it. **Can it be held at all?** The least any motor must give, with every contact force inside its friction cone, is a
linear problem: no solution, or a motor past its limit, is an answer in milliseconds and names the reason. **Does it hold?** The
stand of ``robot.walk`` plays it: the model's own servos with the torque of the second question added, leaning on the ankles, pushed
as asked. This stand never takes a step, so a push a person would answer with a step fells it."""
from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path
from typing import Any, Mapping

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import motion_core as mc  # noqa: E402
import robot_walk as rw  # noqa: E402
from robot_arm import Absent, Failure, Refusal, _load, _name, _only  # noqa: E402, F401 - tool_run.py reads the three refusals here

OUT = Path("out")
LIBRARY = "/opt/tools/motion"
POSES_MAX, LEANS_MAX = 64, 8
#: A pose passes when no limb points further from the person's than this, and holding it leaves the motors this much.
LIMB_DEG, LOAD_MAX = 20.0, 0.8
#: How far inside the edge of what carries it the centre of mass is brought, and how much of the friction may be used.
INSIDE_M, GRIP = 0.02, 0.8
#: The room the fit keeps between two shapes that shall not touch, and how far above the lowest a sole's corner may be and still carry.
ROOM_M, CARRY_M = 0.005, 0.002
#: A mesh that fills less of its convex hull than this is no convex part.
CONVEX = 0.95
#: A pose is held when the pelvis moves less than this and no joint further than this from where it began.
DRIFT_M, DRIFT_DEG = 0.02, 3.0
#: A person's foot counts as standing when its ball (its ankle, where the capture has no toes) is less than this above the lowest one.
LIFT_M = 0.05
EIGHT = [[math.cos(k * math.pi / 4), math.sin(k * math.pi / 4)] for k in range(8)]
SIDES = (("left", "l"), ("right", "r"))
LIMBS = tuple((f"{side}_{what}", f"{side}_{a}_link", f"{side}_{b}_link", f"{p}_{s}", f"{q}_{s}") for side, s in SIDES for what, a, b, p, q in (
    ("thigh", "hip_roll", "knee", "thigh", "calf"), ("shin", "knee", "ankle_pitch", "calf", "foot"),
    ("upper_arm", "shoulder_roll", "elbow", "upperarm", "lowerarm"), ("forearm", "elbow", "wrist_roll", "lowerarm", "hand")))
NOT_THERE = ("the head and neck", "bends along the spine (the G1 has one waist)", "the shoulder blades", "toes", "how the hands and fingers were turned")


# -- the person ---------------------------------------------------------------------------------------------------------

def _unit(v: np.ndarray) -> np.ndarray:
    return v / max(1e-9, float(np.linalg.norm(v)))


def _frame(left: np.ndarray, up: np.ndarray) -> np.ndarray:
    """Axes ahead, left, up as columns, up kept exactly."""
    z = _unit(up)
    x = _unit(np.cross(left, z))
    return np.stack([x, np.cross(z, x), z], axis=1)


class Clip:
    """A captured motion as joint positions, z up, on the library skeleton's names."""

    def __init__(self, names: list[str], pos: np.ndarray, fps: float, what: str):
        try:
            table = mc.resolve_map(mc.GAME_ENGINE_CORE, names)
        except mc.MotionError as error:
            raise Refusal(f"{what}: {error}") from None
        self.at = {bone: pos[:, names.index(source)] for bone, source in table.items()}
        lost = [b for _, _, _, p, q in LIMBS for b in (p, q) if b not in self.at]
        if lost or not ({"neck_01", "spine_01"} <= set(self.at)):
            raise Refusal(f"{what} has no joint for {', '.join(sorted(set(lost)) or ['the neck or the lower spine'])}")
        self.fps, self.frames, self.what = fps, len(pos), what

    def person(self, at_s: float) -> dict[str, Any]:
        i = int(round(at_s * self.fps))
        if not 0 <= i < self.frames:
            raise Refusal(f"{self.what} is {(self.frames - 1) / self.fps:.2f} s long; at_s {at_s:g} is not in it")
        p = {bone: track[i].astype(float) for bone, track in self.at.items()}
        hips = (p["thigh_l"] + p["thigh_r"]) / 2
        pelvis = _frame(p["thigh_l"] - p["thigh_r"], p["spine_01"] - hips if np.linalg.norm(p["spine_01"] - hips) > 0.03 else p["neck_01"] - hips)
        yaw = math.atan2(pelvis[1, 0], pelvis[0, 0]) if np.linalg.norm(pelvis[:2, 0]) > 0.3 else 0.0
        c, s = math.cos(-yaw), math.sin(-yaw)
        level = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])
        sole = {side: p.get(f"ball_{s}", p[f"foot_{s}"])[2] if "ball_l" in p and "ball_r" in p else p[f"foot_{s}"][2] for side, s in SIDES}
        return {"limbs": {name: level @ _unit(p[b] - p[a]) for name, _, _, a, b in LIMBS}, "pelvis": level @ pelvis,
                "chest": level @ _frame(p["upperarm_l"] - p["upperarm_r"], p["neck_01"] - p["spine_01"]),
                "toes": {side: level @ _unit(p[f"ball_{s}"] - p[f"foot_{s}"]) if f"ball_{s}" in p else None for side, s in SIDES},
                "down": [side for side in sole if sole[side] - min(sole.values()) < LIFT_M]}


def read_clip(path: str) -> Clip:
    file, text = Path(path), Path(path).read_text()
    if file.suffix.lower() == ".bvh":
        try:
            m = mc.bvh_motion(text)
        except mc.MotionError as error:
            raise Refusal(f"{path}: {error}") from None
        return Clip(list(m.names), m.pos, m.fps, path)
    doc = json.loads(text)
    if not isinstance(doc, dict) or not isinstance(doc.get("joints"), dict) or not doc.get("fps"):
        raise Refusal(f"{path} is a .bvh or a {mc.MOTION_SCHEMA} .json with fps and joints")
    pos = np.asarray(list(doc["joints"].values()), float).transpose(1, 0, 2)
    return Clip(list(doc["joints"]), pos @ mc.Y_UP_TO_Z_UP.T if doc.get("up", "z") == "y" else pos, float(doc["fps"]), path)


def library_clip(name: str, folder: str) -> Clip:
    import motion_library as ml  # noqa: PLC0415
    try:
        m = ml.Library(folder).clip(name)
    except ml.LibraryError as error:
        raise Refusal(str(error)) from None
    return Clip(list(m.names), m.pos, m.fps, name)


# -- the fit --------------------------------------------------------------------------------------------------------------

def _turned(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """The turn, as a vector in the world, that brings frame ``a`` onto ``b``."""
    r = b @ a.T
    v = np.array([r[2, 1] - r[1, 2], r[0, 2] - r[2, 0], r[1, 0] - r[0, 1]]) / 2
    s, c = float(np.linalg.norm(v)), (float(np.trace(r)) - 1) / 2
    return v * (math.atan2(s, c) / s) if s > 1e-9 else v


def hull(points: np.ndarray) -> np.ndarray:
    """The corners of the smallest convex outline round points on the floor, against the clock."""
    p = np.array(sorted(map(tuple, np.round(points, 6))))
    if len(p) < 3:
        return p

    def half(row: Any) -> list:
        out: list = []
        for q in row:
            while len(out) > 1 and (out[-1][0] - out[-2][0]) * (q[1] - out[-2][1]) - (out[-1][1] - out[-2][1]) * (q[0] - out[-2][0]) <= 0:
                out.pop()
            out.append(q)
        return out
    return np.array(half(p)[:-1] + half(p[::-1])[:-1])


def outside(at: np.ndarray, corners: np.ndarray, inside: float = 0.0) -> np.ndarray:
    """How to move ``at`` to bring it ``inside`` metres within the outline; nothing where it already is. An outline narrower than
    that is aimed at its middle."""
    middle = corners.mean(0)
    if len(corners) < 3:
        return middle - at
    a, b = corners, np.roll(corners, -1, 0)
    edge = (b - a) / np.maximum(1e-9, np.linalg.norm(b - a, axis=1))[:, None]
    inward = np.stack([-edge[:, 1], edge[:, 0]], 1)
    room = np.einsum("ij,ij->i", middle - a, inward)
    need = np.minimum(inside, room)
    now, move = at.copy(), np.zeros(2)
    for _ in range(40):
        deep = np.einsum("ij,ij->i", now - a, inward) - need
        k = int(deep.argmin())
        if deep[k] >= -1e-6:
            break
        now = now - inward[k] * deep[k]
        move = now - at
    return move


class Robot(rw.Walker):
    """The G1 with a pose of its own to hold, balancing over whatever carries it."""

    def __init__(self, mj: Any, m: Any):
        super().__init__(mj, m, None)
        self.lo, self.hi = m.jnt_range[m.actuator_trnid[self.act, 0]].T
        self.home, self.down, self.rest = self.pose.copy(), [0, 1], None
        self.weight = 9.81 * float(sum(m.body_mass[b] for b in self.own))
        self.soles = [[g for g in range(m.ngeom) if int(m.geom_bodyid[g]) == f and int(m.geom_type[g]) == int(mj.mjtGeom.mjGEOM_SPHERE)
                       and (m.geom_contype[g] or m.geom_conaffinity[g])] for f in self.feet]
        if not all(len(s) >= 3 for s in self.soles):
            raise Refusal("the feet of this G1 have no contact spheres under them: take the model robot.fetch gives")
        self.floor = next(g for g in range(m.ngeom) if int(m.geom_type[g]) in (int(mj.mjtGeom.mjGEOM_PLANE), int(mj.mjtGeom.mjGEOM_HFIELD)))

    def _body(self, name: str) -> int:
        b = self.mj.mj_name2id(self.m, self.mj.mjtObj.mjOBJ_BODY, name)
        if b < 0:
            raise Refusal(f"the model has no body {name}")
        return b

    def sole_points(self, foot: int) -> np.ndarray:
        g = self.soles[foot]
        return self.d.geom_xpos[g] - np.array([0, 0, 1.0]) * self.m.geom_size[g, 0][:, None]

    def under(self) -> np.ndarray:
        """The outline of the soles that stand."""
        return hull(np.concatenate([self.carriers(f)[:, :2] for f in self.down]))

    def carriers(self, foot: int) -> np.ndarray:
        """The corners of a sole that are on the floor: a tilted foot stands on an edge."""
        p = self.sole_points(foot)
        return p[p[:, 2] < p[:, 2].min() + CARRY_M]

    def offset(self) -> np.ndarray:
        """The balance point (the centre of mass carried on by its own speed) from the middle of the standing soles."""
        self.mj.mj_subtreeVel(self.m, self.d)
        com, vel = self.d.subtree_com[self.root], self.d.subtree_linvel[self.root]
        feet = np.concatenate([self.sole_points(f) for f in self.down])
        return com[:2] + vel[:2] * math.sqrt(max(0.1, com[2] - feet[:, 2].min()) / 9.81) - feet[:, :2].mean(0)

    def standing(self, held: np.ndarray) -> np.ndarray:
        """The joint targets of the stand: the pose with the torque it needs, each standing ankle leaning against what moved."""
        off = np.clip(self.offset() - self.rest, -0.12, 0.12) * rw.LEAN if self.down and self.rest is not None else np.zeros(2)
        target, load = held.copy(), self.ground()[0]
        for f in self.down:                                                  # a foot that carries little can push little
            ahead = self.d.xmat[self.feet[f]].reshape(3, 3)[:2, 0]
            ahead = ahead / max(1e-9, float(np.linalg.norm(ahead))) * min(1.0, load[f] * len(self.down) / self.weight)
            target[rw.PITCH[f]] += float(off @ ahead)
            target[rw.ROLL[f]] -= float(ahead[0] * off[1] - ahead[1] * off[0])
        kp, kv = self.m.actuator_gainprm[self.act, 0], -self.m.actuator_biasprm[self.act, 2]
        near, most = self.d.qpos[self.qadr] + kv * self.d.qvel[self.dof] / kp, rw.ASK * self.limit / kp
        return np.clip(target, near - most, near + most)


def fit(w: Robot, person: Mapping[str, Any], leans: list[tuple[list[int], list[int]]], at: Mapping[str, float], balance: bool,
        start: np.ndarray | None = None, inside: float = INSIDE_M, rounds: int = 80) -> np.ndarray:
    """The robot's qpos nearest to the person's pose, by damped Gauss-Newton steps inside the joint ranges."""
    mj, m, d = w.mj, w.m, w.d
    nv, yaw = m.nv, math.radians(at.get("yaw_deg", 0.0))
    face = np.array([[math.cos(yaw), -math.sin(yaw), 0], [math.sin(yaw), math.cos(yaw), 0], [0, 0, 1.0]])
    use = np.concatenate([np.arange(w.freed, w.freed + 6), w.dof])
    if start is None:
        mj.mj_resetData(m, d)
        d.qpos[w.qadr] = w.home
        d.qpos[w.free:w.free + 3] = [at.get("x", 0.0), at.get("y", 0.0), rw.HEIGHT]
        quat = np.zeros(4)
        mj.mju_mat2Quat(quat, (face @ person["pelvis"]).ravel())
        d.qpos[w.free + 3:w.free + 7] = quat
    else:
        d.qpos[:] = start
    pelvis, torso = w.root, w.torso
    jp, jr, jq = np.zeros((3, nv)), np.zeros((3, nv)), np.zeros((3, nv))
    stands = [w.feet[("left", "right").index(s)] for s in person["down"]]
    w.down = [("left", "right").index(s) for s in person["down"]]

    def rows() -> tuple[np.ndarray, np.ndarray]:
        r, j = [], []

        def add(miss: np.ndarray, jac: np.ndarray, weight: float) -> None:
            r.append(np.atleast_1d(miss) * weight)
            j.append(np.atleast_2d(jac)[:, use] * weight)
        for name, a, b, _, _ in LIMBS:
            a, b = w._body(a), w._body(b)
            mj.mj_jacBody(m, d, jp, None, a)
            mj.mj_jacBody(m, d, jq, None, b)
            v = d.xpos[b] - d.xpos[a]
            long, u = float(np.linalg.norm(v)), _unit(v)
            add(face @ person["limbs"][name] - u, (np.eye(3) - np.outer(u, u)) @ (jq - jp) / long, 1.0)
        for b, goal, weight in ((torso, person["chest"], 0.6), (pelvis, person["pelvis"], 0.2)):
            mj.mj_jacBody(m, d, None, jr, b)
            add(_turned(d.xmat[b].reshape(3, 3), face @ goal), jr, weight)
        for k, foot in enumerate(w.feet):
            side, turn = ("left", "right")[k], d.xmat[foot].reshape(3, 3)
            mj.mj_jacBody(m, d, None, jr, foot)
            toes = person["toes"][side]
            if foot in stands:                                               # flat on the floor, turned as the person's foot was
                up = np.cross(turn[:, 2], [0, 0, 1.0])
                add(up[:2], jr[:2], 40.0)
                if toes is not None:
                    flat = _unit((face @ toes) * [1, 1, 0])
                    add(float(np.cross(_unit(turn[:, 0] * [1, 1, 0]), flat)[2]), jr[2], 0.3)
                mj.mj_jacBody(m, d, jp, None, foot)
                add(-min(w.sole_points(k)[:, 2]), jp[2], 30.0)
            elif toes is not None:
                add(np.cross(turn[:, 0], face @ toes), jr, 0.3)
        if balance and stands:
            mj.mj_jacSubtreeCom(m, d, jp, w.root)
            add(outside(d.subtree_com[w.root][:2], hull(np.concatenate([w.sole_points(f)[:, :2] for f in w.down])), inside), jp[:2] - _feet_jac(w, stands, jq), 40.0)
        for mine, theirs in leans:
            gap, a, b = _gap(w, mine, theirs)
            way = _unit(b - a) * (1 if gap > 0 else -1)
            mj.mj_jac(m, d, jp, None, a, int(m.geom_bodyid[mine[0]]))
            add(gap + 0.0005, way @ jp, 30.0)
        for i in range(d.ncon):                                              # nothing of the robot inside itself or the scene
            c = d.contact[i]
            a, b = int(m.geom_bodyid[c.geom1]), int(m.geom_bodyid[c.geom2])
            if c.dist > ROOM_M or not ({a, b} & w.own) or ({a, b} & set(w.feet) and w.floor in (c.geom1, c.geom2)) or _own_hand(w, a, b) or any(
                    c.geom1 in x + y and c.geom2 in x + y for x, y in leans):
                continue
            mj.mj_jac(m, d, jp, None, c.pos, a)
            mj.mj_jac(m, d, jq, None, c.pos, b)
            add(ROOM_M - c.dist, c.frame[:3] @ (jq - jp), 15.0)
        still = np.zeros((len(use), nv))
        still[np.arange(len(use)), use] = 1
        wrist = np.array(["wrist" in n for n in rw.JOINTS])
        add(np.where(wrist, -d.qpos[w.qadr], 0.0), still[6:], 0.1)
        return np.concatenate(r), np.concatenate(j)

    margin = m.geom_margin.copy()                                            # shapes are seen before they touch, so that room is kept
    m.geom_margin[[g for g in range(m.ngeom) if int(m.geom_bodyid[g]) in w.own]] = 2 * ROOM_M
    damp = 1e-3
    mj.mj_fwdPosition(m, d)
    miss, jac = rows()
    for _ in range(rounds):
        was = d.qpos.copy()
        q = d.qpos[w.qadr]
        free = np.ones(len(use), bool)                                       # a joint at its end stays there while the step pushes on
        for _ in range(4):
            a = jac[:, free]
            step = np.zeros(len(use))
            step[free] = np.linalg.solve(a.T @ a + damp * np.eye(a.shape[1]), a.T @ miss)
            stuck = ((q <= w.lo + 1e-6) & (step[6:] < 0)) | ((q >= w.hi - 1e-6) & (step[6:] > 0))
            if not (stuck & free[6:]).any():
                break
            free[6:] &= ~stuck
        step *= min(1.0, 0.3 / max(1e-9, float(np.abs(step).max())))
        full = np.zeros(nv)
        full[use] = step
        mj.mj_integratePos(m, d.qpos, full, 1.0)
        d.qpos[w.qadr] = np.clip(d.qpos[w.qadr], w.lo, w.hi)
        mj.mj_fwdPosition(m, d)
        new, more = rows()
        if new @ new < miss @ miss:
            small = (miss @ miss - new @ new) < 1e-7 * (miss @ miss)
            miss, jac, damp = new, more, max(1e-5, damp * 0.4)
            if small:
                break
        else:
            d.qpos[:] = was
            mj.mj_fwdPosition(m, d)
            miss, jac = rows()
            damp *= 6
            if damp > 1e4:
                break
    m.geom_margin[:] = margin
    return d.qpos.copy()


def _feet_jac(w: Robot, stands: list[int], jac: np.ndarray) -> np.ndarray:
    total = np.zeros((2, w.m.nv))
    for foot in stands:
        w.mj.mj_jacBody(w.m, w.d, jac, None, foot)
        total += jac[:2] / len(stands)
    return total


def _gap(w: Robot, mine: list[int], theirs: list[int]) -> tuple[float, np.ndarray, np.ndarray]:
    """The least distance between two groups of shapes (below zero: inside), and the two nearest points."""
    best, ends = math.inf, np.zeros(6)
    for g in mine:
        for h in theirs:
            line = np.zeros(6)
            far = w.mj.mj_geomDistance(w.m, w.d, g, h, 3.0, line)
            if far < best:
                best, ends = far, line
    return best, ends[:3], ends[3:]


def _own_hand(w: Robot, a: int, b: int) -> bool:
    return rw._hand_only([_name(w.mj, w.m, "BODY", a) or "", _name(w.mj, w.m, "BODY", b) or ""])


# -- can it be held -------------------------------------------------------------------------------------------------------

def carried(w: Robot, leans: list[tuple[list[int], list[int]]]) -> dict[str, Any]:
    """The contact forces that carry the weight with the least share of any motor's limit: a linear problem."""
    from scipy.optimize import linprog  # noqa: PLC0415
    mj, m, d = w.mj, w.m, w.d
    d.qvel[:] = 0
    mj.mj_forward(m, d)
    points = [(p, np.array([0, 0, 1.0]), w.feet[f], _mu(m, w.soles[f][0], w.floor)) for f in w.down for p in w.carriers(f)]
    for mine, theirs in leans:
        gap, a, b = _gap(w, mine, theirs)
        away = _unit(a - b) if gap > 1e-6 else -_unit(a - b)
        points.append(((a + b) / 2, away, int(m.geom_bodyid[mine[0]]), _mu(m, mine[0], theirs[0])))
    if not points:
        return {"ok": False, "why": "CANNOT_BALANCE: nothing carries the robot: no foot stands and it leans on nothing"}
    jac, sides = np.zeros((3, m.nv)), []
    for p, out, body, mu in points:
        mj.mj_jac(m, d, jac, None, p, body)
        one = _unit(np.cross(out, [1.0, 0, 0] if abs(out[0]) < 0.8 else [0, 1.0, 0]))
        two = np.cross(out, one)
        sides += [jac.T @ (out + GRIP * mu * (one * math.cos(t) + two * math.sin(t))) for t in np.arange(8) * math.pi / 4]
    push = np.array(sides).T
    need = d.qfrc_bias.copy()
    legs = push[w.dof]
    n = push.shape[1]
    got = linprog(np.r_[np.zeros(n), 1.0], A_ub=np.block([[-legs, -w.limit[:, None]], [legs, -w.limit[:, None]]]), b_ub=np.r_[-need[w.dof], need[w.dof]],
                  A_eq=np.c_[push[w.freed:w.freed + 6], np.zeros(6)], b_eq=need[w.freed:w.freed + 6], bounds=[(0, None)] * (n + 1), method="highs")
    if not got.success:
        off = outside(d.subtree_com[w.root][:2], w.under()) if w.down else np.zeros(2)
        far = float(np.linalg.norm(off))
        return {"ok": False, "outside_m": round(far, 4), "why": f"CANNOT_BALANCE: the centre of mass is {far * 100:.1f} cm outside what carries it"
                if far > 1e-4 else "CANNOT_BALANCE: no contact forces within the friction carry this pose"}
    torque = need[w.dof] - legs @ got.x[:n]
    share = np.abs(torque) / w.limit
    k = int(share.argmax())
    ok = bool(share[k] <= LOAD_MAX)
    return {"ok": ok, "torque": torque, "load": round(float(share[k]), 4), "joint": rw.JOINTS[k],
            "why": None if ok else f"TOO_WEAK: {rw.JOINTS[k]} would give {share[k]:.0%} of its {w.limit[k]:.0f} N m only to hold still; at most {LOAD_MAX:.0%} is allowed"}


def _mu(m: Any, a: int, b: int) -> float:
    if m.geom_priority[a] != m.geom_priority[b]:
        return float(m.geom_friction[a if m.geom_priority[a] > m.geom_priority[b] else b, 0])
    return float(max(m.geom_friction[a, 0], m.geom_friction[b, 0]))


def off_person(w: Robot, person: Mapping[str, Any], yaw: float) -> dict[str, float]:
    """Degrees between each limb and the person's, and of the chest."""
    c, s = math.cos(yaw), math.sin(yaw)
    face, out = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]]), {}
    for name, a, b, _, _ in LIMBS:
        u = _unit(w.d.xpos[w._body(b)] - w.d.xpos[w._body(a)])
        out[name] = round(math.degrees(math.acos(max(-1.0, min(1.0, float(u @ (face @ person["limbs"][name])))))), 1)
    out["chest"] = round(math.degrees(float(np.linalg.norm(_turned(w.d.xmat[w.torso].reshape(3, 3), face @ person["chest"])))), 1)
    return out


# -- the operation --------------------------------------------------------------------------------------------------------

def read_poses(doc: Mapping[str, Any]) -> dict[str, Any]:
    _only("pose", doc, "poses", "hold", "hold_s", "pushes", "survey", "off_max_deg", "inside_m")
    rows = doc.get("poses")
    if not isinstance(rows, list) or not 1 <= len(rows) <= POSES_MAX:
        raise Refusal(f"poses lists 1 to {POSES_MAX} rows: {{id?, clip or motion, at_s, feet?, lean?, at?}}")
    out = []
    for i, row in enumerate(rows):
        _only(f"poses[{i}]", row, "id", "clip", "motion", "at_s", "feet", "lean", "at")
        if ("clip" in row) == ("motion" in row):
            raise Refusal(f"poses[{i}] names either clip, one of the motion library, or motion, a .bvh or render.motion.v1 file you sent")
        feet = row.get("feet")
        if feet is not None and (not isinstance(feet, list) or any(f not in ("left", "right") for f in feet)):
            raise Refusal(f'poses[{i}].feet lists the feet that stand: "left", "right", or none for a robot that sits')
        leans = row.get("lean", [])
        if not isinstance(leans, list) or len(leans) > LEANS_MAX or any(not isinstance(x, dict) or set(x) != {"part", "on"} for x in leans):
            raise Refusal(f"poses[{i}].lean lists at most {LEANS_MAX} {{part, on}}: a body of the robot and the body of the scene it touches")
        at = row.get("at", {})
        _only(f"poses[{i}].at", at, "x", "y", "yaw_deg")
        out.append({"id": str(row.get("id", f"pose_{i}")), "clip": row.get("clip"), "motion": row.get("motion"), "at_s": float(row.get("at_s", 0.0)),
                    "feet": feet, "lean": leans, "at": {k: float(v) for k, v in at.items()}})
    if len({r["id"] for r in out}) != len(out):
        raise Refusal("two poses have one id")
    plan = rw.read_walk({"steps": 0, "stand_s": 1.0, "stop_s": max(0.5, float(doc.get("hold_s", 5.0)) - 1.0), "pushes": doc.get("pushes", []),
                         **({"survey": {"toward": EIGHT, **doc["survey"]}} if isinstance(doc.get("survey"), dict) else {})})
    return {"rows": out, "hold": bool(doc.get("hold", True)), "plan": plan, "off": float(doc.get("off_max_deg", LIMB_DEG)), "inside": float(doc.get("inside_m", INSIDE_M))}


def _fullness(m: Any, geom: int) -> float:
    """The share of its convex hull that a mesh fills; a mesh with holes in it counts as nothing."""
    from scipy.spatial import ConvexHull  # noqa: PLC0415
    k = int(m.geom_dataid[geom])
    v = m.mesh_vert[m.mesh_vertadr[k]:m.mesh_vertadr[k] + m.mesh_vertnum[k]].astype(float)
    f = m.mesh_face[m.mesh_faceadr[k]:m.mesh_faceadr[k] + m.mesh_facenum[k]]
    _, same = np.unique(np.round(v, 7), axis=0, return_inverse=True)
    edges = np.sort(same.reshape(-1)[f][:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), axis=1)
    if (np.unique(edges, axis=0, return_counts=True)[1] % 2).any():
        return 0.0
    return abs(float(np.einsum("ij,ij->i", v[f[:, 0]], np.cross(v[f[:, 1]], v[f[:, 2]])).sum())) / 6 / float(ConvexHull(v).volume)


def shapes(w: Robot, row: Mapping[str, Any]) -> list[tuple[list[int], list[int]]]:
    out = []
    for lean in row["lean"]:
        pair, bodies = [], {key: w._body(str(lean[key])) for key in ("part", "on")}
        for key, b in bodies.items():
            if (b in w.own) != (key == "part"):
                raise Refusal(f"lean.{key} {lean[key]!r} is {'no body of the robot' if key == 'part' else 'a body of the robot itself'}")
            g = [g for g in range(w.m.ngeom) if int(w.m.geom_bodyid[g]) == b and (w.m.geom_contype[g] or w.m.geom_conaffinity[g])]
            if not g:
                raise Refusal(f"lean.{key} {lean[key]!r} has no colliding shape: a scan goes through mesh.collision first, which cuts it into convex parts")
            for one in g if key == "on" else ():
                full = _fullness(w.m, one) if int(w.m.geom_type[one]) == int(w.mj.mjtGeom.mjGEOM_MESH) else 1.0
                if full < CONVEX:
                    raise Refusal(f"RAW_SCAN: a mesh of {lean[key]} fills {full:.0%} of its convex hull, and physics would touch the hull, not the mesh: "
                                  "call mesh.collision with it and put its out/hulls in the scene as that body's shapes")
            pair.append(g)
        out.append((pair[0], pair[1]))
    return out


def pose(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    _only("params", params, "model", "pose", "fps")
    try:
        import mujoco as mj  # noqa: PLC0415
    except ImportError:
        raise Absent("this interpreter has no mujoco") from None
    asked = read_poses(_load(params["pose"]))
    m, bare = rw.floored(mj, str(params["model"]))
    w = Robot(mj, m)
    clips: dict[str, Clip] = {}
    table, keep, fps = [], {}, float(params.get("fps", 50))
    for row in asked["rows"]:
        key = row["clip"] or row["motion"]
        if key not in clips:
            clips[key] = library_clip(key, os.environ.get("RENDER_MOTION_LIBRARY", LIBRARY)) if row["clip"] else read_clip(key)
        person = clips[key].person(row["at_s"])
        if row["feet"] is not None:
            person["down"] = row["feet"]
        leans, yaw = shapes(w, row), math.radians(row["at"].get("yaw_deg", 0.0))
        first = fit(w, person, leans, row["at"], balance=False)
        near = off_person(w, person, yaw)
        q = fit(w, person, leans, row["at"], balance=not leans, start=first, inside=asked["inside"]) if person["down"] else first
        off = off_person(w, person, yaw)
        moved = np.degrees(q[w.qadr] - first[w.qadr])
        ends = [j for j, v, lo, hi in zip(rw.JOINTS, q[w.qadr], w.lo, w.hi) if v < lo + 1e-3 or v > hi - 1e-3]
        can = carried(w, leans)
        torque = can.pop("torque", None)
        worst = max(off, key=off.get)
        out = {"id": row["id"], "from": key, "at_s": row["at_s"], "stands_on": person["down"], "leans_on": [x["on"] for x in row["lean"]],
               "off_person_deg": off, "worst": [worst, off[worst]], "off_before_balance_deg": near[max(near, key=near.get)],
               "moved_to_balance_deg": {j: round(float(v), 1) for j, v in zip(rw.JOINTS, moved) if abs(v) >= 2.0},
               "joints_at_their_end": ends, "can_hold": can, "joints": dict(zip(rw.JOINTS, np.round(q[w.qadr], 5).tolist()))}
        why = can["why"] or (f"NOT_THE_POSE: the nearest pose that balances here has the {worst.replace('_', ' ')} {off[worst]:.0f} degrees off the person's" if off[worst] > asked["off"] else None)
        if can["ok"] and asked["hold"]:
            w.pose = q[w.qadr] + torque / m.actuator_gainprm[w.act, 0]
            w.rest = None
            w.d.qpos[:], w.d.qvel[:] = q, 0
            mj.mj_forward(m, w.d)
            w.rest = w.offset() if w.down else None
            run = rw.go(w, q, asked["plan"], asked["plan"]["pushes"], fps)
            rows = run.pop("rows")
            allowed = {frozenset((_name(mj, m, "BODY", int(m.geom_bodyid[a[0]])), _name(mj, m, "BODY", int(m.geom_bodyid[b[0]])))) for a, b in leans}
            hits = [h for h in run["hits"] if not rw._hand_only(h["bodies"]) and frozenset(h["bodies"]) not in allowed]
            path = np.asarray(rows["qpos"])
            drift = float(np.linalg.norm(path[:, w.free:w.free + 3] - q[w.free:w.free + 3], axis=1).max())
            sag = np.degrees(np.abs(path[:, w.qadr] - q[w.qadr])).max(0)
            k = int(sag.argmax())
            holds = bool(run["fell"] is None and run["end_speed_m_s"] < 0.05 and (asked["plan"]["pushes"] or (drift < DRIFT_M and sag[k] < DRIFT_DEG)))
            out["held"] = {"holds": holds, "fell": run["fell"], "drift_m": round(drift, 4), "sag_deg": [rw.JOINTS[k], round(float(sag[k]), 2)], "slip_m": run["slip_m"],
                           "motor_peak": run["motor_peak"], "motor_joint": run["motor_joint"], "at_limit": run["at_limit"], "hits": hits, "seconds": run["seconds"]}
            if asked["plan"]["survey"] and holds:
                out["survey"] = rw.survey(w, q, asked["plan"], {"early": 1, "near": 0.03, "late_s": 0.0})
            if why is None:
                why = (f"FALLS: {run['fell']['why']}" if run["fell"] else f"DOES_NOT_STAY: the pelvis moves {drift * 100:.1f} cm and {rw.JOINTS[k]} {sag[k]:.1f} degrees"
                       if not holds else f"TOUCHES: {hits[0]['bodies'][0]} and {hits[0]['bodies'][1]}" if hits
                       else f"MOTOR_AT_LIMIT: {next(iter(run['at_limit']))}" if run["at_limit"] else None)
            keep[row["id"]] = {k_: np.asarray(v) for k_, v in rows.items()}
        else:
            keep[row["id"]] = {"t": np.zeros(1), "qpos": q[None], "qvel": np.zeros((1, m.nv)), "ctrl": np.zeros((1, m.nu)), "share": np.zeros((1, len(rw.JOINTS)))}
        table.append({**out, "ok": why is None, "why": why})
    long = max(len(v["t"]) for v in keep.values())
    pad = {k: np.stack([np.concatenate([v[k], np.repeat(v[k][-1:], long - len(v["t"]), 0)]) for v in keep.values()]) for k in ("qpos", "qvel", "ctrl", "share")}
    good = [r["id"] for r in table if r["ok"]]
    report = {"schema": "render.robot_pose.v1", "verdict": "pass" if len(good) == len(table) else "fail", "ok": good, "of": len(table),
              "asked": "fit, balance and motors, then simulated" if asked["hold"] else "fit, balance and motors only: nothing was simulated",
              "poses": table, "not_on_this_robot": list(NOT_THERE), "floor_added": bare,
              "note": "this stand never takes a step: a push a person would answer with a step fells it"}
    OUT.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(OUT / "rows.npz", row_id=np.array(list(keep)), t=max((v["t"] for v in keep.values()), key=len), qpos=pad["qpos"], qvel=pad["qvel"],
                        ctrl=pad["ctrl"], motor_share=pad["share"])
    (OUT / "pose.json").write_text(json.dumps(report, indent=1) + "\n")
    return {"verdict": report["verdict"], "ok": len(good), "of": len(table)}
