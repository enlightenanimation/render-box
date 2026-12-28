"""``robot.walk``: a Unitree G1 stands, takes a counted number of steps and stops, on its own motors. MuJoCo C and NumPy.

Nothing holds the body. Two controllers take turns. **Standing** is the model's own stiff servos holding the bent-knee pose, or the pose the walk ended in.
**Walking** is MuJoCo Playground's G1 joystick policy (Apache-2.0): a small network that reads the pelvis's speed, turn
rate and tilt, the 29 joints, its last answer and a two-foot clock fifty times a second, and answers with joint
targets. It was trained on softer servos, so the walk runs with those (``SOFT``) and the stand with the model's own;
the change is spread over ``BLEND_S``, as the maker's controller changes modes on the real robot.

A step is counted when a foot lands ``STRIDE`` or more from where it last stood, never from the clock. A walk cannot
stop on the spot: the policy is asked for no speed a step or more early, treads until its balance point (where the body
would come to rest) lies between the feet, and only then do the stiff servos take over. When it slows is
rehearsed (0 to 3 steps early, and how long after that landing), and the run that gives the count is the one written. The report says what happened: the steps with their lengths, the speed,
the lean, foot slip, what else touched, and each motor's share of its limit. ``survey`` repeats the run with a push
that grows until the robot falls.

**A path** (``path`` in place of ``steps``) is legs: metres ahead, metres to the left, degrees turned on the spot. The policy alone
does not keep to one, because it was trained to match a speed, not a place: asked for a sideways walk it also creeps ahead. A loop round it
moves a target along the path and asks the policy for the speed that closes the gap; the report says where the pelvis went
against where it was asked to go."""
from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path
from typing import Any, Mapping

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mocap import onnx_graph  # noqa: E402
from robot_arm import Absent, Failure, Refusal, _load, _name, _only, _vec  # noqa: E402

OUT = Path("out")
ROBOT_MODELS = "/opt/tools/share/robot-models"
POLICY = "playground_policies/g1_policy.onnx"
CONTROL_S, GAIT_HZ, ACTION, BLEND_S, STRIDE = 0.02, 1.5, 0.5, 0.3, 0.1
#: Radians of ankle for each metre the balance point is off the feet's middle, on servos of 500 N m/rad. At 0 ten of 24
#: trial walks fell after the stop, at 1 three, at 2 none.
LEAN = 2.0
#: The share of a motor's limit the stand may ask for, spring and damping together: the change from the walk asks most.
ASK = 0.8
STEPS_MAX, PUSHES_MAX = 100, 16
LEGS_MAX, LEG_MOST_M, PATH_MOST_S = 16, 20.0, 240.0
#: The loop round the policy: metres a second asked for each metre off the target, the same for what stays off (each second), and
#: radians a second for each radian of heading; the most each may add to the leg's own speed. The pelvis sways with every step, so
#: the loop reads its place smoothed over SMOOTH_S and changes what it asks by at most CHANGE (metres or radians a second, each second).
NEAR_GAIN, STAY_GAIN, HEAD_GAIN, HELP, SMOOTH_S, CHANGE = 0.5, 0.1, 1.6, 0.25, 0.15, 1.5
#: How near the end of a leg counts as there; how far off the target waits; the most a turn on the spot may wander.
THERE_M, THERE_RAD, WAIT_M, WAIT_RAD, SPOT_M = 0.05, 0.05, 0.3, 0.5, 0.25
PACE = {"ahead": 0.5, "left": 0.12, "turn": 0.4}
FASTEST = {"ahead": 0.8, "left": 0.18, "turn": 0.6}
#: What the policy really does for each command, one axis at a time: (command, metres or radians a second), the mean of the G1 with
#: and without hands over seven seconds each, measured here. Told to stand it creeps ahead at 0.15 m/s and turns left at 0.09 rad/s, and
#: it goes aside at under half the speed asked, so the loop asks for the command that gives the speed it wants.
REAL = {"ahead": ((-0.6, -0.31), (-0.4, -0.14), (-0.2, 0.01), (-0.1, 0.08), (0, 0.15), (0.1, 0.224), (0.2, 0.34), (0.3, 0.434), (0.5, 0.579),
                  (0.7, 0.729), (0.9, 0.875)),
        "left": ((-0.5, -0.256), (-0.35, -0.185), (-0.2, -0.103), (-0.1, -0.056), (0, -0.019), (0.1, 0.018), (0.2, 0.048), (0.35, 0.084), (0.5, 0.152)),
        "turn": ((-1, -0.476), (-0.6, -0.44), (-0.3, -0.202), (0, 0.09), (0.3, 0.348), (0.6, 0.495), (1, 0.732))}
#: While it turns it also slides: metres to the right for each radian turned left, and metres ahead for each radian either way.
TURN_ASIDE, TURN_AHEAD = 0.2, 0.12
LEG = ("hip_pitch", "hip_roll", "hip_yaw", "knee", "ankle_pitch", "ankle_roll")
ARM = ("shoulder_pitch", "shoulder_roll", "shoulder_yaw", "elbow", "wrist_roll", "wrist_pitch", "wrist_yaw")
#: The policy's joints in its own order, and its default pose (Playground's ``knees_bent`` keyframe).
JOINTS = tuple(f"{side}_{part}_joint" for side in ("left", "right") for part in LEG) + (
    "waist_yaw_joint", "waist_roll_joint", "waist_pitch_joint") + tuple(
    f"{side}_{part}_joint" for side in ("left", "right") for part in ARM)
