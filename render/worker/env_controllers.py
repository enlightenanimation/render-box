"""Scripted and planning controllers for ``env.rollout``, written as data (``policy.json``), with no training.

They answer one question: does an environment run, and can its task be done at all? But for ``policy`` they are no learned policies. Each
reads the simulator's own state (``READS``), which a policy that sees only ``observe.json`` does not, so a success rate from
here is never comparable with a published learned policy's. ``kind`` is one of:

- ``zero``: the action nearest to 0 inside the action's range, every step.
- ``random``: a uniform draw of the action's range each step, from ``seed`` and the episode.
- ``steps``: a hand moved through ``steps``, one after the other (a pick, a push, a drawer pulled). ``hand`` is the body or
  site that is steered, ``tool`` the working point in its frame, ``speed`` in m/s, ``grip`` ``{actuators, open, shut}``,
  and ``align`` rows of ``[axis in the hand's frame, direction]`` to keep: a direction is a world vector or ``{of: body, axis}``, that
  body's own axis as the step begins; a third entry ``n`` takes the nearest of ``n`` equal turns about the vertical, or the opposite direction when ``n`` is even (2 for
  the two fingers of a gripper, 4 for a cube). A step has a goal, one of
  ``at`` (a body, a site or ``[x, y, z]``) or ``push`` ``{object, goal, gap}`` (the point ``gap`` behind the object on the line to its
  goal), ``plus`` (added, metres), ``local`` (added in the goal body's own frame), ``carry`` (an object held in the hand: it goes to the goal, not the hand), ``by`` (a move
  relative to where the step began, instead of a goal), ``grip`` ``open`` or ``shut``, ``tol`` (metres), ``hold_s`` (stay so
  long once there), ``for_s`` (go on after this long anyway) and ``until`` (an atom of the package's predicate form).
  The last step is held to the end. Arms driven by joints are steered by inverse kinematics on the arm's own model.
- ``route``: a body on motors or position actuators along x and y, sent to ``goal`` through ``cells`` (the free places of a
  maze, or ``suite`` for the maze the suite built) by the shortest way from cell to cell; ``reach`` is how far apart two joined cells are, ``kp`` and ``kd`` the servo.
- ``sampling``: predictive sampling (Howell and others, 2022, "Predictive Sampling", the plainest planner of MuJoCo MPC). Every ``replan`` steps it
  tries ``samples`` spline plans of ``knots`` points over ``horizon_s`` in the simulator itself, from the present state, and
  follows the best. It maximises the environment's own reward, or ``objective`` (reward terms of the package form) when the
  task has only a predicate. ``noise`` is the spread as a share of the action's range, ``around`` ``pose`` starts from the
  joints' present positions and a list from that action, ``fall`` is what each step after a termination costs.
- ``expert``: the scripted policy the suite itself ships, where its world has one (``ci/benchmark_run.py`` with a suite's own code).
- ``policy``: a walking network of MuJoCo Playground from the image, by ``file`` name; see ``_Policy`` for what it reads.
"""
from __future__ import annotations

import heapq
import math
from typing import Any, Mapping

import mujoco
import numpy as np

KINDS = ("zero", "random", "steps", "route", "sampling", "expert", "policy")
READS = {"zero": "nothing", "random": "nothing", "steps": "simulator state", "route": "simulator state",
         "sampling": "simulator state and the simulator as its model", "expert": "what the suite gives its own scripted policy",
         "policy": "a trained network: body speed, turn rate, tilt, joints and its last answer"}
POLICIES = "/opt/tools/share/robot-models/playground_policies"
KEYS = {"zero": set(), "expert": set(), "policy": {"file", "imu", "pose", "scale", "command"}, "random": {"seed"},
        "steps": {"hand", "tool", "speed", "grip", "align", "arm", "steps"},
        "route": {"body", "goal", "cells", "reach", "kp", "kd", "actuators"},
        "sampling": {"samples", "horizon_s", "knots", "replan", "noise", "around", "fall", "objective", "seed"}}
