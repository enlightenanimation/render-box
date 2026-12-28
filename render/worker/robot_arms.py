"""``robot.move`` with ``arms``: two or more arms work at the same time in one physics run. MuJoCo C and NumPy.

Each arm has its own steps, planned and timed as ``robot_arm.move`` does, and its own clock: a step starts as soon as the
arm's last one ends, or when the step it names in ``after`` has ended on another arm. A path is planned round the other
arms where they are now, then checked against where they are **going to be**: both timed paths are walked side by side,
with what each hand carries. If they would meet, the step waits for the first moment at which they do not. An arm that
waits holds its pose. The simulation steps once for all of them, so what one arm does to the other is in the run."""
from __future__ import annotations

import json
import math
import os
import sys
from types import SimpleNamespace
from typing import Any, Mapping

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import robot_arm as one  # noqa: E402

ARMS_MAX = 4
STEP_KEYS = (*one.STEP_KEYS, "after", "circle")
#: Two paths are compared this often (seconds), a clash tries the next start this much later, and a path that no start
#: clears is planned this many times.
LOOK, LATER, TRIES = 0.04, 0.1, 4


class Side:
    """One arm: its plan model, its motors, its queue and the path it is on."""

    def __init__(self, name: str, doc: Mapping[str, Any], shared: Mapping[str, Any], mj: Any, m: Any, d: Any, model: str, fps: float):
        if not isinstance(doc, dict):
            raise one.Refusal(f"arms.{name} is an object with steps")
        one._only(f"arms.{name}", doc, "tool", "steps", "fingers")
        self.name, self.steps = name, doc.get("steps")
        if not isinstance(self.steps, list) or not 1 <= len(self.steps) <= one.STEPS_MAX:
            raise one.Refusal(f"arms.{name}.steps is a list of 1 to {one.STEPS_MAX} moves")
        for i, s in enumerate(self.steps):
            if not isinstance(s, dict):
                raise one.Refusal(f"arms.{name}.steps[{i}] is an object")
            one._only(f"arms.{name}.steps[{i}]", s, *STEP_KEYS)
        tool = one._tool(doc.get("tool", {"site": f"{name}/{one.GRIP}"}))
        if "site" not in tool:
            raise one.Refusal("tool.site names the hand's site; robot.place writes one called <name>/grip")
        self.arm = one.Arm(mj, mj.MjModel.from_xml_path(model), tool, float(shared.get("clear_m", 0.01)))
        paced = {k: shared[k] for k in ("speed", "accel", "load_max") if k in shared}
        self.run = one.Run(mj, m, d, self.arm, {**paced, "fingers": doc.get("fingers", [])}, fps)
        self.run.target = d.qpos[self.arm.qadr].copy()
        self.at = 0
        self.rows: list[dict[str, Any]] = []
        self.done: set[str] = set()
        self.play: dict[str, Any] | None = None          # the step under way: q, qd, t0, dt, n and what it met
        self.allow: set = set()
        self.idle_peak = 0.0

    def step_name(self, i: int) -> str:
        return str(self.steps[i].get("name", f"step_{i}"))

    def where(self, t: float) -> np.ndarray:
        """The joint angles this arm is asked for at time ``t``."""
        if self.play is None:
            return self.run.target
        q = self.play["q"]
        return q[min(max(0, int(round((t - self.play["t0"]) / self.play["dt"]))), len(q) - 1)]

    def until(self) -> float:
        return -math.inf if self.play is None else self.play["t0"] + len(self.play["q"]) * self.play["dt"]

    def bodies(self) -> set[int]:
        return self.arm.own | ({self.arm.carry[0]} if self.arm.carry else set())


def _hold(arm: one.Arm, now: Any, step: Mapping[str, Any], where: str) -> None:
    arm.d.qpos[:] = now.qpos
    arm.d.qvel[:] = 0
    arm.carry = None
    arm.pose(now.qpos[arm.qadr])
    if step.get("carry") is not None:
        b = arm.mj.mj_name2id(arm.m, arm.mj.mjtObj.mjOBJ_BODY, str(step["carry"]))
        if b < 0 or one._free_base(arm.mj, arm.m, b) is None:
            raise one.Refusal(f"{where}.carry {step['carry']!r} is no loose body of the scene")
        arm.hold(b)


