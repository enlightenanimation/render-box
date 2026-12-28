"""Multi-integrator MuJoCo convergence, trajectory alignment, and sim-to-real margin checks.

Uses real MuJoCo plus NumPy; clones caller-supplied ``MjModel`` objects so
verification calls never mutate caller state.
"""
from __future__ import annotations

import argparse
import copy
import json
import math
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Sequence

import mujoco
import numpy as np

DEFAULT_MAX_QVEL = 1e4
_INTEGRATORS = (
    ("Euler", mujoco.mjtIntegrator.mjINT_EULER),
    ("RK4", mujoco.mjtIntegrator.mjINT_RK4),
    ("implicitfast", mujoco.mjtIntegrator.mjINT_IMPLICITFAST),
)


def _load_model_copy(xml_or_model: Any) -> mujoco.MjModel:
    if isinstance(xml_or_model, mujoco.MjModel):
        return copy.deepcopy(xml_or_model)
    if isinstance(xml_or_model, Path):
        return mujoco.MjModel.from_xml_path(str(xml_or_model))
    if isinstance(xml_or_model, str):
        stripped = xml_or_model.lstrip()
        if stripped.startswith("<"):
            return mujoco.MjModel.from_xml_string(xml_or_model)
        if Path(xml_or_model).is_file():
            return mujoco.MjModel.from_xml_path(xml_or_model)
        raise FileNotFoundError(f"Model file not found: {xml_or_model}")
    raise TypeError(f"xml_or_model must be MjModel, Path, or XML string, got {type(xml_or_model).__name__}")


def _interpolate_series(src_t: np.ndarray, src_y: np.ndarray, dst_t: np.ndarray) -> np.ndarray:
    if src_y.ndim == 1:
        src_y = src_y[:, None]
    out = np.empty((dst_t.shape[0], src_y.shape[1]), dtype=float)
    for col in range(src_y.shape[1]):
        out[:, col] = np.interp(dst_t, src_t, src_y[:, col])
    return out


# ---------------------------------------------------------------------------
# 1. Trajectory comparison and phase-lag estimation
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class TrajectoryComparison:
    """Time-aligned error metrics between reference and test trajectories."""

    overlap_start_s: float
    overlap_end_s: float
    n_samples: int
    l2_error: float
    rmse: float
    raw_l2_norm: float
    max_error: float
    phase_lag_s: float
    per_dim_rmse: np.ndarray
    per_dim_max: np.ndarray
    within_tolerance: bool
    comparison_status: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "overlap_start_s": self.overlap_start_s,
            "overlap_end_s": self.overlap_end_s,
            "n_samples": self.n_samples,
            "l2_error": self.l2_error,
            "rmse": self.rmse,
            "raw_l2_norm": self.raw_l2_norm,
            "max_error": self.max_error,
            "phase_lag_s": self.phase_lag_s,
            "per_dim_rmse": self.per_dim_rmse.tolist(),
            "per_dim_max": self.per_dim_max.tolist(),
            "within_tolerance": self.within_tolerance,
            "comparison_status": self.comparison_status,
        }