STEP_KEYS = {"at", "push", "plus", "local", "carry", "by", "grip", "tol", "hold_s", "for_s", "until", "name", "speed", "align"}
IK_ROUNDS, IK_DAMPING, IK_STEP = 12, 1e-2, 0.2
INTEGRAL, INTEGRAL_MAX = 2.0, 0.25          # what holds a joint servo on its target against gravity, at rest only: 1/s, radians
SAMPLES_MAX, HORIZON_MAX = 512, 400


class Refusal(ValueError):
    """A controller file that cannot be run as written."""


def check(doc: Mapping[str, Any]) -> str:
    """The file's kind, or a refusal that names what is wrong."""
    kind = doc.get("kind")
    if kind not in KINDS:
        raise Refusal(f"controller kind is {kind!r}: one of {', '.join(KINDS)}")
    odd = sorted(set(doc) - KEYS[kind] - {"kind", "act_dim", "note"})
    if odd:
        raise Refusal(f"controller {kind}: {odd[0]} is not one of {', '.join(sorted(KEYS[kind])) or 'its keys (it has none)'}")
    if kind == "steps":
        steps = doc.get("steps")
        if not isinstance(steps, list) or not steps or "hand" not in doc:
            raise Refusal("controller steps: give hand and a list of steps")
        for k, step in enumerate(steps):
            odd = sorted(set(step) - STEP_KEYS)
            if odd:
                raise Refusal(f"controller steps, step {k}: {odd[0]} is not one of {', '.join(sorted(STEP_KEYS))}")
            if sum(key in step for key in ("at", "push", "by")) > 1:
                raise Refusal(f"controller steps, step {k}: give one of at, push or by")
            if "local" in step and not str(step.get("at", "")).startswith("body:"):
                raise Refusal(f"controller steps, step {k}: local goes with at a body")
            if step.get("grip") is not None and "grip" not in doc:
                raise Refusal(f"controller steps, step {k} grips and the file names no grip")
    if kind == "policy" and (not {"file", "imu", "pose", "command"} <= set(doc) or "/" in str(doc["file"])):
        raise Refusal("controller policy: give file (a network's name), imu, pose and command")
    if kind == "route" and not {"body", "goal", "cells"} <= set(doc):
        raise Refusal("controller route: give body, goal and cells")
    if kind == "sampling" and (not 2 <= int(doc.get("samples", 32)) <= SAMPLES_MAX or float(doc.get("horizon_s", 0.6)) <= 0):
        raise Refusal(f"controller sampling: samples is 2 to {SAMPLES_MAX} and horizon_s above 0")
    return kind


def build(doc: Mapping[str, Any], world: Any) -> Any:
    """The controller of ``doc`` for ``world``: ``reset(episode)``, then ``act(step)`` before each control step.

    ``world`` is ``rbenv.Core`` or anything with its ``model``, ``data``, ``low``, ``high``, ``control_s``, ``mode``,
    ``snapshot``, ``restore`` and ``advance``."""
    return {"zero": _Zero, "random": _Random, "steps": _Steps, "route": _Route, "sampling": _Sampling, "expert": _Expert, "policy": _Policy}[check(doc)](doc, world)


class _Expert:
    """The scripted way the suite itself ships: ``world.expert()``, called on what the world showed last."""

    def __init__(self, doc: Mapping[str, Any], world: Any) -> None:
        if not hasattr(world, "expert"):
            raise Refusal("controller expert: this environment ships no scripted expert of its own")
        self.world = world

    def reset(self, episode: int) -> None:
        pass

    def act(self, step: int) -> np.ndarray:
        return self.world.expert()


