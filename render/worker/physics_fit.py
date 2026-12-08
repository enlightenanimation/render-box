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
``geom_friction:<geom>`` (sliding), ``joint_damping:<joint>``, ``joint_stiffness:<joint>``, ``joint_armature:<joint>``,
``joint_frictionloss:<joint>``, ``gravity_z`` and ``qvel0:<joint>`` (the joint's first velocity at the start: a throw's
speed). The run starts from the target's first state (``rows.npz``) or the model's keyframe 0, steps the model's own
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
KINDS = ("body_mass", "geom_friction", "joint_damping", "joint_stiffness", "joint_armature", "joint_frictionloss",
         "gravity_z", "qvel0")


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


def motion(path: str, *, model: Any = None, row: int = 0) -> dict[str, Any]:
    """``{t, ids, pos [sample, point, 3], qpos?, qvel?}`` from a ``rows.npz`` (bodies, by name) or a tracks file."""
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
        checks.append(rr.check("rms_m", "blocker", "pass" if rms <= tolerance else "fail", round(rms, 6), tolerance,
                               tool=TOOL))
        checks.append(rr.check("max_m", "warning", "pass" if mx <= 3 * tolerance else "fail", round(mx, 6),
                               3 * tolerance, tool=TOOL, where=[{"t0": float(target["t"][worst]),
                                                                  "t1": float(target["t"][worst])}]))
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


def parse_fit(rows: Any) -> list[dict[str, Any]]:
    if not isinstance(rows, list) or not 1 <= len(rows) <= PARAMS_MAX:
        P.fail(f"params.fit lists 1 to {PARAMS_MAX} parameters {{name, lo, hi, init?}}")
    out, names = [], set()
    for k, r in enumerate(rows):
        name = r.get("name") if isinstance(r, dict) else None
        kind = str(name).split(":", 1)[0] if isinstance(name, str) else ""
        if kind not in KINDS or (kind != "gravity_z" and ":" not in name) or name in names:
            P.fail(f"params.fit[{k}].name is one of {', '.join(KINDS)} (with :<name> but gravity_z), once each")
        names.add(name)
        lo, hi = r.get("lo"), r.get("hi")
        if not all(isinstance(v, (int, float)) and not isinstance(v, bool) and np.isfinite(v) for v in (lo, hi)) or lo >= hi:
            P.fail(f"params.fit[{k}] has finite numbers lo < hi")
        init = r.get("init", (lo + hi) / 2)
        if not isinstance(init, (int, float)) or not lo <= init <= hi:
            P.fail(f"params.fit[{k}].init is inside [lo, hi]")
        out.append({"name": name, "kind": kind, "target": name.split(":", 1)[1] if ":" in name else None,
                    "lo": float(lo), "hi": float(hi), "init": float(init)})
    return out


def _set_first(obj: Any, field: str, value: float) -> None:
    """Set a spec field, or the first element of one MuJoCo keeps as an array (4.x keeps joint damping as three)."""
    current = getattr(obj, field)
    if isinstance(current, (int, float)):
        setattr(obj, field, value)
    else:
        arr = np.array(current, dtype=np.float64)
        arr.reshape(-1)[0] = value
        setattr(obj, field, arr)