def circle(arm: one.Arm, now: Any, step: Mapping[str, Any], allow: set, clear: float, where: str) -> tuple[list, dict[str, Any]]:
    """The hand goes round a level circle about ``pos`` at one angle: a stir. ``circle`` is {radius, turns}."""
    c = step["circle"]
    if not isinstance(c, dict):
        raise one.Refusal(f"{where}.circle is {{radius, turns}}")
    one._only(f"{where}.circle", c, "radius", "turns")
    radius, turns = float(c.get("radius", 0.02)), float(c.get("turns", 1))
    if not (0.002 <= radius <= 0.5 and 0 < abs(turns) <= 50):
        raise one.Refusal(f"{where}.circle has a radius of 0.002 to 0.5 m and at most 50 turns")
    if "pos" not in step and "body" not in step:
        raise one.Refusal(f"{where}.circle needs its middle: pos, or body with pos")
    arm.set_clear(float(step.get("clear_m", clear)))
    _hold(arm, now, step, where)
    q = np.clip(now.qpos[arm.qadr], arm.lo, arm.hi)
    centre, rot = one._aimed(arm, now, step, where)
    if rot is None:
        rot = arm.d.site_xmat[arm.site].reshape(3, 3).copy()
    n = max(16, int(math.ceil(abs(turns) * 2 * math.pi * radius / 0.004)))
    path, least = [q], math.inf
    for i in range(n + 1):
        a, grow = 2 * math.pi * turns * i / n, min(1.0, 8 * i / n, 8 * (n - i) / n)     # out from the middle, and back to it
        got = arm.ik(centre + radius * grow * np.array([math.cos(a), math.sin(a), 0]), rot, path[-1])
        if got is None or np.abs(got - path[-1]).max() > 0.35:
            raise one.Failure(f"LINE_BREAKS: the arm cannot carry the hand round the circle at {np.round(centre, 3).tolist()}; "
                              "bring the hand to its middle first")
        arm.pose(got)
        gap, who = arm.met(allow)
        least = min(least, gap)
        if gap < arm.clear - 1e-6:
            raise one.Failure(f"LINE_HITS: on the circle {who[0]} and {who[1]} come within {gap:.4f} m, under {arm.clear}")
        path.append(got)
    return path, {"path": "circle", "clearance_m": round(least, 5)}


def meet(side: Side, others: list[Side], q: np.ndarray, dt: float, start: float, allow: set) -> tuple[float, tuple[str, str] | None]:
    """Walks ``q`` from ``start`` beside the other arms' own timed paths: the first time they come closer than the
    clearance, and who (``inf`` and None where they never do)."""
    arm, stride = side.arm, max(1, int(round(LOOK / dt)))
    mine, theirs = side.bodies(), set().union(*[o.bodies() for o in others])
    last = max([start + len(q) * dt] + [o.until() for o in others])
    for k in range(0, int(math.ceil((last - start) / dt)) + stride, stride):
        t = start + k * dt
        for o in others:
            o.arm.pose(o.where(t), contacts=False)
            arm.d.qpos[o.arm.qadr] = o.arm.d.qpos[o.arm.qadr]
            if o.arm.carry:
                adr = int(arm.m.jnt_qposadr[int(arm.m.body_jntadr[o.arm.carry[0]])])
                arm.d.qpos[adr:adr + 7] = o.arm.d.qpos[adr:adr + 7]
        arm.pose(q[min(k, len(q) - 1)])
        for i in range(arm.d.ncon):
            c = arm.d.contact[i]
            a, b = int(arm.m.geom_bodyid[c.geom1]), int(arm.m.geom_bodyid[c.geom2])
            if ((a in mine and b in theirs) or (b in mine and a in theirs)) and frozenset((a, b)) not in allow and float(c.dist) < arm.clear - 1e-6:
                return t, (one._name(arm.mj, arm.m, "BODY", a), one._name(arm.mj, arm.m, "BODY", b))
    return math.inf, None


def _after(step: Mapping[str, Any]) -> list[str]:
    a = step.get("after", [])
    return [a] if isinstance(a, str) else [str(x) for x in a]