POSE = np.array([-0.312, 0, 0, 0.669, -0.363, 0] * 2 + [0, 0, 0.073] + [0.2, 0.2, 0, 0.6, 0, 0, 0] + [0.2, -0.2, 0, 0.6, 0, 0, 0])
HEIGHT = 0.755
#: Radians each shoulder is held out from the side where the model has hands: the policy was trained without them, and its
#: swing brings their thumbs to the hips. It moves the arms around this pose and is not told of it.
ARMS_OUT = 0.2
WIDE = np.array([{"left_shoulder_roll_joint": 1.0, "right_shoulder_roll_joint": -1.0}.get(j, 0.0) for j in JOINTS])
PITCH, ROLL = [4, 10], [5, 11]                               # the two ankles' joints in that order
#: The servos the policy was trained on: (stiffness, damping) by joint, (75, 2) where none is named.
SOFT = {"ankle_pitch": (20.0, 1.0), "ankle_roll": (2.0, 0.2), "wrist": (2.0, 0.2)}
GEAR = {"hip_roll": 0.025101925, "knee": 0.025101925, "hip": 0.01017752, "waist_yaw": 0.01017752, "waist": 0.00721945,
        "ankle": 0.00721945, "wrist_roll": 0.003609725, "wrist": 0.00425, "": 0.003609725}