class Fitter:
    """Compiles the model with candidate values (``MjSpec``) and runs it from the start state, sampled at the target's
    times."""

    def __init__(self, model_path: str, fit: Sequence[Mapping[str, Any]], target: Mapping[str, Any]) -> None:
        self.mj = _mj()
        try:
            self.spec = self.mj.MjSpec.from_file(model_path)
            base = self.spec.compile()
        except Exception as e:  # noqa: BLE001 - the compiler's own message is the reason
            P.fail(f"the model did not compile: {str(e)[:300]}")
        self.fit, self.target = list(fit), target
        self.timestep = float(base.opt.timestep)
        self.handles = [self._handle(row, base) for row in self.fit]
        t = target["t"]
        steps = np.rint((t - t[0]) / self.timestep).astype(np.int64)
        if np.abs(steps * self.timestep - (t - t[0])).max() > 1e-6 * max(1.0, float(t[-1])) or (np.diff(steps) <= 0).any():
            P.fail(f"the target's samples ({len(t)}) do not fall on the model's {self.timestep} s steps")
        if steps[-1] > STEPS_MAX:
            P.fail(f"the target lasts {int(steps[-1]):,} steps of the model, past {STEPS_MAX:,}")
        self.steps = steps
        data = self.mj.MjData(base)
        if "qpos" in target:
            self.q0, self.v0 = target["qpos"][0].copy(), target["qvel"][0].copy()
        else:
            if base.nkey:
                self.mj.mj_resetDataKeyframe(base, data, 0)
            self.q0, self.v0 = data.qpos.copy(), data.qvel.copy()
        self.ids = [self.mj.mj_id2name(base, self.mj.mjtObj.mjOBJ_BODY, b) or f"body{b}" for b in range(1, base.nbody)]
        self.sites = {self.mj.mj_id2name(base, self.mj.mjtObj.mjOBJ_SITE, s): s for s in range(base.nsite)}
        self.evals = 0

    def _handle(self, row: Mapping[str, Any], base: Any) -> Callable[[Any, float], None] | int:
        kind, name, s = row["kind"], row["target"], self.spec
        if kind == "gravity_z":
            return lambda spec, v: spec.option.gravity.__setitem__(2, v)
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
        if kind == "geom_friction":
            if s.geom(name) is None:
                P.fail(f"params.fit {row['name']}: the model has no geom {name}")
            return lambda spec, v: spec.geom(name).friction.__setitem__(0, v)
        if s.joint(name) is None:
            P.fail(f"params.fit {row['name']}: the model has no joint {name}")
        field = kind.split("_", 1)[1]
        return lambda spec, v: _set_first(spec.joint(name), field, v)

    def compiled(self, x: np.ndarray, timestep: float | None = None) -> tuple[Any, np.ndarray]:
        qvel = self.v0.copy()
        for handle, v in zip(self.handles, x):
            if isinstance(handle, int):
                qvel[handle] = float(v)
            else:
                handle(self.spec, float(v))
        model = self.spec.compile()
        if timestep:
            model.opt.timestep = timestep
        return model, qvel

    def run(self, x: np.ndarray, *, half: bool = False) -> dict[str, Any]:
        """The model's run with ``x``: positions of the matched points at the target's samples, and the states."""
        model, qvel = self.compiled(x, self.timestep / 2 if half else None)
        data = self.mj.MjData(model)
        data.qpos[:], data.qvel[:] = self.q0, qvel
        steps = self.steps * (2 if half else 1)
        n = len(steps)
        qpos, qv = np.zeros((n, model.nq)), np.zeros((n, model.nv))
        done = 0
        for k, want in enumerate(steps):
            while done < want:
                self.mj.mj_step(model, data)
                done += 1
            if not np.isfinite(data.qpos).all():
                qpos[k:], qv[k:] = np.nan, np.nan
                break
            qpos[k], qv[k] = data.qpos, data.qvel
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
        if not np.isfinite(qpos).all():
            pos[:] = np.nan
        return {"t": self.target["t"], "ids": ids, "pos": pos, "qpos": qpos, "qvel": qv, "model": model}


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
    base = mj.MjModel.from_xml_path(model_path)
    target = motion(params["target"], model=base, row=int(params.get("target_row", 0)))
    if not 2 <= len(target["t"]) <= SAMPLES_MAX:
        P.fail(f"the target has {len(target['t'])} samples: 2 to {SAMPLES_MAX:,}")
    fitter = Fitter(model_path, fit, target)
    lo = np.asarray([r["lo"] for r in fit])
    hi = np.asarray([r["hi"] for r in fit])
    x0 = np.asarray([r["init"] for r in fit])
    history: list[float] = []
    #: The best values any evaluation found, and their cost: a fit stopped by max_evals keeps them.
    best_seen: list[Any] = [float("inf"), x0.copy()]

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
            if fitter.evals >= max_evals:
                raise StopIteration
            res, _ids = residuals(fitter.run(point), target)
            res = np.where(np.isfinite(res), res, 1e3)
            asked[point.tobytes()] = res
            cost = float(np.sum(res ** 2))
            if cost < best_seen[0]:
                best_seen[:] = [cost, np.asarray(cols[:, c], dtype=np.float64).copy()]
            out.append(res)
        return np.stack(out, axis=1)

    from mujoco import minimize  # noqa: PLC0415
    x_fit, logs = x0.copy(), []
    stopped = "converged"
    try:
        x_fit, logs = minimize.least_squares(x0, residual, bounds=[lo, hi], max_iter=100, verbose=0,
                                             iter_callback=lambda log: history.extend(
                                                 [float(log[-1].objective)] if log else []))
    except StopIteration:
        stopped = "max_evals"
        x_fit = best_seen[1]
    searched = fitter.evals
    x_fit = np.clip(np.asarray(x_fit, dtype=np.float64), lo, hi)
    best = fitter.run(x_fit)
    half = fitter.run(x_fit, half=True)
    law = {"value": float(np.nanmax(np.linalg.norm(half["pos"] - best["pos"], axis=2))) if np.isfinite(half["pos"]).all()
           else float("inf")}
    P.OUT.mkdir(exist_ok=True)
    fitter.compiled(x_fit)
    (P.OUT / "model_fit.xml").write_text(fitter.spec.to_xml())
    arrays = {"row_id": np.asarray(["fit"]), "t": target["t"], "qpos": best["qpos"][None], "qvel": best["qvel"][None],
              "final_qpos": best["qpos"][-1][None], "final_qvel": best["qvel"][-1][None],
              "diverged": np.asarray([not np.isfinite(best["qpos"]).all()])}
    P.write_trace(arrays, P.OUT / "rows.npz")
    res, ids = residuals(best, target)
    doc = {"schema": "render.fit.v1", "params": [{**{k: r[k] for k in ("name", "lo", "hi", "init")},
                                                   "value": round(float(v), 9)} for r, v in zip(fit, x_fit)],
           "stopped": stopped, "evals": searched, "iterations": len(history), "cost_by_iteration": history,
           "rms_m": float(np.sqrt(np.mean(res ** 2))) if len(res) else None, "matched": ids[:200],
           "timestep": fitter.timestep, "samples": int(len(target["t"]))}
    (P.OUT / "fit.json").write_text(json.dumps(doc, sort_keys=True, indent=1))
    inputs = {Path(p).name: P._sha(Path(p)) for p in (model_path, params["target"])}
    metrics = trajectory_report(best, target, tolerance, inputs, extra={"produced_by": "physics.fit"}, law=law)
    write_metrics(metrics)
    report = {"op": "physics.fit", "engine": "mujoco", "versions": {"mujoco": mj.__version__, "numpy": np.__version__},
              "fit": doc["params"], "stopped": stopped, "evals": searched, "rms_m": doc["rms_m"],
              "dt_half_m": law["value"], "score": metrics["score"], "verdict": metrics["verdict"],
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
