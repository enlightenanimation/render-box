"""``robot.place`` and ``robot.move``: a real robot does the work in a composed scene. MuJoCo C and NumPy.

``place`` puts a robot (``robot.fetch``'s folder) into a scene (``physics.compose``'s), and chooses where its base
stands by a reach check: every candidate base pose must bring the hand to every target with no contact, inside the
joint ranges, and with static motor load to spare. It writes one scene with every mesh beside it.

``move`` drives that arm through steps. Each step is planned from the state the last one really ended in: inverse
kinematics by damped least squares, a straight joint-space or tool-space line, or RRT-Connect round what is in the way,
with the model's own shapes as obstacles and a carried object planned as part of the hand. The step is then simulated on the
robot's own actuators. The report keeps what was planned apart from what happened: touches nobody allowed, the motor
load as a share of each limit, the force each finger pressed with, how far a carried object slipped and how deep the
fingers sank into it, and how far the hand was from its target. ``grasp`` and ``put`` steps are written by ``robot_grasp``.

A tool frame: ``site`` (or ``body`` with ``pos``), ``point`` the axis of that frame the hand points along, ``close`` the
axis its fingers close along. A target gives the world directions for both."""
from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Mapping, Sequence

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import robot_grasp  # noqa: E402
from robot_model import servo_seats  # noqa: E402

OUT = Path("out")
TARGETS_MAX, STEPS_MAX, CANDIDATES_MAX = 32, 64, 2_000
AXES = {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1), "-x": (-1, 0, 0), "-y": (0, -1, 0), "-z": (0, 0, -1)}
GRIP = "grip"


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The input gave no answer worth using."""


def _mj() -> Any:
    try:
        import mujoco  # noqa: PLC0415
    except ImportError:
        raise Absent("this interpreter has no mujoco") from None
    return mujoco


def _only(where: str, got: Mapping[str, Any], *known: str) -> None:
    unknown = sorted(set(got) - set(known))
    if unknown:
        raise Refusal(f"{where} has no {unknown[0]}; it takes {', '.join(known)}")


def _load(name: Any) -> dict[str, Any]:
    try:
        doc = json.loads(Path(str(name)).read_text())
    except (OSError, ValueError) as error:
        raise Refusal(f"{name} is not a readable JSON file: {error}") from None
    if not isinstance(doc, dict):
        raise Refusal(f"{name} holds one JSON object")
    return doc


def _vec(v: Any, n: int, where: str) -> np.ndarray:
    try:
        a = np.asarray(v, float)
    except (TypeError, ValueError):
        a = np.zeros(0)
    if a.shape != (n,) or not np.isfinite(a).all():
        raise Refusal(f"{where} is {n} numbers")
    return a


def frame(point: Sequence[float], across: Sequence[float], tool_point: str, tool_close: str, where: str) -> np.ndarray:
    """The rotation that turns the tool's own axes so that it points along ``point`` and its fingers close along
    ``across`` (made square to ``point``)."""
    p, a = np.asarray(point, float), np.asarray(across, float)
    if np.linalg.norm(p) < 1e-9:
        raise Refusal(f"{where}: point is a direction, not zero")
    p = p / np.linalg.norm(p)
    a = a - p * float(a @ p)
    if np.linalg.norm(a) < 1e-6:
        raise Refusal(f"{where}: across is the direction the fingers close along, so it cannot run along point")
    a = a / np.linalg.norm(a)
    tp, tc = np.asarray(AXES[tool_point], float), np.asarray(AXES[tool_close], float)
    if abs(float(tp @ tc)) > 1e-9:
        raise Refusal("tool.point and tool.close are two different axes")
    return np.column_stack([p, a, np.cross(p, a)]) @ np.column_stack([tp, tc, np.cross(tp, tc)]).T


def _quat(mj: Any, mat: np.ndarray) -> np.ndarray:
    q = np.zeros(4)
    mj.mju_mat2Quat(q, mat.ravel())
    return q


# -- one robot in one scene ---------------------------------------------------------------------------------------------

def spec_with_files(mj: Any, path: str, stem: str) -> tuple[Any, dict[str, bytes]]:
    """A model's spec whose meshes, textures and height fields are named ``<stem>_<file>`` and held as bytes."""
    try:
        spec = mj.MjSpec.from_file(str(path))
    except Exception as error:  # noqa: BLE001 - MuJoCo's parser line is the message
        raise Failure(f"MODEL_DOES_NOT_COMPILE: {path}: {str(error)[:300]}") from None
    held: dict[str, bytes] = {}
    here = Path(path).parent
    for things, folder in ((spec.meshes, spec.meshdir), (spec.hfields, spec.meshdir), (spec.textures, spec.texturedir)):
        for thing in things:
            if not thing.file:
                continue
            source = here / (folder or "") / thing.file
            if not source.is_file():
                raise Failure(f"MODEL_DOES_NOT_COMPILE: {path} names {thing.file}, which was not sent: every file "
                              "robot.fetch wrote goes in as an input, in its folders")
            if not thing.name:
                thing.name = Path(thing.file).stem
            name = f"{stem}_{Path(thing.file).name}"
            held[name] = source.read_bytes()
            thing.file = name
    spec.meshdir = spec.texturedir = ""
    return spec, held


def _nameless(body: str | None, k: int) -> str | None:
    """What a joint without a name is called, so that a keyframe's pose of it is carried into the joined scene."""
    return f"{body}_joint{k}" if body else None


def home_of(mj: Any, spec: Any, path: str) -> dict[str, list[float]]:
    """The model's first keyframe by joint and by actuator name; the reference pose where it has none."""
    m = mj.MjModel.from_xml_path(str(path))
    d = mj.MjData(m)
    if m.nkey:
        mj.mj_resetDataKeyframe(m, d, 0)
    joints = {}
    for j in range(m.njnt):
        name = mj.mj_id2name(m, mj.mjtObj.mjOBJ_JOINT, j) or _nameless(mj.mj_id2name(m, mj.mjtObj.mjOBJ_BODY, int(m.jnt_bodyid[j])), j - int(m.body_jntadr[int(m.jnt_bodyid[j])]))
        if name:
            joints[name] = d.qpos[_span(mj, m, j)].tolist()
    for name, value in servo_seats(mj, m, d).items():
        joints[name] = [value]
    ctrl = {mj.mj_id2name(m, mj.mjtObj.mjOBJ_ACTUATOR, a) or str(a): [float(d.ctrl[a])] for a in range(m.nu)}
    return {"joints": joints, "ctrl": ctrl, "keyed": bool(m.nkey)}


def _span(mj: Any, m: Any, j: int) -> slice:
    at = int(m.jnt_qposadr[j])
    return slice(at, at + {int(mj.mjtJoint.mjJNT_FREE): 7, int(mj.mjtJoint.mjJNT_BALL): 4}.get(int(m.jnt_type[j]), 1))


def write_scene(mj: Any, spec: Any, held: Mapping[str, bytes], name: str) -> Any:
    """Compiles the spec, then writes ``out/<name>`` with its files under ``out/assets/`` and compiles what was written:
    the model the next call reads is the one checked here."""
    spec.assets = dict(held)
    try:
        spec.compile()
        text = spec.to_xml()
    except Exception as error:  # noqa: BLE001
        raise Failure(f"SCENE_DOES_NOT_COMPILE: {str(error)[:400]}") from None
    text = text.replace('<compiler ', '<compiler meshdir="assets" texturedir="assets" ', 1) if "meshdir=" not in text else text
    (OUT / "assets").mkdir(parents=True, exist_ok=True)
    for file, data in held.items():
        (OUT / "assets" / file).write_bytes(data)
    (OUT / name).write_text(text)
    try:
        return mj.MjModel.from_xml_path(str(OUT / name))
    except Exception as error:  # noqa: BLE001
        raise Failure(f"SCENE_DOES_NOT_COMPILE as written: {str(error)[:400]}") from None


# -- the arm ------------------------------------------------------------------------------------------------------------