class _Policy:
    """A walking network MuJoCo Playground trained and ships (Apache-2.0), read as its own ``sim2sim`` scripts read it: the speed and turn
    rate at the ``imu`` site in the site's frame, which way is down, the joints from ``pose``, their speeds, the last answer and ``command``
    (metres a second ahead and left, radians a second); the answer times ``scale`` on top of ``pose`` is the joint target."""

    def __init__(self, doc: Mapping[str, Any], world: Any) -> None:
        from pathlib import Path  # noqa: PLC0415

        from robot_walk import Absent, Failure, Policy  # noqa: PLC0415

        try:
            self.net = Policy(Path(POLICIES) / doc["file"])
        except (Absent, Failure) as error:
            raise Refusal(f"controller policy: {error}") from None
        self.world, self.scale = world, float(doc.get("scale", 0.5))
        self.pose, self.command = np.asarray(doc["pose"], dtype=float), np.asarray(doc["command"], dtype=float)
        if len(self.pose) != len(world.low) or len(self.net.mean) != 12 + 3 * len(self.pose):
            raise Refusal("controller policy: the network, the pose and the robot differ in their number of joints")
        self.site = world._id("site", doc["imu"].partition(":")[2])
        joints = world.model.actuator_trnid[world.actuators, 0]
        self.qadr, self.dofs = world.model.jnt_qposadr[joints], world.model.jnt_dofadr[joints]

    def reset(self, episode: int) -> None:
        self.last = np.zeros(len(self.pose))

    def act(self, step: int) -> np.ndarray:
        data, moving = self.world.data, np.zeros(6)
        mujoco.mj_objectVelocity(self.world.model, data, mujoco.mjtObj.mjOBJ_SITE, self.site, moving, 1)
        down = -data.site_xmat[self.site].reshape(3, 3)[2]
        self.last = self.net(np.concatenate([moving[3:], moving[:3], down, data.qpos[self.qadr] - self.pose, data.qvel[self.dofs], self.last, self.command]))
        return self.pose + self.scale * self.last


class _Zero:
    def __init__(self, doc: Mapping[str, Any], world: Any) -> None:
        self.action = np.clip(np.zeros(len(world.low)), world.low, world.high)

    def reset(self, episode: int) -> None:
        pass

    def act(self, step: int) -> np.ndarray:
        return self.action


class _Random:
    def __init__(self, doc: Mapping[str, Any], world: Any) -> None:
        self.world, self.seed = world, int(doc.get("seed", 0))
        self.rng = np.random.default_rng(self.seed)

    def reset(self, episode: int) -> None:
        self.rng = np.random.default_rng([self.seed, episode])

    def act(self, step: int) -> np.ndarray:
        return self.rng.uniform(self.world.low, self.world.high)


# --- a hand through steps ------------------------------------------------------------------------------------------


def _slew(now: np.ndarray, goal: np.ndarray, reach: float) -> np.ndarray:
    gap = goal - now
    far = float(np.linalg.norm(gap))
    return goal.copy() if far <= reach else now + gap * (reach / far)


