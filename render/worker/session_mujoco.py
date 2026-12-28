"""A warm MuJoCo state: ``physics.control``'s runner, one call or a whole session (``session_mujoco.py control <spec>``
or ``session_mujoco.py serve control``).

The builder in ``ops_tools.py`` starts a one-shot call as ``<python.gfx> -I session_mujoco.py control <spec>`` with
``cwd`` = ``/work/scratch``, where the call's inputs sit at their names and ``out/`` exists; ``spec`` is ``{params,
inputs, room}``. A session of the op (``protocol.SESSION_FAMILIES`` ``physics.control``, kind ``model``) starts
``session_mujoco.py serve control`` once, as ``session_server.py``'s resident process: it imports MuJoCo, says
``{"hello": true, "verb": "control", "load_s", "models": ["mujoco <version>"]}``, then answers one request a stdin
line, ``{seq, verb, spec, cwd}``, in ``cwd`` with ``{seq, exit_code, error}`` and the call's ``notes``, exactly as
``tool_run.py serve`` does for the ML ops; ``{"quit": true}`` or the end of stdin ends it. A one-shot call and a
session call run the same ``control``.

What the process holds between calls is one model and its ``MjData``: the state. A call names the model (an MJCF
input, with its meshes and textures as further inputs); when the call's files are byte for byte the ones held, the
call continues from the held state, else it compiles them and starts from the model's initial state. In order, a
call: resets when ``reset`` is true (to keyframe ``keyframe`` when named, which also resets), sets ``qpos`` and
``qvel`` when named, holds ``ctrl`` (one number an actuator) for ``steps`` steps (default 1; 0 only observes), and
writes ``out/obs.json`` (``render.physics_obs.v1``): the time, ``qpos``, ``qvel``, ``act``, ``ctrl``, ``sensordata``
(by sensor name), the contacts (two geoms, distance, normal force; deepest first, at most ``CONTACTS_LISTED``), the
largest absolute velocity over the steps, and the warnings MuJoCo raised during them. A state MuJoCo found bad
(``mjWARN_BADQPOS``, ``BADQVEL`` or ``BADQACC``, after which it resets the data itself) or a non-finite one is ``diverged``: the held state is
dropped and the next call starts from the model's initial state. A full contact or constraint buffer fails the call
``PHYSICS_OVERFLOW``, as ``physics.run``. ``frames`` (any value; the cameras by ``cameras``, the size by
``frame_size``) renders the state after the steps through MuJoCo's EGL renderer into ``out/frames/``, one frame a
camera, as ``physics.run``'s verification frames (``physics.render_frames``).

A session is a lease on a cache, never the source of truth: every answer names the state it started from and the one
it ends in (``from_state``, ``state``: sha256 over the model files' hash, the time, ``qpos``, ``qvel`` and ``act``),
and carries the whole state, so a caller can start any later call, in this session or another, from it with
``reset``, ``qpos`` and ``qvel``. ``continued`` says whether the call ran on the held state.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
import traceback
from pathlib import Path
from typing import Any, Mapping

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # -I leaves this file's folder off the path

import numpy as np  # noqa: E402

import physics  # noqa: E402 - beside this file: MuJoCo's loader, the frames and the failures, shared with physics.run

OUT = Path("out")
OBS_SCHEMA = "render.physics_obs.v1"
#: The steps one call may hold its controls for (``ops.py``'s ``physics.control`` row has the same bound).
CONTROL_STEPS_MAX = 100_000
#: The contacts ``obs.json`` lists, deepest first; ``contacts_dropped`` counts the rest.
CONTACTS_LISTED = 64
#: The one state this process holds (module docstring): the engine, the files' hash, the model and its data.
HELD: dict[str, Any] = {}


def files_hash(cwd: Path, names: list[str]) -> str:
    """sha256 over the call's input files, by name and bytes: the model's identity in this process."""
    digest = hashlib.sha256()
    for name in sorted(names):
        digest.update(name.encode() + b"\0")
        digest.update(hashlib.sha256((cwd / name).read_bytes()).digest())
    return digest.hexdigest()


def state_hash(key: str, data: Any) -> str:
    digest = hashlib.sha256(key.encode())
    held = [np.asarray([data.time]), data.qpos, data.qvel, data.act]
    # a mocap body's pose and an equality's switch are state too; a model with neither keeps the hash it had
    held += [a for a in (getattr(data, n, None) for n in ("mocap_pos", "mocap_quat", "eq_active")) if a is not None and np.size(a)]
    for array in held:
        digest.update(np.ascontiguousarray(array, dtype=np.float64).tobytes())
    return digest.hexdigest()


def _numbers(value: Any, size: int, what: str) -> np.ndarray:
    arr = np.asarray(value, dtype=np.float64)
    if arr.shape != (size,) or not np.isfinite(arr).all():
        physics.fail(f"params.{what} is a list of {size} finite numbers (the model's {what} size)")
    return arr


def _names(mj: Any, model: Any, kind: Any, count: int) -> list[str]:
    return [mj.mj_id2name(model, kind, i) or str(i) for i in range(count)]


def _ids(mj: Any, model: Any, kind: str, names: Any, what: str) -> list[int]:
    found = []
    for name in names:
        index = mj.mj_name2id(model, getattr(mj.mjtObj, f"mjOBJ_{kind.upper()}"), str(name))
        if index < 0:
            physics.fail(f"params.{what} names {name!r}: the model has no {kind} of that name")
        found.append(int(index))
    return found


def _mocap(mj: Any, model: Any, name: Any) -> int:
    index = int(model.body_mocapid[_ids(mj, model, "body", [name], "mocap")[0]])
    if index < 0:
        physics.fail(f"params.mocap names {name!r}, which is not a mocap body of the model")
    return index


BASE_KP = 20.0     # base_velocity's default gain on a motor, in 1/s
TURN_LEAD = 0.5    # radians a wanted orientation may run ahead of the end effector
JOINT_KP = 100.0   # joint_pd's default spring, in 1/s^2 (kd defaults to critical damping)


def _turn(mj: Any, data: Any, site: int, quat: np.ndarray) -> np.ndarray:
    """The rotation (axis times radians, world frame) that turns the site to ``quat``, the short way round."""
    here, back, off, turn = np.zeros(4), np.zeros(4), np.zeros(4), np.zeros(3)
    mj.mju_mat2Quat(here, data.site_xmat[site])
    mj.mju_negQuat(back, here)
    mj.mju_mulQuat(off, quat, back)
    mj.mju_quat2Vel(turn, off, 1.0)
    return turn


def _jacobian6(mj: Any, model: Any, data: Any, site: int, dofs: np.ndarray) -> np.ndarray:
    move, turn = np.zeros((3, model.nv)), np.zeros((3, model.nv))
    mj.mj_jacSite(model, data, move, turn, site)
    return np.vstack([move[:, dofs], turn[:, dofs]])




def _controller(mj: Any, model: Any, data: Any, params: Mapping[str, Any]):
    """The call's controller: what it writes before each step, and what the answer says of it afterwards. The three
    task-space ones are ``worker/rbenv.py``'s (position), turned as well by ``target_quat``; ``joint_pd`` holds joints
    and ``base_velocity`` drives a planar base. None without ``params.controller``."""
    mode = params.get("controller")
    if mode is None:
        return None
    import rbenv  # noqa: PLC0415 - beside this file; its maths is the robot environment's own

    if mode == "joint_pd":   # a joint-space layer on torque motors: spring and damper to joint targets, bias cancelled
        names = list(params.get("arm") or _names(mj, model, mj.mjtObj.mjOBJ_ACTUATOR, model.nu))
        arm = _ids(mj, model, "actuator", names, "arm")
        try:
            dofs, qpos, gear = rbenv.arm_of(model, arm, "osc_pose")
        except rbenv.Unsupported as refusal:
            physics.fail(f"params.arm: {refusal}")
        want = np.asarray(params.get("joint_target"), dtype=np.float64)
        if want.shape != (len(arm),) or not np.isfinite(want).all():
            physics.fail(f"params.joint_target is {len(arm)} joint positions, one for each actuator of params.arm, in its order")
        kp = float(params.get("kp", JOINT_KP))
        kd = float(params["kd"]) if "kd" in params else 2.0 * float(np.sqrt(kp))
        pull, force = np.zeros(model.nv), np.zeros(model.nv)

        def drive() -> None:   # computed torque: the gains are accelerations, so one pair suits light and heavy joints
            pull[dofs] = kp * (want - data.qpos[qpos]) - kd * data.qvel[dofs]
            mj.mj_mulM(model, data, force, pull)   # the inertia matrix times the wanted acceleration
            data.ctrl[arm] = (force[dofs] + data.qfrc_bias[dofs] - data.qfrc_passive[dofs]) / gear   # joint damping cancelled too

        def tell() -> dict[str, Any]:
            at = np.asarray(data.qpos[qpos], dtype=np.float64)
            return {"type": "joint_pd", "arm": names, "joint_target": [physics._f(v) for v in want],
                    "joint_position": [physics._f(v) for v in at], "error": physics._f(np.abs(want - at).max())}
        return drive, tell
    if mode == "base_velocity":   # a base on two slide joints and a turning hinge, commanded in its own frame
        names = list(params.get("arm") or ())
        arm = _ids(mj, model, "actuator", names, "arm")
        joints = [int(j) for j in model.actuator_trnid[arm, 0]] if len(arm) == 3 else []
        kinds = [int(model.jnt_type[j]) for j in joints]
        slide, hinge = int(mj.mjtJoint.mjJNT_SLIDE), int(mj.mjtJoint.mjJNT_HINGE)
        if kinds != [slide, slide, hinge] or np.any(model.actuator_trntype[arm] != mj.mjtTrn.mjTRN_JOINT):
            physics.fail("params.arm names the base's three actuators in order: one on each of its two slide joints, "
                         "then the one on its turning hinge")
        if np.any(model.actuator_biasprm[arm, 1] != 0):
            physics.fail("params.arm: controller base_velocity drives motors or velocity actuators, not position actuators")
        want = np.asarray(params.get("base_velocity"), dtype=np.float64)
        if want.shape != (3,) or not np.isfinite(want).all():
            physics.fail("params.base_velocity is [forward m/s, left m/s, turn rad/s], in the base's own frame")
        dofs, gear = model.jnt_dofadr[joints], model.actuator_gear[arm, 0]
        servo = model.actuator_biasprm[arm, 2] != 0   # a velocity actuator takes the wanted joint velocity itself
        body, kp = int(model.jnt_bodyid[joints[2]]), float(params.get("kp", BASE_KP))
        pull, force = np.zeros(model.nv), np.zeros(model.nv)

        def rates() -> np.ndarray:   # the command, turned from the base's frame onto its joints
            frame = data.xmat[body].reshape(3, 3)
            line = frame[:, 0] * want[0] + frame[:, 1] * want[1]
            return np.array([data.xaxis[joints[0]] @ line, data.xaxis[joints[1]] @ line, want[2]])

        def drive() -> None:
            goal = rates()
            pull[:] = 0.0
            pull[dofs] = kp * (goal - data.qvel[dofs])
            mj.mj_mulM(model, data, force, pull)
            torque = (force[dofs] + data.qfrc_bias[dofs] - data.qfrc_passive[dofs]) / gear
            data.ctrl[arm] = np.where(servo, goal * gear, torque)

        def tell() -> dict[str, Any]:
            frame = data.xmat[body].reshape(3, 3)
            line = data.xaxis[joints[0]] * data.qvel[dofs[0]] + data.xaxis[joints[1]] * data.qvel[dofs[1]]
            at = np.array([frame[:, 0] @ line, frame[:, 1] @ line, data.qvel[dofs[2]]])
            return {"type": "base_velocity", "arm": names, "base_velocity": [physics._f(v) for v in want],
                    "velocity": [physics._f(v) for v in at], "error": physics._f(np.abs(want - at).max())}
        return drive, tell
    if mode == "predictive":   # in-hand predictive control: MuJoCo MPC's predictive sampling, on a copy of the state
        site = _ids(mj, model, "site", [params.get("end_effector")], "end_effector")[0]   # a site on the held object
        goal = np.asarray(params.get("target", data.site_xpos[site]), dtype=np.float64)
        if goal.shape != (3,) or not np.isfinite(goal).all():
            physics.fail("params.target is [x, y, z] in metres, in the world frame, for the object's site")
        quat = None
        if "target_quat" in params:
            quat = np.asarray(params["target_quat"], dtype=np.float64)
            if quat.shape != (4,) or not np.isfinite(quat).all() or np.linalg.norm(quat) < 1e-6:
                physics.fail("params.target_quat is [w, x, y, z], the object's orientation in the world frame")
            quat = quat / np.linalg.norm(quat)
        names = list(params.get("arm") or _names(mj, model, mj.mjtObj.mjOBJ_ACTUATOR, model.nu))
        arm = np.asarray(_ids(mj, model, "actuator", names, "arm"), dtype=np.int64)
        lo, hi = model.actuator_ctrlrange[arm, 0].copy(), model.actuator_ctrlrange[arm, 1].copy()
        free = ~model.actuator_ctrllimited[arm].astype(bool)
        lo[free], hi[free] = -1.0, 1.0   # an unlimited actuator samples in [-1, 1]
        horizon, samples = int(params.get("horizon", 25)), int(params.get("samples", 16))
        replan, noise = int(params.get("replan", 5)), float(params.get("noise", 0.1)) * (hi - lo)
        rng = np.random.default_rng(0)   # the same call from the same state samples the same plans
        scratch = mj.MjData(model)
        plan = np.tile(np.clip(data.ctrl[arm], lo, hi), (horizon, 1))
        # noise is drawn at a few knots and joined linearly across the horizon, as MuJoCo MPC's spline plans are:
        # a fresh draw each step averages out within the actuators' response and every sample looks alike
        knots = min(horizon, 4)
        reach = np.linspace(0.0, knots - 1.0, horizon)
        left = np.minimum(reach.astype(np.int64), knots - 2) if knots > 1 else np.zeros(horizon, dtype=np.int64)
        share = (reach - left)[:, None]
        unstable = (mj.mjtWarning.mjWARN_BADQACC, mj.mjtWarning.mjWARN_BADQVEL, mj.mjtWarning.mjWARN_BADQPOS)

        def wiggle() -> np.ndarray:
            at = rng.normal(0.0, 1.0, (knots, len(arm))) * noise
            return at[left] if knots == 1 else at[left] * (1.0 - share) + at[left + 1] * share
        state = {"clock": 0, "cost": None}

        def cost_of(d: Any, u: np.ndarray) -> float:   # metres, radians at 0.3 m a radian, and a little effort
            c = float(np.linalg.norm(goal - d.site_xpos[site]))
            if quat is not None:
                c += 0.3 * float(np.linalg.norm(_turn(mj, d, site, quat)))
            return c + 1e-3 * float(np.square((u - lo) / (hi - lo) - 0.5).sum())

        def rollout(seq: np.ndarray) -> float:
            mj.mj_copyData(scratch, model, data)
            seen = [int(scratch.warning[w].number) for w in unstable]
            total = 0.0
            for u in seq:
                scratch.ctrl[arm] = u
                mj.mj_step(model, scratch)
                total += cost_of(scratch, u)
            # MuJoCo resets an unstable copy to its initial state and goes on: that plan's cost is not a cost
            if [int(scratch.warning[w].number) for w in unstable] != seen or not np.isfinite(total):
                return float("inf")
            return total

        def drive() -> None:
            nonlocal plan
            if state["clock"] % replan == 0:   # the nominal plan, shifted, against noisy copies of it; keep the cheapest
                shifted = np.vstack([plan[1:], plan[-1:]])
                tries = [shifted] + [np.clip(shifted + wiggle(), lo, hi) for _ in range(samples - 1)]
                costs = [rollout(seq) for seq in tries]
                pick = int(np.argmin(costs))
                if np.isfinite(costs[pick]):
                    plan, state["cost"] = tries[pick], costs[pick]
                else:
                    plan = shifted
                data.ctrl[arm] = plan[0]
            else:
                plan = np.vstack([plan[1:], plan[-1:]])
                data.ctrl[arm] = plan[0]
            state["clock"] += 1

        def tell() -> dict[str, Any]:
            at = np.asarray(data.site_xpos[site], dtype=np.float64)
            block = {"type": "predictive", "end_effector": params["end_effector"], "arm": names,
                     "samples": samples, "horizon": horizon, "replan": replan,
                     "target": [physics._f(v) for v in goal], "position": [physics._f(v) for v in at],
                     "error_m": physics._f(np.linalg.norm(goal - at)),
                     "plan_cost": None if state["cost"] is None else physics._f(state["cost"])}
            if quat is not None:
                block.update(target_quat=[physics._f(v) for v in quat],
                             error_rad=physics._f(np.linalg.norm(_turn(mj, data, site, quat))))
            return block
        return drive, tell
    site = _ids(mj, model, "site", [params.get("end_effector")], "end_effector")[0]
    goal = np.asarray(params.get("target"), dtype=np.float64)
    if goal.shape != (3,) or not np.isfinite(goal).all():
        physics.fail("params.target is [x, y, z] in metres, in the world frame")
    def tell() -> dict[str, Any]:
        at = np.asarray(data.site_xpos[site], dtype=np.float64)
        block = {"type": mode, "end_effector": params["end_effector"], "arm": names,
                 "target": [physics._f(v) for v in goal], "position": [physics._f(v) for v in at],
                 "error_m": physics._f(np.linalg.norm(goal - at))}
        if quat is not None:
            here = np.zeros(4)
            mj.mju_mat2Quat(here, data.site_xmat[site])
            block.update(target_quat=[physics._f(v) for v in quat], quat=[physics._f(v) for v in here],
                         error_rad=physics._f(np.linalg.norm(_turn(mj, data, site, quat))))
        return block

    quat, names = None, []
    if mode == "mocap_weld":
        mocap = _mocap(mj, model, params.get("mocap"))
        offset = data.mocap_pos[mocap] - data.site_xpos[site]

        def drive() -> None:
            data.mocap_pos[mocap] = rbenv.lead_target(goal, data.site_xpos[site]) + offset
        return drive, tell
    names = list(params.get("arm") or _names(mj, model, mj.mjtObj.mjOBJ_ACTUATOR, model.nu))
    arm = _ids(mj, model, "actuator", names, "arm")
    try:
        dofs, qpos, gear = rbenv.arm_of(model, arm, mode)
    except rbenv.Unsupported as refusal:
        physics.fail(f"params.arm: {refusal}")
    if "target_quat" in params:
        quat = np.asarray(params["target_quat"], dtype=np.float64)
        if quat.shape != (4,) or not np.isfinite(quat).all() or np.linalg.norm(quat) < 1e-6:
            physics.fail("params.target_quat is [w, x, y, z], the end effector's orientation in the world frame")
        quat = quat / np.linalg.norm(quat)

    def error() -> np.ndarray:   # where to go this step: metres, then radians about the world axes
        turn = _turn(mj, data, site, quat)
        far = float(np.linalg.norm(turn))
        return np.concatenate([rbenv.lead_target(goal, data.site_xpos[site]) - data.site_xpos[site],
                               turn if far <= TURN_LEAD else turn * TURN_LEAD / far])

    if mode == "ik_pose":
        damping = float(params.get("damping", rbenv.IK_DAMPING))

        def drive() -> None:
            if quat is None:
                data.ctrl[arm] = rbenv.ik_joint_targets(model, data, site, dofs, qpos,
                                                        rbenv.lead_target(goal, data.site_xpos[site]), damping)
                return
            jac = _jacobian6(mj, model, data, site, dofs)
            data.ctrl[arm] = data.qpos[qpos] + jac.T @ np.linalg.solve(jac @ jac.T + damping ** 2 * np.eye(6), error())
    else:
        kp = float(params.get("kp", rbenv.OSC_KP))
        kd = float(params["kd"]) if "kd" in params else None

        def drive() -> None:
            if quat is None:
                data.ctrl[arm] = rbenv.osc_torques(model, data, site, dofs, rbenv.lead_target(goal, data.site_xpos[site]),
                                                   kp, kd) / gear
                return
            jac = _jacobian6(mj, model, data, site, dofs)
            wrench = kp * error() - (2.0 * np.sqrt(kp) if kd is None else kd) * (jac @ data.qvel[dofs])
            data.ctrl[arm] = (jac.T @ wrench + data.qfrc_bias[dofs]) / gear
    return drive, tell


def control(spec: Mapping[str, Any], engine: Any = None) -> dict[str, Any]:
    """One call on the held state (module docstring); its report, also written as ``out/obs.json``."""
    params = spec.get("params") or {}
    started = time.perf_counter()
    engine = engine or HELD.get("engine") or physics.MujocoC()
    HELD["engine"] = engine
    mj = engine.mj
    cwd = Path.cwd()
    names = [str(name) for name in spec.get("inputs") or ()]   # ops_tools._spec carries the input names as plain strings
    model_name = str(params.get("model") or "")
    reuse_held = (not names and HELD.get("key") is not None
                  and (not model_name or model_name == HELD.get("model_name")))
    if reuse_held:
        model_name = str(HELD["model_name"])
    elif model_name not in names:
        physics.fail("params.model names the call's MJCF input")
    steps = int(params.get("steps", 1))
    if not 0 <= steps <= CONTROL_STEPS_MAX:
        physics.fail(f"params.steps is 0 to {CONTROL_STEPS_MAX:,}")
    key = HELD["key"] if reuse_held else files_hash(cwd, names)
    continued = HELD.get("key") == key and not params.get("reset") and "keyframe" not in params
    if HELD.get("key") != key:
        HELD.pop("key", None)
        model, _ = engine.load(str(cwd / model_name))
        HELD.update(key=key, model_name=model_name, model=model, data=mj.MjData(model))
    model, data = HELD["model"], HELD["data"]
    if not continued:
        mj.mj_resetData(model, data)
        keyframe = params.get("keyframe")
        if keyframe is not None:
            if not 0 <= int(keyframe) < model.nkey:
                physics.fail(f"params.keyframe {keyframe}: the model has {model.nkey} keyframes")
            mj.mj_resetDataKeyframe(model, data, int(keyframe))
    for what, size in (("qpos", model.nq), ("qvel", model.nv), ("ctrl", model.nu)):
        if what in params:
            getattr(data, what)[:] = _numbers(params[what], size, what)
    if "mocap_pose" in params:
        pose = np.asarray(params["mocap_pose"], dtype=np.float64)
        if pose.shape not in ((3,), (7,)) or not np.isfinite(pose).all() or (len(pose) == 7 and not np.any(pose[3:])):
            physics.fail("params.mocap_pose is [x, y, z] or [x, y, z, qw, qx, qy, qz]")
        mocap = _mocap(mj, model, params.get("mocap"))
        data.mocap_pos[mocap] = pose[:3]
        if len(pose) == 7:
            data.mocap_quat[mocap] = pose[3:] / np.linalg.norm(pose[3:])
    for what, on in (("equality_on", 1), ("equality_off", 0)):
        for index in _ids(mj, model, "equality", params.get(what) or (), what):
            data.eq_active[index] = on
    mj.mj_forward(model, data)
    driven = _controller(mj, model, data, params)
    from_state = state_hash(key, data)
    warn = mj.mjtWarning
    kinds = [w for w in warn.__members__.values() if w.name != "mjNWARNING"]
    before = {w: int(data.warning[w].number) for w in kinds}
    qvel_max = float(np.abs(data.qvel).max()) if model.nv else 0.0
    t0 = time.perf_counter()
    for _ in range(steps):
        if driven:           # the controller reads this step's kinematics, as the robot environment's does
            mj.mj_forward(model, data)
            driven[0]()
        mj.mj_step(model, data)
        if model.nv:
            speed = np.abs(data.qvel)
            qvel_max = max(qvel_max, float(speed.max()) if np.isfinite(speed).all() else float("inf"))
    s_step = time.perf_counter() - t0
    # mj_step computes sensors and contacts before it integrates: a forward pass makes them the reported state's
    # (it changes no state)
    if steps and all(np.isfinite(a).all() for a in (data.qpos, data.qvel, data.act)):
        mj.mj_forward(model, data)
    warnings = {w.name.removeprefix("mjWARN_").lower(): int(data.warning[w].number) - n for w, n in before.items()}
    warnings = {name: n for name, n in warnings.items() if n > 0}
    for name in ("contactfull", "cnstrfull"):
        if warnings.get(name):
            HELD.pop("key", None)
            physics.fail(f"MuJoCo's {name} buffer filled during the steps, so contacts were dropped: raise the model's "
                         "<size memory=\"...\"/>", physics.OVERFLOW)
    diverged = any(warnings.get(k) for k in ("badqpos", "badqvel", "badqacc")) \
        or not all(np.isfinite(a).all() for a in (data.qpos, data.qvel, data.act))
    contacts, force = [], np.zeros(6)
    for i in range(int(data.ncon)):
        con = data.contact[i]
        mj.mj_contactForce(model, data, i, force)
        contacts.append({"geoms": [mj.mj_id2name(model, mj.mjtObj.mjOBJ_GEOM, int(g)) or str(int(g)) for g in con.geom],
                         "dist_m": physics._f(con.dist), "normal_force_n": physics._f(force[0])})
    contacts.sort(key=lambda c: c["dist_m"] if c["dist_m"] is not None else 0.0)
    sensors = _names(mj, model, mj.mjtObj.mjOBJ_SENSOR, model.nsensor)
    sensordata = {name: [physics._f(v) for v in data.sensordata[model.sensor_adr[i]:model.sensor_adr[i] + model.sensor_dim[i]]]
                  for i, name in enumerate(sensors)}
    report: dict[str, Any] = {
        "schema": OBS_SCHEMA, "engine": "mujoco", "versions": engine.versions(), "model": model_name,
        "model_sha256": key, "continued": continued, "from_state": from_state, "steps": steps,
        "timestep": physics._f(model.opt.timestep), "time": physics._f(data.time),
        "qpos": [physics._f(v) for v in data.qpos], "qvel": [physics._f(v) for v in data.qvel],
        "act": [physics._f(v) for v in data.act], "ctrl": [physics._f(v) for v in data.ctrl],
        "actuators": _names(mj, model, mj.mjtObj.mjOBJ_ACTUATOR, model.nu), "sensordata": sensordata,
        "contacts": contacts[:CONTACTS_LISTED], "contacts_dropped": max(0, len(contacts) - CONTACTS_LISTED),
        "qvel_max": physics._f(qvel_max), "warnings": warnings, "diverged": diverged,
        "state": state_hash(key, data)}
    report["mocap"] = {mj.mj_id2name(model, mj.mjtObj.mjOBJ_BODY, b): [physics._f(v) for v in (
        *data.mocap_pos[model.body_mocapid[b]], *data.mocap_quat[model.body_mocapid[b]])]
        for b in range(model.nbody) if model.body_mocapid[b] >= 0}
    report["equality"] = {name: bool(data.eq_active[i])
                          for i, name in enumerate(_names(mj, model, mj.mjtObj.mjOBJ_EQUALITY, model.neq))}
    report["controller"] = driven[1]() if driven else None
    report["frames"] = None if not params.get("frames") else physics.render_frames(
        engine, model, {**params, "frames": 1, "frame_row": 0}, ["state"], np.asarray([data.time]),
        np.asarray(data.qpos, dtype=np.float64)[None, None], np.asarray(data.qvel, dtype=np.float64)[None, None])
    report["timings"] = {"s_step": round(s_step, 4), "s_call": round(time.perf_counter() - started, 4)}
    if diverged:
        HELD.pop("key", None)   # the next call starts from the model's initial state, never from a broken one
    OUT.mkdir(exist_ok=True)
    (OUT / "obs.json").write_text(json.dumps(report, sort_keys=True, indent=1))
    return {**report, "state_hash": report["state"]}


VERBS = {"control": control}


def answer_request(verb: str, request: Any) -> dict[str, Any]:
    """One request of a session (``tool_run.answer_request``'s shape): run in its ``cwd``, answered by ``seq``."""
    if not isinstance(request, dict) or request.get("verb") != verb or not isinstance(request.get("spec"), dict) \
            or not isinstance(request.get("cwd"), str):
        seq = request.get("seq") if isinstance(request, dict) else None
        return {"seq": seq, "exit_code": 2, "error": f"a request is {{seq, verb: {verb}, spec, cwd}}"}
    physics.NOTES.clear()
    here = os.getcwd()
    try:
        os.chdir(request["cwd"])
        code = physics.run_verb(lambda: VERBS[verb](request["spec"]))
        error = None if code == 0 else "the call failed: see its log"
    except Exception as failure:  # noqa: BLE001 - one call's failure is that call's; the process goes on
        traceback.print_exc(file=sys.stderr)
        code, error = 1, f"{type(failure).__name__}: {failure}"[:500]
        HELD.pop("key", None)    # what the held state is after an unknown failure is unknown: start again
    finally:
        os.chdir(here)
    answer = {"seq": request.get("seq"), "exit_code": code, "error": error}
    if physics.NOTES:
        answer["notes"] = dict(physics.NOTES)
    return answer


def mark_answered(answer: dict) -> None:
    """Said on the log stream just before a call's answer: everything the call printed is before this line, and the
    server closes the call's log once it has read it (``session_server.ANSWERED``)."""
    if isinstance(answer.get("seq"), int):
        sys.stdout.flush()
        sys.stderr.flush()
        os.write(2, b"render_session: answered %d\n" % answer["seq"])


def serve(verb: str) -> int:
    """``physics.control``'s session process (module docstring)."""
    if verb not in VERBS:
        print(f"usage: session_mujoco.py serve <{'|'.join(VERBS)}>", file=sys.stderr)
        return 2
    answers = os.fdopen(os.dup(1), "w", buffering=1)
    os.dup2(2, 1)   # MuJoCo's and a verb's prints go to the log stream, never into the answers
    started = time.monotonic()
    try:
        HELD["engine"] = physics.MujocoC()
    except Exception as failure:  # noqa: BLE001 - the session fails to load, by name
        traceback.print_exc(file=sys.stderr)
        answers.write(json.dumps({"hello": False, "error": f"{type(failure).__name__}: {failure}"[:500]}) + "\n")
        return 1
    answers.write(json.dumps({"hello": True, "verb": verb, "load_s": round(time.monotonic() - started, 3),
                              "models": [f"mujoco {HELD['engine'].mj.__version__}"]}) + "\n")
    for line in sys.stdin:
        try:
            request = json.loads(line)
        except ValueError:
            request = None
        if isinstance(request, dict) and request.get("quit"):
            break
        answer = answer_request(verb, request)
        mark_answered(answer)
        answers.write(json.dumps(answer) + "\n")
    return 0


def main(argv: list[str]) -> int:
    if len(argv) == 2 and argv[0] == "serve":
        return serve(argv[1])
    if len(argv) != 2 or argv[0] not in VERBS:
        print(f"usage: session_mujoco.py <{'|'.join(VERBS)}> <spec json> | serve <verb>", file=sys.stderr)
        return 2
    spec = json.loads(argv[1])
    return physics.run_verb(lambda: VERBS[argv[0]](spec))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