class Crew:
    """The arms, the one simulation they share, and what happened in it."""

    def __init__(self, params: Mapping[str, Any], doc: Mapping[str, Any]):
        one._only(str(params["moves"]), doc, "arms", "clear_m", "speed", "accel", "load_max", "touch")
        arms = doc["arms"]
        if not isinstance(arms, dict) or not 2 <= len(arms) <= ARMS_MAX:
            raise one.Refusal(f"arms is an object of 2 to {ARMS_MAX} arms by name, each {{tool?, fingers?, steps}}")
        self.mj = mj = one._mj()
        try:
            self.m = m = mj.MjModel.from_xml_path(str(params["model"]))
        except Exception as error:  # noqa: BLE001
            raise one.Failure(f"MODEL_DOES_NOT_COMPILE: {str(error)[:300]}") from None
        self.d = d = mj.MjData(m)
        if m.nkey:
            mj.mj_resetDataKeyframe(m, d, 0)
        if "state" in params:
            held = one._load(params["state"])
            d.qpos[:], d.qvel[:] = one._vec(held.get("qpos"), m.nq, "state.qpos"), one._vec(held.get("qvel"), m.nv, "state.qvel")
            if "ctrl" in held:
                d.ctrl[:] = one._vec(held["ctrl"], m.nu, "state.ctrl")
        mj.mj_forward(m, d)
        self.doc, self.fps, self.dt = doc, float(params.get("fps", 50)), float(m.opt.timestep)
        self.clear = float(doc.get("clear_m", 0.01))
        self.sides = [Side(str(n), a, doc, mj, m, d, str(params["model"]), self.fps) for n, a in arms.items()]
        owned = [b for s in self.sides for b in s.arm.own]
        if len(owned) != len(set(owned)):
            raise one.Refusal("two of the arms hang on one base body; each arm here is its own robot, placed with its own name")
        names = {f"{s.name}:{s.step_name(i)}" for s in self.sides for i in range(len(s.steps))}
        for s in self.sides:
            for i, step in enumerate(s.steps):
                for a in _after(step):
                    if a not in names or a.split(":")[0] == s.name:
                        raise one.Refusal(f"arms.{s.name}.steps[{i}].after names a step of another arm, as \"arm:step\"; {a!r} is none")
        self.rng = np.random.default_rng(int(params.get("seed", 0)))
        self.base = one._allow(mj, m, doc.get("touch", []), "touch")
        self.motors = {int(a) for s in self.sides for a in s.arm.act}
        self.stopped: str | None = None
        self.both = 0
        self.log: dict[str, list] = {n: [] for n in ("t", "qpos", "qvel", "ctrl", "share")}
        self.sample()

    def sample(self) -> None:
        d = self.d
        share = np.concatenate([np.abs(d.actuator_force[s.arm.act]) / s.arm.limit for s in self.sides])
        for n, v in (("t", float(d.time)), ("qpos", d.qpos.copy()), ("qvel", d.qvel.copy()), ("ctrl", d.ctrl.copy()), ("share", share)):
            self.log[n].append(v)

    def start(self, s: Side) -> None:
        """Plans the arm's next step and gives it the first start at which it clears the other arms."""
        step, where = s.steps[s.at], f"arms.{s.name}.steps[{s.at}]"
        mj, m, d, dt, now = self.mj, self.m, self.d, self.dt, float(self.d.time)
        others = [o for o in self.sides if o is not s]
        s.allow = self.base | one._allow(mj, m, step.get("touch", []), f"{where}.touch")
        allow = s.allow.union(*[o.allow for o in others])
        line = "circle" in step or bool(step.get("line"))
        ahead = s.steps[s.at + 1] if s.at + 1 < len(s.steps) else {}
        ahead = ahead if ahead.get("line") and "joints" not in ahead and "circle" not in ahead else None
        more = self.base | one._allow(mj, m, ahead.get("touch", []), f"{where} (the next)") if ahead else None
        plain = {k: v for k, v in step.items() if k != "after"}
        why = ""
        for turn in range(TRIES):
            seen = SimpleNamespace(qpos=d.qpos.copy(), xpos=d.xpos.copy())
            if turn % 2:                                 # round where the others will stop, not where they are
                for o in others:
                    if o.play is not None:
                        seen.qpos[o.arm.qadr] = o.play["q"][-1]
            if "circle" in step:
                path, how = circle(s.arm, seen, plain, allow, self.clear, where)
            else:
                path, how = one._plan(s.arm, seen, plain, allow, self.clear, self.rng, where, ahead, more)
            if path is None:
                q, qd = s.run.target[None].copy(), np.zeros((1, len(s.arm.act)))
            else:
                q, qd, calm = s.run.paced(path, {"speed": step.get("speed", 1.0), "line": line})
                how = {**how, "slowed_to": round(calm, 3)} if calm < 1 else how
            begin = now
            while True:
                t, who = meet(s, others, q, dt, begin, allow)
                if who is None:
                    s.play = {"q": q, "qd": qd, "t0": begin, "dt": dt, "fixed": self.fixed(step, where), "hits": {}, "press": [],
                              "n": max(len(q), int(round(float(step.get("seconds", 0.0)) / dt))) + (int(round(0.15 / dt)) if path is not None else 0),
                              "peak": np.zeros(len(s.arm.act)), "lag": 0.0, "row": {"name": s.step_name(s.at), "t0": round(begin, 4),
                                                                                  "waited_s": round(begin - now, 3), **how, "planned": True}}
                    return
                why = f"ARMS_MEET: {who[0]} and {who[1]} would meet at {t:.2f} s"
                if begin > max(o.until() for o in others):
                    break
                begin += LATER
        raise one.Failure(why + " whenever this step starts: send the other arm away first, or let this step wait with after")

    def fixed(self, step: Mapping[str, Any], where: str) -> dict[int, tuple[float, float]]:
        out = {}
        for name, value in (step.get("ctrl") or {}).items():
            a = self.mj.mj_name2id(self.m, self.mj.mjtObj.mjOBJ_ACTUATOR, str(name))
            if a < 0 or a in self.motors:
                raise one.Refusal(f"{where}.ctrl: {name!r} is no actuator beside the arms' own")
            out[a] = (float(self.d.ctrl[a]), float(value))
        return out

    def begin(self) -> None:
        """Starts every arm that is free and whose ``after`` is done; stops the run where none can ever go on."""
        done = {f"{s.name}:{n}" for s in self.sides for n in s.done}
        for s in self.sides:
            if s.play is not None or s.at >= len(s.steps) or any(a not in done for a in _after(s.steps[s.at])):
                continue
            try:
                self.start(s)
            except one.Failure as error:
                self.stopped = f"{s.name}:{s.step_name(s.at)}: {error}"
                s.rows.append({"name": s.step_name(s.at), "t0": round(float(self.d.time), 4), "planned": False, "why": str(error), "hits": []})
                return
        if all(s.play is None for s in self.sides):
            waits = [f"{s.name} for {', '.join(_after(s.steps[s.at]))}" for s in self.sides if s.at < len(s.steps)]
            self.stopped = "every arm waits for another: " + "; ".join(waits)

    def step(self) -> None:
        mj, m, d, dt, moving = self.mj, self.m, self.d, self.dt, 0
        for s in self.sides:
            p, still = s.play, np.zeros(len(s.arm.act))
            i = -1 if p is None else int(round((d.time - p["t0"]) / dt))
            if i < 0:
                s.run.drive(s.run.target, still)
                continue
            s.run.target = p["q"][min(i, len(p["q"]) - 1)]
            pace = p["qd"][i] if i < len(p["q"]) else still
            s.run.drive(s.run.target, pace)
            moving += float(np.abs(pace).max()) > 0.02
            for a, (was, to) in p["fixed"].items():
                d.ctrl[a] = was + (to - was) * min(1.0, (i + 1) / max(1, p["n"] // 2))
        self.both += moving >= 2
        mj.mj_step(m, d)
        if not np.isfinite(d.qpos).all() or d.warning[mj.mjtWarning.mjWARN_BADQACC].number:
            self.stopped = "the simulation blew up"
            return
        self.watch()

    def watch(self) -> None:
        mj, m, d, touches, force = self.mj, self.m, self.d, [], np.zeros(6)
        for c in range(d.ncon):
            con = d.contact[c]
            mj.mj_contactForce(m, d, c, force)
            if force[0] > 0:
                touches.append((int(m.geom_bodyid[con.geom1]), int(m.geom_bodyid[con.geom2]), float(force[0]), -float(con.dist)))
        may = self.base.union(*[s.allow for s in self.sides])
        for s in self.sides:
            p, loose, own = s.play, s.arm.carry[0] if s.arm.carry else -1, s.arm.own
            share = np.abs(d.actuator_force[s.arm.act]) / s.arm.limit
            pressed = np.zeros(max(1, len(s.run.fingers)))
            into = p["hits"] if p else s.rows[-1]["late"] if s.rows else {}
            for a, b, newton, depth in touches:
                mine = (a in own) + (b in own)
                if not mine and loose not in (a, b):
                    continue
                if mine == 1 and (a in s.run.finger_of or b in s.run.finger_of):
                    pressed[s.run.finger_of.get(a, s.run.finger_of.get(b, 0))] += newton
                if mine == 2 or frozenset((a, b)) in may or (mine and loose in (a, b)):
                    continue
                pair = tuple(sorted((one._name(mj, m, "BODY", a), one._name(mj, m, "BODY", b))))
                hit = into.setdefault(pair, {"bodies": list(pair), "at_s": round(float(d.time), 3), "force_N": 0.0, "depth_m": 0.0})
                hit["force_N"], hit["depth_m"] = round(max(hit["force_N"], newton), 3), round(max(hit["depth_m"], depth), 6)
            if p is None or d.time < p["t0"]:
                s.idle_peak = max(s.idle_peak, float(share.max()))
                continue
            i = int(round((d.time - p["t0"]) / self.dt))
            p["peak"] = np.maximum(p["peak"], share)
            p["lag"] = max(p["lag"], float(np.abs(d.qpos[s.arm.qadr] - s.run.target).max()))
            if i >= p["n"] // 2:
                p["press"].append(pressed)
            if i >= p["n"]:
                self.close(s, p)

    def close(self, s: Side, p: dict[str, Any]) -> None:
        d, arm = self.d, s.arm
        carried, arm.carry = arm.carry, None
        arm.d.qpos[:] = d.qpos
        arm.pose(p["q"][-1], contacts=False)
        miss = float(np.linalg.norm(arm.d.site_xpos[arm.site] - d.site_xpos[arm.site]))
        arm.carry = carried
        s.rows.append({**p["row"], "seconds": round(float(d.time) - p["t0"], 3), "motor_peak": round(float(p["peak"].max()), 4),
                       "motor_joint": arm.names[int(p["peak"].argmax())], "lag_max_rad": round(p["lag"], 4), "end_error_m": round(miss, 5),
                       "hits": list(p["hits"].values()), "late": {},
                       "finger_N": np.round(np.mean(p["press"], axis=0), 3).tolist() if s.run.fingers else None})
        s.done.add(p["row"]["name"])
        s.play, s.at = None, s.at + 1

    def report(self) -> dict[str, Any]:
        for s in self.sides:
            for r in s.rows:
                r["hits"] = r["hits"] + list(r.pop("late", {}).values())
        done = [r for s in self.sides for r in s.rows if r["planned"]]
        hits = [{**h, "arm": s.name, "step": r["name"]} for s in self.sides for r in s.rows for h in r["hits"]]
        peak = max([r["motor_peak"] for r in done] + [s.idle_peak for s in self.sides])
        end, most = max((r["end_error_m"] for r in done), default=0.0), float(self.doc.get("load_max", 0.8))
        checks = [("finished", self.stopped is None, self.stopped, "every step of every arm was planned and played"),
                  ("no_hits", not hits, len(hits), "nothing touched that no step allowed, one arm and another among them"),
                  ("motors", peak <= most, round(peak, 4), f"the arms' motors stayed at or under {most} of their limits"),
                  ("on_target", end <= 0.005, end, "each hand ended each step within 5 mm of its plan")]
        names = [n for s in self.sides for n in s.arm.names]
        limits = [v for s in self.sides for v in s.arm.limit.tolist()]
        return {"schema": "render.robot_move.v1", "verdict": "pass" if all(c[1] for c in checks) else "fail",
                "failed": [c[0] for c in checks if not c[1]], "stopped": self.stopped,
                "checks": [{"id": a, "ok": bool(b), "value": c, "note": e} for a, b, c, e in checks], "seconds": round(float(self.d.time), 3),
                "together_s": round(self.both * self.dt, 3), "motor_peak": round(peak, 4),
                "motors": dict(zip(names, np.round(np.asarray(self.log["share"]).max(axis=0), 4).tolist())),
                "motor_limits": {n: None if math.isinf(v) else v for n, v in zip(names, limits)}, "hits": hits,
                "arms": {s.name: s.rows for s in self.sides}, "samples": len(self.log["t"]),
                "next": "task.check judges out/rows.npz against the goal; measure.dynamics reads the same rows"}


def move(params: Mapping[str, Any], doc: Mapping[str, Any]) -> dict[str, Any]:
    crew = Crew(params, doc)
    keep, k = max(1, int(round(1 / crew.fps / crew.dt))), 0
    while crew.stopped is None and any(s.at < len(s.steps) for s in crew.sides):
        crew.begin()
        if crew.stopped is None:
            crew.step()
            k += 1
            if k % keep == 0:
                crew.sample()
    report, d, log = crew.report(), crew.d, {n: np.asarray(v) for n, v in crew.log.items()}
    one.OUT.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(one.OUT / "rows.npz", row_id=np.array(["move"]), t=log["t"], qpos=log["qpos"][None], qvel=log["qvel"][None],
                        ctrl=log["ctrl"][None], motor_share=log["share"][None])
    (one.OUT / "state.json").write_text(json.dumps({"time": float(d.time), "qpos": d.qpos.tolist(), "qvel": d.qvel.tolist(),
                                                    "ctrl": d.ctrl.tolist()}) + "\n")
    (one.OUT / "move.json").write_text(json.dumps(report, indent=1) + "\n")
    return {n: report[n] for n in ("verdict", "failed", "seconds", "together_s", "motor_peak", "stopped")}
