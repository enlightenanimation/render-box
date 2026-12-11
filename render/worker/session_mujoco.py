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
    for array in (np.asarray([data.time]), data.qpos, data.qvel, data.act):
        digest.update(np.ascontiguousarray(array, dtype=np.float64).tobytes())
    return digest.hexdigest()


def _numbers(value: Any, size: int, what: str) -> np.ndarray:
    arr = np.asarray(value, dtype=np.float64)
    if arr.shape != (size,) or not np.isfinite(arr).all():
        physics.fail(f"params.{what} is a list of {size} finite numbers (the model's {what} size)")
    return arr


def _names(mj: Any, model: Any, kind: Any, count: int) -> list[str]:
    return [mj.mj_id2name(model, kind, i) or str(i) for i in range(count)]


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
    if model_name not in names:
        physics.fail("params.model names the call's MJCF input")
    steps = int(params.get("steps", 1))
    if not 0 <= steps <= CONTROL_STEPS_MAX:
        physics.fail(f"params.steps is 0 to {CONTROL_STEPS_MAX:,}")
    key = files_hash(cwd, names)
    continued = HELD.get("key") == key and not params.get("reset") and "keyframe" not in params
    if HELD.get("key") != key:
        HELD.pop("key", None)
        model, _ = engine.load(str(cwd / model_name))
        HELD.update(key=key, model=model, data=mj.MjData(model))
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
    mj.mj_forward(model, data)
    from_state = state_hash(key, data)
    warn = mj.mjtWarning
    kinds = [w for w in warn.__members__.values() if w.name != "mjNWARNING"]
    before = {w: int(data.warning[w].number) for w in kinds}
    qvel_max = float(np.abs(data.qvel).max()) if model.nv else 0.0
    t0 = time.perf_counter()
    for _ in range(steps):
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
    report["frames"] = None if "frames" not in params else physics.render_frames(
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
        answers.write(json.dumps(answer_request(verb, request)) + "\n")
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
