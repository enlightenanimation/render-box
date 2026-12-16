"""``physics.optimize``: a Sobol sample of a MuJoCo model's parameters, their sensitivity indices and the best design.

The call names a model (MJCF) and a design ``.json``: ``{"params": [{name, lo, hi}], "steps": n, "objective":
{"quantity", "reduce", "goal", "target"?}}``. A parameter name is one of ``physics.fit``'s (``body_mass:<body>``,
``geom_friction:<geom>``, ``joint_damping:<joint>``, ``joint_stiffness:<joint>``, ``joint_armature:<joint>``,
``joint_frictionloss:<joint>``, ``gravity_z``, ``qvel0:<joint>``), at most 8. The quantity is ``qpos:<joint>``,
``qvel:<joint>``, ``body_pos:<body>:<x|y|z>`` or ``site_pos:<site>:<x|y|z>``, read at every sample of one run from the
model's keyframe 0 with that keyframe's controls held (zero without one); ``reduce`` (final, max, min, mean, abs_max) makes it one number, and ``goal`` (min, max, target)
makes that the cost.

Three stages, serial, on CPU, so the same call repeats to the bit:

1. **Sample.** ``samples`` points (a power of two) of an unscrambled Sobol sequence (Joe and Kuo's direction numbers,
   Gray-code order) in ``2 d`` dimensions: the first ``d`` columns are matrix A, the next ``d`` matrix B. Every A and B
   row is run.
2. **Sensitivity** (``sensitivity``, on by default): the ``d`` mixed matrices AB_i are run too, and each parameter's
   first-order and total index of the reduced quantity come from Jansen's estimators (Saltelli et al. 2010). The same
   indices from the first half of the rows are reported beside them; their largest difference is the
   ``indices_stable`` warning.
3. **Optimise.** A bounded Nelder-Mead search from the best sampled point spends what ``max_evals`` leaves.

Checks in ``out/metrics.json`` (``studio.report.v1``): ``finite`` and ``rerun`` (the optimum scored again by a model
compiled afresh from the file, outside the optimiser) are blockers; ``on_bound`` (no value sits on a bound),
``dt_half`` (the value at half the timestep) and ``indices_stable`` are warnings. It writes ``out/optimum.json``,
``out/samples.json`` (every run: its values, the reduced quantity and the cost), ``out/model_best.xml``,
``out/rows.npz`` (the best run in ``physics.run``'s form) and ``out/report.json``. ``qvel0`` is a start state, not a
model value, so ``model_best.xml`` does not carry it: ``optimum.json`` does.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Mapping

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import physics as P  # noqa: E402
import physics_fit as F  # noqa: E402

rr = F.rr
OP = "physics.optimize"
TOOL = "render-box optimize v1"
PARAMS_MAX = 8
SAMPLES_MAX = 1024
EVALS_MAX = 20_000
STEPS_MAX = 200_000
TRACE_MAX = 2000
REDUCES = ("final", "max", "min", "mean", "abs_max")
GOALS = ("min", "max", "target")
QUANTITIES = ("qpos", "qvel", "body_pos", "site_pos")
#: Joe and Kuo (2008), new-joe-kuo-6, dimensions 2 to 16: (degree s, coefficients a, initial m_1..m_s). Dimension 1 is
#: the van der Corput sequence.
JOE_KUO = ((1, 0, (1,)), (2, 1, (1, 3)), (3, 1, (1, 3, 1)), (3, 2, (1, 1, 1)), (4, 1, (1, 1, 3, 3)),
           (4, 4, (1, 3, 5, 13)), (5, 2, (1, 1, 5, 5, 17)), (5, 4, (1, 1, 5, 5, 5)), (5, 7, (1, 1, 7, 11, 19)),
           (5, 11, (1, 1, 5, 1, 1)), (5, 13, (1, 1, 1, 3, 11)), (5, 14, (1, 3, 5, 5, 31)),
           (6, 1, (1, 3, 3, 9, 7, 49)), (6, 13, (1, 1, 1, 15, 21, 21)), (6, 16, (1, 3, 1, 13, 27, 49)))
BITS = 32


def code_digest() -> str:
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def sobol(n: int, d: int) -> np.ndarray:
    """The first ``n`` points of the unscrambled Sobol sequence in ``d`` dimensions (1 to 16), in [0, 1)."""
    if not 1 <= d <= len(JOE_KUO) + 1:
        P.fail(f"a Sobol sample has 1 to {len(JOE_KUO) + 1} dimensions")
    v = np.zeros((d, BITS), dtype=np.uint64)
    v[0] = [1 << (BITS - 1 - k) for k in range(BITS)]
    for j in range(1, d):
        s, a, m = JOE_KUO[j - 1]
        col = [m[k] << (BITS - 1 - k) for k in range(s)]
        for k in range(s, BITS):
            x = col[k - s] ^ (col[k - s] >> s)
            for i in range(1, s):
                if (a >> (s - 1 - i)) & 1:
                    x ^= col[k - i]
            col.append(x)
        v[j] = col
    out = np.zeros((n, d), dtype=np.uint64)
    x = np.zeros(d, dtype=np.uint64)
    for i in range(1, n):
        c, k = 0, i - 1
        while k & 1:
            k >>= 1
            c += 1
        x = x ^ v[:, c]
        out[i] = x
    return out.astype(np.float64) / float(1 << BITS)


def jansen(fa: np.ndarray, fb: np.ndarray, fab: np.ndarray) -> tuple[list[float | None], list[float | None]]:
    """First-order and total indices from f(A), f(B) and f(AB_i) (rows: i), by Jansen's estimators."""
    var = float(np.var(np.concatenate([fa, fb])))
    if not np.isfinite(var) or var <= 1e-300:
        return [None] * len(fab), [None] * len(fab)
    first = [round(float(1.0 - np.mean((fb - fab[i]) ** 2) / (2 * var)), 6) for i in range(len(fab))]
    total = [round(float(np.mean((fa - fab[i]) ** 2) / (2 * var)), 6) for i in range(len(fab))]
    return first, total