class Arm:
    """The joints between the tool and the robot's base, their actuators, and the pose, contact and load of a state."""

    def __init__(self, mj: Any, m: Any, tool: Mapping[str, Any], clear: float = 0.0, whole: Sequence[str] = ()):
        self.mj, self.m, self.d = mj, m, mj.MjData(m)
        self.point, self.close = tool.get("point", "z"), tool.get("close", "y")
        self.site = mj.mj_name2id(m, mj.mjtObj.mjOBJ_SITE, tool["site"])
        if self.site < 0:
            raise Refusal(f"tool.site {tool['site']!r} is not a site of the model")
        moves = {}
        for a in range(m.nu):
            if int(m.actuator_trntype[a]) == int(mj.mjtTrn.mjTRN_JOINT):
                moves[int(m.actuator_trnid[a, 0])] = a
        body, chain = int(m.site_bodyid[self.site]), []
        while body:
            for j in range(int(m.body_jntadr[body]), int(m.body_jntadr[body]) + int(m.body_jntnum[body])) if m.body_jntnum[body] else ():
                if j in moves and int(m.jnt_type[j]) in (int(mj.mjtJoint.mjJNT_HINGE), int(mj.mjtJoint.mjJNT_SLIDE)):
                    chain.append(j)
            body = int(m.body_parentid[body])
        self.joints = [j for j in reversed(chain) if not whole or _name(mj, m, "JOINT", j) in whole]
        if not self.joints:
            raise Refusal(f"no actuated joint moves site {tool['site']!r}")
        self.names = [_name(mj, m, "JOINT", j) for j in self.joints]
        self.qadr = np.array([int(m.jnt_qposadr[j]) for j in self.joints])
        self.dof = np.array([int(m.jnt_dofadr[j]) for j in self.joints])
        self.act = np.array([moves[j] for j in self.joints])
        limited = np.array([bool(m.jnt_limited[j]) for j in self.joints])
        self.lo = np.where(limited, [m.jnt_range[j, 0] for j in self.joints], -2 * math.pi)
        self.hi = np.where(limited, [m.jnt_range[j, 1] for j in self.joints], 2 * math.pi)
        self.limit = np.array([_limit(m, a) for a in self.act])
        self.root = int(m.body_rootid[int(m.site_bodyid[self.site])])
        self.own = {b for b in range(1, m.nbody) if int(m.body_rootid[b]) == self.root}
        self.carry: tuple[int, np.ndarray, np.ndarray] | None = None      # free body, place in the tool, turn in the tool
        #: What may be carried, with its shapes' own margin: while it is, the clearance is kept round it as round the arm.
        self.loose = {int(m.geom_bodyid[g]): float(m.geom_margin[g]) for g in range(m.ngeom) if int(m.geom_bodyid[g]) not in self.own
                      and _free_base(mj, m, int(m.body_rootid[int(m.geom_bodyid[g])])) is not None}
        self.set_clear(clear)

    def set_clear(self, clear: float) -> None:
        self.clear = clear
        kin = int(self.m.body_rootid[self.carry[0]]) if self.carry else -1
        for g in range(self.m.ngeom):
            b = int(self.m.geom_bodyid[g])
            if b in self.own or b in self.loose:
                self.m.geom_margin[g] = clear if b in self.own or int(self.m.body_rootid[b]) == kin else self.loose[b]

    def hold(self, body: int | None) -> None:
        """Carry ``body`` (or nothing) from where it is now, as part of the hand, with the same clearance round it."""
        self.carry = None
        if body is not None:
            r = self.d.site_xmat[self.site].reshape(3, 3)
            self.carry = (body, r.T @ (self.d.xpos[body] - self.d.site_xpos[self.site]), r.T @ self.d.xmat[body].reshape(3, 3))
        self.set_clear(self.clear)

    def pose(self, q: np.ndarray, contacts: bool = True) -> None:
        self.d.qpos[self.qadr] = q
        self.mj.mj_kinematics(self.m, self.d)
        if self.carry is not None:
            body, at, turn = self.carry
            r = self.d.site_xmat[self.site].reshape(3, 3)
            adr = int(self.m.jnt_qposadr[int(self.m.body_jntadr[body])])
            self.d.qpos[adr:adr + 3] = self.d.site_xpos[self.site] + r @ at
            self.d.qpos[adr + 3:adr + 7] = _quat(self.mj, r @ turn)
            self.mj.mj_kinematics(self.m, self.d)
        self.mj.mj_comPos(self.m, self.d)
        if contacts:
            self.mj.mj_collision(self.m, self.d)

    def met(self, allow: set[frozenset]) -> tuple[float, tuple[str, str] | None]:
        """The least distance (never above ``clear``) between the robot or what it carries and anything not allowed."""
        least, who = self.clear, None
        mine = self.own | ({self.carry[0]} if self.carry else set())
        for i in range(self.d.ncon):
            c = self.d.contact[i]
            a, b = int(self.m.geom_bodyid[c.geom1]), int(self.m.geom_bodyid[c.geom2])
            if (a not in mine and b not in mine) or float(c.dist) >= least:
                continue
            if self.carry and {a, b} <= mine and self.carry[0] in (a, b):
                continue                                                      # the hand and what it holds
            # its own links may pass close, and a pair that may touch may not pass through: a mug wider than the hand shows here
            floor = -0.002 if (a in self.own and b in self.own) or frozenset((a, b)) in allow else least
            if float(c.dist) < floor:
                least, who = float(c.dist), (_name(self.mj, self.m, "BODY", a), _name(self.mj, self.m, "BODY", b))
        return least, who

    def apart(self, pairs: set[frozenset]) -> float:
        """The least distance between these pairs of bodies, as far as the clearance sees."""
        return min((float(c.dist) for c in (self.d.contact[i] for i in range(self.d.ncon))
                    if frozenset((int(self.m.geom_bodyid[c.geom1]), int(self.m.geom_bodyid[c.geom2]))) in pairs), default=math.inf)

    def error(self, pos: np.ndarray, rot: np.ndarray | None) -> np.ndarray:
        """How far the tool is from ``pos`` and from ``rot``: a whole orientation (3 x 3), a direction to point along with
        the turn about it left free (3), or None."""
        e = np.zeros(6)
        e[:3] = pos - self.d.site_xpos[self.site]
        if rot is None:
            return e[:3]
        now = self.d.site_xmat[self.site].reshape(3, 3)
        if rot.ndim == 2:
            self.mj.mju_quat2Vel(e[3:], _quat(self.mj, rot @ now.T), 1.0)
            return e
        along = now @ np.asarray(AXES[self.point], float)
        turn, cos = np.cross(along, rot), float(along @ rot)
        size = float(np.linalg.norm(turn))
        if size < 1e-9 and cos < 0:                                           # straight back: any square axis will do
            turn = np.cross(along, [1.0, 0, 0] if abs(along[0]) < 0.9 else [0, 1.0, 0])
            size = float(np.linalg.norm(turn))
            cos = -1.0
            e[3:] = turn / size * math.pi
        elif size >= 1e-9:
            e[3:] = turn / size * math.atan2(size, cos)
        return e

    def jac(self) -> np.ndarray:
        jp, jr = np.zeros((3, self.m.nv)), np.zeros((3, self.m.nv))
        self.mj.mj_jacSite(self.m, self.d, jp, jr, self.site)
        return np.vstack([jp, jr])[:, self.dof]

    def ik(self, pos: np.ndarray, rot: np.ndarray | None, start: np.ndarray, rounds: int = 120) -> np.ndarray | None:
        """Damped least squares from ``start``, kept inside the ranges; None past 1 mm or 0.5 degrees."""
        q = np.clip(start, self.lo, self.hi)
        for _ in range(rounds):
            self.pose(q, contacts=False)
            e = self.error(pos, rot)
            if np.linalg.norm(e[:3]) < 2e-4 and (rot is None or np.linalg.norm(e[3:]) < 2e-3):
                return q
            e[:3] = _short(e[:3], 0.15)
            if rot is not None:
                e[3:] = _short(e[3:], 0.5)
            j = self.jac()[: len(e)]
            if rot is not None and rot.ndim == 1:
                j[3:] -= np.outer(rot, rot @ j[3:])                           # the turn about the pointing direction is free
            free = ~(((q <= self.lo + 1e-9) & (j.T @ e < 0)) | ((q >= self.hi - 1e-9) & (j.T @ e > 0)))
            j = j * free
            dq = j.T @ np.linalg.solve(j @ j.T + 1e-5 * np.eye(len(e)), e)
            q = np.clip(q + _short(dq, 0.6), self.lo, self.hi)
        self.pose(q, contacts=False)
        e = self.error(pos, rot)
        return q if np.linalg.norm(e[:3]) < 1e-3 and (rot is None or np.linalg.norm(e[3:]) < 8.7e-3) else None

    def asks(self, q: np.ndarray, qd: np.ndarray, dt: float) -> float:
        """The most any motor must give along a timed path, as a share of its limit, with what is carried."""
        m, d, mj, most = self.m, self.d, self.mj, 0.0
        if len(q) < 3:
            return 0.0
        qdd = np.gradient(qd, dt, axis=0)
        kilo = float(m.body_subtreemass[self.carry[0]]) if self.carry else 0.0
        gear, out = np.abs(m.actuator_gear[self.act, 0]), np.zeros(m.nv)
        busy = np.unique(np.concatenate([np.linspace(0, len(q) - 1, 40).astype(int), np.abs(qdd).argmax(axis=0), np.abs(qd).argmax(axis=0)]))
        for i in busy:
            self.pose(q[i], contacts=False)
            d.qvel[:], d.qacc[:] = 0, 0
            d.qvel[self.dof], d.qacc[self.dof] = qd[i], qdd[i]
            mj.mj_fwdPosition(m, d)
            mj.mj_fwdVelocity(m, d)
            mj.mj_rne(m, d, 1, out)
            turn = out[self.dof] + m.dof_armature[self.dof] * qdd[i] - d.qfrc_passive[self.dof]
            if kilo:
                jac = self.jac()[:3]
                turn = turn + jac.T @ (kilo * (jac @ qdd[i] + [0, 0, 9.81]))
            most = max(most, float((np.abs(turn) / (self.limit * np.where(gear > 0, gear, 1))).max()))
        d.qvel[:], d.qacc[:] = 0, 0
        return most

    def static_load(self, payload: float) -> np.ndarray:
        """Each arm motor's load at rest in the pose, as a share of its limit, with ``payload`` kg at the tool."""
        d = self.d
        qvel, qacc = d.qvel.copy(), d.qacc.copy()
        d.qvel[:] = 0
        self.mj.mj_fwdPosition(self.m, d)
        self.mj.mj_fwdVelocity(self.m, d)
        load = d.qfrc_bias[self.dof] - d.qfrc_gravcomp[self.dof] + self.jac()[2] * payload * 9.81
        d.qvel[:], d.qacc[:] = qvel, qacc
        gear = np.abs(self.m.actuator_gear[self.act, 0])
        return np.abs(load) / (self.limit * np.where(gear > 0, gear, 1))


def _name(mj: Any, m: Any, kind: str, i: int) -> str:
    return mj.mj_id2name(m, getattr(mj.mjtObj, f"mjOBJ_{kind}"), i) or ("world" if kind == "BODY" and not i else f"{kind.lower()}_{i}")


def _short(v: np.ndarray, most: float) -> np.ndarray:
    n = float(np.linalg.norm(v))
    return v if n <= most else v * (most / n)


def _limit(m: Any, a: int) -> float:
    """The most an actuator can push, in its own units: its force range, else its joint's, else a motor's control range."""
    if m.actuator_forcelimited[a]:
        return float(np.abs(m.actuator_forcerange[a]).max())
    j = int(m.actuator_trnid[a, 0])
    if int(m.actuator_trntype[a]) == 0 and m.jnt_actfrclimited[j]:
        return float(np.abs(m.jnt_actfrcrange[j]).max())
    if m.actuator_ctrllimited[a] and not np.any(m.actuator_biasprm[a, :3]):
        return float(np.abs(m.actuator_ctrlrange[a]).max() * abs(m.actuator_gainprm[a, 0]))
    return math.inf


