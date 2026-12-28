"""``physics.fit`` ("move like this") and ``measure.trajectory`` (how far a motion is from a target): MuJoCo C, CPU.

    python physics_fit.py fit <spec json>
    python physics_fit.py measure <spec json>

**The target** is the motion to match, either form:
- a ``physics.run`` / ``physics.batch`` ``rows.npz`` (``target_row``, default 0): every body's centre of mass a sample,
  from replaying its states in the model;
- a ``render.tracks.v1`` file (``sim_cache.py``): named tracks a sample, each matched to the model's site of that name,
  else its body of that name (a tracked clip's points, a crowd's agents, another run's export).

**measure.trajectory** scores a candidate motion (the same two forms; an ``rows.npz`` needs ``model``) against the
target at the target's samples: the residual a sample is the mean distance between matched points. It writes
``out/metrics.json``, a ``studio.report.v1`` envelope (``run_record.py``) with op ``measure.trajectory``: blockers
``finite`` (every position a number) and ``matched`` (at least one point in both), the residual lanes ``rms_m``
(blocker, at most ``tolerance_m``, default 0.01 m) and ``max_m`` (warning, at most 3x), and ``score`` from them
(1 at zero residual, falling to 0 at the tolerance). It is a verifier ``world_compare`` ranks by, and the reward a
training run reads.

**physics.fit** finds the parameters within their bounds that make the model's own run match the target, by
least squares (``mujoco.minimize.least_squares``, Levenberg-Marquardt with finite-difference Jacobians, bounded).
``params.fit`` names a ``.json`` input listing ``{name, lo, hi, init?}`` (a list, or ``{"params": [...]}``); a name is one of ``body_mass:<body>`` (a body with explicit inertia),
``geom_friction:<geom>`` (sliding), ``geom_torsional:<geom>`` and ``geom_rolling:<geom>`` (the frictions that stop a
spin on the spot, from condim 4, and a roll, condim 6; both in metres, and with either one a rows.npz target is matched
in how far each body turned too), ``geom_timeconst:<geom>`` and ``geom_dampratio:<geom>`` (the contact's
``solref``: its stiffness time constant in seconds and its damping ratio, below 1 a bounce, the restitution a drop
or a bounce shows), ``joint_damping:<joint>``, ``joint_stiffness:<joint>``, ``joint_armature:<joint>``,
``joint_frictionloss:<joint>``, ``gravity_z`` and ``qvel0:<joint>`` (the joint's first velocity at the start: a throw's
speed; ``qvel0:<joint>@<n>`` is recording n's own). ``params.logs`` adds up to seven more recordings, all robot logs
or all motions: several tracked throws fit in one call with one parameter set, recording n starting from the
model's keyframe n. The run starts from the target's first state (``rows.npz``) or the model's keyframe 0, steps the model's own
timestep and samples at the target's times, which must fall on steps. Each evaluation compiles the model with the
candidate values (``MjSpec``), so the written model is exactly what was scored.

It writes ``out/fit.json`` (each parameter's start, bounds and fitted value, the residual a sample, the evaluations
and each iteration's cost), ``out/model_fit.xml`` (the model with the fitted values), ``out/rows.npz`` (the fitted run
in ``physics.run``'s form, one row, so ``physics.measure`` reads it), ``out/metrics.json`` (``measure.trajectory``'s
report of the fitted run, the reward) and ``out/report.json``. A law check rides with it: the fitted run again at half
the timestep, whose distance from the fitted run is the ``dt_half_m`` warning (a fit that only matches through a
too-large step fails it). The fit is serial, one thread, so the same call repeats to the bit.
"""
from __future__ import annotations

import hashlib
import importlib.util
import itertools
import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import physics as P  # noqa: E402
import sim_cache as SC  # noqa: E402

try:
    from .. import run_record as rr
except ImportError:   # run by path (``-I``): the package's module beside the worker folder
    _rr = importlib.util.spec_from_file_location("render_run_record", Path(__file__).resolve().parent.parent / "run_record.py")
    rr = importlib.util.module_from_spec(_rr)
    sys.modules[_rr.name] = rr
    _rr.loader.exec_module(rr)

MEASURE_OP = "measure.trajectory"
TOOL = "render-box trajectory v1"
PARAMS_MAX = 16
EVALS_MAX = 2000
SAMPLES_MAX = 20_000
STEPS_MAX = 200_000
KINDS = ("body_mass", "geom_friction", "geom_torsional", "geom_rolling", "geom_timeconst", "geom_dampratio", "joint_damping", "joint_stiffness",
         "joint_armature", "joint_frictionloss", "gravity_z", "qvel0", "actuator_gain", "actuator_damping",
         "actuator_gear", "actuator_timeconst", "tendon_stiffness", "tendon_damping", "tendon_frictionloss",
         "equality_coef", "delay")
#: A geom's three frictions: their slot in ``friction`` and the contact dimension (condim) from which each acts.
FRICTIONS = {"geom_friction": (0, 3), "geom_torsional": (1, 4), "geom_rolling": (2, 6)}
#: Values of a friction tried across its bounds before the search: an object that sticks gives the search no slope.
FRICTION_STARTS = 8
#: MuJoCo takes any friction below this as this (mjMINMU).
FRICTION_MIN = 1e-5
#: Kinds named without a ``:<name>``.
BARE = ("gravity_z", "delay")


def code_digest() -> str:
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


# -- reading motions ---------------------------------------------------------------------------------------------------

def _mj() -> Any:
    try:
        import mujoco  # noqa: PLC0415
    except ImportError:
        P.fail("this image has no MuJoCo (the mujoco Python package)", P.NOT_IN_IMAGE)
    return mujoco


def body_positions(mj: Any, model: Any, qpos: np.ndarray) -> np.ndarray:
    """[sample, body, 3]: each body's centre of mass (``xipos``; a body's own frame can sit still on its pivot) for
    bodies 1.., by kinematics of each state."""
    data = mj.MjData(model)
    out = np.zeros((qpos.shape[0], model.nbody - 1, 3))
    for k, q in enumerate(qpos):
        data.qpos[:] = q
        mj.mj_kinematics(model, data)
        out[k] = data.xipos[1:]
    return out