def parse_design(doc: Any) -> dict[str, Any]:
    if not isinstance(doc, dict):
        P.fail("params.design is a JSON object {params, steps, objective}")
    rows = doc.get("params")
    if not isinstance(rows, list) or not 1 <= len(rows) <= PARAMS_MAX:
        P.fail(f"params.design lists 1 to {PARAMS_MAX} params {{name, lo, hi}}")
    fit = F.parse_fit([{k: r[k] for k in ("name", "lo", "hi") if k in r} if isinstance(r, dict) else r for r in rows])
    steps = doc.get("steps")
    if not isinstance(steps, int) or isinstance(steps, bool) or not 1 <= steps <= STEPS_MAX:
        P.fail(f"params.design steps is 1 to {STEPS_MAX:,}")
    obj = doc.get("objective")
    quantity = obj.get("quantity") if isinstance(obj, dict) else None
    parts = quantity.split(":") if isinstance(quantity, str) else []
    if not parts or parts[0] not in QUANTITIES or len(parts) != (3 if parts[0].endswith("_pos") else 2) \
            or (parts[0].endswith("_pos") and parts[2] not in ("x", "y", "z")) or not parts[1]:
        P.fail("params.design objective.quantity is qpos:<joint>, qvel:<joint>, body_pos:<body>:<x|y|z> or "
               "site_pos:<site>:<x|y|z>")
    reduce, goal = obj.get("reduce", "final"), obj.get("goal", "min")
    if reduce not in REDUCES or goal not in GOALS:
        P.fail(f"params.design objective.reduce is one of {', '.join(REDUCES)} and goal one of {', '.join(GOALS)}")
    target = obj.get("target")
    if goal == "target" and (not isinstance(target, (int, float)) or isinstance(target, bool) or not np.isfinite(target)):
        P.fail("params.design objective.target is a number when goal is target")
    return {"fit": fit, "steps": steps, "parts": parts, "quantity": quantity, "reduce": reduce, "goal": goal,
            "target": float(target) if goal == "target" else None}