def _estimate_phase_lag_s(t_overlap: np.ndarray, ref_y: np.ndarray, test_y: np.ndarray) -> float:
    """Estimate lag (seconds) such that ``test(t) ~= ref(t - lag)`` via cross-correlation."""
    duration = float(t_overlap[-1] - t_overlap[0])
    if t_overlap.shape[0] < 4 or duration <= 0.0:
        return 0.0
    n_u = max(t_overlap.shape[0], 128)
    t_u = np.linspace(t_overlap[0], t_overlap[-1], n_u)
    dt_u = float(t_u[1] - t_u[0])
    r = _interpolate_series(t_overlap, ref_y, t_u)
    q = _interpolate_series(t_overlap, test_y, t_u)
    r = r - np.mean(r, axis=0, keepdims=True)
    q = q - np.mean(q, axis=0, keepdims=True)
    denom = float(np.sqrt(np.sum(r * r) * np.sum(q * q)))
    if denom <= 1e-18:
        return 0.0

    max_lag_steps = max(1, min(n_u // 2 - 1, int(round(0.45 * duration / dt_u))))
    lags = np.arange(-max_lag_steps, max_lag_steps + 1)
    scores = np.empty(lags.shape[0], dtype=float)
    for idx, lag in enumerate(lags):
        if lag >= 0:
            r_seg = r[: n_u - lag]
            q_seg = q[lag:]
        else:
            r_seg = r[-lag:]
            q_seg = q[: n_u + lag]
        seg_den = float(np.sqrt(np.sum(r_seg * r_seg) * np.sum(q_seg * q_seg)))
        scores[idx] = float(np.sum(r_seg * q_seg) / seg_den) if seg_den > 1e-18 else 0.0

    best_idx = int(np.argmax(scores))
    lag_steps = float(lags[best_idx])
    if 0 < best_idx < scores.shape[0] - 1:
        y0, y1, y2 = float(scores[best_idx - 1]), float(scores[best_idx]), float(scores[best_idx + 1])
        curv = y0 - 2.0 * y1 + y2
        if abs(curv) > 1e-12:
            delta = 0.5 * (y0 - y2) / curv
            lag_steps += max(-0.5, min(0.5, delta))
    return float(lag_steps * dt_u)


def compare_trajectories(
    ref_t: Any,
    ref_q: Any,
    test_t: Any,
    test_q: Any,
    *,
    tol_l2: float = 1e-2,
    tol_max: float = 5e-2,
    max_phase_lag_s: float | None = None,
) -> TrajectoryComparison:
    """Compare two time-indexed trajectories via interpolation on their overlap.

    ``l2_error`` is the sample-count-invariant time-RMS of the vector 2-norm
    (``sqrt(mean_t ||q_test(t) - q_ref(t)||_2^2)``). ``rmse`` is the entry-wise
    root mean squared error and ``raw_l2_norm`` is the Frobenius norm.
    """
    rt = np.asarray(ref_t, dtype=float)
    tt = np.asarray(test_t, dtype=float)
    rq = np.asarray(ref_q, dtype=float)
    tq = np.asarray(test_q, dtype=float)

    if rt.ndim != 1 or tt.ndim != 1 or rt.size == 0 or tt.size == 0:
        raise ValueError("ref_t and test_t must be non-empty 1D arrays")
    if not (np.all(np.isfinite(rt)) and np.all(np.isfinite(tt))):
        raise ValueError("Timestamps must be finite")
    if rt.size > 1 and np.any(np.diff(rt) <= 0.0):
        raise ValueError("ref_t must be strictly increasing")
    if tt.size > 1 and np.any(np.diff(tt) <= 0.0):
        raise ValueError("test_t must be strictly increasing")

    if rq.ndim == 1:
        rq = rq[:, None]
    if tq.ndim == 1:
        tq = tq[:, None]
    if rq.ndim != 2 or tq.ndim != 2:
        raise ValueError("ref_q and test_q must be 1D or 2D arrays")
    if rq.shape[0] != rt.shape[0] or tq.shape[0] != tt.shape[0]:
        raise ValueError("Trajectory lengths must match timestamp lengths")
    if rq.shape[1] != tq.shape[1]:
        raise ValueError(f"Trajectory dimensions differ: {rq.shape[1]} vs {tq.shape[1]}")

    t_start = max(float(rt[0]), float(tt[0]))
    t_end = min(float(rt[-1]), float(tt[-1]))
    if t_end < t_start:
        raise ValueError(f"Trajectories have no overlapping time interval: [{rt[0]}, {rt[-1]}] vs [{tt[0]}, {tt[-1]}]")

    if t_end == t_start:
        t_eval = np.array([t_start], dtype=float)
    else:
        mask = (rt >= t_start) & (rt <= t_end)
        t_eval = rt[mask]
        if t_eval.size < 2 or t_eval[0] > t_start + 1e-12:
            t_eval = np.unique(np.concatenate([[t_start], t_eval, [t_end]]))

    r_al = _interpolate_series(rt, rq, t_eval)
    t_al = _interpolate_series(tt, tq, t_eval)
    diff = t_al - r_al
    finite_all = bool(np.all(np.isfinite(diff)))

    if not finite_all:
        nan_dim = np.full(rq.shape[1], float("nan"), dtype=float)
        return TrajectoryComparison(
            overlap_start_s=t_start,
            overlap_end_s=t_end,
            n_samples=int(t_eval.size),
            l2_error=float("inf"),
            rmse=float("inf"),
            raw_l2_norm=float("inf"),
            max_error=float("inf"),
            phase_lag_s=float("nan"),
            per_dim_rmse=nan_dim,
            per_dim_max=nan_dim,
            within_tolerance=False,
            comparison_status="exceeded_tolerance",
        )

    l2_error = float(np.sqrt(np.mean(np.sum(diff * diff, axis=1))))
    rmse = float(np.sqrt(np.mean(diff * diff)))
    raw_l2_norm = float(np.linalg.norm(diff))
    max_error = float(np.max(np.abs(diff)))
    per_dim_rmse = np.sqrt(np.mean(diff * diff, axis=0))
    per_dim_max = np.max(np.abs(diff), axis=0)
    phase_lag = _estimate_phase_lag_s(t_eval, r_al, t_al)

    within = l2_error <= tol_l2 and max_error <= tol_max
    if max_phase_lag_s is not None:
        within = within and abs(phase_lag) <= max_phase_lag_s

    return TrajectoryComparison(
        overlap_start_s=t_start,
        overlap_end_s=t_end,
        n_samples=int(t_eval.size),
        l2_error=l2_error,
        rmse=rmse,
        raw_l2_norm=raw_l2_norm,
        max_error=max_error,
        phase_lag_s=phase_lag,
        per_dim_rmse=per_dim_rmse,
        per_dim_max=per_dim_max,
        within_tolerance=bool(within),
        comparison_status="within_tolerance" if within else "exceeded_tolerance",
    )


# ---------------------------------------------------------------------------
# 2. Multi-integrator convergence verification (real MuJoCo)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class IntegratorRunMetrics:
    integrator: str
    timestep: float
    n_steps: int
    end_time_s: float
    qpos_l2_error: float
    qpos_max_error: float
    qvel_l2_error: float
    qvel_max_error: float
    initial_energy: float
    final_energy: float
    max_abs_energy_drift: float
    final_energy_drift: float
    energy_drift_ratio: float
    max_abs_qvel: float
    finite: bool
    warnings_triggered: list[str]
    stable: bool

    def to_dict(self) -> dict[str, Any]:
        return {
            "integrator": self.integrator,
            "timestep": self.timestep,
            "n_steps": self.n_steps,
            "end_time_s": self.end_time_s,
            "qpos_l2_error": self.qpos_l2_error,
            "qpos_max_error": self.qpos_max_error,
            "qvel_l2_error": self.qvel_l2_error,
            "qvel_max_error": self.qvel_max_error,
            "initial_energy": self.initial_energy,
            "final_energy": self.final_energy,
            "max_abs_energy_drift": self.max_abs_energy_drift,
            "final_energy_drift": self.final_energy_drift,
            "energy_drift_ratio": self.energy_drift_ratio,
            "max_abs_qvel": self.max_abs_qvel,
            "finite": self.finite,
            "warnings_triggered": list(self.warnings_triggered),
            "stable": self.stable,
        }


@dataclass(frozen=True)
class IntegratorConvergenceReport:
    duration_s: float
    timesteps: tuple[float, ...]
    reference_integrator: str
    reference_timestep: float
    conservative_system: bool
    runs: dict[str, list[IntegratorRunMetrics]]
    convergence_order: dict[str, float | None]
    pair_orders: dict[str, list[float]]
    stability_status: str
    stable: bool

    def to_dict(self) -> dict[str, Any]:
        return {
            "duration_s": self.duration_s,
            "timesteps": list(self.timesteps),
            "reference_integrator": self.reference_integrator,
            "reference_timestep": self.reference_timestep,
            "conservative_system": self.conservative_system,
            "runs": {name: [r.to_dict() for r in rows] for name, rows in self.runs.items()},
            "convergence_order": dict(self.convergence_order),
            "pair_orders": dict(self.pair_orders),
            "stability_status": self.stability_status,
            "stable": self.stable,
        }


def _simulate_once(
    base_model: mujoco.MjModel,
    integrator_enum: mujoco.mjtIntegrator,
    dt: float,
    duration_s: float,
    control_fn: Callable[[float, np.ndarray, np.ndarray], Any] | None,
    initial_qpos: np.ndarray | None,
    initial_qvel: np.ndarray | None,
    max_qvel: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, bool, list[str], float]:
    model = copy.deepcopy(base_model)
    model.opt.integrator = int(integrator_enum)
    model.opt.timestep = float(dt)
    model.opt.enableflags |= int(mujoco.mjtEnableBit.mjENBL_ENERGY)

    data = mujoco.MjData(model)
    if initial_qpos is not None:
        data.qpos[:] = initial_qpos
    if initial_qvel is not None:
        data.qvel[:] = initial_qvel
    mujoco.mj_forward(model, data)

    n_steps = max(1, int(round(duration_s / dt)))
    t_arr = np.empty(n_steps + 1, dtype=float)
    qpos_arr = np.empty((n_steps + 1, model.nq), dtype=float)
    qvel_arr = np.empty((n_steps + 1, model.nv), dtype=float)
    energy_arr = np.empty(n_steps + 1, dtype=float)

    t_arr[0] = float(data.time)
    qpos_arr[0] = data.qpos
    qvel_arr[0] = data.qvel
    energy_arr[0] = float(data.energy[0] + data.energy[1])

    warn_map = (
        ("mjWARN_BADQACC", int(mujoco.mjtWarning.mjWARN_BADQACC)),
        ("mjWARN_BADQVEL", int(mujoco.mjtWarning.mjWARN_BADQVEL)),
        ("mjWARN_BADQPOS", int(mujoco.mjtWarning.mjWARN_BADQPOS)),
    )
    prev_warn = {w_idx: int(data.warning[w_idx].number) for _, w_idx in warn_map}
    finite = bool(np.all(np.isfinite(data.qpos)) and np.all(np.isfinite(data.qvel)))
    max_abs_qvel = float(np.max(np.abs(data.qvel))) if (finite and model.nv > 0) else (0.0 if finite else float("inf"))
    warnings_triggered: list[str] = []
    recorded = 1

    for step_idx in range(1, n_steps + 1):
        if control_fn is not None and model.nu > 0:
            ctrl = np.asarray(control_fn(float(data.time), data.qpos.copy(), data.qvel.copy()), dtype=float)
            data.ctrl[:] = ctrl
        prev_time = float(data.time)
        mujoco.mj_step(model, data)

        # MuJoCo resets data.time to 0 on severe divergence warnings (e.g. BADQACC).
        step_warns = [w_name for w_name, w_idx in warn_map if int(data.warning[w_idx].number) > prev_warn[w_idx]]
        if step_warns:
            for w_name in step_warns:
                if w_name not in warnings_triggered:
                    warnings_triggered.append(w_name)
        is_step_finite = bool(
            np.all(np.isfinite(data.qpos)) and np.all(np.isfinite(data.qvel)) and np.all(np.isfinite(data.qacc))
        )
        if not is_step_finite:
            finite = False
            max_abs_qvel = float("inf")
            break
        if step_warns or float(data.time) <= prev_time:
            if model.nv > 0:
                step_qvel = float(np.max(np.abs(data.qvel)))
                if step_qvel > max_abs_qvel:
                    max_abs_qvel = step_qvel
            if "mjWARN_BADQACC" not in warnings_triggered and float(data.time) <= prev_time:
                warnings_triggered.append("time_reset")
            break

        mujoco.mj_energyPos(model, data)
        mujoco.mj_energyVel(model, data)
        t_arr[step_idx] = float(data.time)
        qpos_arr[step_idx] = data.qpos
        qvel_arr[step_idx] = data.qvel
        energy_arr[step_idx] = float(data.energy[0] + data.energy[1])
        recorded = step_idx + 1
        if model.nv > 0:
            step_qvel = float(np.max(np.abs(data.qvel)))
            if step_qvel > max_abs_qvel:
                max_abs_qvel = step_qvel

    for w_name, w_idx in warn_map:
        if int(data.warning[w_idx].number) > 0 and w_name not in warnings_triggered:
            warnings_triggered.append(w_name)

    return (
        t_arr[:recorded],
        qpos_arr[:recorded],
        qvel_arr[:recorded],
        energy_arr[:recorded],
        finite,
        warnings_triggered,
        max_abs_qvel,
    )


def _reference_errors(
    ref_t: np.ndarray,
    ref_y: np.ndarray,
    test_t: np.ndarray,
    test_y: np.ndarray,
) -> tuple[float, float]:
    """Measure ``(l2_error, max_error)`` of ``test_y`` against ``ref_y`` at ``test_t`` knots.

    Matches exact reference timestamps directly when available so high-order
    integrators (e.g. RK4) are not masked by linear interpolation error.
    """
    overlap = (test_t >= float(ref_t[0]) - 1e-12) & (test_t <= float(ref_t[-1]) + 1e-12)
    t_eval = test_t[overlap]
    y_test = test_y[overlap]
    if t_eval.size == 0:
        return float("inf"), float("inf")

    idx = np.clip(np.searchsorted(ref_t, t_eval), 0, ref_t.size - 1)
    idx_prev = np.maximum(0, idx - 1)
    pick_prev = np.abs(ref_t[idx_prev] - t_eval) < np.abs(ref_t[idx] - t_eval)
    nearest = np.where(pick_prev, idx_prev, idx)
    exact_match = np.abs(ref_t[nearest] - t_eval) <= 1e-10

    if bool(np.all(exact_match)):
        y_ref = ref_y[nearest]
    else:
        y_ref = _interpolate_series(ref_t, ref_y, t_eval)

    diff = y_test - y_ref
    if not np.all(np.isfinite(diff)):
        return float("inf"), float("inf")
    l2_err = float(np.sqrt(np.mean(np.sum(diff * diff, axis=1))))
    max_err = float(np.max(np.abs(diff)))
    return l2_err, max_err


def verify_integrator_convergence(
    xml_or_model: Any,
    *,
    duration_s: float = 1.0,
    timesteps: Sequence[float] = (0.004, 0.002, 0.001),
    control_fn: Callable[[float, np.ndarray, np.ndarray], Any] | None = None,
    initial_qpos: Any = None,
    initial_qvel: Any = None,
    max_energy_drift_ratio: float = 0.05,
    max_qvel: float = DEFAULT_MAX_QVEL,
) -> IntegratorConvergenceReport:
    """Compare MuJoCo Euler, RK4, and ``implicitfast`` integrators across timesteps.

    Uses a fine RK4 reference (``min(timesteps) / 4``) to measure ``qpos`` and
    ``qvel`` L2/max errors, energy drift, and empirical convergence order.
    """
    if not math.isfinite(duration_s) or duration_s <= 0.0:
        raise ValueError(f"duration_s must be finite and positive, got {duration_s}")
    ts_sorted = tuple(sorted({float(dt) for dt in timesteps}, reverse=True))
    if not ts_sorted or any((not math.isfinite(dt) or dt <= 0.0) for dt in ts_sorted):
        raise ValueError("timesteps must contain strictly positive finite floats")

    base_model = _load_model_copy(xml_or_model)
    q0 = None if initial_qpos is None else np.asarray(initial_qpos, dtype=float).copy()
    v0 = None if initial_qvel is None else np.asarray(initial_qvel, dtype=float).copy()
    if q0 is not None and q0.shape != (base_model.nq,):
        raise ValueError(f"initial_qpos must have shape ({base_model.nq},), got {q0.shape}")
    if v0 is not None and v0.shape != (base_model.nv,):
        raise ValueError(f"initial_qvel must have shape ({base_model.nv},), got {v0.shape}")

    dt_ref = ts_sorted[-1] / 4.0
    ref_t, ref_qpos, ref_qvel, _, ref_finite, ref_warns, _ = _simulate_once(
        base_model, mujoco.mjtIntegrator.mjINT_RK4, dt_ref, duration_s, control_fn, q0, v0, max_qvel
    )
    ref_ok = bool(ref_finite and not ref_warns and ref_t.size >= 2 and np.all(np.diff(ref_t) > 0.0))

    conservative = control_fn is None
    runs: dict[str, list[IntegratorRunMetrics]] = {}
    conv_orders: dict[str, float | None] = {}
    pair_orders_map: dict[str, list[float]] = {}

    for name, int_enum in _INTEGRATORS:
        rows: list[IntegratorRunMetrics] = []
        for dt in ts_sorted:
            t_arr, qp_arr, qv_arr, e_arr, finite, warns, peak_qvel = _simulate_once(
                base_model, int_enum, dt, duration_s, control_fn, q0, v0, max_qvel
            )
            series_ok = bool(
                finite and not warns and t_arr.size >= 2 and np.all(np.diff(t_arr) > 0.0) and np.all(np.isfinite(e_arr))
            )
            if series_ok and ref_ok:
                q_l2, q_max = _reference_errors(ref_t, ref_qpos, t_arr, qp_arr)
                v_l2, v_max = _reference_errors(ref_t, ref_qvel, t_arr, qv_arr)
            else:
                q_l2 = q_max = v_l2 = v_max = float("inf")

            if series_ok:
                e0 = float(e_arr[0])
                ef = float(e_arr[-1])
                drift_abs = float(np.max(np.abs(e_arr - e0)))
                drift_final = ef - e0
                denom = abs(e0) if abs(e0) > 1e-6 else 1.0
                drift_ratio = drift_abs / denom
            else:
                e0 = float(e_arr[0]) if e_arr.size else float("nan")
                ef = float("nan")
                drift_abs = drift_final = drift_ratio = float("inf")

            stable = bool(finite and not warns and peak_qvel <= max_qvel and series_ok)
            if conservative and math.isfinite(drift_ratio) and name == "RK4" and dt == ts_sorted[-1]:
                stable = stable and drift_ratio <= max_energy_drift_ratio

            rows.append(
                IntegratorRunMetrics(
                    integrator=name,
                    timestep=dt,
                    n_steps=int(max(0, t_arr.size - 1)),
                    end_time_s=float(t_arr[-1]) if t_arr.size else 0.0,
                    qpos_l2_error=q_l2,
                    qpos_max_error=q_max,
                    qvel_l2_error=v_l2,
                    qvel_max_error=v_max,
                    initial_energy=e0,
                    final_energy=ef,
                    max_abs_energy_drift=drift_abs,
                    final_energy_drift=drift_final,
                    energy_drift_ratio=drift_ratio,
                    max_abs_qvel=peak_qvel,
                    finite=finite,
                    warnings_triggered=warns,
                    stable=stable,
                )
            )
        runs[name] = rows

        p_list: list[float] = []
        for idx in range(len(rows) - 1):
            e_c = rows[idx].qpos_l2_error
            e_f = rows[idx + 1].qpos_l2_error
            dt_c = rows[idx].timestep
            dt_f = rows[idx + 1].timestep
            if math.isfinite(e_c) and math.isfinite(e_f) and e_c > 1e-13 and e_f > 1e-13 and dt_c > dt_f:
                p_list.append(float(math.log(e_c / e_f) / math.log(dt_c / dt_f)))
        pair_orders_map[name] = p_list
        conv_orders[name] = float(np.median(p_list)) if p_list else None

    all_finest_stable = all(rows[-1].stable for rows in runs.values())
    if conservative:
        rk4_finest = runs["RK4"][-1]
        all_finest_stable = all_finest_stable and rk4_finest.energy_drift_ratio <= max_energy_drift_ratio

    return IntegratorConvergenceReport(
        duration_s=float(duration_s),
        timesteps=ts_sorted,
        reference_integrator="RK4",
        reference_timestep=dt_ref,
        conservative_system=conservative,
        runs=runs,
        convergence_order=conv_orders,
        pair_orders=pair_orders_map,
        stability_status="stable" if all_finest_stable else "unstable",
        stable=bool(all_finest_stable),
    )


# ---------------------------------------------------------------------------
# 3. Sim-to-real margin checks
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Sim2RealMarginsReport:
    """Safety and validity margin checks over recorded MuJoCo trajectories."""

    all_finite: bool
    nonfinite_fields: list[str]
    max_abs_qvel: float | None
    velocity_spike: bool
    velocity_spike_details: dict[str, Any] | None
    joint_margins: list[dict[str, Any]]
    joint_limit_violation: bool
    joint_limit_warning: bool
    actuator_margins: list[dict[str, Any]]
    torque_saturated: bool
    actuator_clipped: bool
    margin_status: str
    healthy: bool

    def to_dict(self) -> dict[str, Any]:
        return {
            "all_finite": self.all_finite,
            "nonfinite_fields": list(self.nonfinite_fields),
            "max_abs_qvel": self.max_abs_qvel,
            "velocity_spike": self.velocity_spike,
            "velocity_spike_details": self.velocity_spike_details,
            "joint_margins": list(self.joint_margins),
            "joint_limit_violation": self.joint_limit_violation,
            "joint_limit_warning": self.joint_limit_warning,
            "actuator_margins": list(self.actuator_margins),
            "torque_saturated": self.torque_saturated,
            "actuator_clipped": self.actuator_clipped,
            "margin_status": self.margin_status,
            "healthy": self.healthy,
        }


def _range_utilization(samples: np.ndarray, lo: float, hi: float) -> tuple[float, bool]:
    """Compute peak utilization ratio against ``[lo, hi]`` and clip flag."""
    finite_vals = samples[np.isfinite(samples)]
    if finite_vals.size == 0:
        return 0.0, False
    clipped = bool(np.any(finite_vals < lo - 1e-12) or np.any(finite_vals > hi + 1e-12))
    pos_ratio = float(np.max(finite_vals) / hi) if hi > 0.0 else (0.0 if np.max(finite_vals) <= 0.0 else float("inf"))
    neg_ratio = float(np.min(finite_vals) / lo) if lo < 0.0 else (0.0 if np.min(finite_vals) >= 0.0 else float("inf"))
    # If both bounds have the same sign, use distance into the active limit.
    if lo >= 0.0 and hi > lo:
        pos_ratio = float(np.max(np.abs(finite_vals - lo)) / (hi - lo))
        neg_ratio = 0.0
    elif hi <= 0.0 and hi > lo:
        neg_ratio = float(np.max(np.abs(hi - finite_vals)) / (hi - lo))
        pos_ratio = 0.0
    return float(max(0.0, pos_ratio, neg_ratio)), clipped


def check_sim2real_margins(
    model: Any,
    qpos_traj: Any,
    qvel_traj: Any,
    ctrl_traj: Any = None,
    *,
    joint_limit_margin_rad: float = 0.05,
    slide_limit_margin_m: float = 0.01,
    torque_limit_ratio: float = 0.9,
    max_qvel: float = DEFAULT_MAX_QVEL,
) -> Sim2RealMarginsReport:
    """Check joint limit clearance, actuator saturation, velocity spikes, and NaN/Inf."""
    mj_model = model if isinstance(model, mujoco.MjModel) else _load_model_copy(model)
    qpos = np.asarray(qpos_traj, dtype=float)
    qvel = np.asarray(qvel_traj, dtype=float)
    if qpos.ndim == 1:
        qpos = qpos[:, None] if mj_model.nq == 1 else qpos[None, :]
    if qvel.ndim == 1:
        qvel = qvel[:, None] if mj_model.nv == 1 else qvel[None, :]
    if qpos.ndim != 2 or qpos.shape[1] != mj_model.nq:
        raise ValueError(f"qpos_traj must have shape (T, {mj_model.nq}), got {qpos.shape}")
    if qvel.ndim != 2 or qvel.shape[1] != mj_model.nv:
        raise ValueError(f"qvel_traj must have shape (T, {mj_model.nv}), got {qvel.shape}")

    ctrl: np.ndarray | None = None
    if ctrl_traj is not None:
        ctrl = np.asarray(ctrl_traj, dtype=float)
        if ctrl.ndim == 1:
            ctrl = ctrl[:, None] if mj_model.nu == 1 else ctrl[None, :]
        if ctrl.ndim != 2 or ctrl.shape[1] != mj_model.nu:
            raise ValueError(f"ctrl_traj must have shape (T, {mj_model.nu}), got {ctrl.shape}")

    nonfinite_fields: list[str] = []
    if not np.all(np.isfinite(qpos)):
        nonfinite_fields.append("qpos")
    if not np.all(np.isfinite(qvel)):
        nonfinite_fields.append("qvel")
    if ctrl is not None and not np.all(np.isfinite(ctrl)):
        nonfinite_fields.append("ctrl")
    all_finite = len(nonfinite_fields) == 0

    velocity_spike = False
    spike_details: dict[str, Any] | None = None
    max_abs_qvel: float | None = None
    if qvel.size > 0:
        finite_mask = np.isfinite(qvel)
        if np.any(finite_mask):
            abs_qv = np.where(finite_mask, np.abs(qvel), -1.0)
            flat_idx = int(np.argmax(abs_qv))
            step_i, dof_i = divmod(flat_idx, mj_model.nv)
            max_abs_qvel = float(abs_qv[step_i, dof_i])
            if max_abs_qvel > max_qvel:
                velocity_spike = True
                spike_details = {"step": step_i, "dof": dof_i, "value": max_abs_qvel, "limit": float(max_qvel)}
    else:
        max_abs_qvel = 0.0

    # Joint limits (hinge and slide joints only).
    joint_margins: list[dict[str, Any]] = []
    joint_limit_violation = False
    joint_limit_warning = False
    jnt_hinge = int(mujoco.mjtJoint.mjJNT_HINGE)
    jnt_slide = int(mujoco.mjtJoint.mjJNT_SLIDE)
    for j_id in range(mj_model.njnt):
        j_type = int(mj_model.jnt_type[j_id])
        if j_type not in (jnt_hinge, jnt_slide) or not bool(mj_model.jnt_limited[j_id]):
            continue
        q_adr = int(mj_model.jnt_qposadr[j_id])
        vals = qpos[:, q_adr]
        finite_vals = vals[np.isfinite(vals)]
        if finite_vals.size == 0:
            continue
        lo, hi = float(mj_model.jnt_range[j_id, 0]), float(mj_model.jnt_range[j_id, 1])
        margin = float(joint_limit_margin_rad if j_type == jnt_hinge else slide_limit_margin_m)
        min_obs = float(np.min(finite_vals))
        max_obs = float(np.max(finite_vals))
        min_clearance = float(min(min_obs - lo, hi - max_obs))
        if min_clearance < 0.0:
            j_status = "violated"
            joint_limit_violation = True
        elif min_clearance < margin:
            j_status = "near_limit"
            joint_limit_warning = True
        else:
            j_status = "clear"
        j_name = mujoco.mj_id2name(mj_model, mujoco.mjtObj.mjOBJ_JOINT, j_id) or f"joint_{j_id}"
        joint_margins.append(
            {
                "name": j_name,
                "joint_id": j_id,
                "kind": "hinge" if j_type == jnt_hinge else "slide",
                "range": [lo, hi],
                "min_observed": min_obs,
                "max_observed": max_obs,
                "min_clearance": min_clearance,
                "required_margin": margin,
                "status": j_status,
            }
        )

    # Actuator control / force saturation.
    actuator_margins: list[dict[str, Any]] = []
    torque_saturated = False
    actuator_clipped = False
    if ctrl is not None and mj_model.nu > 0:
        for a_id in range(mj_model.nu):
            a_vals = ctrl[:, a_id]
            finite_vals = a_vals[np.isfinite(a_vals)]
            if finite_vals.size == 0:
                continue
            a_name = mujoco.mj_id2name(mj_model, mujoco.mjtObj.mjOBJ_ACTUATOR, a_id) or f"actuator_{a_id}"
            peak_ratio = 0.0
            sat_fraction = 0.0
            clipped = False
            checked_kind = "unlimited"
            bounds_used: list[float] | None = None

            if bool(mj_model.actuator_ctrllimited[a_id]):
                lo, hi = float(mj_model.actuator_ctrlrange[a_id, 0]), float(mj_model.actuator_ctrlrange[a_id, 1])
                peak_ratio, clipped = _range_utilization(finite_vals, lo, hi)
                checked_kind = "ctrlrange"
                bounds_used = [lo, hi]
                if hi > 0.0 and lo < 0.0:
                    per_step = np.maximum(
                        np.where(finite_vals > 0.0, finite_vals / hi, 0.0),
                        np.where(finite_vals < 0.0, finite_vals / lo, 0.0),
                    )
                    sat_fraction = float(np.mean(per_step >= torque_limit_ratio))

            # Also check gear-scaled actuator force range for direct affine-free motors.
            is_direct_motor = (
                int(mj_model.actuator_dyntype[a_id]) == int(mujoco.mjtDyn.mjDYN_NONE)
                and int(mj_model.actuator_gaintype[a_id]) == int(mujoco.mjtGain.mjGAIN_FIXED)
                and int(mj_model.actuator_biastype[a_id]) == int(mujoco.mjtBias.mjBIAS_NONE)
            )
            if bool(mj_model.actuator_forcelimited[a_id]) and is_direct_motor:
                gear0 = float(mj_model.actuator_gear[a_id, 0])
                gain0 = float(mj_model.actuator_gainprm[a_id, 0])
                f_est = finite_vals * gear0 * gain0
                flo, fhi = float(mj_model.actuator_forcerange[a_id, 0]), float(mj_model.actuator_forcerange[a_id, 1])
                f_ratio, f_clip = _range_utilization(f_est, flo, fhi)
                if f_ratio >= peak_ratio:
                    peak_ratio = f_ratio
                    checked_kind = "forcerange"
                    bounds_used = [flo, fhi]
                    if fhi > 0.0 and flo < 0.0:
                        per_step_f = np.maximum(
                            np.where(f_est > 0.0, f_est / fhi, 0.0),
                            np.where(f_est < 0.0, f_est / flo, 0.0),
                        )
                        sat_fraction = float(np.mean(per_step_f >= torque_limit_ratio))
                clipped = clipped or f_clip

            if clipped:
                a_status = "clipped"
                actuator_clipped = True
                torque_saturated = True
            elif peak_ratio >= torque_limit_ratio:
                a_status = "saturated"
                torque_saturated = True
            else:
                a_status = "nominal"

            actuator_margins.append(
                {
                    "name": a_name,
                    "actuator_id": a_id,
                    "checked_against": checked_kind,
                    "bounds": bounds_used,
                    "peak_ratio": peak_ratio,
                    "saturation_fraction": sat_fraction,
                    "limit_ratio": float(torque_limit_ratio),
                    "status": a_status,
                }
            )

    if (not all_finite) or velocity_spike or joint_limit_violation or actuator_clipped:
        margin_status = "critical"
    elif joint_limit_warning or torque_saturated:
        margin_status = "warning"
    else:
        margin_status = "nominal"

    return Sim2RealMarginsReport(
        all_finite=all_finite,
        nonfinite_fields=nonfinite_fields,
        max_abs_qvel=max_abs_qvel,
        velocity_spike=velocity_spike,
        velocity_spike_details=spike_details,
        joint_margins=joint_margins,
        joint_limit_violation=joint_limit_violation,
        joint_limit_warning=joint_limit_warning,
        actuator_margins=actuator_margins,
        torque_saturated=torque_saturated,
        actuator_clipped=actuator_clipped,
        margin_status=margin_status,
        healthy=(margin_status == "nominal"),
    )


# ---------------------------------------------------------------------------
# CLI entrypoint
# ---------------------------------------------------------------------------

_CLI_VERBS = ("convergence", "compare", "margins")


def _json_safe(obj: Any) -> Any:
    if isinstance(obj, np.ndarray):
        return _json_safe(obj.tolist())
    if isinstance(obj, np.bool_):
        return bool(obj)
    if isinstance(obj, np.integer):
        return int(obj)
    if isinstance(obj, (np.floating, float)):
        val = float(obj)
        return val if math.isfinite(val) else None
    if isinstance(obj, dict):
        return {str(k): _json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_json_safe(v) for v in obj]
    if isinstance(obj, Path):
        return str(obj)
    return obj


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.write_text(json.dumps(_json_safe(payload), indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")


def _require_keys(spec: dict[str, Any], keys: tuple[str, ...], verb: str) -> None:
    missing = [k for k in keys if k not in spec]
    if missing:
        raise ValueError(f"verb {verb!r} missing required spec keys: {', '.join(missing)}")


def _resolve_model(raw: Any, spec_dir: Path) -> Any:
    if isinstance(raw, str):
        stripped = raw.lstrip()
        if not stripped.startswith("<"):
            candidate = Path(raw)
            if not candidate.is_file():
                rel_candidate = spec_dir / raw
                if rel_candidate.is_file():
                    return str(rel_candidate)
    return raw


def _dispatch_cli(verb: str, spec: dict[str, Any], spec_dir: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    if verb == "convergence":
        _require_keys(spec, ("model",), verb)
        conv = verify_integrator_convergence(
            _resolve_model(spec["model"], spec_dir),
            duration_s=float(spec.get("duration_s", 1.0)),
            timesteps=tuple(float(dt) for dt in spec.get("timesteps", (0.004, 0.002, 0.001))),
            initial_qpos=spec.get("initial_qpos"),
            initial_qvel=spec.get("initial_qvel"),
            max_energy_drift_ratio=float(spec.get("max_energy_drift_ratio", 0.05)),
            max_qvel=float(spec.get("max_qvel", DEFAULT_MAX_QVEL)),
        )
        report = {
            "schema": "render.sim_crosscheck.report.v1",
            "verb": verb,
            "status": conv.stability_status,
            "ok": bool(conv.stable),
            "duration_s": conv.duration_s,
            "timesteps": list(conv.timesteps),
            "reference_integrator": conv.reference_integrator,
            "reference_timestep": conv.reference_timestep,
            "conservative_system": conv.conservative_system,
            "convergence_order": conv.convergence_order,
        }
        return conv.to_dict(), report
    if verb == "compare":
        _require_keys(spec, ("ref_t", "ref_q", "test_t", "test_q"), verb)
        max_lag = spec.get("max_phase_lag_s")
        comp = compare_trajectories(
            spec["ref_t"],
            spec["ref_q"],
            spec["test_t"],
            spec["test_q"],
            tol_l2=float(spec.get("tol_l2", 1e-2)),
            tol_max=float(spec.get("tol_max", 5e-2)),
            max_phase_lag_s=float(max_lag) if max_lag is not None else None,
        )
        report = {
            "schema": "render.sim_crosscheck.report.v1",
            "verb": verb,
            "status": comp.comparison_status,
            "ok": bool(comp.within_tolerance),
            "n_samples": comp.n_samples,
            "l2_error": comp.l2_error,
            "rmse": comp.rmse,
            "max_error": comp.max_error,
            "phase_lag_s": comp.phase_lag_s,
        }
        return comp.to_dict(), report
    if verb == "margins":
        _require_keys(spec, ("model", "qpos_traj", "qvel_traj"), verb)
        mrep = check_sim2real_margins(
            _resolve_model(spec["model"], spec_dir),
            spec["qpos_traj"],
            spec["qvel_traj"],
            ctrl_traj=spec.get("ctrl_traj"),
            joint_limit_margin_rad=float(spec.get("joint_limit_margin_rad", 0.05)),
            slide_limit_margin_m=float(spec.get("slide_limit_margin_m", 0.01)),
            torque_limit_ratio=float(spec.get("torque_limit_ratio", 0.9)),
            max_qvel=float(spec.get("max_qvel", DEFAULT_MAX_QVEL)),
        )
        report = {
            "schema": "render.sim_crosscheck.report.v1",
            "verb": verb,
            "status": mrep.margin_status,
            "ok": bool(mrep.healthy),
            "all_finite": mrep.all_finite,
            "velocity_spike": mrep.velocity_spike,
            "joint_limit_violation": mrep.joint_limit_violation,
            "joint_limit_warning": mrep.joint_limit_warning,
            "torque_saturated": mrep.torque_saturated,
            "actuator_clipped": mrep.actuator_clipped,
        }
        return mrep.to_dict(), report
    raise ValueError(f"Unsupported verb {verb!r}; expected one of {', '.join(_CLI_VERBS)}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="MuJoCo simulation crosscheck CLI.")
    parser.add_argument("verb", choices=_CLI_VERBS, help="Crosscheck verb to execute.")
    parser.add_argument("spec_json", help="Path to JSON specification file.")
    parser.add_argument("out_dir", help="Output directory for crosscheck.json and report.json.")
    args = parser.parse_args(argv)
    try:
        spec_path = Path(args.spec_json)
        spec = json.loads(spec_path.read_text(encoding="utf-8"))
        if not isinstance(spec, dict):
            raise ValueError("spec JSON must be an object")
        crosscheck, report = _dispatch_cli(args.verb, spec, spec_path.parent)
        out_dir = Path(args.out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        _write_json(out_dir / "crosscheck.json", crosscheck)
        _write_json(out_dir / "report.json", report)
    except (OSError, ValueError, TypeError, KeyError, json.JSONDecodeError, mujoco.FatalError) as exc:
        print(f"sim_crosscheck {args.verb}: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