def turned(mj: Any, model: Any, t: np.ndarray, qpos: np.ndarray, qvel: np.ndarray) -> np.ndarray:
    """[sample, body, 3]: how far each body 1.. has turned about the world's axes since the first sample, as metres of
    arc at its own radius (the integral of its angular velocity, so whole turns count). A ball that spins on the spot
    moves here and nowhere in ``body_positions``."""
    data = mj.MjData(model)
    rate = np.zeros((qpos.shape[0], model.nbody - 1, 3))
    for k in range(qpos.shape[0]):
        data.qpos[:], data.qvel[:] = qpos[k], qvel[k]
        mj.mj_kinematics(model, data)
        mj.mj_comPos(model, data)
        mj.mj_comVel(model, data)
        rate[k] = data.cvel[1:, :3]
    radius = np.asarray([max([float(model.geom_rbound[g]) for g in range(model.ngeom) if model.geom_bodyid[g] == b],
                             default=0.0) for b in range(1, model.nbody)])
    steps = 0.5 * (rate[1:] + rate[:-1]) * np.diff(t)[:, None, None]
    return np.concatenate([np.zeros_like(rate[:1]), np.cumsum(steps, axis=0)]) * radius[None, :, None]


def with_turns(mj: Any, model: Any, found: dict[str, Any]) -> dict[str, Any]:
    """The motion with a ``turn:<body>`` point beside each body, for a fit of what slows a spin or a roll."""
    turns = turned(mj, model, found["t"], np.nan_to_num(found["qpos"]), np.nan_to_num(found["qvel"]))
    names = [mj.mj_id2name(model, mj.mjtObj.mjOBJ_BODY, b) or f"body{b}" for b in range(1, model.nbody)]
    return {**found, "ids": [*found["ids"], *(f"turn:{n}" for n in names)],
            "pos": np.concatenate([found["pos"], turns], axis=1)}


def contact_dim(model: Any, geom: int) -> int:
    """The largest contact dimension any contact of this geom can have: an explicit pair's own, else the higher
    priority geom's, else the larger of the two."""
    dims = [int(model.pair_dim[p]) for p in range(model.npair) if geom in (model.pair_geom1[p], model.pair_geom2[p])]
    mine, rank = int(model.geom_condim[geom]), int(model.geom_priority[geom])
    for other in range(model.ngeom):
        if other != geom and model.geom_bodyid[other] != model.geom_bodyid[geom]:
            theirs, their_rank = int(model.geom_condim[other]), int(model.geom_priority[other])
            dims.append(mine if rank > their_rank else theirs if their_rank > rank else max(mine, theirs))
    return max(dims, default=mine)


def motion(path: str, *, model: Any = None, row: int = 0) -> dict[str, Any]:
    """``{t, ids, pos [sample, point, 3], qpos?, qvel?}`` from a ``rows.npz`` (bodies, by name) or a tracks file."""
    if str(path).endswith(".csv"):
        P.fail(f"{Path(path).name} is a robot log: physics.fit replays it (measure.trajectory compares motions)")
    if str(path).endswith(".npz"):
        if model is None:
            P.fail("a rows.npz motion needs the model it ran (params.model)")
        trace = P.read_trace(Path(path))
        qpos = np.asarray(trace["qpos"], dtype=np.float64)
        if qpos.ndim != 3 or qpos.shape[2] != model.nq or not 0 <= row < qpos.shape[0]:
            P.fail(f"{Path(path).name}: row {row} of states {qpos.shape} is not this model's (nq {model.nq})")
        mj = _mj()
        ids = [mj.mj_id2name(model, mj.mjtObj.mjOBJ_BODY, b) or f"body{b}" for b in range(1, model.nbody)]
        return {"t": np.asarray(trace["t"], dtype=np.float64), "ids": ids, "pos": body_positions(mj, model, qpos[row]),
                "qpos": qpos[row], "qvel": np.asarray(trace["qvel"], dtype=np.float64)[row]}
    try:
        doc = SC.read_tracks(Path(path))
    except (OSError, ValueError) as e:
        P.fail(str(e)[:300])
    ids = sorted(doc["tracks"])
    pos = SC.positions(doc, ids)
    return {"t": np.arange(pos.shape[0], dtype=np.float64) / float(doc["fps"]), "ids": ids, "pos": pos}


def residuals(candidate: Mapping[str, Any], target: Mapping[str, Any]) -> tuple[np.ndarray, list[str]]:
    """The mean matched-point distance a target sample ([sample]), the candidate read at the target's times (linear
    between its samples), and the matched ids."""
    ids = [i for i in target["ids"] if i in set(candidate["ids"])]
    if not ids:
        return np.zeros(0), []
    ci = [candidate["ids"].index(i) for i in ids]
    ti = [target["ids"].index(i) for i in ids]
    tc, tt = candidate["t"], target["t"]
    pos = np.empty((len(tt), len(ids), 3))
    for a in range(3):
        for k, c in enumerate(ci):
            pos[:, k, a] = np.interp(tt, tc, candidate["pos"][:, c, a])
    return np.linalg.norm(pos - target["pos"][:, ti], axis=2).mean(axis=1), ids