class Design:
    """One model, its parameters and its objective: ``value(x)`` runs the model and reduces the quantity."""

    def __init__(self, model_path: str, design: Mapping[str, Any]) -> None:
        self.design = design
        mj = F._mj()
        base = mj.MjModel.from_xml_path(model_path)
        stride = -(-design["steps"] // TRACE_MAX)
        marks = np.unique(np.append(np.arange(0, design["steps"] + 1, stride), design["steps"]))
        parts = design["parts"]
        target = {"t": marks * float(base.opt.timestep), "ids": [parts[1]] if parts[0] == "site_pos" else []}
        self.fitter = F.Fitter(model_path, design["fit"], target)
        if base.nkey and base.nu:
            self.fitter.ctrl0 = np.array(base.key_ctrl[0], dtype=np.float64)
        kind, name = parts[0], parts[1]
        if kind in ("qpos", "qvel"):
            j = mj.mj_name2id(base, mj.mjtObj.mjOBJ_JOINT, name)
            if j < 0:
                P.fail(f"objective {design['quantity']}: the model has no joint {name}")
            self.index = int(base.jnt_qposadr[j] if kind == "qpos" else base.jnt_dofadr[j])
        elif name not in (self.fitter.sites if kind == "site_pos" else self.fitter.ids):
            P.fail(f"objective {design['quantity']}: the model has no {kind[:-4]} {name}")
        self.lo = np.asarray([r["lo"] for r in design["fit"]])
        self.hi = np.asarray([r["hi"] for r in design["fit"]])

    def series(self, run: Mapping[str, Any]) -> np.ndarray:
        kind, name = self.design["parts"][0], self.design["parts"][1]
        if kind in ("qpos", "qvel"):
            return run[kind][:, self.index]
        return run["pos"][:, run["ids"].index(name), "xyz".index(self.design["parts"][2])]

    def reduced(self, run: Mapping[str, Any]) -> float:
        q = self.series(run)
        if not np.isfinite(q).all() or not np.isfinite(run["qpos"]).all():
            return float("nan")
        how = self.design["reduce"]
        return float({"final": q[-1], "max": q.max(), "min": q.min(), "mean": q.mean(), "abs_max": np.abs(q).max()}[how])

    def cost(self, value: float) -> float:
        if not np.isfinite(value):
            return float("inf")
        goal = self.design["goal"]
        return value if goal == "min" else -value if goal == "max" else abs(value - self.design["target"])

    def at(self, unit: np.ndarray) -> np.ndarray:
        return self.lo + np.clip(unit, 0.0, 1.0) * (self.hi - self.lo)

    def value(self, unit: np.ndarray, *, half: bool = False) -> tuple[float, dict[str, Any]]:
        run = self.fitter.run(self.at(unit), half=half)
        return self.reduced(run), run


def nelder_mead(cost: Any, x0: np.ndarray, f0: float, budget: int) -> tuple[np.ndarray, float, str]:
    """Bounded Nelder-Mead in the unit cube (points are clipped): the best point, its cost and why it stopped."""
    d = len(x0)
    if budget < d + 1:
        return x0, f0, "max_evals"
    pts, vals = [x0.copy()], [f0]
    for i in range(d):
        p = x0.copy()
        p[i] = p[i] + 0.05 if p[i] <= 0.9 else p[i] - 0.05
        pts.append(p)
        vals.append(cost(p))
    used, stopped = d, "max_evals"
    while used + 2 <= budget:
        order = np.argsort(vals, kind="stable")
        pts, vals = [pts[i] for i in order], [vals[i] for i in order]
        if max(np.abs(p - pts[0]).max() for p in pts[1:]) < 1e-6:
            stopped = "converged"
            break
        centre = np.mean(pts[:-1], axis=0)
        refl = np.clip(centre + (centre - pts[-1]), 0, 1)
        fr = cost(refl)
        used += 1
        if fr < vals[0]:
            exp = np.clip(centre + 2 * (centre - pts[-1]), 0, 1)
            fe = cost(exp)
            used += 1
            pts[-1], vals[-1] = (exp, fe) if fe < fr else (refl, fr)
        elif fr < vals[-2]:
            pts[-1], vals[-1] = refl, fr
        else:
            con = centre + 0.5 * ((refl if fr < vals[-1] else pts[-1]) - centre)
            fc = cost(con)
            used += 1
            if fc < min(fr, vals[-1]):
                pts[-1], vals[-1] = con, fc
            elif used + d <= budget:
                for i in range(1, d + 1):
                    pts[i] = pts[0] + 0.5 * (pts[i] - pts[0])
                    vals[i] = cost(pts[i])
                used += d
            else:
                break
    best = int(np.argmin(vals))
    return pts[best], vals[best], stopped


def verb_optimize(spec: Mapping[str, Any]) -> dict[str, Any]:
    started = time.perf_counter()
    params = spec["params"]
    model_path = params["model"]
    try:
        design = parse_design(json.loads(Path(params["design"]).read_text()))
    except (OSError, ValueError) as e:
        P.fail(f"params.design is not JSON: {str(e)[:200]}")
    n = int(params.get("samples", 64))
    if not 8 <= n <= SAMPLES_MAX or n & (n - 1):
        P.fail(f"params.samples is a power of two, 8 to {SAMPLES_MAX}")
    sensitivity = bool(params.get("sensitivity", True))
    d = len(design["fit"])
    sampled = n * (2 + (d if sensitivity else 0))
    max_evals = int(params.get("max_evals", sampled + 200))
    if not sampled + 3 <= max_evals <= EVALS_MAX:
        P.fail(f"params.max_evals is at least the sample's {sampled} runs plus 3 and at most {EVALS_MAX:,}")
    tolerance = float(params.get("tolerance", 0.02))
    if not 0 < tolerance <= 1:
        P.fail("params.tolerance is above 0 and at most 1")
    D = Design(model_path, design)
    log: list[dict[str, Any]] = []

    def score(unit: np.ndarray, stage: str) -> float:
        value, _run = D.value(unit)
        c = D.cost(value)
        log.append({"stage": stage, "values": [round(float(v), 9) for v in D.at(unit)],
                    "value": value if np.isfinite(value) else None, "cost": c if np.isfinite(c) else None})
        return c

    points = sobol(n, 2 * d)
    A, B = points[:, :d], points[:, d:]
    fa = np.asarray([score(u, "A") for u in A])
    fb = np.asarray([score(u, "B") for u in B])
    units, costs = [*A, *B], [*fa, *fb]
    indices = None
    if sensitivity:
        va = np.asarray([r["value"] if r["value"] is not None else np.nan for r in log[:n]])
        vb = np.asarray([r["value"] if r["value"] is not None else np.nan for r in log[n:2 * n]])
        vab = np.zeros((d, n))
        for i in range(d):
            for k in range(n):
                u = A[k].copy()
                u[i] = B[k, i]
                costs.append(score(u, f"AB{i}"))
                units.append(u)
                vab[i, k] = log[-1]["value"] if log[-1]["value"] is not None else np.nan
        ok = np.isfinite(va) & np.isfinite(vb) & np.isfinite(vab).all(axis=0)
        first, total = jansen(va[ok], vb[ok], vab[:, ok])
        h = n // 2
        okh = ok[:h]
        first_h, total_h = jansen(va[:h][okh], vb[:h][okh], vab[:, :h][:, okh])
        shifts = [abs(a - b) for a, b in zip(first + total, first_h + total_h) if a is not None and b is not None]
        indices = {"rows": int(ok.sum()), "shift": round(max(shifts), 6) if shifts else None,
                   "params": [{"name": r["name"], "first": first[i], "total": total[i], "first_half_sample": first_h[i],
                               "total_half_sample": total_h[i]} for i, r in enumerate(design["fit"])]}
    start = int(np.argmin(costs))
    if not np.isfinite(costs[start]):
        P.fail("no sampled design gave a finite run: narrow the bounds or shorten the step")
    unit, cost, stopped = nelder_mead(lambda u: score(np.clip(u, 0, 1), "search"), np.asarray(units[start], dtype=float),
                                      float(costs[start]), max_evals - sampled)
    unit = np.clip(unit, 0, 1)
    x = D.at(unit)
    searched = D.fitter.evals
    # Outside the optimiser: a model compiled afresh from the file scores the same values.
    fresh = Design(model_path, design)
    value, best = fresh.value(unit)
    value_half, _ = fresh.value(unit, half=True)
    nominal = Design(model_path, {**design, "fit": [{**design["fit"][0], "kind": "qvel0_none"}][:0]})
    nominal_value = nominal.reduced(nominal.fitter.run(np.zeros(0)))
    finite = bool(np.isfinite(value))
    rerun = abs(D.cost(value) - cost) if finite else float("inf")
    edge = [r["name"] for r, u in zip(design["fit"], unit) if u <= 1e-6 or u >= 1 - 1e-6]
    scale = max(abs(value), abs(nominal_value) if np.isfinite(nominal_value) else 0.0, 1e-9) if finite else 1.0
    half = abs(value_half - value) / scale if finite and np.isfinite(value_half) else float("inf")
    checks = [rr.check("finite", "blocker", "pass" if finite else "fail", finite, True, tool=TOOL),
              rr.check("rerun", "blocker", "pass" if rerun <= 1e-9 else "fail", rerun if np.isfinite(rerun) else None,
                       1e-9, tool=TOOL, reason=None if rerun <= 1e-9 else "a fresh model does not repeat the optimum"),
              rr.check("on_bound", "warning", "fail" if edge else "pass", len(edge), 0, tool=TOOL,
                       reason=f"on a bound: {', '.join(edge)}" if edge else None),
              rr.check("dt_half", "warning", "pass" if half <= tolerance else "fail",
                       round(half, 6) if np.isfinite(half) else None, tolerance, tool=TOOL)]
    quality = {"dt_half": max(0.0, 1.0 - half / tolerance) if np.isfinite(half) else 0.0}
    if indices is not None and indices["shift"] is not None:
        checks.append(rr.check("indices_stable", "warning", "pass" if indices["shift"] <= 0.1 else "fail",
                               indices["shift"], 0.1, tool=TOOL))
        quality["indices_stable"] = max(0.0, 1.0 - indices["shift"] / 0.1)
    P.OUT.mkdir(exist_ok=True)
    fresh.fitter.compiled(x)
    (P.OUT / "model_best.xml").write_text(fresh.fitter.spec.to_xml())
    arrays = {"row_id": np.asarray(["best"]), "t": best["t"], "qpos": best["qpos"][None], "qvel": best["qvel"][None],
              "final_qpos": best["qpos"][-1][None], "final_qvel": best["qvel"][-1][None],
              "diverged": np.asarray([not finite])}
    P.write_trace(arrays, P.OUT / "rows.npz")
    doc = {"schema": "render.optimize.v1", "objective": {k: design[k] for k in ("quantity", "reduce", "goal", "target")},
           "steps": design["steps"], "timestep": D.fitter.timestep,
           "params": [{"name": r["name"], "lo": r["lo"], "hi": r["hi"], "value": round(float(v), 9)}
                      for r, v in zip(design["fit"], x)],
           "value": value if finite else None, "cost": cost, "value_half_timestep": value_half if np.isfinite(value_half) else None,
           "nominal_value": nominal_value if np.isfinite(nominal_value) else None,
           "samples": n, "evals": searched, "stopped": stopped, "sensitivity": indices}
    (P.OUT / "optimum.json").write_text(json.dumps(doc, sort_keys=True, indent=1))
    (P.OUT / "samples.json").write_text(json.dumps({"schema": "render.optimize.samples.v1",
                                                    "names": [r["name"] for r in design["fit"]], "rows": log},
                                                   sort_keys=True))
    inputs = {Path(p).name: P._sha(Path(p)) for p in (model_path, params["design"])}
    metrics = rr.metrics_doc(OP, inputs=inputs, thresholds={"tolerance": tolerance, "indices_shift": 0.1, "rerun": 1e-9},
                             checks=checks, code_digest=code_digest(), quality=quality,
                             extra={"optimum": {"params": doc["params"], "value": doc["value"], "cost": cost}})
    problems = rr.metrics_problems(metrics)
    if problems:
        raise P.PhysicsFailure(f"the report breaks its rules: {problems[0]}")
    (P.OUT / "metrics.json").write_text(json.dumps(metrics, sort_keys=True, indent=1) + "\n")
    report = {"op": OP, "engine": "mujoco", "versions": {"mujoco": F._mj().__version__, "numpy": np.__version__},
              "optimum": doc["params"], "value": doc["value"], "cost": cost, "evals": searched, "stopped": stopped,
              "verdict": metrics["verdict"], "score": metrics["score"],
              "s_call": round(time.perf_counter() - started, 4), "output_hash": P.arrays_hash(arrays).hexdigest()}
    (P.OUT / "report.json").write_text(json.dumps(report, sort_keys=True, indent=1, default=str))
    return report


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] != "optimize":
        print("usage: physics_optimize.py optimize <spec json>", file=sys.stderr)
        return 2
    spec = json.loads(argv[1])
    return P.run_verb(lambda: verb_optimize(spec))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