class Policy:
    """A normalised network of dense layers with swish between them and tanh on the mean, read from its ONNX file."""

    def __init__(self, path: Path):
        if not path.is_file():
            raise Absent(f"the image holds no {path.name}")
        held, nodes = onnx_graph(path.read_bytes())
        ops = [n[1] for n in nodes]
        if ops[:2] != ["Sub", "Mul"] or ops[-2:] != ["Split", "Tanh"] or set(ops[2:-2]) != {"Gemm", "Sigmoid", "Mul"}:
            raise Failure("the policy file is not the network this verb reads")
        self.mean, self.scale = held[nodes[0][2][1]], held[nodes[1][2][1]]
        self.layers = [(held[n[2][1]], held[n[2][2]]) for n in nodes if n[1] == "Gemm"]

    def __call__(self, obs: np.ndarray) -> np.ndarray:
        x = (obs.astype(np.float32) - self.mean) * self.scale
        for i, (w, b) in enumerate(self.layers):
            x = x @ w + b
            if i < len(self.layers) - 1:
                x = x * 0.5 * (1 + np.tanh(x / 2))           # x times its sigmoid, with no overflow
        return np.tanh(x[: len(x) // 2]).astype(float)


def _first(table: Mapping[str, Any], joint: str, other: Any) -> Any:
    return next((v for k, v in table.items() if k in joint), other)


class Walker:
    """One G1 in one scene, its feet and its two controllers."""

    def __init__(self, mj: Any, m: Any, policy: Policy):
        self.mj, self.m, self.policy = mj, m, policy
        self.d = mj.MjData(m)
        ids = [mj.mj_name2id(m, mj.mjtObj.mjOBJ_JOINT, j) for j in JOINTS]
        if min(ids) < 0:
            raise Refusal(f"robot.walk drives a Unitree G1 (robot.fetch unitree_g1); the model has no {JOINTS[ids.index(-1)]}")
        moves = {int(m.actuator_trnid[a, 0]): a for a in range(m.nu) if int(m.actuator_trntype[a]) == int(mj.mjtTrn.mjTRN_JOINT)}
        if any(j not in moves for j in ids):
            raise Refusal("every one of the G1's 29 body joints needs its position servo")
        self.act = np.array([moves[j] for j in ids])
        self.qadr, self.dof = m.jnt_qposadr[ids].astype(int), m.jnt_dofadr[ids].astype(int)
        self.root = int(m.body_rootid[m.jnt_bodyid[ids[0]]])
        free = int(m.body_jntadr[self.root])
        if free < 0 or int(m.jnt_type[free]) != int(mj.mjtJoint.mjJNT_FREE):
            raise Refusal("the robot's pelvis is fixed; a walk needs the free joint the model came with")
        self.free, self.freed = int(m.jnt_qposadr[free]), int(m.jnt_dofadr[free])
        self.imu = mj.mj_name2id(m, mj.mjtObj.mjOBJ_SITE, "imu_in_pelvis")
        if self.imu < 0:
            raise Refusal("the model has no site imu_in_pelvis, where the policy's sensors sit")
        self.limit = np.array([np.abs(m.actuator_forcerange[a]).max() if m.actuator_forcelimited[a] else np.abs(m.jnt_actfrcrange[j]).max()
                               for a, j in zip(self.act, ids)])
        self.feet = [mj.mj_name2id(m, mj.mjtObj.mjOBJ_BODY, f"{s}_ankle_roll_link") for s in ("left", "right")]
        self.own = {b for b in range(1, m.nbody) if int(m.body_rootid[b]) == self.root}
        self.torso = mj.mj_name2id(m, mj.mjtObj.mjOBJ_BODY, "torso_link")
        stiff = m.actuator_gainprm[self.act, 0].copy(), -m.actuator_biasprm[self.act, 2].copy(), m.dof_damping[self.dof].copy()
        soft = np.array([_first(SOFT, j, (75.0, 2.0)) for j in JOINTS])
        wrist = np.array(["wrist" in j for j in JOINTS])     # 500 N m/rad on a 5 N m wrist only shakes it
        stiff = np.where(wrist, 40.0, stiff[0]), np.where(wrist, 1.0, stiff[1]), stiff[2]
        self.gains = stiff, (soft[:, 0], np.zeros(len(JOINTS)), soft[:, 1])
        # the rotor inertia and dry friction the policy was trained with, on both controllers
        m.dof_armature[self.dof] = [_first(GEAR, j, GEAR[""]) for j in JOINTS]
        m.dof_frictionloss[self.dof] = 0.1
        hands = any("hand_thumb" in (mj.mj_id2name(m, mj.mjtObj.mjOBJ_BODY, b) or "") for b in self.own)
        self.pose = POSE + WIDE * (ARMS_OUT if hands else 0.0)
        self.every = max(1, int(round(CONTROL_S / m.opt.timestep)))
        self.soft = 0.0
        self.set_soft(0.0)

    def set_soft(self, share: float) -> None:
        """The servos between the model's own (0) and the policy's (1)."""
        self.soft = share
        kp, kv, damp = (a + (b - a) * share for a, b in zip(*self.gains))
        self.m.actuator_gainprm[self.act, 0], self.m.actuator_biasprm[self.act, 1], self.m.actuator_biasprm[self.act, 2] = kp, -kp, -kv
        self.m.dof_damping[self.dof] = damp

    def heading(self) -> np.ndarray:
        x = self.d.xmat[self.root].reshape(3, 3)[:, 0]
        return x[:2] / max(1e-9, float(np.linalg.norm(x[:2])))

    def sense(self, command: np.ndarray, last: np.ndarray, phase: np.ndarray) -> np.ndarray:
        d, vel = self.d, np.zeros(6)
        self.mj.mj_objectVelocity(self.m, d, self.mj.mjtObj.mjOBJ_SITE, self.imu, vel, 1)
        down = -d.site_xmat[self.imu].reshape(3, 3)[2]
        return np.concatenate([vel[3:], vel[:3], down, command, d.qpos[self.qadr] - self.pose, d.qvel[self.dof], last, np.cos(phase), np.sin(phase)])

    def balance(self) -> np.ndarray:
        """From the nearest point between the feet's middles to the balance point (the centre of mass carried on by its own
        speed), as [ahead, left] of the pelvis."""
        d = self.d
        self.mj.mj_subtreeVel(self.m, d)
        com, vel = d.subtree_com[self.root], d.subtree_linvel[self.root]
        feet = np.array([d.xpos[f] + d.xmat[f].reshape(3, 3)[:, 0] * 0.035 for f in self.feet])
        point = com[:2] + vel[:2] * math.sqrt(max(0.1, com[2] - feet[:, 2].min()) / 9.81)
        a, b = feet[0, :2], feet[1, :2]
        along = min(0.75, max(0.25, float((point - a) @ (b - a)) / max(1e-6, float((b - a) @ (b - a)))))
        off, x = point - (a + (b - a) * along), self.heading()
        return np.array([off @ x, x[0] * off[1] - x[1] * off[0]])

    def standing(self, held: np.ndarray) -> np.ndarray:
        """The stand's joint targets: the held pose, leaning on the ankles against the balance point's drift."""
        d, off = self.d, np.clip(self.balance(), -0.12, 0.12) * LEAN
        target = held.copy()
        target[PITCH] += off[0]
        target[ROLL] -= off[1]
        kp, kv = self.m.actuator_gainprm[self.act, 0], -self.m.actuator_biasprm[self.act, 2]
        near, most = d.qpos[self.qadr] + kv * d.qvel[self.dof] / kp, ASK * self.limit / kp
        return np.clip(target, near - most, near + most)

    def take_hold(self) -> np.ndarray:
        """From the walk to the stand at once, from the torque the motors have now: soft ankles would let it tip. The pose it holds."""
        pull = self.d.actuator_force[self.act].copy()
        self.set_soft(0.0)
        return self.d.qpos[self.qadr] + np.clip(pull / self.m.actuator_gainprm[self.act, 0], -0.05, 0.05)

    def would_stand(self, seconds: float = 2.0) -> bool:
        """Tries the stop on a copy of this instant: does it stay up, come to rest, and leave every leg motor something?"""
        real, up, spare = self.d, 1.0, True
        self.d = self.mj.MjData(self.m)
        self.mj.mj_copyData(self.d, self.m, real)
        held, was = self.take_hold(), float(real.xpos[self.root][2])
        for k in range(int(seconds / self.m.opt.timestep)):
            if k % self.every == 0:
                self.d.ctrl[self.act] = self.standing(held)
            self.mj.mj_step(self.m, self.d)
            up = float(self.d.xmat[self.root].reshape(3, 3)[2, 2])
            spare = spare and float((np.abs(self.d.actuator_force[self.act]) / self.limit)[:15].max()) < 0.99
            if up < 0.9 or not spare or self.d.xpos[self.root][2] < 0.85 * was:
                break
        else:
            up = up if np.linalg.norm(self.d.qvel[self.freed:self.freed + 2]) < 0.03 else 0.0
        self.d = real
        self.set_soft(1.0)
        return up >= 0.9 and spare

    def ground(self) -> tuple[np.ndarray, list[tuple[int, int, float]]]:
        """The newtons under each foot, and every other touch of the robot: bodies and force."""
        load, other, force = np.zeros(2), [], np.zeros(6)
        for i in range(self.d.ncon):
            c = self.d.contact[i]
            a, b = int(self.m.geom_bodyid[c.geom1]), int(self.m.geom_bodyid[c.geom2])
            if a not in self.own and b not in self.own:
                continue
            self.mj.mj_contactForce(self.m, self.d, i, force)
            foot = next((k for k, f in enumerate(self.feet) if f in (a, b)), None)
            if foot is not None and not (a in self.own and b in self.own):
                load[foot] += force[0]
            elif force[0] > 0:
                other.append((a, b, float(force[0])))
        return load, other


def _toward(v: Any, where: str) -> np.ndarray:
    v = _vec(v, 2, where)
    if np.linalg.norm(v) < 1e-9:
        raise Refusal(f"{where} is a direction, not zero")
    return v / np.linalg.norm(v)


def read_path(doc: Mapping[str, Any]) -> list[tuple[str, float, float]]:
    """The legs of a path: ``(ahead | left | turn, metres or radians, speed)``."""
    if any(k in doc for k in ("steps", "forward", "side", "turn", "survey")):
        raise Refusal("walk has a path, or steps with forward, side and turn, not both; survey goes with steps")
    legs = doc["path"]
    if not isinstance(legs, list) or not 1 <= len(legs) <= LEGS_MAX:
        raise Refusal(f"walk.path is a list of 1 to {LEGS_MAX} legs, each {{ahead_m}}, {{left_m}} or {{turn_deg}}, with speed if you like")
    out, long = [], 0.0
    for i, leg in enumerate(legs):
        _only(f"path[{i}]", leg, "ahead_m", "left_m", "turn_deg", "speed")
        named = [k for k in ("ahead_m", "left_m", "turn_deg") if k in leg]
        if len(named) != 1:
            raise Refusal(f"path[{i}] names one of ahead_m, left_m and turn_deg")
        kind, far = named[0].split("_")[0], float(leg[named[0]])
        far = math.radians(far) if kind == "turn" else far
        if not (0.05 <= abs(far) <= (4 * math.pi if kind == "turn" else LEG_MOST_M)):
            raise Refusal(f"path[{i}] is 0.05 to {LEG_MOST_M:g} m, or 3 to 720 degrees, either way")
        most, speed = 0.25 if kind == "ahead" and far < 0 else FASTEST[kind], float(leg.get("speed", PACE[kind] if far > 0 or kind != "ahead" else 0.2))
        if not 0.05 <= speed <= most:
            raise Refusal(f"path[{i}].speed is 0.05 to {most} for this leg: the policy goes no faster that way with room left to correct it")
        out.append((kind, far, speed))
        long += abs(far) / speed
    if long > PATH_MOST_S:
        raise Refusal(f"the path takes {long:.0f} s; at most {PATH_MOST_S:g}")
    return out


class Follow:
    """The loop round the policy: a target that moves along the legs, and the speed that brings the pelvis to it."""

    def __init__(self, legs: list, at: np.ndarray, yaw: float):
        self.legs, self.i, self.gone, self.waited = legs, 0, 0.0, 0.0
        self.at, self.yaw, self.begun = at.copy(), yaw, (at.copy(), yaw)
        self.stay, self.rows, self.wide = np.zeros(2), [], 0.0
        self.seen, self.said = (at.copy(), yaw), np.zeros(3)

    def done(self) -> bool:
        return self.i >= len(self.legs)

    def ask(self, pos: np.ndarray, yaw: float, dt: float) -> np.ndarray:
        """The command [ahead, left, turn] for this instant."""
        real, mix = (pos, yaw), min(1.0, dt / max(SMOOTH_S, 1e-6))
        self.seen = self.seen[0] + (pos - self.seen[0]) * mix, self.seen[1] + wrap(yaw - self.seen[1]) * mix
        pos, yaw = self.seen
        push = np.zeros(3)
        kind = None
        if not self.done():
            kind, far, speed = self.legs[self.i]
            pace = min(speed, 0.6 * math.sqrt(max(0.0, abs(far) - self.gone)) + 0.03)     # it slows into the end of a leg
            step = min(pace * dt, abs(far) - self.gone)
            if np.linalg.norm(self.at - pos) > WAIT_M or abs(wrap(self.yaw - yaw)) > WAIT_RAD:
                step = 0.0                                                    # the target waits for a robot that was pushed off
            self.gone += step
            sign = math.copysign(1.0, far)
            c, s = math.cos(self.yaw), math.sin(self.yaw)
            if kind == "turn":
                self.yaw += sign * step
                push[2] = sign * step / dt
            else:
                way = np.array([c, s]) if kind == "ahead" else np.array([-s, c])
                self.at = self.at + way * sign * step
                push[0 if kind == "ahead" else 1] = sign * step / dt
        gap, turn = self.at - pos, wrap(self.yaw - yaw)
        c, s = math.cos(yaw), math.sin(yaw)
        near = np.array([c * gap[0] + s * gap[1], -s * gap[0] + c * gap[1]])
        self.stay = np.clip(self.stay + STAY_GAIN * near * dt, -HELP, HELP)
        want = push + [*np.clip(NEAR_GAIN * near + self.stay, -HELP, HELP), min(0.4, max(-0.4, HEAD_GAIN * turn))]
        want = want + [-TURN_AHEAD * abs(want[2]), TURN_ASIDE * want[2], 0.0]
        out = np.array([np.interp(v, [b for _, b in REAL[k]], [a for a, _ in REAL[k]]) for v, k in zip(want, ("ahead", "left", "turn"))])
        if kind is not None:
            start, was = self.begun
            along = np.array([math.cos(was), math.sin(was)]) if kind != "left" else np.array([-math.sin(was), math.cos(was)])
            off = real[0] - start
            self.wide = max(self.wide, float(np.linalg.norm(off)) if kind == "turn" else abs(float(along[0] * off[1] - along[1] * off[0])))
            if self.gone >= abs(far) - 1e-9:
                self.waited += dt
                if (np.linalg.norm(gap) < THERE_M and abs(turn) < THERE_RAD) or self.waited > 3:
                    self.close()
        self.said = self.said + np.clip(np.clip(out, (-1.0, -0.5, -1.0), (1.0, 0.5, 1.0)) - self.said, -CHANGE * dt, CHANGE * dt)
        return self.said.copy()

    def near(self) -> bool:
        """Is the robot, sway apart, where the path ends?"""
        return bool(np.linalg.norm(self.at - self.seen[0]) < THERE_M and abs(wrap(self.yaw - self.seen[1])) < THERE_RAD)

    def close(self) -> None:
        self.i, self.gone, self.waited = self.i + 1, 0.0, 0.0
        self.rows.append({"wide": self.wide, "start": self.begun[0], "want": (self.at.copy(), self.yaw), "yaw0": self.begun[1]})
        self.begun, self.wide = (self.at.copy(), self.yaw), 0.0

    def report(self, pos: np.ndarray, yaw: float, reached: list) -> list[dict[str, Any]]:
        """Each leg: what was asked, how far off the pelvis was at its end, and how far it strayed from the line on the way."""
        out = []
        for i, ((kind, far, speed), row) in enumerate(zip(self.legs, self.rows)):
            at, face = reached[i] if i + 1 < len(self.legs) else (pos, yaw)
            off, turn = float(np.linalg.norm(at - row["want"][0])), abs(math.degrees(wrap(face - row["want"][1])))
            size = abs(math.degrees(far)) if kind == "turn" else abs(far)
            out.append({"leg": f"{kind}_{'deg' if kind == 'turn' else 'm'}", "asked": round(math.degrees(far) if kind == "turn" else far, 3), "speed": speed,
                        "end_off_m": round(off, 4), "end_turned_off_deg": round(turn, 2), "strayed_m": round(row["wide"], 4),
                        "off_share": round(turn / size if kind == "turn" else max(off, row["wide"]) / size, 4),
                        **({"on_the_spot": bool(row["wide"] <= SPOT_M)} if kind == "turn" else {})})
        return out


def wrap(a: float) -> float:
    return (a + math.pi) % (2 * math.pi) - math.pi


def read_walk(doc: Mapping[str, Any]) -> dict[str, Any]:
    _only("walk", doc, "steps", "forward", "side", "turn", "stand_s", "stop_s", "pushes", "survey", "path", "off_max")
    path = read_path(doc) if "path" in doc else None
    if path:
        doc = {**doc, "steps": 1}
    steps = doc.get("steps", 5)
    if not isinstance(steps, int) or isinstance(steps, bool) or not 0 <= steps <= STEPS_MAX:
        raise Refusal(f"walk.steps is a whole number from 0 (stand) to {STEPS_MAX}")
    command = [float(doc.get(k, v)) for k, v in (("forward", 0.5), ("side", 0.0), ("turn", 0.0))]
    for value, most, name in zip(command, (1.0, 0.5, 1.0), ("forward", "side", "turn")):
        if not abs(value) <= most:
            raise Refusal(f"walk.{name} is at most {most} either way, the range the policy was trained on")
    if steps and max(abs(c) for c in command) < 0.1:
        raise Refusal("walk asks for steps at no speed: give forward, side or turn")
    out = {"path": path, "off_max": float(doc.get("off_max", 0.05)), "steps": steps, "command": np.array(command), "stand_s": float(doc.get("stand_s", 1.0)), "stop_s": float(doc.get("stop_s", 3.0)),
           "pushes": [], "survey": None}
    if not (0 <= out["stand_s"] <= 30 and 0.5 <= out["stop_s"] <= 60):
        raise Refusal("walk.stand_s is 0 to 30 seconds and stop_s 0.5 to 60")
    out["most_s"] = sum(abs(far) / speed * 1.1 + 6 for _, far, speed in path) + 16 if path else 2.0 * steps + 6
    pushes = doc.get("pushes", [])
    if not isinstance(pushes, list) or len(pushes) > PUSHES_MAX:
        raise Refusal(f"walk.pushes is a list of at most {PUSHES_MAX}")
    for i, p in enumerate(pushes):
        _only(f"pushes[{i}]", p, "at_s", "toward", "impulse_Ns", "seconds")
        out["pushes"].append((float(p.get("at_s", 0)), _toward(p.get("toward", [1, 0]), f"pushes[{i}].toward"), float(p["impulse_Ns"]),
                              max(0.002, float(p.get("seconds", 0.1)))))
    if doc.get("survey") is not None:
        s = doc["survey"]
        _only("survey", s, "at_s", "toward", "most_Ns", "seconds")
        ways = s.get("toward", [[1, 0], [-1, 0], [0, 1], [0, -1]])
        if not isinstance(ways, list) or not 1 <= len(ways) <= 8:
            raise Refusal("survey.toward is a list of 1 to 8 directions [forward, left]")
        out["survey"] = {"at_s": s.get("at_s"), "toward": [_toward(w, "survey.toward") for w in ways], "most": float(s.get("most_Ns", 80)),
                         "seconds": max(0.002, float(s.get("seconds", 0.1)))}
    return out


def go(w: Walker, start: np.ndarray, plan: Mapping[str, Any], pushes: list, fps: float, tune: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """One run from ``start``. Phases: stand, walk, tread (the policy at no speed), stand."""
    mj, m, d = w.mj, w.m, w.d
    tune = {"early": 1, "near": 0.03, "late_s": 0.0, **(tune or {})}
    mj.mj_resetData(m, d)
    d.qpos[:] = start
    fingers = d.ctrl.copy()
    for a in range(m.nu):
        if int(m.actuator_trntype[a]) == int(mj.mjtTrn.mjTRN_JOINT) and m.actuator_biasprm[a, 1] < 0:
            fingers[a] = d.qpos[int(m.jnt_qposadr[int(m.actuator_trnid[a, 0])])]
    d.ctrl[:] = fingers
    w.set_soft(0.0)
    d.ctrl[w.act] = w.pose
    mj.mj_forward(m, d)
    dt, high = float(m.opt.timestep), float(d.xpos[w.root][2])
    upright = d.xmat[w.root].reshape(3, 3)[:, 2].copy()        # a stand may begin bent over: it falls when it leaves that
    ahead0, side0 = w.heading(), None
    side0 = np.array([-ahead0[1], ahead0[0]])
    keep = max(1, int(round(1 / fps / dt)))
    rows: dict[str, list] = {k: [] for k in ("t", "qpos", "qvel", "ctrl", "share")}
    phase, last, target = np.array([0.0, math.pi]), np.zeros(len(JOINTS)), w.pose.copy()
    mode, steps, taps = "stand", [], 0
    held = w.pose.copy()
    weight, bore = 9.81 * float(sum(m.body_mass[b] for b in w.own)), [d.xpos[f][:2].copy() for f in w.feet]
    down, planted, air = [True, True], [d.xpos[f][:2].copy() for f in w.feet], [0.0, 0.0]
    peak, low, lean, slip, hits, fell = np.zeros(len(JOINTS)), 1.0, 0.0, np.zeros(2), {}, None
    walk_from = walk_to = slow_at = None
    marks, flat_out = {"stand": 0.0}, np.zeros(len(JOINTS))
    end = None
    follow, reached, tries = None, [], 0
    k = 0
    while True:
        t = k * dt
        if mode == "stand" and walk_from is None and plan["steps"] and t >= plan["stand_s"] - 1e-9:
            mode, walk_from = "walk", (t, d.xpos[w.root][:2].copy())
            marks["walk"] = round(t, 3)
        if end is None and not plan["steps"]:
            end = plan["stand_s"] + plan["stop_s"]
        if end is not None and t >= end - 1e-9:
            break
        if k % w.every == 0:
            if mode in ("walk", "tread"):
                command = plan["command"].copy() if mode == "walk" else np.zeros(3)
                if plan["path"]:
                    x, here = w.heading(), d.xpos[w.root][:2].copy()
                    yaw = math.atan2(x[1], x[0])
                    if follow is None:
                        follow = Follow(plan["path"], here, yaw)
                    command = follow.ask(here, yaw, CONTROL_S)
                    if len(follow.rows) > len(reached):
                        reached.append((here, yaw))
                        if follow.done():
                            slow_at = t
                elif not plan["command"][2]:                   # keep to the line and the heading it set out on
                    now = w.heading()
                    off = math.atan2(float(now @ side0), float(now @ ahead0))
                    wide = float((d.xpos[w.root][:2] - walk_from[1]) @ side0) - plan["command"][1] * (t - walk_from[0] if mode == "walk" else walk_to[0] - walk_from[0])
                    command[2] = min(0.5, max(-0.5, -1.5 * off))
                    command[1] += min(0.2, max(-0.2, -0.8 * wide)) if mode == "walk" else 0.0
                last = w.policy(w.sense(command, last, phase))
                aim = w.pose + ACTION * last
                share = min(1.0, (t - walk_from[0]) / BLEND_S)
                w.set_soft(share)
                target = w.pose + (aim - w.pose) * share if share < 1 else aim
                phase = np.mod(phase + 2 * math.pi * GAIT_HZ * CONTROL_S + math.pi, 2 * math.pi) - math.pi
            elif "stop" in marks or not plan["steps"] or walk_from is None:
                target = w.standing(held)
            d.ctrl[w.act] = target
        d.xfrc_applied[w.torso] = 0
        for at, way, impulse, long in pushes:
            if at <= t < at + long:
                d.xfrc_applied[w.torso, :2] = (ahead0 * way[0] + side0 * way[1]) * impulse / long
        mj.mj_step(m, d)
        k += 1
        if not np.isfinite(d.qpos).all():
            fell = {"at_s": round(t, 3), "why": "the simulation blew up"}
            break
        load, other = w.ground()
        for i, foot in enumerate(w.feet):
            at = d.xpos[foot][:2]
            if load[i] > 5:
                if not down[i]:
                    moved = at - planted[i]
                    if air[i] >= 0.08:
                        reach = float((at - d.xpos[w.feet[1 - i]][:2]) @ ahead0)
                        if np.linalg.norm(moved) >= STRIDE:
                            steps.append({"foot": ("left", "right")[i], "at_s": round(t, 3), "moved_m": round(float(np.linalg.norm(moved)), 4),
                                          "ahead_of_other_m": round(reach, 4), "air_s": round(air[i], 3)})
                            if mode == "walk" and not plan["path"] and slow_at is None and len(steps) >= plan["steps"] - tune["early"]:
                                slow_at = t + tune["late_s"]
                        elif mode == "tread":
                            taps += 1
                    planted[i] = at.copy()
                elif load[i] > 0.3 * weight:                 # a foot that carries the body; one that peels off may drag
                    slip[i] = max(slip[i], float(np.linalg.norm(at - bore[i])))
                if load[i] <= 0.3 * weight:
                    bore[i] = at.copy()
                down[i], air[i] = True, 0.0
            else:
                air[i], bore[i] = air[i] + dt, at.copy()     # what it travels in the air is no slip
                if air[i] > 0.03:
                    down[i] = False
        if mode == "walk" and slow_at is not None and t >= slow_at:
            mode, walk_to = "tread", (t, d.xpos[w.root][:2].copy())
            marks["tread"] = round(t, 3)
        if mode == "tread" and plan["path"] and load.min() > 40 and k % (3 * w.every) == 0 and np.linalg.norm(w.balance()) < 0.08 and (
                follow.near() or t > walk_to[0] + 10):
            tries += 1
            if w.would_stand():
                mode, held = "stand", w.take_hold()
                marks["stop"], end = round(t, 3), t + plan["stop_s"]
        if mode == "tread" and not plan["path"] and len(steps) >= plan["steps"] and load.min() > 40 and k % w.every == 0 and np.linalg.norm(w.balance()) < tune["near"]:
            mode, held = "stand", w.take_hold()
            marks["stop"], end = round(t, 3), t + plan["stop_s"]
        if walk_from is not None and end is None and t > walk_from[0] + plan["most_s"]:
            end = t
        for a, b, force in other:
            pair = tuple(sorted((_name(mj, m, "BODY", a), _name(mj, m, "BODY", b))))
            hit = hits.setdefault(pair, {"bodies": list(pair), "at_s": round(t, 3), "force_N": 0.0})
            hit["force_N"] = round(max(hit["force_N"], force), 2)
        share = np.abs(d.actuator_force[w.act]) / w.limit
        peak, flat_out = np.maximum(peak, share), flat_out + (share > 0.999) * dt
        up = float(d.xmat[w.root].reshape(3, 3)[:, 2] @ upright)
        low, lean = min(low, float(d.xpos[w.root][2]) / high), max(lean, math.degrees(math.acos(max(-1.0, min(1.0, up)))))
        if k % keep == 0:
            for key, value in (("t", d.time), ("qpos", d.qpos.copy()), ("qvel", d.qvel.copy()), ("ctrl", d.ctrl.copy()),
                               ("share", np.abs(d.actuator_force[w.act]) / w.limit)):
                rows[key].append(value)
        if low < 0.7 or lean > 45:
            fell = {"at_s": round(t, 3), "why": f"the pelvis is at {low:.0%} of its height and leans {lean:.0f} degrees"}
            break
    drift = float(np.linalg.norm(d.qvel[w.freed:w.freed + 2]))
    out = {"steps": steps, "marks": marks, "fell": fell, "height_share": round(low, 4), "lean_deg": round(lean, 2),
           "slip_m": round(float(slip.max()), 4), "end_speed_m_s": round(drift, 4), "mode": mode, "taps": taps,
           "motor_peak": round(float(peak.max()), 4), "motor_joint": JOINTS[int(peak.argmax())], "leg_peak": round(float(peak[:15].max()), 4),
           "at_limit": {j: round(float(s), 3) for j, s in zip(JOINTS, flat_out) if s > 0},
           "motors": dict(zip(JOINTS, np.round(peak, 4).tolist())),
           "hits": list(hits.values()), "seconds": round(k * dt, 3), "rows": rows}
    if follow is not None:
        x = w.heading()
        out["stops_tried"] = tries
        out["legs"] = follow.report(d.xpos[w.root][:2].copy(), math.atan2(x[1], x[0]), reached)
    if walk_from is not None:
        a, b = walk_from, walk_to or (k * dt, d.xpos[w.root][:2].copy())
        out["held"] = mode == "stand" and marks.get("stop") is not None
        out["walked_m"] = round(float((d.xpos[w.root][:2] - a[1]) @ ahead0), 4)
        out["aside_m"] = round(float((d.xpos[w.root][:2] - a[1]) @ side0), 4)
        out["speed_m_s"] = round(float(np.linalg.norm(b[1] - a[1])) / max(dt, b[0] - a[0]), 4)
    return out


def seat(w: Walker) -> np.ndarray:
    """The start: where the model's keyframe puts the robot, knees bent, its soles at the height they had there."""
    mj, m, d = w.mj, w.m, w.d
    mj.mj_resetDataKeyframe(m, d, 0) if m.nkey else mj.mj_resetData(m, d)
    mj.mj_kinematics(m, d)
    sole = min(d.xpos[f][2] for f in w.feet)
    yaw = w.heading()
    d.qpos[w.qadr] = w.pose
    half = math.atan2(yaw[1], yaw[0]) / 2
    d.qpos[w.free + 3:w.free + 7] = [math.cos(half), 0, 0, math.sin(half)]
    mj.mj_kinematics(m, d)
    d.qpos[w.free + 2] += sole - min(d.xpos[f][2] for f in w.feet)
    return d.qpos.copy()


def floored(mj: Any, path: str) -> tuple[Any, bool]:
    """The model, with a floor under it where it has none (a robot's own file does not)."""
    try:
        spec = mj.MjSpec.from_file(str(path))
    except Exception as error:  # noqa: BLE001 - MuJoCo's parser line is the message
        raise Failure(f"MODEL_DOES_NOT_COMPILE: {path}: {str(error)[:300]}") from None
    bare = not any(int(g.type) in (int(mj.mjtGeom.mjGEOM_PLANE), int(mj.mjtGeom.mjGEOM_HFIELD)) for g in spec.worldbody.geoms)
    if bare:
        spec.worldbody.add_geom(name="walk_floor", type=mj.mjtGeom.mjGEOM_PLANE, size=[20, 20, 0.1])
    spec.option.timestep = min(float(spec.option.timestep), 0.002)
    try:
        return spec.compile(), bare
    except Exception as error:  # noqa: BLE001
        raise Failure(f"MODEL_DOES_NOT_COMPILE: {path}: {str(error)[:300]}") from None


def on_path(run: Mapping[str, Any], plan: Mapping[str, Any]) -> bool:
    legs = run.get("legs", [])
    return len(legs) == len(plan["path"]) and all(leg["off_share"] <= plan["off_max"] and leg.get("on_the_spot", True) for leg in legs)


def good(run: Mapping[str, Any], plan: Mapping[str, Any]) -> bool:
    if plan["path"]:
        return run["fell"] is None and run["held"] and run["end_speed_m_s"] < 0.05 and on_path(run, plan)
    return run["fell"] is None and len(run["steps"]) == plan["steps"] and (not plan["steps"] or run["held"]) and run["end_speed_m_s"] < 0.05


def rehearse(w: Walker, start: np.ndarray, plan: Mapping[str, Any], fps: float) -> tuple[dict[str, Any], dict[str, Any], list]:
    """The run whose stop gives the count: how many steps early it slows, how long after that landing, and how near the
    balance point must be."""
    if not plan["steps"]:
        return go(w, start, plan, plan["pushes"], fps), {}, []
    tried, best = [], None
    if plan["path"]:                                       # the loop decides where it stops, and tries each stop on a copy first
        return go(w, start, plan, plan["pushes"], fps), {}, []
    for near, late in ((n, a) for n in (0.05, 0.03) for a in (0.0, 0.1, 0.2)):
        for early in (e for e in (1, 2, 3, 0) if e <= plan["steps"]):
            tune = {"early": early, "near": near, "late_s": late}
            run = go(w, start, plan, plan["pushes"], fps, tune)
            legs = [j for j in run["at_limit"] if j in JOINTS[:15]]
            tried.append({**tune, "steps": len(run["steps"]), "fell": run["fell"] is not None, "at_limit": legs, "ok": good(run, plan) and not legs})
            rank = (run["fell"] is None, -abs(len(run["steps"]) - plan["steps"]), run["held"], not legs)
            if best is None or rank > best[0]:
                best = (rank, run, tune)
            if tried[-1]["ok"]:
                return run, tune, tried
    return best[1], best[2], tried


def survey(w: Walker, start: np.ndarray, plan: Mapping[str, Any], tune: Mapping[str, Any]) -> list[dict[str, Any]]:
    """For each direction the largest push the robot stands or walks on after, by halving, to 1 newton second."""
    s, rows = plan["survey"], []
    mass = float(sum(w.m.body_mass[b] for b in w.own))
    at = float(s["at_s"]) if s["at_s"] is not None else plan["stand_s"] + (0.8 if plan["steps"] else 0.0)

    def stays(way: np.ndarray, impulse: float) -> bool:
        return go(w, start, plan, [(at, way, impulse, s["seconds"])], 10, tune)["fell"] is None

    for way in s["toward"]:
        lo, hi = 0.0, s["most"]
        if stays(way, hi):
            lo = hi
        while hi - lo > 1.0:
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if stays(way, mid) else (lo, mid)
        rows.append({"toward": np.round(way, 4).tolist(), "at_s": round(at, 3), "seconds": s["seconds"], "stays_up_Ns": round(lo, 2),
                     "falls_Ns": None if lo == hi else round(hi, 2), "speed_change_m_s": round(lo / mass, 3)})
    return rows


def walk(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    _only("params", params, "model", "walk", "fps")
    try:
        import mujoco as mj  # noqa: PLC0415
    except ImportError:
        raise Absent("this interpreter has no mujoco") from None
    plan = read_walk(_load(params["walk"]))
    m, bare = floored(mj, str(params["model"]))
    w = Walker(mj, m, Policy(Path(os.environ.get("RENDER_ROBOT_MODELS", ROBOT_MODELS)) / POLICY))
    start, fps = seat(w), float(params.get("fps", 50))
    run, tune, tried = rehearse(w, start, plan, fps)
    rows = run.pop("rows")
    pushed = survey(w, start, plan, tune) if plan["survey"] else None
    hits = [h for h in run["hits"] if not _hand_only(h["bodies"])]
    touched = {j: s for j, s in run["at_limit"].items() if j in JOINTS[:15]}
    checks = [("stays_up", run["fell"] is None, run["fell"], "the pelvis kept 70 % of its height and leaned at most 45 degrees to the end"),
              ("steps", len(run["steps"]) == plan["steps"], len(run["steps"]), f"{plan['steps']} steps asked for") if not plan["path"] else
              ("on_path", on_path(run, plan), max((leg["off_share"] for leg in run.get("legs", [])), default=None),
               f"each leg ended, and stayed, within {plan['off_max']:.0%} of its own length of the path asked; a turn wandered at most {SPOT_M} m"),
              ("stops", run["fell"] is None and run["end_speed_m_s"] < 0.05 and (not plan["steps"] or run["held"]), run["end_speed_m_s"],
               "it ends at rest on its own servos, under 0.05 m/s"),
              ("feet_only", not hits, len(hits), "nothing but the feet touched anything"),
              ("motors", not touched, touched, "no leg or waist motor touched its limit, not for one simulation step (seconds at it, by joint)")]
    warnings = [f"MOTOR_AT_LIMIT: {j} for {s} s" for j, s in run["at_limit"].items()]
    lengths = [s["ahead_of_other_m"] for s in run["steps"]]
    report = {"schema": "render.robot_walk.v1", "verdict": "pass" if all(c[1] for c in checks) else "fail", "failed": [c[0] for c in checks if not c[1]],
              "checks": [{"id": a, "ok": bool(b), "value": c, "note": e} for a, b, c, e in checks], **run, "hits": hits, "warnings": warnings,
              "motor_reserve": {j: round(1 - p, 4) for j, p in run["motors"].items()},
              "step_length_m": {"longest": max(lengths), "mean": round(sum(lengths) / len(lengths), 4)} if lengths else None,
              "asked": {"steps": plan["steps"], "forward": plan["command"][0], "side": plan["command"][1], "turn": plan["command"][2]} if not plan["path"] else {"path": [[a, round(b, 4), c] for a, b, c in plan["path"]]},
              "rehearsed": tried, "stop": tune, "survey": pushed, "floor_added": bare, "mass_kg": round(float(sum(m.body_mass[b] for b in w.own)), 3),
              "controller": "MuJoCo Playground G1 joystick policy (Apache-2.0), 50 Hz, on servos of 75 N m/rad (ankles 20 and 2)"
              + ("; a position loop of ours round it: the policy alone drifts off a path" if plan["path"] else ""),
              "next": "task.check and physics.keys read out/rows.npz with the model you sent"}
    OUT.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(OUT / "rows.npz", row_id=np.array(["walk"]), t=np.asarray(rows["t"]), qpos=np.asarray(rows["qpos"])[None],
                        qvel=np.asarray(rows["qvel"])[None], ctrl=np.asarray(rows["ctrl"])[None], motor_share=np.asarray(rows["share"])[None])
    (OUT / "walk.json").write_text(json.dumps(report, indent=1) + "\n")
    return {k: report[k] for k in ("verdict", "failed", "seconds", "speed_m_s") if k in report} | {"steps": len(run["steps"])}


def _hand_only(pair: list[str]) -> bool:
    """The model's own fingers rest on their own hand from the first instant: that is no touch worth a line."""
    return all("hand" in b or "wrist" in b for b in pair) and len({b.split("_")[0] for b in pair}) == 1