def drift_reading(candidate: Mapping[str, Any], target: Mapping[str, Any], ids: Sequence[str],
                  res: np.ndarray) -> str:
    """Which way and how the candidate strays, for the next take: the mean signed offset (candidate minus target) a
    world axis, the gap over the first and the last quarter of the samples (a gap that grows is a rate or a force; a
    steady one a start value or an offset) and the worst sample's time and point."""
    ci = [candidate["ids"].index(i) for i in ids]
    ti = [target["ids"].index(i) for i in ids]
    tt = target["t"]
    pos = np.stack([np.stack([np.interp(tt, candidate["t"], candidate["pos"][:, c, a]) for a in range(3)], axis=1)
                    for c in ci], axis=1)
    d = pos - target["pos"][:, ti]
    off = d.mean(axis=(0, 1))
    q = max(1, len(res) // 4)
    first, last = float(res[:q].mean()), float(res[-q:].mean())
    worst = int(np.argmax(res))
    point = ids[int(np.argmax(np.linalg.norm(d[worst], axis=1)))]
    trend = "grows" if last > 2 * first + 1e-9 else "shrinks" if first > 2 * last + 1e-9 else "stays"
    return (f"mean offset x {off[0]:+.4g} y {off[1]:+.4g} z {off[2]:+.4g} m (candidate minus target); the gap {trend} "
            f"from {first:.4g} to {last:.4g} m over the motion; worst at t {float(tt[worst]):.4g} s on {point}")[:400]


def trajectory_report(candidate: Mapping[str, Any], target: Mapping[str, Any], tolerance: float,
                      inputs: Mapping[str, str], extra: Mapping[str, Any] | None = None,
                      law: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """``measure.trajectory``'s ``studio.report.v1``: the residual's lanes and the score."""
    res, ids = residuals(candidate, target)
    finite = bool(np.isfinite(candidate["pos"]).all())
    checks = [rr.check("finite", "blocker", "pass" if finite else "fail", finite, True, tool=TOOL),
              rr.check("matched", "blocker", "pass" if ids else "fail", len(ids), 1, tool=TOOL,
                       reason=None if ids else "no point of the target is in the candidate")]
    quality: dict[str, float] = {}
    rms = mx = None
    if ids and finite:
        rms, mx = float(np.sqrt(np.mean(res ** 2))), float(res.max())
        worst = int(np.argmax(res))
        why = drift_reading(candidate, target, ids, res)
        checks.append(rr.check("rms_m", "blocker", "pass" if rms <= tolerance else "fail", round(rms, 6), tolerance,
                               tool=TOOL, reason=why if rms > tolerance else None))
        checks.append(rr.check("max_m", "warning", "pass" if mx <= 3 * tolerance else "fail", round(mx, 6),
                               3 * tolerance, tool=TOOL, where=[{"t0": float(target["t"][worst]),
                                                                  "t1": float(target["t"][worst])}],
                               reason=why if mx > 3 * tolerance else None))
        quality = {"rms_m": max(0.0, 1.0 - rms / tolerance), "max_m": max(0.0, 1.0 - mx / (3 * tolerance))}
    else:
        checks.append(rr.not_measured("rms_m", "blocker", tolerance, tool=TOOL, reason="nothing to compare"))
    if law is not None:
        checks.append(rr.check("dt_half_m", "warning", "pass" if law["value"] <= tolerance else "fail",
                               round(float(law["value"]), 6), tolerance, tool=TOOL))
        quality["dt_half_m"] = max(0.0, 1.0 - float(law["value"]) / tolerance)
    doc = rr.metrics_doc(MEASURE_OP, inputs=inputs, thresholds={"tolerance_m": tolerance, "max_m": 3 * tolerance},
                         checks=checks, code_digest=code_digest(), quality=quality,
                         extra={"residual": {"rms_m": rms, "max_m": mx, "samples": int(len(res)), "matched": ids[:200],
                                             "per_sample_m": [round(float(v), 6) for v in res[:SAMPLES_MAX]]},
                                **(extra or {})})
    problems = rr.metrics_problems(doc)
    if problems:
        raise P.PhysicsFailure(f"the report breaks its rules: {problems[0]}")
    return doc


def write_metrics(doc: Mapping[str, Any]) -> None:
    text = json.dumps(doc, sort_keys=True, indent=1) + "\n"
    P.OUT.mkdir(exist_ok=True)
    (P.OUT / "metrics.json").write_text(text)
    folder = os.environ.get("RENDER_OP_RUN")
    if folder and Path(folder).is_dir():
        (Path(folder) / "metrics.json").write_text(text)
        rows = [rr.event(0, "measure.scored", MEASURE_OP, {"score": doc["score"], "verdict": doc["verdict"]})]
        (Path(folder) / "events.jsonl").write_text(rr.events_text(rows))


def _tolerance(params: Mapping[str, Any]) -> float:
    tol = float(params.get("tolerance_m", 0.01))
    if not 0 < tol <= 100:
        P.fail("params.tolerance_m is above 0 m and at most 100")
    return tol


def verb_measure(spec: Mapping[str, Any]) -> dict[str, Any]:
    params = spec["params"]
    mj = _mj() if params.get("model") else None
    model = mj.MjModel.from_xml_path(params["model"]) if mj else None
    target = motion(params["target"], model=model, row=int(params.get("target_row", 0)))
    candidate = motion(params["candidate"], model=model, row=int(params.get("candidate_row", 0)))
    inputs = {Path(p).name: P._sha(Path(p)) for p in (params["target"], params["candidate"], params.get("model")) if p}
    doc = trajectory_report(candidate, target, _tolerance(params), inputs)
    write_metrics(doc)
    return doc


# -- the fit -----------------------------------------------------------------------------------------------------------

def read_fit(value: Any) -> Any:
    """``params.fit``: a ``.json`` input holding the list (the call's form), or the list itself (a direct run)."""
    if isinstance(value, str):
        try:
            doc = json.loads(Path(value).read_text())
        except (OSError, ValueError) as e:
            P.fail(f"params.fit is not JSON: {str(e)[:200]}")
        return doc.get("params") if isinstance(doc, dict) else doc
    return value


LOG_ROLES = ("q", "ctrl", "tau")
LOGS_MAX = 8
RESIDUALS = ("points", "joints", "torque")


def read_log(path: str, columns: Mapping[str, str] | None = None) -> dict[str, Any]:
    """A robot log as ``{t, ids: [], pos [sample, 0, 3], log: {q, ctrl, tau}}``: a ``log.read`` table (.csv, ``t``
    then one column a field) or an .npz of named arrays. A column named ``q:<joint>``, ``ctrl:<actuator>`` or
    ``tau:<actuator>`` (or renamed so by ``columns``) is a joint position, a recorded command or a measured actuator
    force; other columns are ignored."""
    p = Path(path)
    if p.suffix.lower() == ".csv":
        import csv  # noqa: PLC0415
        with p.open(newline="") as f:
            rows = list(csv.reader(f))
        if len(rows) < 3:
            P.fail(f"{p.name}: a log table needs a header and at least two rows")
        head = [h.strip() for h in rows[0]]
        try:
            data = np.asarray([[float(v) if v.strip() not in ("", "nan") else np.nan for v in r] for r in rows[1:]
                               if len(r) == len(head)], dtype=np.float64)
        except ValueError:
            P.fail(f"{p.name}: every log cell is a number")
        cols = {h: data[:, i] for i, h in enumerate(head)}
    else:
        z = np.load(p, allow_pickle=False)
        cols = {k: np.asarray(z[k], dtype=np.float64).reshape(-1) for k in z.files}
    if columns:
        cols = {str(columns.get(k, k)): v for k, v in cols.items()}
    if "t" not in cols:
        P.fail(f"{p.name}: the log has no t column (seconds)")
    t = cols["t"]
    roles: dict[str, dict[str, np.ndarray]] = {r: {} for r in LOG_ROLES}
    for key, arr in cols.items():
        role, _, name = key.partition(":")
        if role in roles and name:
            if arr.shape != t.shape:
                P.fail(f"{p.name}: column {key} is not as long as t")
            roles[role][name] = arr
    keep = np.isfinite(t)
    for arr in (*roles["q"].values(), *roles["tau"].values()):
        keep &= np.isfinite(arr)
    t = t[keep]
    roles = {r: {n: a[keep] for n, a in d.items()} for r, d in roles.items()}
    if len(t) < 2 or (np.diff(t) <= 0).any():
        P.fail(f"{p.name}: the log's t rises sample by sample over at least two finite samples")
    if not roles["q"] and not roles["tau"]:
        P.fail(f"{p.name}: the log has no q:<joint> or tau:<actuator> column to fit to")
    return {"t": t, "ids": [], "pos": np.zeros((len(t), 0, 3)), "log": roles}


def is_log(path: str) -> bool:
    p = str(path).lower()
    if p.endswith(".csv"):
        return True
    if p.endswith(".npz"):
        with np.load(path, allow_pickle=False) as z:
            return "row_id" not in z.files
    return False


def parse_fit(rows: Any) -> list[dict[str, Any]]:
    if not isinstance(rows, list) or not 1 <= len(rows) <= PARAMS_MAX:
        P.fail(f"params.fit lists 1 to {PARAMS_MAX} parameters {{name, lo, hi, init?}}")
    out, names = [], set()
    for k, r in enumerate(rows):
        name = r.get("name") if isinstance(r, dict) else None
        kind = str(name).split(":", 1)[0] if isinstance(name, str) else ""
        if kind not in KINDS or ((kind not in BARE) != (":" in str(name))) or name in names:
            P.fail(f"params.fit[{k}].name is one of {', '.join(KINDS)} (with :<name> but {' and '.join(BARE)}), once each")
        names.add(name)
        target, recording = (name.split(":", 1)[1] if ":" in name else None), None
        if target and "@" in target:
            target, _, at = target.rpartition("@")
            if kind != "qvel0" or not at.isdigit() or not 0 <= int(at) < LOGS_MAX or not target:
                P.fail(f"params.fit[{k}]: only qvel0:<joint>@<n> is fitted for one recording (n 0 to {LOGS_MAX - 1}: "
                       "0 the target, then each of params.logs)")
            recording = int(at)
        lo, hi = r.get("lo"), r.get("hi")
        if not all(isinstance(v, (int, float)) and not isinstance(v, bool) and np.isfinite(v) for v in (lo, hi)) or lo >= hi:
            P.fail(f"params.fit[{k}] has finite numbers lo < hi")
        if kind == "delay" and (lo < 0 or hi > 1):
            P.fail(f"params.fit[{k}]: a delay is fitted within 0 to 1 s")
        init = r.get("init", (lo + hi) / 2)
        if not isinstance(init, (int, float)) or not lo <= init <= hi:
            P.fail(f"params.fit[{k}].init is inside [lo, hi]")
        out.append({"name": name, "kind": kind, "target": target, "recording": recording,
                    "lo": float(lo), "hi": float(hi), "init": float(init)})
    return out


def _set_first(obj: Any, field: str, value: float) -> None:
    """Set a spec field, or the first element of one MuJoCo keeps as an array (4.x keeps joint damping as three)."""
    _set_slot(obj, field, 0, value)


def _set_slot(obj: Any, field: str, slot: int, value: float) -> None:
    current = getattr(obj, field)
    if isinstance(current, (int, float)):
        setattr(obj, field, value)
    else:
        arr = np.array(current, dtype=np.float64)
        arr.reshape(-1)[slot] = value
        setattr(obj, field, arr)


#: An actuator kind's field, slot and sign: a position servo keeps kp in gainprm[0] and -kp in biasprm[1], kv as
#: -biasprm[2]; a rotor's thrust coefficient is its gear; a motor's lag is dynprm[0] of a filter actuator.
ACTUATOR_SLOTS = {"actuator_gain": ("gainprm", 0, 1.0), "actuator_damping": ("biasprm", 2, -1.0),
                  "actuator_gear": ("gear", 0, 1.0), "actuator_timeconst": ("dynprm", 0, 1.0)}


class Fitter:
    """Compiles the model with candidate values (``MjSpec``) and runs it from the start state, sampled at the target's
    times. A robot log is replayed with its recorded commands (shifted by a fitted ``delay``) and compared joint by
    joint or actuator by actuator."""

    def __init__(self, model_path: str, fit: Sequence[Mapping[str, Any]], target: Mapping[str, Any],
                 controls: Mapping[str, Any] | None = None, index: int = 0) -> None:
        self.mj = _mj()
        try:
            self.spec = self.mj.MjSpec.from_file(model_path)
            base = self.spec.compile()
        except Exception as e:  # noqa: BLE001 - the compiler's own message is the reason
            P.fail(f"the model did not compile: {str(e)[:300]}")
        self.fit = list(fit)
        #: Which recording this run replays: a ``qvel0:<joint>@<n>`` value belongs to recording n alone.
        self.index = index
        self.timestep = float(base.opt.timestep)
        #: Torsional and rolling friction slow a turn: the turn is matched too, where the target holds the states.
        self.turns = "qpos" in target and any(r["kind"] in ("geom_torsional", "geom_rolling") for r in self.fit)
        if self.turns:
            target = with_turns(self.mj, base, dict(target))
        self.handles = [self._handle(row, base) for row in self.fit]
        self.log = target.get("log")
        t = target["t"]
        steps = np.rint((t - t[0]) / self.timestep).astype(np.int64)
        if self.log is not None:
            # A robot's clock jitters: each sample is read at its nearest step, and samples sharing a step are dropped.
            keep = np.r_[True, np.diff(steps) > 0]
            target = {**target, "t": t[keep], "pos": target["pos"][keep],
                      "log": {r: {n: a[keep] for n, a in d.items()} for r, d in self.log.items()}}
            self.log, t, steps = target["log"], t[keep], steps[keep]
        elif np.abs(steps * self.timestep - (t - t[0])).max() > 1e-6 * max(1.0, float(t[-1])) or (np.diff(steps) <= 0).any():
            P.fail(f"the target's samples ({len(t)}) do not fall on the model's {self.timestep} s steps")
        if steps[-1] > STEPS_MAX:
            P.fail(f"the target lasts {int(steps[-1]):,} steps of the model, past {STEPS_MAX:,}")
        self.target, self.steps = target, steps
        data = self.mj.MjData(base)
        if index and "qpos" not in target and self.log is None:
            # Several tracked throws: each starts from its own keyframe (recording n from keyframe n).
            if base.nkey <= index:
                P.fail(f"recording {index} of params.logs is tracks: the model needs keyframe {index}, its start "
                       f"(it has {base.nkey})")
            self.mj.mj_resetDataKeyframe(base, data, index)
        elif base.nkey:
            self.mj.mj_resetDataKeyframe(base, data, 0)
        self.q0, self.v0 = data.qpos.copy(), data.qvel.copy()
        if "qpos" in target:
            self.q0, self.v0 = target["qpos"][0].copy(), target["qvel"][0].copy()
        self.qmap: list[tuple[str, int]] = []
        self.taumap: list[tuple[str, int]] = []
        if self.log is not None:
            for name, arr in self.log["q"].items():
                j = self.mj.mj_name2id(base, self.mj.mjtObj.mjOBJ_JOINT, name)
                if j < 0 or int(base.jnt_type[j]) not in (2, 3):
                    P.fail(f"the log's q:{name} is not a hinge or slide joint of the model")
                qa, da = int(base.jnt_qposadr[j]), int(base.jnt_dofadr[j])
                self.q0[qa] = arr[0]
                self.v0[da] = float(np.gradient(arr[:3], t[:3])[0]) if len(arr) >= 3 else 0.0
                self.qmap.append((name, qa))
            for name in self.log["tau"]:
                self.taumap.append((name, self._actuator(base, name, "tau")))
        sources = dict(self.log["ctrl"]) if self.log is not None else {}
        ctrl_t = t
        if controls is not None:
            sources, ctrl_t = dict(controls["log"]["ctrl"]), controls["t"]
            if not sources:
                P.fail("params.controls has no ctrl:<actuator> column")
        self.ctrl_src = [(self._actuator(base, n, "ctrl"), ctrl_t, a) for n, a in sources.items()]
        if any(r["kind"] == "delay" for r in self.fit) and not self.ctrl_src:
            P.fail("params.fit delay shifts recorded commands: give a log with ctrl:<actuator> columns or params.controls")
        self.t0 = float(t[0])
        self.ids = [self.mj.mj_id2name(base, self.mj.mjtObj.mjOBJ_BODY, b) or f"body{b}" for b in range(1, base.nbody)]
        self.sites = {self.mj.mj_id2name(base, self.mj.mjtObj.mjOBJ_SITE, s): s for s in range(base.nsite)}
        self.evals = 0
        #: Controls held through every run (``physics.optimize`` sets keyframe 0's); None leaves them at zero.
        self.ctrl0: np.ndarray | None = None

    def _actuator(self, base: Any, name: str, role: str) -> int:
        a = self.mj.mj_name2id(base, self.mj.mjtObj.mjOBJ_ACTUATOR, name)
        if a < 0:
            P.fail(f"the log's {role}:{name} names no actuator of the model")
        return int(a)

    def _handle(self, row: Mapping[str, Any], base: Any) -> Callable[[Any, float], None] | int | str | None:
        kind, name, s = row["kind"], row["target"], self.spec
        if row.get("recording") is not None and row["recording"] != self.index:
            return None   # another recording's start speed: this run leaves it alone
        if kind == "gravity_z":
            return lambda spec, v: spec.option.gravity.__setitem__(2, v)
        if kind == "delay":
            return "delay"
        if kind == "qvel0":
            j = self.mj.mj_name2id(base, self.mj.mjtObj.mjOBJ_JOINT, name)
            if j < 0:
                P.fail(f"params.fit {row['name']}: the model has no joint {name}")
            return int(base.jnt_dofadr[j])
        if kind == "body_mass":
            body = s.body(name)
            if body is None:
                P.fail(f"params.fit {row['name']}: the model has no body {name}")
            if not body.explicitinertial:
                P.fail(f"params.fit {row['name']}: the body's mass comes from its geoms; give it an <inertial> to fit")
            return lambda spec, v: _set_first(spec.body(name), "mass", v)
        if kind in FRICTIONS:
            g = self.mj.mj_name2id(base, self.mj.mjtObj.mjOBJ_GEOM, name)
            if g < 0:
                P.fail(f"params.fit {row['name']}: the model has no geom {name}")
            slot, need = FRICTIONS[kind]
            if contact_dim(base, g) < need:
                P.fail(f"params.fit {row['name']}: its contacts have condim {contact_dim(base, g)}, where this friction "
                       f"does nothing; give the geom condim=\"{need}\"")
            return lambda spec, v: spec.geom(name).friction.__setitem__(slot, v)
        if kind in ("geom_timeconst", "geom_dampratio"):
            if s.geom(name) is None:
                P.fail(f"params.fit {row['name']}: the model has no geom {name}")
            slot = 0 if kind == "geom_timeconst" else 1
            return lambda spec, v: spec.geom(name).solref.__setitem__(slot, v)
        if kind in ACTUATOR_SLOTS:
            a = self.mj.mj_name2id(base, self.mj.mjtObj.mjOBJ_ACTUATOR, name)
            if a < 0:
                P.fail(f"params.fit {row['name']}: the model has no actuator {name}")
            if kind == "actuator_timeconst" and int(base.actuator_dyntype[a]) == 0:
                P.fail(f"params.fit {row['name']}: the actuator has no activation dynamics; give it dyntype filter")
            field, slot, sign = ACTUATOR_SLOTS[kind]
            servo = kind == "actuator_gain" and float(base.actuator_biasprm[a][1]) != 0.0

            def set_actuator(spec: Any, v: float) -> None:
                act = spec.actuator(name)
                _set_slot(act, field, slot, sign * v)
                if servo:
                    _set_slot(act, "biasprm", 1, -v)
            return set_actuator
        if kind.startswith("tendon_"):
            if s.tendon(name) is None:
                P.fail(f"params.fit {row['name']}: the model has no tendon {name}")
            field = kind.split("_", 1)[1]
            return lambda spec, v: _set_first(spec.tendon(name), field, v)
        if kind == "equality_coef":
            e = self.mj.mj_name2id(base, self.mj.mjtObj.mjOBJ_EQUALITY, name)
            if e < 0 or int(base.eq_type[e]) != int(self.mj.mjtEq.mjEQ_JOINT):
                P.fail(f"params.fit {row['name']}: the model has no joint equality {name}")
            return lambda spec, v: _set_slot(spec.equality(name), "data", 1, v)
        if s.joint(name) is None:
            P.fail(f"params.fit {row['name']}: the model has no joint {name}")
        field = kind.split("_", 1)[1]
        return lambda spec, v: _set_first(spec.joint(name), field, v)

    def compiled(self, x: np.ndarray, timestep: float | None = None) -> tuple[Any, np.ndarray]:
        qvel = self.v0.copy()
        for handle, v in zip(self.handles, x):
            if isinstance(handle, int) and not isinstance(handle, bool):
                qvel[handle] = float(v)
            elif callable(handle):
                handle(self.spec, float(v))
        model = self.spec.compile()
        if timestep:
            model.opt.timestep = timestep
        return model, qvel

    def delay(self, x: np.ndarray) -> float:
        return next((float(v) for h, v in zip(self.handles, x) if h == "delay"), 0.0)

    def run(self, x: np.ndarray, *, half: bool = False) -> dict[str, Any]:
        """The model's run with ``x``: positions of the matched points at the target's samples, and the states."""
        model, qvel = self.compiled(x, self.timestep / 2 if half else None)
        data = self.mj.MjData(model)
        data.qpos[:], data.qvel[:] = self.q0, qvel
        if self.ctrl0 is not None and len(self.ctrl0) == model.nu:
            data.ctrl[:] = self.ctrl0
        steps = self.steps * (2 if half else 1)
        commands = None
        if self.ctrl_src:
            dt = self.timestep / (2 if half else 1)
            when = self.t0 + np.arange(int(steps[-1]) + 1) * dt - self.delay(x)
            commands = np.zeros((len(when), model.nu))
            for a, tc, arr in self.ctrl_src:
                ok = np.isfinite(arr)
                commands[:, a] = np.interp(when, tc[ok], arr[ok])
        n = len(steps)
        qpos, qv, tau = np.zeros((n, model.nq)), np.zeros((n, model.nv)), np.zeros((n, model.nu))
        done = 0
        for k, want in enumerate(steps):
            while done < want:
                if commands is not None:
                    data.ctrl[:] = commands[done]
                self.mj.mj_step(model, data)
                done += 1
            if not np.isfinite(data.qpos).all():
                qpos[k:], qv[k:], tau[k:] = np.nan, np.nan, np.nan
                break
            qpos[k], qv[k], tau[k] = data.qpos, data.qvel, data.actuator_force
        self.evals += 1
        pos = body_positions(self.mj, model, np.nan_to_num(qpos))
        ids = list(self.ids)
        if self.sites and any(i in self.sites for i in self.target["ids"]):
            site_pos = np.zeros((n, len(self.sites), 3))
            for k in range(n):
                data.qpos[:] = np.nan_to_num(qpos[k])
                self.mj.mj_kinematics(model, data)
                site_pos[k] = data.site_xpos
            names = [str(nm) for nm in self.sites]
            keep = [i for i, nm in enumerate(names) if nm not in ids]
            pos = np.concatenate([pos, site_pos[:, keep]], axis=1)
            ids += [names[i] for i in keep]
        found = {"t": self.target["t"], "ids": ids, "pos": pos, "qpos": qpos, "qvel": qv, "tau": tau, "model": model}
        if self.turns:
            found = with_turns(self.mj, model, found)
        if not np.isfinite(qpos).all():
            found["pos"][:] = np.nan
        return found

    def residual(self, run: Mapping[str, Any], mode: str) -> np.ndarray:
        """The run against the target: matched-point distance a sample (points), or the joint-position (rad or m)
        or actuator-force differences, every sample and column flat (joints, torque)."""
        if mode == "points":
            return residuals(run, self.target)[0]
        if mode == "joints":
            if not self.qmap:
                P.fail("residual joints needs q:<joint> columns in every log")
            pred = run["qpos"][:, [a for _, a in self.qmap]]
            meas = np.stack([self.log["q"][n] for n, _ in self.qmap], axis=1)
        else:
            if not self.taumap:
                P.fail("residual torque needs tau:<actuator> columns in every log")
            pred = run["tau"][:, [a for _, a in self.taumap]]
            meas = np.stack([self.log["tau"][n] for n, _ in self.taumap], axis=1)
        return (pred - meas).reshape(-1)


def log_report(res: Sequence[np.ndarray], mode: str, tolerance: float, inputs: Mapping[str, str],
               law: Mapping[str, Any], extra: Mapping[str, Any]) -> dict[str, Any]:
    """The fitted replay of every log as ``studio.report.v1``: RMS within tolerance blocks, the largest difference
    and the half-step check warn."""
    unit = "joint" if mode == "joints" else "torque"
    flat = np.concatenate([np.asarray(r, dtype=np.float64) for r in res]) if res else np.zeros(0)
    finite = bool(len(flat) and np.isfinite(flat).all())
    checks = [rr.check("finite", "blocker", "pass" if finite else "fail", finite, True, tool=TOOL)]
    quality: dict[str, float] = {}
    rms = mx = None
    if finite:
        rms, mx = float(np.sqrt(np.mean(flat ** 2))), float(np.abs(flat).max())
        checks.append(rr.check(f"rms_{unit}", "blocker", "pass" if rms <= tolerance else "fail", round(rms, 6),
                               tolerance, tool=TOOL))
        checks.append(rr.check(f"max_{unit}", "warning", "pass" if mx <= 3 * tolerance else "fail", round(mx, 6),
                               3 * tolerance, tool=TOOL))
        quality = {f"rms_{unit}": max(0.0, 1.0 - rms / tolerance), f"max_{unit}": max(0.0, 1.0 - mx / (3 * tolerance))}
    else:
        checks.append(rr.not_measured(f"rms_{unit}", "blocker", tolerance, tool=TOOL, reason="the replay diverged"))
    checks.append(rr.check("dt_half_m", "warning", "pass" if law["value"] <= tolerance else "fail",
                           round(float(law["value"]), 6), tolerance, tool=TOOL))
    doc = rr.metrics_doc(MEASURE_OP, inputs=inputs, thresholds={"tolerance": tolerance, "max": 3 * tolerance},
                         checks=checks, code_digest=code_digest(), quality=quality,
                         extra={"residual": {"mode": mode, "rms": rms, "max": mx, "logs": len(res),
                                             "rms_by_log": [float(np.sqrt(np.mean(np.asarray(r) ** 2))) if len(r) else None
                                                            for r in res]}, **extra})
    problems = rr.metrics_problems(doc)
    if problems:
        raise P.PhysicsFailure(f"the report breaks its rules: {problems[0]}")
    return doc


def intervals(stack: Callable[[np.ndarray], np.ndarray], x: np.ndarray, lo: np.ndarray, hi: np.ndarray
              ) -> list[dict[str, Any]]:
    """Each fitted value's standard error and 95% interval from the residual's Jacobian at the fit (forward
    differences): cov = s^2 (J^T J)^-1, s^2 the residual's sum of squares over its degrees of freedom. A parameter
    the data cannot see shows as a wide interval or a strong correlation; one that moves nothing at all is ``seen``
    false, with its bounds as the interval."""
    r0 = stack(x)
    cols = []
    for i in range(len(x)):
        h = 1e-4 * (hi[i] - lo[i])
        xi = x.copy()
        xi[i] = x[i] + h if x[i] + h <= hi[i] else x[i] - h
        cols.append((stack(xi) - r0) / (xi[i] - x[i]))
    jac = np.stack(cols, axis=1)
    dof = max(1, len(r0) - len(x))
    s2 = float(np.sum(r0 ** 2)) / dof
    cov = s2 * np.linalg.pinv(jac.T @ jac)
    std = np.sqrt(np.clip(np.diag(cov), 0, None))
    corr = cov / np.outer(std, std) if (std > 0).all() else np.zeros_like(cov)
    out = []
    for i in range(len(x)):
        others = [abs(float(corr[i, j])) for j in range(len(x)) if j != i]
        if not np.abs(jac[:, i]).max() * (hi[i] - lo[i]) > 1e-9:
            out.append({"std": None, "lo95": float(lo[i]), "hi95": float(hi[i]), "max_correlation": 0.0, "seen": False})
            continue
        out.append({"seen": True, "std": float(std[i]), "lo95": float(x[i] - 1.96 * std[i]), "hi95": float(x[i] + 1.96 * std[i]),
                    "max_correlation": round(max(others), 4) if others else 0.0})
    return out


def verb_fit(spec: Mapping[str, Any]) -> dict[str, Any]:
    started = time.perf_counter()
    params = spec["params"]
    mj = _mj()
    model_path = params["model"]
    fit = parse_fit(read_fit(params.get("fit")))
    tolerance = _tolerance(params)
    max_evals = int(params.get("max_evals", 300))
    if not 1 <= max_evals <= EVALS_MAX:
        P.fail(f"params.max_evals is 1 to {EVALS_MAX}")
    columns = read_fit(params["columns"]) if params.get("columns") else None
    if columns is not None and not (isinstance(columns, dict) and all(isinstance(v, str) for v in columns.values())):
        P.fail("params.columns maps a log's column names to q:<joint>, ctrl:<actuator> or tau:<actuator>")
    base = mj.MjModel.from_xml_path(model_path)
    paths = [params["target"], *list(params.get("logs") or [])]
    if len(paths) > LOGS_MAX:
        P.fail(f"params.target and params.logs are at most {LOGS_MAX} recordings together")
    logs = [is_log(p) for p in paths]
    if len(set(logs)) > 1:
        P.fail("params.target and params.logs are all robot log tables, or all motions (rows.npz or tracks): not a mix")
    late = [r["name"] for r in fit if r.get("recording") is not None and r["recording"] >= len(paths)]
    if late:
        P.fail(f"params.fit {late[0]} names a recording past the {len(paths)} given")
    targets = [read_log(p, columns) if lg else motion(p, model=base, row=int(params.get("target_row", 0)))
               for p, lg in zip(paths, logs)]
    for p, target in zip(paths, targets):
        if not 2 <= len(target["t"]) <= SAMPLES_MAX:
            P.fail(f"{Path(p).name} has {len(target['t'])} samples: 2 to {SAMPLES_MAX:,}")
    controls = read_log(params["controls"], columns) if params.get("controls") else None
    if controls is not None and len(paths) > 1:
        P.fail("params.controls goes with one target; with params.logs put each log's ctrl:<actuator> columns in it")
    mode = str(params.get("residual") or ("points" if not logs[0] else "joints" if targets[0]["log"]["q"] else "torque"))
    if mode not in RESIDUALS or (mode == "points") == logs[0]:
        P.fail("params.residual is points for a rows.npz or tracks target, joints or torque for a robot log")
    fitters = [Fitter(model_path, fit, tg, controls, index=k) for k, tg in enumerate(targets)]
    lo = np.asarray([r["lo"] for r in fit])
    hi = np.asarray([r["hi"] for r in fit])
    x0 = np.asarray([r["init"] for r in fit])
    history: list[float] = []
    #: The best values any evaluation found, and their cost: a fit stopped by max_evals keeps them.
    best_seen: list[Any] = [float("inf"), x0.copy()]

    def stack(point: np.ndarray) -> np.ndarray:
        """Every recording's residual, one after another (a diverged run counts 1e3 a term)."""
        parts = [f.residual(f.run(point), mode) for f in fitters]
        res = np.concatenate(parts) if parts else np.zeros(0)
        return np.where(np.isfinite(res), res, 1e3)

    #: Each distinct point's residual: the solver asks the same point again (a step held at a bound, a refused step),
    #: and max_evals counts runs of the model, not questions.
    asked: dict[bytes, np.ndarray] = {}

    def residual(x: np.ndarray) -> np.ndarray:
        cols = x.reshape(len(fit), -1)
        out = []
        for c in range(cols.shape[1]):
            point = np.asarray(cols[:, c], dtype=np.float64)
            if point.tobytes() in asked:
                out.append(asked[point.tobytes()])
                continue
            if sum(f.evals for f in fitters) >= max_evals:
                raise StopIteration
            res = stack(point)
            asked[point.tobytes()] = res
            cost = float(np.sum(res ** 2))
            if cost < best_seen[0]:
                best_seen[:] = [cost, point.copy()]
            out.append(res)
        return np.stack(out, axis=1)

    from mujoco import minimize  # noqa: PLC0415
    x_fit, logs_seen = x0.copy(), []
    stopped = "converged"
    try:
        frictions = [i for i, row in enumerate(fit) if row["kind"] in FRICTIONS and hi[i] > 0]
        if frictions:
            residual(x0[:, None])
        for group in (frictions,) if len(frictions) <= 2 else [(i,) for i in frictions]:
            # Two frictions are tried together (a roll and a spin trade against each other), more one after another.
            tried = [np.geomspace(min(max(lo[i], FRICTION_MIN), hi[i]), hi[i], FRICTION_STARTS) for i in group]
            base = (best_seen[1] if frictions else x0).copy()
            for values in itertools.product(*tried) if group else ():
                trial = base.copy()
                trial[list(group)] = values
                residual(trial[:, None])
        if frictions:
            x0 = best_seen[1].copy()
        x_fit, logs_seen = minimize.least_squares(x0, residual, bounds=[lo, hi], max_iter=100, verbose=0,
                                                  iter_callback=lambda log: history.extend(
                                                      [float(log[-1].objective)] if log else []))
    except StopIteration:
        stopped = "max_evals"
        x_fit = best_seen[1]
    searched = sum(f.evals for f in fitters)
    x_fit = np.clip(np.asarray(x_fit, dtype=np.float64), lo, hi)
    spread = intervals(stack, x_fit, lo, hi)
    first = fitters[0]
    best = first.run(x_fit)
    half = first.run(x_fit, half=True)
    law = {"value": float(np.nanmax(np.linalg.norm(half["pos"] - best["pos"], axis=2))) if best["pos"].shape[1]
           and np.isfinite(half["pos"]).all() else
           float(np.nanmax(np.abs(half["qpos"] - best["qpos"]))) if np.isfinite(half["qpos"]).all() else float("inf")}
    P.OUT.mkdir(exist_ok=True)
    first.compiled(x_fit)
    (P.OUT / "model_fit.xml").write_text(first.spec.to_xml())
    arrays = {"row_id": np.asarray(["fit"]), "t": first.target["t"], "qpos": best["qpos"][None], "qvel": best["qvel"][None],
              "final_qpos": best["qpos"][-1][None], "final_qvel": best["qvel"][-1][None],
              "diverged": np.asarray([not np.isfinite(best["qpos"]).all()])}
    P.write_trace(arrays, P.OUT / "rows.npz")
    per_log = [f.residual(f.run(x_fit), mode) for f in fitters]
    flat = np.concatenate(per_log) if per_log else np.zeros(0)
    ids = residuals(best, first.target)[1] if mode == "points" else \
        [f"q:{n}" for n, _ in first.qmap] if mode == "joints" else [f"tau:{n}" for n, _ in first.taumap]
    rms = float(np.sqrt(np.mean(flat ** 2))) if len(flat) else None
    doc = {"schema": "render.fit.v1", "params": [{**{k: r[k] for k in ("name", "lo", "hi", "init")},
                                                   "value": round(float(v), 9), **s} for r, v, s in zip(fit, x_fit, spread)],
           "stopped": stopped, "evals": searched, "iterations": len(history), "cost_by_iteration": history,
           "residual": mode, "rms": rms, "rms_m": rms if mode == "points" else None, "matched": ids[:200],
           "logs": [{"file": Path(p).name, "samples": int(len(f.target["t"])),
                     "rms": float(np.sqrt(np.mean(r ** 2))) if len(r) else None} for p, f, r in zip(paths, fitters, per_log)],
           "replayed_commands": bool(first.ctrl_src), "timestep": first.timestep, "samples": int(len(first.target["t"]))}
    unseen = [r["name"] for r, s in zip(fit, spread) if not s["seen"]]
    if unseen:
        doc["unseen"] = {"names": unseen, "why": "the run is the same whatever this value is, so the number is only its start. "
                         "For a friction: the other geom's larger value or higher priority wins the contact (give this "
                         "geom priority=\"1\"), or the object never slides, spins or rolls in the recording"}
    (P.OUT / "fit.json").write_text(json.dumps(doc, sort_keys=True, indent=1))
    inputs = {Path(p).name: P._sha(Path(p)) for p in (model_path, *paths, params.get("controls")) if p}
    if mode == "points":
        metrics = trajectory_report(best, first.target, tolerance, inputs, extra={"produced_by": "physics.fit"}, law=law)
    else:
        metrics = log_report(per_log, mode, tolerance, inputs, law, {"produced_by": "physics.fit"})
    write_metrics(metrics)
    report = {"op": "physics.fit", "engine": "mujoco", "versions": {"mujoco": mj.__version__, "numpy": np.__version__},
              "fit": doc["params"], "unseen": unseen, "stopped": stopped, "evals": searched, "residual": mode, "rms": rms,
              "rms_m": doc["rms_m"], "dt_half_m": law["value"], "score": metrics["score"], "verdict": metrics["verdict"],
              "s_call": round(time.perf_counter() - started, 4),
              "output_hash": P.arrays_hash(arrays).hexdigest()}
    (P.OUT / "report.json").write_text(json.dumps(report, sort_keys=True, indent=1, default=str))
    return report


VERBS = {"fit": verb_fit, "measure": verb_measure}


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] not in VERBS:
        print(f"usage: physics_fit.py <{'|'.join(VERBS)}> <spec json>", file=sys.stderr)
        return 2
    spec = json.loads(argv[1])
    return P.run_verb(lambda: VERBS[argv[0]](spec))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