class _Steps:
    def __init__(self, doc: Mapping[str, Any], world: Any) -> None:
        self.doc, self.world, self.model, self.data = doc, world, world.model, world.data
        self.tool = np.asarray(doc.get("tool", (0, 0, 0)), dtype=float)
        self.speed = float(doc.get("speed", 0.25))
        self.kind, _, name = doc["hand"].partition(":")
        if self.kind not in ("body", "site"):
            raise Refusal("controller steps: hand is body:<name> or site:<name>")
        self.hand = world._id(self.kind, name)
        self.body = self.hand if self.kind == "body" else int(self.model.site_bodyid[self.hand])
        self.grip = doc.get("grip")
        self.task = world.mode in ("ik_pose", "osc_pose", "mocap_weld")
        names = list(world.robot["actuators"])
        self.fingers = [] if not self.grip else [names.index(n) for n in self.grip["actuators"] if n in names]
        if not self.task:
            arm = [names.index(n) for n in doc["arm"]] if "arm" in doc else [k for k in range(len(names)) if k not in self.fingers]
            self.arm = np.array(arm)
            joints = [int(self.model.actuator_trnid[world.actuators[k], 0]) for k in arm]
            self.dofs = np.array([int(self.model.jnt_dofadr[j]) for j in joints])
            self.qadr = np.array([int(self.model.jnt_qposadr[j]) for j in joints])
            limited = np.array([bool(self.model.jnt_limited[j]) for j in joints])
            span = np.array([self.model.jnt_range[j] for j in joints])
            self.lo, self.hi = np.where(limited, span[:, 0], -np.inf), np.where(limited, span[:, 1], np.inf)
            if world.mode == "joint_position":        # never past what the action can ask
                self.lo, self.hi = np.maximum(self.lo, world.low[self.arm]), np.minimum(self.hi, world.high[self.arm])
            self.scratch = mujoco.MjData(self.model)
            self.gear = self.model.actuator_gear[[world.actuators[k] for k in arm], 0]
        else:
            self.scale = world.task_scale
            if self.kind != "site" or self.hand != world.hand or self.tool.any():
                raise Refusal("controller steps: a task-space controller steers its own end effector: hand is that site, with no tool")

    # where things are

    def _frame(self, data: Any) -> tuple[np.ndarray, np.ndarray]:
        turn = (data.xmat if self.kind == "body" else data.site_xmat)[self.hand].reshape(3, 3)
        return (data.xpos if self.kind == "body" else data.site_xpos)[self.hand] + turn @ self.tool, turn

    def reset(self, episode: int) -> None:
        self.index, self.begun, self.there, self.done = -1, 0, None, False
        self.point = self._frame(self.data)[0].copy()
        if not self.task:
            self.q = self.data.qpos[self.qadr].copy()
            self.home, self.lean = self.q.copy(), np.zeros(len(self.q))
        self.shut = False
        self._next(0)

    def _next(self, step: int) -> None:
        if self.index + 1 >= len(self.doc["steps"]):
            self.done = True
            return
        self.index += 1
        self.begun, self.there = step, None
        now = self.doc["steps"][self.index]
        self.start = self._frame(self.data)[0].copy()
        self.held = self.start - self.world._pos(now["carry"]) if "carry" in now else np.zeros(3)
        if now.get("grip") is not None:
            self.shut = now["grip"] == "shut"
        self.ways = [] if self.task else [self._way(row) for row in now.get("align", self.doc.get("align", ()))]

    def _way(self, row: Any) -> tuple[np.ndarray, np.ndarray]:
        """One row of ``align`` as the step begins: the axis in the hand's frame and the direction it is to keep."""
        axis, way = np.asarray(row[0], dtype=float), row[1]
        if isinstance(way, dict):
            way = self.data.xmat[self.world._id("body", way["of"].partition(":")[2])].reshape(3, 3) @ np.asarray(way["axis"], dtype=float)
        way = np.asarray(way, dtype=float)
        have = self._frame(self.data)[1] @ axis
        turns = [2 * math.pi * k / int(row[2]) for k in range(int(row[2]))] if len(row) > 2 else [0.0]
        ways = [np.array([math.cos(a) * way[0] - math.sin(a) * way[1], math.sin(a) * way[0] + math.cos(a) * way[1], way[2]]) for a in turns]
        ways += [-w for w in ways] if len(turns) % 2 == 0 else []
        return axis, max(ways, key=lambda w: float(w @ have))

    def _goal(self, step: Mapping[str, Any]) -> np.ndarray:
        plus = np.asarray(step.get("plus", (0, 0, 0)), dtype=float)
        if "by" in step:
            return self.start + np.asarray(step["by"], dtype=float)
        if "push" in step:
            thing, goal = self.world._pos(step["push"]["object"]), self.world._pos(step["push"]["goal"])
            way = (goal - thing) * (1, 1, 0)
            way /= max(float(np.linalg.norm(way)), 1e-9)
            off = (self._frame(self.data)[0] - thing) * (1, 1, 0)       # out of line, the hand backs off and comes round
            return thing - way * (float(step["push"]["gap"]) + 2 * float(np.linalg.norm(off - (off @ way) * way))) + plus
        if "local" in step:
            plus = plus + self.data.xmat[self.world._id("body", step["at"].partition(":")[2])].reshape(3, 3) @ np.asarray(step["local"], dtype=float)
        if "at" in step:
            place = self.world._pos(step["at"]) if isinstance(step["at"], str) else np.asarray(step["at"], dtype=float)
            return place + plus + self.held
        return self.start

    def act(self, step: int) -> np.ndarray:
        now = self.doc["steps"][self.index]
        here, _ = self._frame(self.data)
        goal = self._goal(now)
        if not self.done:
            spent = (step - self.begun) * self.world.control_s
            near = float(np.linalg.norm(goal - here)) < float(now.get("tol", 0.01))
            if near and self.there is None:
                self.there = step
            over = self.there is not None and (step - self.there) * self.world.control_s >= float(now.get("hold_s", 0.0))
            if "until" in now:
                over = self.world._atom(now["until"])
            if over or spent >= float(now.get("for_s", 6.0)):
                self._next(step)
                now = self.doc["steps"][self.index]
                goal = self._goal(now)
        self.point = _slew(self.point, goal, float(now.get("speed", self.speed)) * self.world.control_s)
        action = np.zeros(len(self.world.low))
        if self.task:
            action[:3] = np.clip((self.point - self.world.target) / self.scale, -1, 1)
            action[3:] = self.grip["shut" if self.shut else "open"] if self.grip else 0.0
            return action
        self._solve(self.ways)
        joints = self.data.qpos[self.qadr]
        if np.array_equal(self.point, goal):          # while the target moves, the servo's lag is no error to make up for
            self.lean = np.clip(self.lean + INTEGRAL * (self.q - joints) * self.world.control_s, -INTEGRAL_MAX, INTEGRAL_MAX)
        if self.world.mode == "joint_position":
            action[self.arm] = self.q + self.lean
        elif self.world.mode == "joint_velocity":
            action[self.arm] = (self.q - joints + self.lean) * 0.5 / self.world.control_s
        else:
            action[self.arm] = (400.0 * (self.q - joints) - 40.0 * self.data.qvel[self.dofs] + self.data.qfrc_bias[self.dofs]) / self.gear
        if self.fingers:
            action[self.fingers] = self.grip["shut" if self.shut else "open"]
        return action

    def _solve(self, align: Any) -> None:
        """The joints that put the tool on ``self.point`` with the asked directions: damped least squares, from the last answer."""
        self.scratch.qpos[:] = self.data.qpos
        jacp, jacr = np.zeros((3, self.model.nv)), np.zeros((3, self.model.nv))
        for _ in range(IK_ROUNDS):
            self.scratch.qpos[self.qadr] = self.q
            mujoco.mj_kinematics(self.model, self.scratch)
            mujoco.mj_comPos(self.model, self.scratch)
            here, turn = self._frame(self.scratch)
            mujoco.mj_jac(self.model, self.scratch, jacp, jacr, here, self.body)
            miss, rows = [self.point - here], [jacp[:, self.dofs]]
            if len(align):
                bend = np.zeros(3)
                for axis, way in align:
                    have, want = turn @ axis, way
                    cross = np.cross(have, want)
                    if float(have @ want) < -0.99:                    # exactly the other way: any turn helps
                        cross = np.array([1.0, 0.0, 0.0]) if abs(have[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
                    bend += cross
                miss.append(0.3 * bend)
                rows.append(0.3 * jacr[:, self.dofs])
            error, jac = np.concatenate(miss), np.concatenate(rows)
            if float(np.linalg.norm(error)) < 1e-4:
                break
            grip = np.linalg.solve(jac @ jac.T + IK_DAMPING ** 2 * np.eye(len(error)), np.column_stack([error, jac]))
            move = jac.T @ grip[:, 0]
            rest = 0.05 * (self.home - self.q)
            move = move + rest - jac.T @ (grip[:, 1:] @ rest)         # drift home where it does not move the hand
            self.q = np.clip(self.q + np.clip(move, -IK_STEP, IK_STEP), self.lo, self.hi)


# --- a body through a maze -----------------------------------------------------------------------------------------


class _Route:
    def __init__(self, doc: Mapping[str, Any], world: Any) -> None:
        self.doc, self.world = doc, world
        self.cells = np.asarray(world.cells() if doc["cells"] == "suite" else doc["cells"], dtype=float)
        self.reach, self.kp, self.kd = float(doc.get("reach", 1.01)), float(doc.get("kp", 4.0)), float(doc.get("kd", 1.0))
        self.took: list[int] = []

    def _nearest(self, place: np.ndarray) -> int:
        return int(np.argmin(np.linalg.norm(self.cells - place[:2], axis=1)))

    def _way(self, start: int, end: int) -> list[int]:
        best, queue = {start: (0.0, -1)}, [(0.0, start)]
        while queue:
            cost, at = heapq.heappop(queue)
            if at == end:
                break
            for to in range(len(self.cells)):
                gap = float(np.linalg.norm(self.cells[to] - self.cells[at]))
                if 0 < gap <= self.reach and cost + gap < best.get(to, (math.inf, 0))[0]:
                    best[to] = (cost + gap, at)
                    heapq.heappush(queue, (cost + gap, to))
        if end not in best:
            raise Refusal("controller route: no way joins the two cells")
        way = [end]
        while best[way[-1]][1] >= 0:
            way.append(best[way[-1]][1])
        return way[::-1]

    def reset(self, episode: int) -> None:
        self.way = self._way(self._nearest(self.world._pos(self.doc["body"])), self._nearest(self.world._pos(self.doc["goal"])))[1:]
        self.last = self.world._pos(self.doc["body"])[:2].copy()

    def act(self, step: int) -> np.ndarray:
        here, goal = self.world._pos(self.doc["body"])[:2], self.world._pos(self.doc["goal"])[:2]
        while len(self.way) and np.linalg.norm(self.cells[self.way[0]] - here) < 0.25 * self.reach:
            self.way.pop(0)
        to = self.cells[self.way[0]] if self.way else goal
        speed = (here - self.last) / self.world.control_s
        self.last = here.copy()
        return np.clip(self.kp * (to - here) - self.kd * speed, self.world.low, self.world.high)


# --- a planner that tries plans in the simulator --------------------------------------------------------------------


class _Sampling:
    def __init__(self, doc: Mapping[str, Any], world: Any) -> None:
        self.doc, self.world = doc, world
        self.samples, self.knots = int(doc.get("samples", 32)), max(int(doc.get("knots", 4)), 2)
        self.horizon = min(max(round(float(doc.get("horizon_s", 0.6)) / world.control_s), 2), HORIZON_MAX)
        self.replan = max(int(doc.get("replan", 1)), 1)
        self.spread = float(doc.get("noise", 0.2)) * (world.high - world.low)
        self.fall, self.seed = float(doc.get("fall", 0.0)), int(doc.get("seed", 0))
        self.objective = doc.get("objective")
        at = np.linspace(0, self.knots - 1, self.horizon)
        low = np.minimum(at.astype(int), self.knots - 2)
        self.blend = np.zeros((self.horizon, self.knots))             # plan [horizon, action] = blend @ knots
        self.blend[np.arange(self.horizon), low] = 1 - (at - low)
        self.blend[np.arange(self.horizon), low + 1] += at - low
        self.shift = self.replan * (self.knots - 1) / (self.horizon - 1)

    def reset(self, episode: int) -> None:
        self.rng = np.random.default_rng([self.seed, episode])
        first = np.zeros(len(self.world.low))
        if isinstance(self.doc.get("around"), list):
            first = np.asarray(self.doc["around"], dtype=float)
        elif self.doc.get("around") == "pose":
            model = self.world.model
            first = self.world.data.qpos[model.jnt_qposadr[model.actuator_trnid[self.world.actuators, 0]]].copy()
        self.best = np.tile(np.clip(first, self.world.low, self.world.high), (self.knots, 1))
        self.at = 0

    def _score(self, plan: np.ndarray) -> float:
        total = 0.0
        for k, action in enumerate(plan):
            reward, ended = self.world.advance(action)
            total += reward if self.objective is None else self.world.score(self.objective)
            if ended:
                return total - self.fall * (len(plan) - 1 - k)
        return total

    def act(self, step: int) -> np.ndarray:
        if step % self.replan == 0:
            if step:                                                  # the plan moves on by what was used of it
                when = np.clip(np.arange(self.knots) + self.shift, 0, self.knots - 1)
                self.best = np.stack([np.interp(when, np.arange(self.knots), column) for column in self.best.T], axis=1)
            tries = np.repeat(self.best[None], self.samples, axis=0)
            wide = np.where(np.arange(self.samples) % 2 == 0, 1.0, 0.25)[:, None, None]
            tries[1:] += (self.rng.standard_normal(tries.shape) * self.spread * wide)[1:]
            tries = np.clip(tries, self.world.low, self.world.high)
            held = self.world.snapshot()
            scores = []
            for knots in tries:
                self.world.restore(held)
                scores.append(self._score(self.blend @ knots))
            self.world.restore(held, settle=True)
            self.best, self.at = tries[int(np.argmax(np.nan_to_num(scores, nan=-np.inf)))], 0
        action = (self.blend @ self.best)[min(self.at, self.horizon - 1)]
        self.at += 1
        return action