def _allow(mj: Any, m: Any, pairs: Any, where: str) -> set[frozenset]:
    """Pairs of bodies that may touch. A name stands for the body and every part joined on it."""
    def family(name: Any) -> list[int]:
        b = 0 if name == "world" else mj.mj_name2id(m, mj.mjtObj.mjOBJ_BODY, str(name))
        if b < 0:
            raise Refusal(f"{where} names {name!r}, which is no body of the scene")
        found = [b]
        for i in range(b + 1, m.nbody):
            if b and int(m.body_parentid[i]) in found:
                found.append(i)
        return found
    out: set[frozenset] = set()
    if not isinstance(pairs, list):
        raise Refusal(f"{where} is a list of pairs of body names")
    for pair in pairs:
        if not isinstance(pair, list) or len(pair) != 2:
            raise Refusal(f"{where} is a list of pairs of body names, like [[\"mug\", \"hand\"]]")
        out |= {frozenset((a, b)) for a in family(pair[0]) for b in family(pair[1])}
    return out


def _tool(tool: Any) -> dict[str, Any]:
    if not isinstance(tool, dict):
        raise Refusal('tool is {"site"} or {"body", "pos"}, with point (z) and close (y), the hand\'s own axes')
    _only("tool", tool, "site", "body", "pos", "point", "close")
    for k, v in (("point", tool.get("point", "z")), ("close", tool.get("close", "y"))):
        if v not in AXES:
            raise Refusal(f"tool.{k} is one of {', '.join(AXES)}")
    if ("site" in tool) == ("body" in tool):
        raise Refusal("tool names a site of the robot, or a body and pos, a point in that body")
    return dict(tool)


# -- robot.place --------------------------------------------------------------------------------------------------------

def place(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    _only("params", params, "scene", "robot", "place", "hand", "seed")
    mj = _mj()
    doc = _load(params["place"])
    _only(str(params["place"]), doc, "tool", "targets", "base", "payload_kg", "clear_m", "load_max", "grip", "mount", "touch", "home", "scene_joints", "name")
    tool = _tool(doc.get("tool"))
    targets = doc.get("targets")
    if not isinstance(targets, list) or not 1 <= len(targets) <= TARGETS_MAX:
        raise Refusal(f"targets is a list of 1 to {TARGETS_MAX} places the hand must reach")
    base = doc.get("base") or {}
    _only("base", base, "x", "y", "z", "yaw_deg", "pedestal")
    grid = {}
    for k in ("x", "y", "z", "yaw_deg"):
        v = base.get(k, 0.0)
        v = v if isinstance(v, list) else [v]
        if not v or not all(isinstance(n, (int, float)) and math.isfinite(n) for n in v):
            raise Refusal(f"base.{k} is a number, or a list of the numbers to try")
        grid[k] = v
    tries = [(x, y, z, math.radians(w)) for z in grid["z"] for x in grid["x"] for y in grid["y"] for w in grid["yaw_deg"]]
    if len(tries) > CANDIDATES_MAX:
        raise Refusal(f"base names {len(tries)} poses to try; at most {CANDIDATES_MAX}")

    # the robot, its hand and its tool frame; a named robot's parts are all called <name>/..., so a scene can take two
    pre = str(doc.get("name", ""))
    if pre and not (len(pre) <= 32 and pre.replace("_", "").isalnum()):
        raise Refusal("name is at most 32 letters, digits and underscores; it goes before each of the robot's own names")
    stem, pre = (f"{pre}_", f"{pre}/") if pre else ("", "")
    robot, held = spec_with_files(mj, str(params["robot"]), f"{stem}robot")
    home = home_of(mj, robot, str(params["robot"]))
    _drop_keys(robot)
    if "hand" in params:
        hand, more = spec_with_files(mj, str(params["hand"]), f"{stem}hand")
        hand_home = home_of(mj, hand, str(params["hand"]))
        _drop_keys(hand)
        mount = str(doc.get("mount", "attachment_site"))
        site = robot.site(mount)
        if site is None:
            raise Refusal(f"mount {mount!r} is no site of the robot: name the site its hand is bolted to")
        robot.attach(hand, prefix="hand/", site=site)
        held.update(more)
        home["joints"].update({f"hand/{k}": v for k, v in hand_home["joints"].items()})
        home["ctrl"].update({f"hand/{k}": v for k, v in hand_home["ctrl"].items()})
    for name, value in (doc.get("home") or {}).items():
        home["joints"][name] = [float(value)]
        for act in robot.actuators:
            if act.target == name:
                home["ctrl"][act.name] = [float(value)]
    if "site" in tool:
        grip_site = robot.site(tool["site"])
        if grip_site is None:
            raise Refusal(f"tool.site {tool['site']!r} is no site of the robot; it has {', '.join(s.name for s in robot.sites if s.name)[:300]}")
        at, turn, on = list(grip_site.pos), list(grip_site.quat), grip_site.parent
    else:
        on = robot.body(tool["body"])
        if on is None:
            raise Refusal(f"tool.body {tool['body']!r} is no body of the robot")
        at, turn = _vec(tool.get("pos", [0, 0, 0]), 3, "tool.pos").tolist(), [1.0, 0.0, 0.0, 0.0]
    on.add_site(name=GRIP, pos=at, quat=turn, size=[0.004] * 3, group=5)
    if doc.get("grip") is not None:
        _set_grip(mj, robot, doc["grip"])
    firm = doc.get("grip") is not None and doc["grip"].get("contacts", "firm") == "firm"
    if firm:
        _firm(on.find_all("geom"))

    scene, scene_held = spec_with_files(mj, str(params["scene"]), "scene")
    scene_home = home_of(mj, scene, str(params["scene"]))
    _drop_keys(scene)
    taken = {j.name for j in scene.joints if j.name}
    for b in scene.bodies:
        for k, j in enumerate(b.joints):
            given = None if j.name else _nameless(b.name, k)
            if given in taken:
                raise Refusal(f"the scene's joint {given!r} has the name this operation gives the unnamed joint of body {b.name!r}: "
                              "name that joint yourself, or rename the other")
            j.name = j.name or given or ""
    held.update(scene_held)
    if pre and any(b.name.startswith(pre) for b in scene.bodies):
        raise Refusal(f"the scene already has a robot called {pre[:-1]}: give this one another name")
    roots = [pre + b.name for b in robot.worldbody.bodies]
    home = {k: {pre + n: v for n, v in home[k].items()} for k in ("joints", "ctrl")}
    grip, stand_name = pre + GRIP, pre + "pedestal"
    if len(roots) != 1:
        raise Refusal(f"the robot has {len(roots)} root bodies; one base is placed")
    root_pos, root_quat = np.array(robot.worldbody.bodies[0].pos, float), np.array(robot.worldbody.bodies[0].quat, float)
    fine = robot.option.integrator, max(10.0, float(robot.option.impratio))
    try:
        scene.attach(robot, prefix=pre, frame=scene.worldbody.add_frame())
    except Exception as error:  # noqa: BLE001 - MuJoCo names the clash
        raise Failure(f"SCENE_DOES_NOT_COMPILE: the robot and the scene could not be joined: {str(error)[:300]}") from None
    floats = any(int(j.type) == int(mj.mjtJoint.mjJNT_FREE) for j in robot.worldbody.bodies[0].joints)
    pedestal = bool(base.get("pedestal", not floats)) and max(grid["z"]) > 0.02
    if pedestal:
        stand = scene.worldbody.add_body(name=stand_name, pos=[0, 0, 0])
        stand.add_geom(name=stand_name, type=mj.mjtGeom.mjGEOM_BOX, size=[0.1, 0.1, 0.1], rgba=[0.35, 0.35, 0.38, 1])
        for part in [robot.worldbody.bodies[0], *robot.worldbody.bodies[0].bodies]:       # the base and the links bolted on it stand there
            scene.add_exclude(bodyname1=stand_name, bodyname2=part.name if part.name.startswith(pre) else pre + part.name)
    if firm:
        for b in scene.worldbody.bodies:
            if any(int(j.type) == int(mj.mjtJoint.mjJNT_FREE) for j in b.joints):
                _firm(b.find_all("geom"))
        scene.option.noslip_iterations = max(3, int(scene.option.noslip_iterations))
    # a hand on fine contact settings needs them scene-wide
    scene.option.integrator, scene.option.impratio = fine
    scene.option.cone = mj.mjtCone.mjCONE_ELLIPTIC
    scene.option.timestep = min(float(scene.option.timestep), 0.002)
    scene.assets = dict(held)
    try:
        m = scene.compile()
    except Exception as error:  # noqa: BLE001
        raise Failure(f"SCENE_DOES_NOT_COMPILE: {str(error)[:400]}") from None

    clear = float(doc.get("clear_m", 0.01))
    arm = Arm(mj, m, {"site": grip, "point": tool.get("point", "z"), "close": tool.get("close", "y")}, clear)
    joints0, ctrl0 = {**scene_home["joints"], **home["joints"]}, {**scene_home["ctrl"], **home["ctrl"]}
    _seat(mj, m, arm.d, joints0)
    during = doc.get("scene_joints") or {}                                    # a door that will stand open while the hand reaches
    for name, value in during.items():
        if name not in scene_home["joints"] or len(scene_home["joints"][name]) != 1:
            raise Refusal(f"scene_joints names {name!r}, which is no hinge or slide of the scene")
        during = {**during, name: [float(value)]}
    _seat(mj, m, arm.d, during)
    root = mj.mj_name2id(m, mj.mjtObj.mjOBJ_BODY, roots[0])
    stand_id = mj.mj_name2id(m, mj.mjtObj.mjOBJ_GEOM, stand_name) if pedestal else -1
    allow = _allow(mj, m, doc.get("touch", []), "touch")
    allow |= {frozenset((root, 0))}
    want = [_target(mj, m, arm, t, i) for i, t in enumerate(targets)]
    payload, most = float(doc.get("payload_kg", 0.0)), float(doc.get("load_max", 0.8))
    rng = np.random.default_rng(int(params.get("seed", 0)))
    q_home = arm.d.qpos[arm.qadr].copy()
    seeds = [q_home] + [arm.lo + rng.random(len(arm.lo)) * (arm.hi - arm.lo) for _ in range(11)]
    seeds = [q if i == 0 or i % 3 == 0 else 0.5 * (q + np.clip(q_home, arm.lo, arm.hi)) for i, q in enumerate(seeds)]
    free = _free_base(mj, m, root)
    home_free = None if free is None else arm.d.qpos[free:free + 7].copy()
    rows = []
    for x, y, z, yaw in tries:
        turn = np.array([math.cos(yaw / 2), 0, 0, math.sin(yaw / 2)])
        out, pos = np.zeros(4), np.zeros(3)
        mj.mju_mulQuat(out, turn, root_quat)
        mj.mju_rotVecQuat(pos, root_pos, turn)
        m.body_pos[root], m.body_quat[root] = pos + [x, y, z], out
        if stand_id >= 0:
            m.geom_size[stand_id] = [0.1, 0.1, max(z / 2, 1e-3)]
            m.geom_pos[stand_id] = [x, y, z / 2]
            m.geom_aabb[stand_id, 3:] = m.geom_size[stand_id]
            m.geom_rbound[stand_id] = float(np.linalg.norm(m.geom_size[stand_id]))
        _stand_at(mj, arm.d.qpos, free, home_free, turn, (x, y, z))
        turned = [{**t, "rot": _other_way(t["rot"], arm.point)} for t in want]
        ways = [want, turned] if any(t["rot"] is not None for t in turned) else [want]
        rows.append(max((_try_base(arm, (x, y, z, yaw), w, allow, seeds, q_home, payload, most) for w in ways),
                        key=lambda r: (r["reached"], r["margin"])))
    rows.sort(key=lambda r: (-r["reached"], -r["margin"]))
    best = rows[0]
    report = {"schema": "render.robot_place.v1", "verdict": "pass" if best["reached"] == len(want) and best["home_clear"] else "fail",
              "base": {k: best[k] for k in ("x", "y", "z", "yaw_deg")}, "targets": best["targets"], "margin": best["margin"],
              "joints": arm.names, "motor_limits": [None if math.isinf(v) else v for v in arm.limit.tolist()],
              "tried": len(rows), "fit": sum(r["reached"] == len(want) for r in rows), "clear_m": clear, "load_max": most,
              "payload_kg": payload, "candidates": [{k: v for k, v in r.items() if k != "targets"} for r in rows[:200]],
              "next": "robot.move drives out/scene.xml (send out/assets/ beside it)"}
    if best["reached"] < len(want):
        lost = [t["name"] for t in best["targets"] if not t["ok"]]
        report["why"] = f"the best of {len(rows)} base poses reaches {best['reached']} of {len(want)}; it misses {', '.join(lost)}"

    # write the scene with the base where the check put it, resting at home
    x, y, z, yaw = best["x"], best["y"], best["z"], math.radians(best["yaw_deg"])
    body = scene.body(roots[0])
    turn = np.array([math.cos(yaw / 2), 0, 0, math.sin(yaw / 2)])
    rel_q, rel_p = np.zeros(4), np.zeros(3)
    mj.mju_mulQuat(rel_q, turn, root_quat)
    mj.mju_rotVecQuat(rel_p, root_pos, turn)
    body.pos, body.quat = (rel_p + [x, y, z]).tolist(), rel_q.tolist()
    if pedestal:
        g = scene.geom(stand_name)
        g.size, g.pos = [0.1, 0.1, max(z / 2, 1e-3)], [x, y, z / 2]
    OUT.mkdir(parents=True, exist_ok=True)
    mj.mj_resetData(m, arm.d)
    _seat(mj, m, arm.d, joints0)
    _stand_at(mj, arm.d.qpos, free, home_free, turn, (x, y, z))
    ctrl = [ctrl0.get(_name(mj, m, "ACTUATOR", a), [0.0])[0] for a in range(m.nu)]
    scene.add_key(name="home", qpos=arm.d.qpos.tolist(), ctrl=ctrl)
    final = write_scene(mj, scene, held, "scene.xml")
    weigh = [float(w.body_mass.sum()) - (float(w.body(stand_name).mass[0]) if pedestal else 0.0) for w in (final, m)]
    if abs(weigh[0] - weigh[1]) > 1e-4 * weigh[1]:                            # the file keeps six digits; the pedestal was resized
        raise Failure("the written scene does not weigh what the joined one does: send the model with its inertias written out")
    check = mj.MjData(final)
    mj.mj_resetDataKeyframe(final, check, 0)
    check.qpos[arm.qadr] = np.asarray(best["targets"][0]["q"]) if best["targets"][0]["q"] else check.qpos[arm.qadr]
    mj.mj_kinematics(final, check)
    if best["targets"][0]["q"]:
        gap = float(np.linalg.norm(check.site_xpos[mj.mj_name2id(final, mj.mjtObj.mjOBJ_SITE, grip)] - want[0]["pos"]))
        if gap > 2e-3:
            raise Failure(f"the written scene puts the hand {gap:.4f} m from the first target: the base moved on writing")
    (OUT / "place.json").write_text(json.dumps(report, indent=1) + "\n")
    return {"verdict": report["verdict"], "base": report["base"], "fit": report["fit"], "tried": len(rows),
            "margin": round(best["margin"], 3)}


def _drop_keys(spec: Any) -> None:
    for key in list(spec.keys):
        key.delete() if hasattr(key, "delete") else spec.delete(key)


def _free_base(mj: Any, m: Any, root: int) -> int | None:
    j = int(m.body_jntadr[root])
    return int(m.jnt_qposadr[j]) if j >= 0 and int(m.jnt_type[j]) == int(mj.mjtJoint.mjJNT_FREE) else None


def _stand_at(mj: Any, qpos: np.ndarray, free: int | None, home: np.ndarray | None, turn: np.ndarray, at: Sequence[float]) -> None:
    """A robot that floats (legs, wheels) is placed by its free joint: its home pose, turned about the vertical and moved."""
    if free is None:
        return
    pos, quat = np.zeros(3), np.zeros(4)
    mj.mju_rotVecQuat(pos, home[:3], turn)
    mj.mju_mulQuat(quat, turn, home[3:])
    qpos[free:free + 3], qpos[free + 3:free + 7] = pos + np.asarray(at, float), quat


def _seat(mj: Any, m: Any, d: Any, joints: Mapping[str, Sequence[float]]) -> None:
    for name, value in joints.items():
        j = mj.mj_name2id(m, mj.mjtObj.mjOBJ_JOINT, name)
        if j >= 0:
            d.qpos[_span(mj, m, j)] = value
    mj.mj_kinematics(m, d)


def _set_grip(mj: Any, robot: Any, grip: Any) -> None:
    """The hand's force setpoint, as real grippers take one: its servo stops at ``force`` (the actuator's own unit) and is
    stiff enough to press that hard a quarter of its travel before its end."""
    if not isinstance(grip, dict) or "actuator" not in grip or "force" not in grip:
        raise Refusal("grip is {actuator, force, contacts?}: the hand's actuator, and the most it may push, in its own unit")
    _only("grip", grip, "actuator", "force", "contacts")
    if grip.get("contacts", "firm") not in ("firm", "file"):
        raise Refusal('grip.contacts is "firm" (the hand and every loose object hold) or "file" (every contact stays as the files wrote it)')
    act = robot.actuator(str(grip["actuator"]))
    if act is None:
        raise Refusal(f"grip.actuator {grip['actuator']!r} is no actuator; the robot has {', '.join(a.name for a in robot.actuators)[:300]}")
    force, most = float(grip["force"]), float(np.abs(np.asarray(act.forcerange)).max())
    if force <= 0 or (most > 0 and force > most + 1e-9):
        raise Refusal(f"grip.force is above 0 and at most {most}, what this hand's model allows")
    gain, bias = np.array(act.gainprm, float), np.array(act.biasprm, float)
    kp = -bias[1]
    if kp > 0:
        span = float(np.ptp(np.asarray(act.ctrlrange))) * abs(gain[0]) / kp
        raise_by = max(1.0, force / (kp * 0.25 * span)) if span > 0 else 1.0
        gain[0] *= raise_by
        bias[1] *= raise_by
        bias[2] *= math.sqrt(raise_by)
        act.gainprm, act.biasprm = gain.tolist(), bias.tolist()
    act.forcerange, act.forcelimited = [-force, force], True


def _firm(geoms: Any) -> None:
    """Contact that holds: MuJoCo's default lets a held cup creep out of the fingers and lets them sink into it. A shape
    whose stiffness somebody chose keeps it."""
    for g in geoms:
        if abs(float(g.solref[0]) - 0.02) < 1e-9 and abs(float(g.solref[1]) - 1) < 1e-9:
            g.solref = [0.004, 1.0]
        if int(g.condim) == 3:
            g.condim = 4


def _target(mj: Any, m: Any, arm: Arm, t: Any, i: int) -> dict[str, Any]:
    where = f"targets[{i}]"
    if not isinstance(t, dict):
        raise Refusal(f"{where} is an object with pos, and usually point and across")
    _only(where, t, "name", "pos", "body", "point", "across", "touch", "payload_kg", "line")
    pos = _vec(t.get("pos", [0, 0, 0]), 3, f"{where}.pos")
    if "body" in t:
        b = mj.mj_name2id(m, mj.mjtObj.mjOBJ_BODY, str(t["body"]))
        if b < 0:
            raise Refusal(f"{where}.body {t['body']!r} is no body of the scene")
        pos = pos + arm.d.xpos[b]
    rot = _aim(arm, t, where)
    return {"name": str(t.get("name", f"target_{i}")), "pos": pos, "rot": rot,
            "touch": _allow(mj, m, t.get("touch", []), f"{where}.touch"), "payload": t.get("payload_kg"),
            "line": bool(t.get("line")) and i > 0}


def _other_way(rot: np.ndarray | None, point: str) -> np.ndarray | None:
    """The same grip with the hand turned half round about the way it points: two fingers close along one line either way."""
    if rot is None or rot.ndim == 1:
        return None
    p = np.asarray(AXES[point], float)
    return rot @ (2 * np.outer(p, p) - np.eye(3))


def _aim(arm: Arm, t: Mapping[str, Any], where: str) -> np.ndarray | None:
    """What a target asks of the hand's angle: ``point`` and ``across`` fix it, ``point`` alone leaves the turn about it free
    (all a five-joint arm can promise), neither asks nothing."""
    if "across" in t and "point" not in t:
        raise Refusal(f"{where}: across needs point beside it")
    if "point" not in t:
        return None
    if "across" in t:
        return frame(_vec(t["point"], 3, f"{where}.point"), _vec(t["across"], 3, f"{where}.across"), arm.point, arm.close, where)
    p = _vec(t["point"], 3, f"{where}.point")
    if np.linalg.norm(p) < 1e-9:
        raise Refusal(f"{where}: point is a direction, not zero")
    return p / np.linalg.norm(p)


def _try_base(arm: Arm, at: tuple, want: list, allow: set, seeds: list, q_home: np.ndarray, payload: float, most: float) -> dict[str, Any]:
    """One base pose: how many targets it reaches, and the least room any of them leaves."""
    x, y, z, yaw = at
    arm.pose(q_home)
    gap, who = arm.met(allow)
    row = {"x": x, "y": y, "z": z, "yaw_deg": round(math.degrees(yaw), 3), "home_clear": gap >= 0, "reached": 0, "margin": -1.0,
           "home_hits": list(who) if who and gap < 0 else None, "targets": []}
    if gap < 0:
        row["targets"] = [{"name": t["name"], "ok": False, "q": None, "why": "the robot at home hits " + " and ".join(who)} for t in want]
        return row
    worst, last = 1.0, q_home
    for i, t in enumerate(want):
        best = None
        why = "out of reach at this angle"
        ahead = want[i + 1] if i + 1 < len(want) and want[i + 1]["line"] else None
        for q0 in [last] if t["line"] else [last, *seeds]:
            if t["line"]:
                try:
                    q = _line(arm, last, t["pos"], t["rot"], allow | t["touch"], t["name"])[0][-1]
                except Failure as error:
                    why = str(error)
                    break
            else:
                q = arm.ik(t["pos"], t["rot"], q0)
            if q is None:
                continue
            arm.pose(q)
            gap, who = arm.met(allow | t["touch"])
            load = arm.static_load(float(payload if t["payload"] is None else t["payload"]))
            span = np.minimum(q - arm.lo, arm.hi - q) / (arm.hi - arm.lo)
            sv = float(np.linalg.svd(arm.jac(), compute_uv=False)[-1]) if len(arm.lo) >= 6 else None
            peak = float(load.max())
            ok = gap >= arm.clear - 1e-9 and peak <= most
            margin = min(float(span.min()) / 0.1, (most - peak) / most, 1.0 if sv is None else sv / 0.05, 1.0)
            if ok and ahead is not None and (best is None or margin > best["rank"]):
                rank = margin if _leads(arm, q, ahead["pos"], ahead["rot"], allow | ahead["touch"]) else margin - 2.0
            else:
                rank = margin
            if not ok:
                why = f"hits {who[0]} and {who[1]}" if gap < arm.clear - 1e-9 and who else f"a motor holds {peak:.0%} of its limit"
                continue
            if best is None or rank > best["rank"]:
                best = {"name": t["name"], "ok": True, "rank": rank, "q": q.tolist(), "margin": round(margin, 4), "load_share": round(peak, 4),
                        "load_joint": arm.names[int(load.argmax())], "joint_margin_share": round(float(span.min()), 4),
                        "singular_min": None if sv is None else round(sv, 4)}
            if best["rank"] > 0.5:
                break
        if best is None:
            row["targets"].append({"name": t["name"], "ok": False, "q": None, "why": why})
        else:
            best.pop("rank")
            row["targets"].append(best)
            row["reached"] += 1
            worst, last = min(worst, best["margin"]), np.asarray(best["q"])
    row["margin"] = round(worst, 4) if row["reached"] == len(want) else -1.0
    return row


# -- robot.move ---------------------------------------------------------------------------------------------------------

STEP_KEYS = ("name", "pos", "body", "point", "across", "joints", "line", "ctrl", "carry", "touch", "seconds", "speed", "clear_m")


def move(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    _only("params", params, "model", "moves", "seed", "fps", "state")
    mj = _mj()
    doc = _load(params["moves"])
    if "arms" in doc:
        import robot_arms  # noqa: PLC0415
        try:
            return robot_arms.move(params, doc)
        except (robot_arms.one.Absent, robot_arms.one.Refusal, robot_arms.one.Failure) as stop:   # its copy of this file has its own classes
            raise {"Absent": Absent, "Refusal": Refusal, "Failure": Failure}[type(stop).__name__](str(stop)) from None
    _only(str(params["moves"]), doc, "tool", "steps", "clear_m", "speed", "accel", "load_max", "touch", "fingers", "hand", "slip_max_m",
          "depth_max_m")
    steps = doc.get("steps")
    if not isinstance(steps, list) or not 1 <= len(steps) <= STEPS_MAX:
        raise Refusal(f"steps is a list of 1 to {STEPS_MAX} moves")
    for i, s in enumerate(steps):
        if not isinstance(s, dict):
            raise Refusal(f"steps[{i}] is an object")
        if ("grasp" in s) and ("put" in s):
            raise Refusal(f"steps[{i}] is a grasp or a put, not both")
        _only(f"steps[{i}]", s, *(robot_grasp.KEYS if "grasp" in s or "put" in s else STEP_KEYS))
    try:
        m = mj.MjModel.from_xml_path(str(params["model"]))
        plan_m = mj.MjModel.from_xml_path(str(params["model"]))
    except Exception as error:  # noqa: BLE001
        raise Failure(f"MODEL_DOES_NOT_COMPILE: {str(error)[:300]}") from None
    tool = _tool(doc.get("tool", {"site": GRIP}))
    if "site" not in tool:
        raise Refusal("tool.site names the hand's site; robot.place writes one called grip")
    d = mj.MjData(m)
    if m.nkey:
        mj.mj_resetDataKeyframe(m, d, 0)
    if "state" in params:
        held = _load(params["state"])
        d.qpos[:], d.qvel[:] = _vec(held.get("qpos"), m.nq, "state.qpos"), _vec(held.get("qvel"), m.nv, "state.qvel")
        if "ctrl" in held:
            d.ctrl[:] = _vec(held["ctrl"], m.nu, "state.ctrl")
    mj.mj_forward(m, d)
    clear = float(doc.get("clear_m", 0.01))
    arm = Arm(mj, plan_m, tool, clear)
    run = Run(mj, m, d, arm, doc, float(params.get("fps", 50)))
    rng = np.random.default_rng(int(params.get("seed", 0)))
    base_allow = _allow(mj, m, doc.get("touch", []), "touch")
    rows, stopped = [], None
    most, me = float(doc.get("load_max", 0.8)), SimpleNamespace(**globals())     # this file's own functions and errors, however it was loaded
    hand = robot_grasp.hand_of(me, m, doc) if any("grasp" in s or "put" in s for s in steps) else None

    def play(i: int, name: str, step: Mapping[str, Any], nxt: Any, note: Mapping[str, Any]) -> str | None:
        """Plans and plays one plain step; the reason it could not be done, or None."""
        row = {"name": name, "t0": round(float(d.time), 4), **note}
        allow = base_allow | _allow(mj, m, step.get("touch", []), f"steps[{i}].touch")
        try:
            more = base_allow | _allow(mj, m, nxt.get("touch", []), f"steps[{i + 1}].touch") if nxt else None
            if step.get("carry") is not None and run.held is None:
                b = mj.mj_name2id(m, mj.mjtObj.mjOBJ_BODY, str(step["carry"]))
                allow = allow | (run.beside(b) if b > 0 else set())           # it may rub on what it stands on or against
            path, how = _plan(arm, d, step, allow, clear, rng, f"steps[{i}]", nxt, more)
            if step.get("carry") is not None:
                weigh(arm, path if path is not None else [d.qpos[arm.qadr].copy()], arm.carry[0], most)
        except Failure as error:
            rows.append({**row, "planned": False, "why": str(error)})
            return str(error)
        row.update(how, planned=True)
        row.update(run.play(path, step, allow, i))
        rows.append(row)
        if row["diverged"]:
            return "the simulation blew up"
        if row.get("lost"):
            return row["lost"]
        return None

    def ahead(i: int, some: Sequence[Mapping[str, Any]]) -> Any:
        nxt = some[i + 1] if i + 1 < len(some) else {}
        return nxt if nxt.get("line") and "joints" not in nxt else None

    held, set_down, spoiled = None, set(), {}
    wide = robot_grasp.openings(me, m, d, arm, hand, run.fingers) if hand else []
    loose = wide[-1] if wide else {}
    for i, step in enumerate(steps):
        name = str(step.get("name", f"step_{i}"))
        if "grasp" not in step and "put" not in step:
            why = play(i, name, step, ahead(i, steps), {})
            held = step.get("carry", None if step.get("ctrl") else held)
        else:
            own = float(step.get("clear_m", min(clear, 0.004)))
            allow = base_allow | _allow(mj, m, step.get("touch", []), f"steps[{i}].touch")
            tries = int(step.get("tries", 8 if isinstance(step.get("grasp"), list) else 3))
            for k in range(tries):
                first = len(rows)
                try:
                    if "grasp" in step:
                        took, parts, note = robot_grasp.pick(me, arm, d, step, hand, allow, own, most, rng, set_down, spoiled, wide)
                        loose = note.pop("loose")
                    else:
                        parts, note = robot_grasp.put(me, arm, d, step, hand, held, allow, own, most, rng, loose)
                except Failure as error:
                    why = str(error)
                    rows.append({"name": name, "t0": round(float(d.time), 4), "planned": False, "why": why})
                    break
                why = next((w for n, part in enumerate(parts) if (w := play(i, part["name"], part, None, note if n == 0 else {}))), None)
                if why is None or k + 1 == tries or "TOO_WEAK_A_GRIP" in why:
                    break
                if "put" in step:                                            # it turned a little in the hand on the way: plan again from here
                    if "LOST" in why or not any(row["planned"] for row in rows[first:]) or parts[2]["name"] in [row["name"] for row in rows[first:]]:
                        break
                    rows[-1]["given_up"] = why
                    continue
                for row in rows[first:]:                                     # let go, back off, and try the next way to hold it
                    row["given_up"] = why
                spoiled[took] = spoiled.get(took, 0) + 1
                back = {"ctrl": {hand["actuator"]: loose["ctrl"]}, "seconds": hand["seconds"], "touch": parts[1]["touch"]}
                if play(i, f"{name}: open again", back, None, {"given_up": why}):
                    break
                off = {"pos": (d.site_xpos[arm.site] - np.asarray(parts[1]["point"]) * 0.08).tolist(), "line": True, "touch": parts[1]["touch"],
                       "point": parts[1]["point"], "across": parts[1]["across"], "clear_m": own, "speed": 0.5}
                play(i, f"{name}: back off", off, None, {"given_up": why})
            if why is None and "put" in step:
                set_down.add(held)
            held = took if why is None and "grasp" in step else None
        if why is not None:
            stopped = f"{name}: {why}"
            break
    report = run.report(rows, stopped, most)
    OUT.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(OUT / "rows.npz", row_id=np.array(["move"]), t=np.asarray(run.t), qpos=np.asarray(run.qpos)[None],
                        qvel=np.asarray(run.qvel)[None], ctrl=np.asarray(run.ctrl)[None], motor_share=np.asarray(run.share)[None])
    (OUT / "state.json").write_text(json.dumps({"time": float(d.time), "qpos": d.qpos.tolist(), "qvel": d.qvel.tolist(),
                                                "ctrl": d.ctrl.tolist()}) + "\n")
    (OUT / "move.json").write_text(json.dumps(report, indent=1) + "\n")
    return {k: report[k] for k in ("verdict", "failed", "seconds", "motor_peak", "stopped")}


def _aimed(arm: Arm, now: Any, step: Mapping[str, Any], where: str) -> tuple[np.ndarray, np.ndarray | None]:
    """A step's place in the world and the hand's angle there, keeping the way round the hand is already turned."""
    pos = _vec(step.get("pos", [0, 0, 0]), 3, f"{where}.pos")
    if "body" in step:
        b = arm.mj.mj_name2id(arm.m, arm.mj.mjtObj.mjOBJ_BODY, str(step["body"]))
        if b < 0:
            raise Refusal(f"{where}.body {step['body']!r} is no body of the scene")
        pos = pos + now.xpos[b]
    rot = _aim(arm, step, where)
    if rot is not None and rot.ndim == 2:
        here = arm.d.site_xmat[arm.site].reshape(3, 3)
        other = _other_way(rot, arm.point)
        if float(np.trace(other @ here.T)) > float(np.trace(rot @ here.T)):
            rot = other
    return pos, rot


def _plan(arm: Arm, now: Any, step: Mapping[str, Any], allow: set, clear: float, rng: Any, where: str,
          ahead: Mapping[str, Any] | None = None, ahead_allow: set | None = None) -> tuple[Any, dict[str, Any]]:
    """The joint path of one step from the state the simulation is in: ``(path or None, how it was found)``. Of the joint
    angles that reach a place, those from which the next step's straight line (``ahead``) can start come first."""
    mj, m = arm.mj, arm.m
    arm.d.qpos[:] = now.qpos
    arm.d.qvel[:] = 0
    q = np.clip(now.qpos[arm.qadr], arm.lo, arm.hi)
    arm.carry = None
    arm.pose(now.qpos[arm.qadr])
    carry = step.get("carry")
    if carry is not None:
        b = mj.mj_name2id(m, mj.mjtObj.mjOBJ_BODY, str(carry))
        if b < 0 or _free_base(mj, m, b) is None:
            raise Refusal(f"{where}.carry {carry!r} is no loose body of the scene")
        arm.hold(b)
    arm.set_clear(float(step.get("clear_m", clear)))
    if "joints" in step:
        goal = q.copy()
        for name, value in step["joints"].items():
            if name not in arm.names:
                raise Refusal(f"{where}.joints: {name!r} is not one of {', '.join(arm.names)}")
            goal[arm.names.index(name)] = float(value)
        goals = [goal]
    elif "pos" in step or "body" in step:
        pos, rot = _aimed(arm, now, step, where)
        if step.get("line"):
            return _line(arm, q, pos, rot, allow, where)
        goals = []
        ways = [rot] if carry is not None else [w for w in (rot, _other_way(rot, arm.point)) if w is not None] or [None]
        for k in range(24):
            found = arm.ik(pos, ways[k % len(ways)], q if k == 0 else np.clip(q + rng.normal(0, 0.25 * (1 + k / 4), len(q)), arm.lo, arm.hi))
            if found is not None and not any(np.abs(found - g).max() < 0.05 for g in goals):
                arm.pose(found)
                if arm.met(allow)[0] >= arm.clear - 1e-9:
                    goals.append(found)
        if not goals:
            found = next((f for f in (arm.ik(pos, w, q) for w in ways) if f is not None), None)
            if found is None:
                raise Failure(f"NO_REACH: no joint angles put the hand at {np.round(pos, 3).tolist()} at that angle: move the base (robot.place) or the angle")
            arm.pose(found)
            gap, who = arm.met(allow)
            raise Failure(f"GOAL_HITS: at {np.round(pos, 3).tolist()} {who[0]} and {who[1]} come within {gap:.4f} m, under {arm.clear}")
        goals.sort(key=lambda g: float(np.abs(g - q).max()))
        if ahead is not None:
            on = []
            for g in goals:
                arm.pose(g)
                if _leads(arm, g, *_aimed(arm, now, ahead, where), ahead_allow or set()):
                    on.append(g)
                    if len(on) == 3:
                        break
            goals = on or goals
    else:
        return None, {"path": "none"}
    return _reach(arm, q, goals, allow, rng, where)


def _clear_line(arm: Arm, a: np.ndarray, b: np.ndarray, allow: set, start_ok: float) -> float:
    n = max(1, int(math.ceil(float(np.abs(b - a).max()) / 0.02)))
    least = math.inf
    for i in range(n + 1):
        arm.pose(a + (b - a) * (i / n))
        least = min(least, arm.met(allow)[0])
        if least < start_ok:
            return least
    return least


def _reach(arm: Arm, q: np.ndarray, goals: list, allow: set, rng: Any, where: str) -> tuple[list, dict[str, Any]]:
    arm.pose(q)
    here, who = arm.met(allow)
    need = min(arm.clear, here) - 1e-6          # a step may start closer than the clearance, never go closer than that
    if here < -0.001:
        raise Failure(f"START_HITS: {who[0]} and {who[1]} already overlap by {-here:.4f} m; allow the pair in touch, or back off first")
    for g in goals:
        least = _clear_line(arm, q, g, allow, need)
        if least >= need:
            return [q, g], {"path": "straight", "clearance_m": round(least, 5)}
    trees = [([q], [-1]), (list(goals), [-1] * len(goals))]

    def grow(tree: tuple, to: np.ndarray) -> int | None:
        nodes, parent = tree
        i = int(np.argmin(np.abs(np.asarray(nodes) - to).max(axis=1)))
        gap = float(np.abs(to - nodes[i]).max())
        new = to if gap <= 0.25 else nodes[i] + (to - nodes[i]) * (0.25 / gap)
        if _clear_line(arm, nodes[i], new, allow, need) < need:
            return None
        nodes.append(new)
        parent.append(i)
        return len(nodes) - 1

    def trace(tree: tuple, i: int) -> list:
        out = []
        while i != -1:
            out.append(tree[0][i])
            i = tree[1][i]
        return out

    path = None
    for k in range(6000):
        a, b = trees[k % 2], trees[1 - k % 2]
        target = arm.lo + rng.random(len(q)) * (arm.hi - arm.lo) if rng.random() > 0.1 else b[0][0]
        i = grow(a, target)
        if i is None:
            continue
        while True:
            j = grow(b, a[0][i])
            if j is None:
                break
            if np.abs(b[0][j] - a[0][i]).max() < 1e-9:
                one, two = trace(a, i), trace(b, j)
                path = one[::-1] + two[1:] if k % 2 == 0 else two[::-1] + one[1:]
                break
        if path is not None:
            break
    if path is None:
        raise Failure("NO_PATH: 6,000 tries found no way round what stands between: open the door wider, go by a point in between, or move the base")
    for _ in range(150):
        if len(path) < 3:
            break
        i, j = sorted(rng.choice(len(path), 2, replace=False))
        if j - i > 1 and _clear_line(arm, path[i], path[j], allow, need) >= need:
            path = path[: i + 1] + path[j:]
    least = min(_clear_line(arm, a, b, allow, -math.inf) for a, b in zip(path, path[1:]))
    return path, {"path": "planned", "corners": len(path) - 2, "clearance_m": round(least, 5)}


def _leads(arm: Arm, q: np.ndarray, pos: np.ndarray, rot: np.ndarray | None, allow: set) -> bool:
    """Can the hand go straight on to the next place from these joint angles? One place often has several, and some are a dead end."""
    try:
        _line(arm, q, pos, rot, allow, "")
        return True
    except Failure:
        return False


def weigh(arm: Arm, path: Sequence[np.ndarray], body: int, most: float) -> None:
    """Stops a carry whose weight alone asks a motor for more than ``most`` of its limit anywhere on the path."""
    kilo = float(arm.m.body_subtreemass[int(arm.m.body_rootid[body])])
    for q in path[:: max(1, len(path) // 12)]:
        arm.pose(q, contacts=False)
        load = arm.static_load(kilo)
        if load.max() > most:
            j = int(load.argmax())
            raise Failure(f"TOO_HEAVY: {_name(arm.mj, arm.m, 'BODY', body)} weighs {kilo:.2f} kg, and holding it there takes {load[j]:.0%} of what "
                          f"{arm.names[j]}'s motor can give ({arm.limit[j]:g}); at most {most:.0%} is allowed: carry it nearer the base, or use a stronger arm")


def _line(arm: Arm, q: np.ndarray, pos: np.ndarray, rot: np.ndarray, allow: set, where: str, closer: set = frozenset()) -> tuple[list, dict[str, Any]]:
    """The hand travels straight: inverse kinematics every 5 mm, each from the last. ``closer``: pairs that may come nearer than
    the clearance but may not touch."""
    arm.pose(q)
    here, who = arm.met(allow)
    need = min(arm.clear, here) - 1e-6
    p0, r0 = arm.d.site_xpos[arm.site].copy(), arm.d.site_xmat[arm.site].reshape(3, 3).copy()
    spin = np.zeros(3)
    if rot is None:
        rot = r0 if len(arm.names) >= 6 else r0 @ np.asarray(AXES[arm.point], float)
    way = rot if rot.ndim == 1 else None                                      # only a direction is asked
    was = r0 @ np.asarray(AXES[arm.point], float)
    if way is None:
        arm.mj.mju_quat2Vel(spin, _quat(arm.mj, rot @ r0.T), 1.0)
    else:
        spin = np.array([math.acos(max(-1.0, min(1.0, float(was @ way)))), 0, 0])
    n = max(2, int(math.ceil(max(np.linalg.norm(pos - p0) / 0.005, np.linalg.norm(spin) / 0.03))))
    path, least = [q], math.inf
    for i in range(1, n + 1):
        s = i / n
        turn, mat = np.zeros(4), np.zeros(9)
        angle = float(np.linalg.norm(spin)) * s
        arm.mj.mju_axisAngle2Quat(turn, spin / max(np.linalg.norm(spin), 1e-12), angle)
        arm.mj.mju_quat2Mat(mat, turn)
        at = p0 + (pos - p0) * s
        if way is not None:
            lean = was + (way - was) * s
            aim = lean / max(float(np.linalg.norm(lean)), 1e-9)
        else:
            aim = mat.reshape(3, 3) @ r0
        got = arm.ik(at, aim, path[-1])
        if got is None or np.abs(got - path[-1]).max() > 0.35:
            raise Failure(f"LINE_BREAKS: the arm cannot carry the hand straight past {np.round(at, 3).tolist()}: it runs out of reach or "
                          "flips there; start from other joint angles or move the base")
        arm.pose(got)
        gap, who = arm.met(allow | closer)
        if closer and arm.apart(closer) < 0.0005:
            raise Failure("LINE_HITS: the open hand does not pass round it")
        least = min(least, gap)
        if gap < need:
            raise Failure(f"LINE_HITS: at {np.round(at, 3).tolist()} {who[0]} and {who[1]} come within {gap:.4f} m, under {arm.clear}")
        path.append(got)
    return path, {"path": "line", "clearance_m": round(least, 5)}


#: Seconds over which a joint may change its pace inside a straight-line move.
ROUND_S = 0.08


def timed(path: Sequence[np.ndarray], speed: float, accel: float, dt: float, line: bool) -> tuple[np.ndarray, np.ndarray]:
    """``(q, qd)`` every ``dt`` along the path: steady speed smoothed twice over ``speed / accel`` seconds, so speed and
    acceleration stay under their limits and the ends are at rest. A planned path with corners rests at each; on a line
    the joints' own corners (one reaches its range and the others take over) are rounded over ``ROUND_S``."""
    pieces = [np.asarray(path)] if line or len(path) == 2 else [np.asarray(path[i:i + 2]) for i in range(len(path) - 1)]
    out = []
    for piece in pieces:
        far = np.abs(np.diff(piece, axis=0)).max(axis=1)
        s = np.concatenate([[0.0], np.cumsum(far)])
        if s[-1] < 1e-9:
            out.append(piece[-1:])
            continue
        n = max(1, int(math.ceil(s[-1] / speed / dt)))
        w = max(1, int(math.ceil(speed / accel / dt)))
        at = np.concatenate([np.zeros(2 * w), np.linspace(0, s[-1], n + 1), np.full(2 * w, s[-1])])
        box = np.ones(w) / w
        at = np.convolve(np.convolve(at, box, "valid"), box, "valid")
        at = np.clip(at, 0, s[-1])
        keep = np.concatenate([[True], np.diff(s) > 1e-12])
        joints = np.column_stack([np.interp(at, s[keep], piece[keep][:, k]) for k in range(piece.shape[1])])
        if len(piece) > 2:
            r = max(1, int(round(ROUND_S / dt)))
            joints = np.concatenate([np.repeat(joints[:1], r, axis=0), joints, np.repeat(joints[-1:], r, axis=0)])
            joints = np.column_stack([np.convolve(k, np.ones(r) / r, "valid") for k in joints.T])
        out.append(joints)
    q = np.concatenate(out)
    return q, np.gradient(q, dt, axis=0) if len(q) > 1 else np.zeros_like(q)


class Run:
    """The real simulation: the arm's own actuators follow each path, and everything that touches is written down."""

    def __init__(self, mj: Any, m: Any, d: Any, arm: Arm, doc: Mapping[str, Any], fps: float):
        self.mj, self.m, self.d, self.arm = mj, m, d, arm
        self.speed, self.accel = float(doc.get("speed", 0.8)), float(doc.get("accel", 2.5))
        if self.speed <= 0 or self.accel <= 0:
            raise Refusal("speed (rad/s) and accel (rad/s2) are above 0")
        self.every = max(1, int(round(1 / fps / m.opt.timestep)))
        self.t: list = []
        self.qpos: list = []
        self.qvel: list = []
        self.ctrl: list = []
        self.share: list = []
        self.count = 0
        self.fingers = [mj.mj_name2id(m, mj.mjtObj.mjOBJ_BODY, str(f)) for f in doc.get("fingers", [])]
        if any(f < 0 for f in self.fingers):
            raise Refusal("fingers lists the hand's finger bodies")
        self.finger_of = {}
        for k, f in enumerate(self.fingers):
            for b in range(1, m.nbody):
                up = b
                while up and up != f:
                    up = int(m.body_parentid[up])
                if up == f and f:
                    self.finger_of[b] = k
        self.kp, self.kv = np.array([-m.actuator_biasprm[a, 1] for a in arm.act]), np.array([-m.actuator_biasprm[a, 2] for a in arm.act])
        self.motor = self.kp <= 0                          # a torque motor: the controller closes the loop here
        self.gear = np.where(np.abs(m.actuator_gear[arm.act, 0]) > 0, m.actuator_gear[arm.act, 0], 1.0)
        self.gain = np.where(np.abs(m.actuator_gainprm[arm.act, 0]) > 0, m.actuator_gainprm[arm.act, 0], 1.0)
        # A motor's spring is 400 N m a radian with 40 of damping, softer on a light joint: damping that undoes more than
        # half a joint's speed in one step makes its motor swing between its limits.
        self.soft = np.minimum(1.0, 0.5 * m.dof_M0[arm.dof] / (40 * m.opt.timestep))
        self.target = d.qpos[arm.qadr].copy()
        self.trunk = arm.root if _free_base(mj, m, arm.root) is not None else None
        self.stood = None if self.trunk is None else (d.xpos[self.trunk].copy(), d.xmat[self.trunk].reshape(3, 3).copy())
        self.low, self.lean, self.slid = 1.0, 0.0, 0.0
        self.free = {b for b in range(1, m.nbody) if b not in arm.own and _free_base(mj, m, int(m.body_rootid[b])) is not None}
        self.most = float(doc.get("load_max", 0.8))
        self.load = (-1, 0.0)
        self.slip_max, self.depth_max = float(doc.get("slip_max_m", 0.002)), float(doc.get("depth_max_m", 0.001))
        self.held: tuple[int, np.ndarray, np.ndarray] | None = None             # the carried body, and its place in the hand when the carry began
        self.sample()

    def beside(self, body: int) -> set[frozenset]:
        """What the body touches or all but touches now, apart from the hand."""
        m, d, kin = self.m, self.d, int(self.m.body_rootid[body])
        out = {frozenset((int(m.geom_bodyid[c.geom1]), int(m.geom_bodyid[c.geom2]))) for c in (d.contact[i] for i in range(d.ncon))}
        return {p for p in out if any(int(m.body_rootid[b]) == kin for b in p) and not p & self.arm.own}

    def grip_needed(self, body: int, mu: float) -> float:
        """The newtons each of the hand's fingers must press with to carry the body's weight by friction."""
        return 9.81 * float(self.m.body_subtreemass[int(self.m.body_rootid[body])]) / max(1e-6, mu * max(2, len(self.fingers)))

    def in_hand(self, body: int) -> tuple[np.ndarray, np.ndarray]:
        r = self.d.site_xmat[self.arm.site].reshape(3, 3)
        return r.T @ (self.d.xpos[body] - self.d.site_xpos[self.arm.site]), r.T @ self.d.xmat[body].reshape(3, 3)

    def sample(self) -> None:
        self.t.append(float(self.d.time))
        self.qpos.append(self.d.qpos.copy())
        self.qvel.append(self.d.qvel.copy())
        self.ctrl.append(self.d.ctrl.copy())
        self.share.append(np.abs(self.d.actuator_force[self.arm.act]) / self.arm.limit)

    def weight(self) -> np.ndarray:
        """What the carried object weighs at each motor, brought in and let out over 0.2 s: a real arm is told its load too."""
        step = float(self.m.opt.timestep) / 0.2
        if self.held is not None:
            self.load = self.held[0], min(1.0, (self.load[1] if self.load[0] == self.held[0] else 0.0) + step)
        else:
            self.load = self.load[0], max(0.0, self.load[1] - step)
        body, share = self.load
        if share <= 0:
            return np.zeros(len(self.arm.dof))
        root, jac = int(self.m.body_rootid[body]), np.zeros((3, self.m.nv))
        self.mj.mj_jac(self.m, self.d, jac, None, self.d.subtree_com[root], int(self.m.site_bodyid[self.arm.site]))
        return jac[2, self.arm.dof] * 9.81 * float(self.m.body_subtreemass[root]) * share

    def drive(self, q: np.ndarray, qd: np.ndarray) -> None:
        """Position servos take the path plus what cancels gravity and their own damping; motors take a stiff spring."""
        d, arm = self.d, self.arm
        carry = d.qfrc_bias[arm.dof] - d.qfrc_passive[arm.dof] + self.weight()
        if self.motor.all():
            d.ctrl[arm.act] = (carry + self.soft * (400 * (q - d.qpos[arm.qadr]) + 40 * (qd - d.qvel[arm.dof]))) / self.gear / self.gain
        else:
            force = carry / self.gear + self.kp * q * self.gear + self.kv * qd * self.gear
            d.ctrl[arm.act] = force / self.gain
        lo, hi = self.m.actuator_ctrlrange[arm.act].T
        on = self.m.actuator_ctrllimited[arm.act].astype(bool)
        d.ctrl[arm.act] = np.where(on, np.clip(d.ctrl[arm.act], lo, hi), d.ctrl[arm.act])

    def paced(self, path: Any, step: Mapping[str, Any]) -> tuple[np.ndarray, np.ndarray, float]:
        """The path in time, as fast as asked and no faster than the motors allow: near a pose where the wrist flips, a straight
        line asks a joint for more than its motor has, and a slower one does not."""
        dt, speed, calm = float(self.m.opt.timestep), self.speed * float(step.get("speed", 1.0)), 1.0
        while True:
            q, qd = timed(path, speed * calm, self.accel * calm ** 2, dt, bool(step.get("line")))
            if calm < 0.2 or self.arm.asks(q, qd, dt) <= 0.85 * self.most:
                return q, qd, calm
            calm *= 0.75

    def play(self, path: Any, step: Mapping[str, Any], allow: set, index: int) -> dict[str, Any]:
        mj, m, d, arm = self.mj, self.m, self.d, self.arm
        dt = float(m.opt.timestep)
        q, qd, calm = self.paced(path, step) if path is not None else (self.target[None], np.zeros((1, len(arm.act))), 1.0)
        n = max(len(q), int(round(float(step.get("seconds", 0.0)) / dt)))
        tail = int(round(0.15 / dt)) if path is not None else 0
        fixed = {}
        for name, value in (step.get("ctrl") or {}).items():
            a = mj.mj_name2id(m, mj.mjtObj.mjOBJ_ACTUATOR, str(name))
            if a < 0 or a in arm.act:
                raise Refusal(f"steps[{index}].ctrl: {name!r} is no actuator beside the arm's own")
            fixed[a] = (float(d.ctrl[a]), float(value))
        hits: dict[tuple, dict] = {}
        press = np.zeros(max(1, len(self.fingers)))
        if arm.carry is None:
            self.held = None
        elif self.held is None or self.held[0] != arm.carry[0]:
            self.held = (arm.carry[0], *self.in_hand(arm.carry[0]))
        slip, twist, sunk, gone, mu, firm = 0.0, 0.0, 0.0, 0, 0.0, []
        press_n, peak, diverged, slowest = 0, np.zeros(len(arm.act)), False, 0.0
        for k in range(n + tail):
            i = min(k, len(q) - 1)
            self.target = q[i]
            self.drive(q[i], qd[i] if k < len(q) else np.zeros(len(arm.act)))
            for a, (was, to) in fixed.items():
                d.ctrl[a] = was + (to - was) * min(1.0, (k + 1) / max(1, n // 2))
            mj.mj_step(m, d)
            self.count += 1
            if not np.isfinite(d.qpos).all() or d.warning[mj.mjtWarning.mjWARN_BADQACC].number:
                diverged = True
                break
            peak = np.maximum(peak, np.abs(d.actuator_force[arm.act]) / arm.limit)
            slowest = max(slowest, float(np.abs(d.qpos[arm.qadr] - q[i]).max()))
            force = np.zeros(6)
            pressed = np.zeros(max(1, len(self.fingers)))
            for c in range(d.ncon):
                con = d.contact[c]
                a, b = int(m.geom_bodyid[con.geom1]), int(m.geom_bodyid[con.geom2])
                loose = arm.carry[0] if arm.carry else -1
                if a not in arm.own and b not in arm.own and loose not in (a, b):
                    continue
                mj.mj_contactForce(m, d, c, force)
                if force[0] <= 0:
                    continue
                inside = a in arm.own and b in arm.own
                if not inside and (a in self.finger_of or b in self.finger_of):
                    pressed[self.finger_of.get(a, self.finger_of.get(b, 0))] += force[0]
                    if a in self.free or b in self.free:
                        sunk, mu = max(sunk, -float(con.dist)), float(con.friction[0])
                if inside or frozenset((a, b)) in allow or (loose in (a, b) and (a in arm.own or b in arm.own)):
                    continue
                pair = tuple(sorted((_name(mj, m, "BODY", a), _name(mj, m, "BODY", b))))
                hit = hits.setdefault(pair, {"bodies": list(pair), "at_s": round(float(d.time), 3), "force_N": 0.0, "depth_m": 0.0})
                hit["force_N"], hit["depth_m"] = round(max(hit["force_N"], float(force[0])), 3), round(max(hit["depth_m"], -float(con.dist)), 6)
            if self.held is not None:
                at, turn = self.in_hand(self.held[0])
                slip = max(slip, float(np.linalg.norm(at - self.held[1])))
                twist = max(twist, math.degrees(math.acos(max(-1.0, min(1.0, (float(np.sum(turn * self.held[2])) - 1) / 2)))))
                if slip < 0.003 and pressed.any():
                    firm.append(float(pressed.max()))
                gone = gone + 1 if self.fingers and not pressed.any() else 0
            if k >= (n + tail) // 2:
                press += pressed
                press_n += 1
            if self.count % self.every == 0:
                self.sample()
            if self.trunk is not None:
                pos0, mat0 = self.stood
                now = d.xmat[self.trunk].reshape(3, 3)
                self.low = min(self.low, float(d.xpos[self.trunk][2] / pos0[2]))
                self.lean = max(self.lean, math.degrees(math.acos(max(-1.0, min(1.0, float(mat0[:, 2] @ now[:, 2]))))))
                self.slid = max(self.slid, float(np.linalg.norm((d.xpos[self.trunk] - pos0)[:2])))
        mj.mj_forward(m, d)
        site = arm.site
        arm.d.qpos[:] = d.qpos
        arm.pose(q[-1], contacts=False)
        miss = float(np.linalg.norm(arm.d.site_xpos[site] - d.site_xpos[site]))
        more: dict[str, Any] = {"pressed_m": round(sunk, 6)} if self.fingers else {}
        if self.held is not None:
            more.update(slip_m=round(slip, 6), turned_deg=round(twist, 3))
            if gone * dt > 0.05 or slip > 0.03:
                press_most = float(np.median(firm)) if firm else 0.0
                need = self.grip_needed(self.held[0], mu) if mu else 0.0
                more["lost"] = f"LOST: {_name(mj, m, 'BODY', self.held[0])} slid {slip * 1000:.0f} mm out of the hand: " + (
                    f"TOO_WEAK_A_GRIP: a finger pressed with {press_most:.2f} N, and at friction {mu:.2f} its weight alone needs {need:.2f} N; aim for twice that and raise "
                    "grip.force in robot.place" if need > press_most else "it was not held squarely, or it moved too fast for the grip; hold it "
                    "nearer its middle, raise grip.force, or lower speed")
        if calm < 1:
            more["slowed_to"] = round(calm, 3)
        return {**more, "seconds": round(k * dt, 3), "motor_peak": round(float(peak.max()), 4), "motor_joint": arm.names[int(peak.argmax())],
                "lag_max_rad": round(slowest, 4), "end_error_m": round(miss, 5), "hits": list(hits.values()),
                "finger_N": [round(float(v), 3) for v in press / max(1, press_n)] if self.fingers else None, "diverged": diverged}

    def report(self, rows: list, stopped: str | None, most: float) -> dict[str, Any]:
        done = [r for r in rows if r["planned"]]
        kept = [r for r in done if "given_up" not in r]
        slips, sunk = [r for r in kept if "slip_m" in r], max((r["pressed_m"] for r in kept if "pressed_m" in r), default=0.0)
        slip = max((r["slip_m"] for r in slips), default=0.0)
        hits = [{**h, "step": r["name"]} for r in done for h in r["hits"]]
        peak = max((r["motor_peak"] for r in done), default=0.0)
        end = max((r["end_error_m"] for r in done), default=0.0)
        checks = [("finished", stopped is None, stopped, "every step was planned and played"),
                  ("no_hits", not hits, len(hits), "nothing touched that no step allowed"),
                  ("motors", peak <= most, peak, f"the arm's motors stayed at or under {most} of their limits"),
                  ("on_target", end <= 0.005, end, "the hand ended each step within 5 mm of its plan")]
        if slips:
            checks.append(("held", slip <= self.slip_max and not any("lost" in r for r in slips), slip,
                           f"what the hand carried moved at most {self.slip_max * 1000:g} mm in the grip"))
            checks.append(("not_crushed", sunk <= self.depth_max, sunk, f"no finger sank more than {self.depth_max * 1000:g} mm into it"))
        if self.trunk is not None:
            checks.append(("stands", self.low >= 0.9 and self.lean <= 15, {"height_share": round(self.low, 4), "lean_deg": round(self.lean, 2),
                           "slid_m": round(self.slid, 4)}, "a floating robot's trunk kept 90 % of its height and leaned at most 15 degrees"))
        return {"schema": "render.robot_move.v1", "verdict": "pass" if all(c[1] for c in checks) else "fail",
                "failed": [c[0] for c in checks if not c[1]], "stopped": stopped,
                "checks": [{"id": a, "ok": bool(b), "value": c, "note": e} for a, b, c, e in checks], "seconds": round(float(self.d.time), 3),
                "motor_peak": peak, "motors": {n: round(float(v), 4) for n, v in zip(self.arm.names, np.asarray(self.share).max(axis=0))},
                "motor_limits": {n: None if math.isinf(v) else float(v) for n, v in zip(self.arm.names, self.arm.limit)},
                "hits": hits, "steps": rows, "samples": len(self.t),
                "next": "task.check judges out/rows.npz against the goal; measure.dynamics reads the same rows"}
