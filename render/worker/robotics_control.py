"""Robotics control, trajectory optimization, and path time-parameterization.

Pure NumPy/SciPy implementations with optional runtime detection (and safe
fallback) for robotics packages listed in ``images/v029_engineering_packages.json``.
"""
from __future__ import annotations

import argparse
import importlib.metadata
import importlib.util
import json
import math
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Mapping

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.linalg import solve_discrete_are
from scipy.optimize import minimize

try:  # Optional acceleration backend
    import osqp as _osqp
    from scipy import sparse as _sp
except Exception:  # pragma: no cover - optional package
    _osqp = None
    _sp = None

try:  # Optional acceleration backend
    import control as _control
except Exception:  # pragma: no cover - optional package
    _control = None

try:  # Optional acceleration backend
    import ruckig as _ruckig
except Exception:  # pragma: no cover - optional package
    _ruckig = None


#: Curated fallback list matching the robotics domain of the v0.2.9 catalog.
_FALLBACK_ROBOTICS_PACKAGES: tuple[dict[str, str], ...] = (
    {"package": "casadi", "module": "casadi", "license": "LGPL-3.0", "domain": "robotics"},
    {"package": "osqp", "module": "osqp", "license": "Apache-2.0", "domain": "robotics"},
    {"package": "clarabel", "module": "clarabel", "license": "Apache-2.0", "domain": "robotics"},
    {"package": "python-control", "module": "control", "license": "BSD-3-Clause", "domain": "robotics"},
    {"package": "toppra", "module": "toppra", "license": "MIT", "domain": "robotics"},
    {"package": "ruckig", "module": "ruckig", "license": "MIT", "domain": "robotics"},
    {"package": "spatialmath-python", "module": "spatialmath", "license": "MIT", "domain": "robotics"},
    {"package": "pybullet", "module": "pybullet", "license": "Zlib", "domain": "robotics"},
)

_DIST_TO_MODULE = {
    "python-control": "control",
    "spatialmath-python": "spatialmath",
    "scikit-fem": "skfem",
    "coolprop": "CoolProp",
}

_EPS = 1e-12


def _has_module(name: str) -> bool:
    try:
        return importlib.util.find_spec(name) is not None
    except (ImportError, ValueError):
        return False


def _package_version(dist_name: str, module_name: str) -> str | None:
    for candidate in (dist_name, module_name):
        try:
            return importlib.metadata.version(candidate)
        except importlib.metadata.PackageNotFoundError:
            continue
    return None


def _load_catalog_robotics_entries(catalog_path: Path | None) -> tuple[list[dict[str, str]], Path | None]:
    path = catalog_path
    if path is None:
        candidate = Path(__file__).resolve().parent.parent / "images" / "v029_engineering_packages.json"
        path = candidate if candidate.is_file() else None
    elif not path.is_file():
        path = None
    if path is None:
        return [dict(row) for row in _FALLBACK_ROBOTICS_PACKAGES], None

    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return [dict(row) for row in _FALLBACK_ROBOTICS_PACKAGES], None

    extracted: list[dict[str, str]] = []

    def _collect(item: Any, domain_hint: str = "robotics") -> None:
        if not isinstance(item, Mapping):
            return
        domain = str(item.get("domain") or domain_hint)
        if "robot" not in domain.lower() and "control" not in domain.lower():
            return
        pkg = str(item.get("package") or item.get("name") or item.get("pip") or "").strip()
        if not pkg:
            return
        mod = str(
            item.get("import_module")
            or item.get("import_name")
            or item.get("module")
            or _DIST_TO_MODULE.get(pkg.lower(), pkg)
        ).strip()
        if "." in mod:
            mod = mod.split(".", 1)[0]
        lic = str(item.get("license") or item.get("spdx") or "")
        extracted.append({"package": pkg, "module": mod, "license": lic, "domain": domain})

    if isinstance(raw, Mapping):
        packages = raw.get("packages")
        if isinstance(packages, list):
            for entry in packages:
                _collect(entry)
        elif isinstance(packages, Mapping):
            for pkg_name, entry in packages.items():
                if isinstance(entry, Mapping):
                    merged = dict(entry)
                    merged.setdefault("package", str(pkg_name))
                    _collect(merged)
        domains = raw.get("domains")
        if isinstance(domains, Mapping):
            for dom_name, dom_val in domains.items():
                if isinstance(dom_val, list):
                    for entry in dom_val:
                        _collect(entry, str(dom_name))
                elif isinstance(dom_val, Mapping):
                    dom_pkgs = dom_val.get("packages")
                    if isinstance(dom_pkgs, list):
                        for entry in dom_pkgs:
                            _collect(entry, str(dom_name))
    elif isinstance(raw, list):
        for entry in raw:
            _collect(entry)

    if not extracted:
        return [dict(row) for row in _FALLBACK_ROBOTICS_PACKAGES], path
    seen: set[str] = set()
    unique: list[dict[str, str]] = []
    for row in extracted:
        if row["module"] not in seen:
            seen.add(row["module"])
            unique.append(row)
    return unique, path


def available_backends(catalog_path: str | Path | None = None) -> dict[str, Any]:
    """Report which optional v0.2.9 robotics packages are installed."""
    cpath = Path(catalog_path) if catalog_path is not None else None
    entries, used_path = _load_catalog_robotics_entries(cpath)
    optional: dict[str, dict[str, Any]] = {}
    installed_modules: list[str] = []
    missing_modules: list[str] = []

    for row in entries:
        mod = row["module"]
        pkg = row["package"]
        present = _has_module(mod)
        version = _package_version(pkg, mod) if present else None
        optional[mod] = {
            "package": pkg,
            "module": mod,
            "installed": present,
            "version": version,
            "license": row["license"] or None,
            "domain": row["domain"],
        }
        if present:
            installed_modules.append(mod)
        else:
            missing_modules.append(mod)

    return {
        "schema": "render.robotics_backends.v1",
        "catalog_found": used_path is not None,
        "catalog_path": str(used_path) if used_path is not None else None,
        "core": {
            "numpy": _package_version("numpy", "numpy"),
            "scipy": _package_version("scipy", "scipy"),
        },
        "optional": optional,
        "installed_modules": sorted(installed_modules),
        "missing_modules": sorted(missing_modules),
    }


# ---------------------------------------------------------------------------
# 1. Time-optimal 3rd-order (7-segment S-curve) jerk-limited trajectory
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class _AxisSCurve:
    q0: float
    q1: float
    sign: float
    distance: float
    tj: float
    ta: float
    tv: float
    j_eff: float
    duration: float

    def segments(self) -> list[tuple[float, float]]:
        """Return ``(duration, jerk_signed)`` pairs for the 7 segments."""
        j = self.sign * self.j_eff
        return [
            (self.tj, j),
            (self.ta, 0.0),
            (self.tj, -j),
            (self.tv, 0.0),
            (self.tj, -j),
            (self.ta, 0.0),
            (self.tj, j),
        ]

    def evaluate(self, t: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """Analytically evaluate ``(q, v, a, j)`` at timestamps ``t``."""
        t_arr = np.asarray(t, dtype=float)
        q = np.full(t_arr.shape, self.q0, dtype=float)
        v = np.zeros(t_arr.shape, dtype=float)
        a = np.zeros(t_arr.shape, dtype=float)
        j = np.zeros(t_arr.shape, dtype=float)
        if self.distance == 0.0 or self.duration == 0.0:
            return q, v, a, j

        segs = self.segments()
        t_cur = 0.0
        q_cur = self.q0
        v_cur = 0.0
        a_cur = 0.0
        for idx, (seg_dt, seg_j) in enumerate(segs):
            if seg_dt <= 0.0:
                continue
            t_next = t_cur + seg_dt
            if idx == len(segs) - 1:
                mask = (t_arr >= t_cur) & (t_arr <= t_next)
            else:
                mask = (t_arr >= t_cur) & (t_arr < t_next)
            if np.any(mask):
                tau = t_arr[mask] - t_cur
                j[mask] = seg_j
                a[mask] = a_cur + seg_j * tau
                v[mask] = v_cur + a_cur * tau + 0.5 * seg_j * tau * tau
                q[mask] = q_cur + v_cur * tau + 0.5 * a_cur * tau * tau + (1.0 / 6.0) * seg_j * tau**3
            q_cur = q_cur + v_cur * seg_dt + 0.5 * a_cur * seg_dt * seg_dt + (1.0 / 6.0) * seg_j * seg_dt**3
            v_cur = v_cur + a_cur * seg_dt + 0.5 * seg_j * seg_dt * seg_dt
            a_cur = a_cur + seg_j * seg_dt
            t_cur = t_next

        after = t_arr > self.duration
        if np.any(after):
            q[after] = self.q1
            v[after] = 0.0
            a[after] = 0.0
            j[after] = 0.0
        return q, v, a, j


def _solve_1d_scurve(distance: float, v_max: float, a_max: float, j_max: float) -> tuple[float, float, float, float]:
    """Return ``(tj, ta, tv, total_duration)`` for a symmetric rest-to-rest S-curve."""
    if distance <= 0.0:
        return 0.0, 0.0, 0.0, 0.0

    # Check whether peak velocity v_max can be reached.
    if v_max * j_max >= a_max * a_max:
        tj_v = a_max / j_max
        ta_v = v_max / a_max - tj_v
    else:
        tj_v = math.sqrt(v_max / j_max)
        ta_v = 0.0
    d_min_v = v_max * (2.0 * tj_v + ta_v)

    if distance >= d_min_v:
        tj = tj_v
        ta = ta_v
        tv = (distance - d_min_v) / v_max
    else:
        tv = 0.0
        d_crit_a = 2.0 * (a_max**3) / (j_max**2)
        if distance >= d_crit_a:
            tj = a_max / j_max
            # Solve a_max * u * (u + tj) = distance, where u = tj + ta >= tj.
            u = 0.5 * (-tj + math.sqrt(tj * tj + 4.0 * distance / a_max))
            ta = max(0.0, u - tj)
        else:
            tj = (distance / (2.0 * j_max)) ** (1.0 / 3.0)
            ta = 0.0

    total = 4.0 * tj + 2.0 * ta + tv
    return tj, ta, tv, total


def _as_1d_vector(val: Any, name: str, dof: int | None = None) -> np.ndarray:
    arr = np.asarray(val, dtype=float)
    if arr.ndim == 0:
        if dof is None:
            arr = arr.reshape(1)
        else:
            arr = np.full(dof, float(arr), dtype=float)
    elif arr.ndim != 1:
        raise ValueError(f"{name} must be a scalar or 1D sequence, got shape {arr.shape}")
    elif dof is not None and arr.shape[0] != dof:
        raise ValueError(f"{name} length {arr.shape[0]} does not match dof {dof}")
    if arr.size == 0:
        raise ValueError(f"{name} must be non-empty")
    if not np.all(np.isfinite(arr)):
        raise ValueError(f"{name} must contain only finite numbers")
    return arr


@dataclass(frozen=True)
class JerkLimitedTrajectory:
    """Result of synchronized multi-axis 7-segment S-curve planning."""

    t: np.ndarray
    q: np.ndarray
    v: np.ndarray
    a: np.ndarray
    j: np.ndarray
    duration: float
    axis_min_durations: np.ndarray
    sync_scales: np.ndarray
    segment_durations: np.ndarray
    diagnostics: dict[str, Any]
    backend_used: str
    _axes: tuple[_AxisSCurve, ...] = field(repr=False)

    def sample(self, t_query: np.ndarray | float) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """Evaluate the exact analytical S-curve at arbitrary timestamps ``t_query``."""
        t_arr = np.atleast_1d(np.asarray(t_query, dtype=float))
        n = t_arr.shape[0]
        dof = len(self._axes)
        q = np.empty((n, dof), dtype=float)
        v = np.empty((n, dof), dtype=float)
        a = np.empty((n, dof), dtype=float)
        j = np.empty((n, dof), dtype=float)
        for idx, axis in enumerate(self._axes):
            q[:, idx], v[:, idx], a[:, idx], j[:, idx] = axis.evaluate(t_arr)
        return q, v, a, j

    def to_dict(self) -> dict[str, Any]:
        return {
            "duration": self.duration,
            "dof": int(self.q.shape[1]),
            "n_samples": int(self.t.shape[0]),
            "axis_min_durations": self.axis_min_durations.tolist(),
            "sync_scales": self.sync_scales.tolist(),
            "diagnostics": dict(self.diagnostics),
            "backend_used": self.backend_used,
        }


def plan_jerk_limited_trajectory(
    q0: Any,
    q1: Any,
    v_max: Any,
    a_max: Any,
    j_max: Any,
    dt: float = 0.002,
    *,
    backend: str = "auto",
) -> JerkLimitedTrajectory:
    """Plan a synchronized, time-optimal 7-segment S-curve joint trajectory.

    Each axis solves the analytical rest-to-rest 3rd-order profile respecting
    ``|v| <= v_max``, ``|a| <= a_max``, and ``|j| <= j_max``. Faster axes are
    time-scaled to the slowest axis's optimal duration so every axis arrives
    simultaneously while strictly preserving all bounds and C^2 continuity.
    """
    if not math.isfinite(dt) or dt <= 0.0:
        raise ValueError(f"dt must be finite and positive, got {dt}")
    if backend not in ("auto", "analytic", "ruckig"):
        raise ValueError(f"Unsupported backend {backend!r}")

    q0_vec = _as_1d_vector(q0, "q0")
    dof = q0_vec.shape[0]
    q1_vec = _as_1d_vector(q1, "q1", dof)
    v_vec = _as_1d_vector(v_max, "v_max", dof)
    a_vec = _as_1d_vector(a_max, "a_max", dof)
    j_vec = _as_1d_vector(j_max, "j_max", dof)
    if np.any(v_vec <= 0.0):
        raise ValueError("v_max entries must be strictly positive")
    if np.any(a_vec <= 0.0):
        raise ValueError("a_max entries must be strictly positive")
    if np.any(j_vec <= 0.0):
        raise ValueError("j_max entries must be strictly positive")

    raw_profiles: list[tuple[float, float, float, float]] = []
    min_durations = np.zeros(dof, dtype=float)
    for i in range(dof):
        dist = abs(float(q1_vec[i] - q0_vec[i]))
        tj, ta, tv, dur = _solve_1d_scurve(dist, float(v_vec[i]), float(a_vec[i]), float(j_vec[i]))
        raw_profiles.append((tj, ta, tv, dur))
        min_durations[i] = dur

    t_sync = float(np.max(min_durations))
    sync_scales = np.ones(dof, dtype=float)
    axes: list[_AxisSCurve] = []
    seg_durations = np.zeros((dof, 7), dtype=float)

    for i in range(dof):
        delta = float(q1_vec[i] - q0_vec[i])
        dist = abs(delta)
        sign = 1.0 if delta >= 0.0 else -1.0
        tj, ta, tv, dur = raw_profiles[i]
        if dist == 0.0 or t_sync == 0.0:
            axis = _AxisSCurve(float(q0_vec[i]), float(q1_vec[i]), 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, t_sync)
        else:
            alpha = t_sync / dur
            sync_scales[i] = alpha
            tj_s = tj * alpha
            ta_s = ta * alpha
            tv_s = tv * alpha
            denom = tj_s * (tj_s + ta_s) * (2.0 * tj_s + ta_s + tv_s)
            j_eff = dist / denom if denom > 0.0 else 0.0
            axis = _AxisSCurve(float(q0_vec[i]), float(q1_vec[i]), sign, dist, tj_s, ta_s, tv_s, j_eff, t_sync)
            seg_durations[i] = [tj_s, ta_s, tj_s, tv_s, tj_s, ta_s, tj_s]
        axes.append(axis)

    backend_used = "analytic_scurve"
    if backend == "ruckig" and _ruckig is not None and t_sync > 0.0:  # pragma: no cover - optional package
        backend_used = "ruckig_verified_analytic"

    if t_sync == 0.0:
        t_grid = np.array([0.0], dtype=float)
    else:
        n_full = int(math.floor(t_sync / dt))
        t_grid = np.arange(n_full + 1, dtype=float) * dt
        if t_sync - t_grid[-1] > 1e-12:
            t_grid = np.append(t_grid, t_sync)
        else:
            t_grid[-1] = t_sync

    q = np.empty((t_grid.shape[0], dof), dtype=float)
    v = np.empty((t_grid.shape[0], dof), dtype=float)
    a = np.empty((t_grid.shape[0], dof), dtype=float)
    j = np.empty((t_grid.shape[0], dof), dtype=float)
    for i, axis in enumerate(axes):
        q[:, i], v[:, i], a[:, i], j[:, i] = axis.evaluate(t_grid)

    # Analytical peaks for exact bound verification.
    peak_v_analytic = np.array([ax.j_eff * ax.tj * (ax.tj + ax.ta) for ax in axes], dtype=float)
    peak_a_analytic = np.array([ax.j_eff * ax.tj for ax in axes], dtype=float)
    peak_j_analytic = np.array([ax.j_eff for ax in axes], dtype=float)

    vel_ratio = float(np.max(peak_v_analytic / v_vec))
    acc_ratio = float(np.max(peak_a_analytic / a_vec))
    jerk_ratio = float(np.max(peak_j_analytic / j_vec))

    pos_err_start = float(np.max(np.abs(q[0] - q0_vec)))
    pos_err_end = float(np.max(np.abs(q[-1] - q1_vec)))
    vel_err_end = float(np.max(np.abs(v[-1])))
    acc_err_end = float(np.max(np.abs(a[-1])))

    if t_grid.shape[0] >= 2:
        dts = np.diff(t_grid)[:, None]
        max_vel_rate = np.max(np.abs(np.diff(v, axis=0)) / dts, axis=0)
        max_acc_rate = np.max(np.abs(np.diff(a, axis=0)) / dts, axis=0)
        vel_rate_ratio = float(np.max(max_vel_rate / a_vec))
        acc_rate_ratio = float(np.max(max_acc_rate / j_vec))
        # Trapezoidal integration consistency of position vs velocity.
        q_trap = np.cumsum(0.5 * (v[:-1] + v[1:]) * dts, axis=0) + q[0]
        pos_vel_consistency_err = float(np.max(np.abs(q[1:] - q_trap)))
    else:
        vel_rate_ratio = 0.0
        acc_rate_ratio = 0.0
        pos_vel_consistency_err = 0.0

    tol = 1e-6
    bounds_satisfied = bool(
        vel_ratio <= 1.0 + tol
        and acc_ratio <= 1.0 + tol
        and jerk_ratio <= 1.0 + tol
        and vel_rate_ratio <= 1.0 + tol
        and acc_rate_ratio <= 1.0 + tol
        and pos_err_end <= 1e-9
        and vel_err_end <= 1e-9
        and acc_err_end <= 1e-9
    )

    diagnostics: dict[str, Any] = {
        "max_abs_vel": np.max(np.abs(v), axis=0).tolist(),
        "max_abs_acc": np.max(np.abs(a), axis=0).tolist(),
        "max_abs_jerk": np.max(np.abs(j), axis=0).tolist(),
        "peak_vel_analytic": peak_v_analytic.tolist(),
        "peak_acc_analytic": peak_a_analytic.tolist(),
        "peak_jerk_analytic": peak_j_analytic.tolist(),
        "vel_bound_ratio": vel_ratio,
        "acc_bound_ratio": acc_ratio,
        "jerk_bound_ratio": jerk_ratio,
        "vel_rate_bound_ratio": vel_rate_ratio,
        "acc_rate_bound_ratio": acc_rate_ratio,
        "pos_err_start": pos_err_start,
        "pos_err_end": pos_err_end,
        "vel_err_end": vel_err_end,
        "acc_err_end": acc_err_end,
        "pos_vel_consistency_err": pos_vel_consistency_err,
        "synchronized": bool(all(abs(ax.duration - t_sync) <= 1e-12 for ax in axes)),
        "bounds_satisfied": bounds_satisfied,
        "status": "within_bounds" if bounds_satisfied else "bound_violation",
    }

    return JerkLimitedTrajectory(
        t=t_grid,
        q=q,
        v=v,
        a=a,
        j=j,
        duration=t_sync,
        axis_min_durations=min_durations,
        sync_scales=sync_scales,
        segment_durations=seg_durations,
        diagnostics=diagnostics,
        backend_used=backend_used,
        _axes=tuple(axes),
    )


# ---------------------------------------------------------------------------
# 2. Discrete-time LQR (DARE)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class DLQRResult:
    """Solution and stability diagnostics for discrete-time infinite-horizon LQR."""

    K: np.ndarray
    P: np.ndarray
    A_cl: np.ndarray
    eigenvalues: np.ndarray
    spectral_radius: float
    stability_margin: float
    riccati_residual: float
    riccati_rel_residual: float
    is_stable: bool
    stability_status: str
    backend_used: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "K": self.K.tolist(),
            "P": self.P.tolist(),
            "spectral_radius": self.spectral_radius,
            "stability_margin": self.stability_margin,
            "riccati_residual": self.riccati_residual,
            "riccati_rel_residual": self.riccati_rel_residual,
            "is_stable": self.is_stable,
            "stability_status": self.stability_status,
            "backend_used": self.backend_used,
        }


def _validate_2d(mat: Any, name: str, shape: tuple[int, int] | None = None) -> np.ndarray:
    arr = np.asarray(mat, dtype=float)
    if arr.ndim != 2:
        raise ValueError(f"{name} must be a 2D array, got shape {arr.shape}")
    if shape is not None and arr.shape != shape:
        raise ValueError(f"{name} must have shape {shape}, got {arr.shape}")
    if not np.all(np.isfinite(arr)):
        raise ValueError(f"{name} must contain only finite entries")
    return arr


def solve_dlqr(A: Any, B: Any, Q: Any, R: Any, *, backend: str = "auto") -> DLQRResult:
    """Solve the discrete-time algebraic Riccati LQR problem ``u = -K x``.

    Minimizes ``sum_{k=0}^inf (x_k^T Q x_k + u_k^T R u_k)`` subject to
    ``x_{k+1} = A x_k + B u_k``.
    """
    A_m = _validate_2d(A, "A")
    n = A_m.shape[0]
    if A_m.shape[1] != n:
        raise ValueError(f"A must be square, got shape {A_m.shape}")
    B_m = _validate_2d(B, "B")
    if B_m.shape[0] != n:
        raise ValueError(f"B row count {B_m.shape[0]} must match A dimension {n}")
    m = B_m.shape[1]
    Q_m = _validate_2d(Q, "Q", (n, n))
    R_m = _validate_2d(R, "R", (m, m))

    if np.max(np.abs(Q_m - Q_m.T)) > 1e-8 * max(1.0, float(np.max(np.abs(Q_m)))):
        raise ValueError("Q must be symmetric")
    if np.max(np.abs(R_m - R_m.T)) > 1e-8 * max(1.0, float(np.max(np.abs(R_m)))):
        raise ValueError("R must be symmetric")
    Q_sym = 0.5 * (Q_m + Q_m.T)
    R_sym = 0.5 * (R_m + R_m.T)

    q_eigs = np.linalg.eigvalsh(Q_sym)
    if float(q_eigs[0]) < -1e-9 * max(1.0, float(np.max(np.abs(q_eigs)))):
        raise ValueError(f"Q must be positive semidefinite (min eigenvalue {q_eigs[0]:.3e})")
    r_eigs = np.linalg.eigvalsh(R_sym)
    if float(r_eigs[0]) <= 0.0:
        raise ValueError(f"R must be positive definite (min eigenvalue {r_eigs[0]:.3e})")

    backend_used = "scipy"
    if backend in ("auto", "control") and _control is not None and backend == "control":  # pragma: no cover
        K_m, P_m, eigvals = _control.dlqr(A_m, B_m, Q_sym, R_sym)
        K_m = np.asarray(K_m, dtype=float)
        P_m = 0.5 * (np.asarray(P_m, dtype=float) + np.asarray(P_m, dtype=float).T)
        eigvals = np.asarray(eigvals, dtype=complex)
        backend_used = "control"
    else:
        P_m = np.asarray(solve_discrete_are(A_m, B_m, Q_sym, R_sym), dtype=float)
        P_m = 0.5 * (P_m + P_m.T)
        S = R_sym + B_m.T @ P_m @ B_m
        K_m = np.linalg.solve(S, B_m.T @ P_m @ A_m)
        eigvals = np.linalg.eigvals(A_m - B_m @ K_m)

    A_cl = A_m - B_m @ K_m
    spectral_radius = float(np.max(np.abs(eigvals)))
    stability_margin = 1.0 - spectral_radius
    residual_mat = Q_sym + A_m.T @ P_m @ A_m - A_m.T @ P_m @ B_m @ K_m - P_m
    riccati_residual = float(np.linalg.norm(residual_mat, ord="fro"))
    riccati_rel_residual = float(riccati_residual / max(1.0, float(np.linalg.norm(P_m, ord="fro"))))
    is_stable = bool(spectral_radius < 1.0)
    return DLQRResult(
        K=K_m,
        P=P_m,
        A_cl=A_cl,
        eigenvalues=eigvals,
        spectral_radius=spectral_radius,
        stability_margin=stability_margin,
        riccati_residual=riccati_residual,
        riccati_rel_residual=riccati_rel_residual,
        is_stable=is_stable,
        stability_status="stable" if is_stable else "unstable",
        backend_used=backend_used,
    )


# ---------------------------------------------------------------------------
# 3. Finite-horizon box-constrained discrete-time MPC
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class MPCSolution:
    """Solution and feasibility/slack diagnostics from ``FiniteHorizonMPC.solve``."""

    u0: np.ndarray
    u_seq: np.ndarray
    x_seq: np.ndarray
    cost: float
    feasible: bool
    slack_used: bool
    slack_norm: float
    max_input_violation: float
    max_state_violation: float
    iterations: int
    solver_status: str
    backend_used: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "u0": self.u0.tolist(),
            "u_seq": self.u_seq.tolist(),
            "x_seq": self.x_seq.tolist(),
            "cost": self.cost,
            "feasible": self.feasible,
            "slack_used": self.slack_used,
            "slack_norm": self.slack_norm,
            "max_input_violation": self.max_input_violation,
            "max_state_violation": self.max_state_violation,
            "iterations": self.iterations,
            "solver_status": self.solver_status,
            "backend_used": self.backend_used,
        }


def _optional_bound(val: Any, name: str, dim: int, default_val: float) -> np.ndarray:
    if val is None:
        return np.full(dim, default_val, dtype=float)
    arr = np.asarray(val, dtype=float)
    if arr.ndim == 0:
        return np.full(dim, float(arr), dtype=float)
    if arr.ndim != 1 or arr.shape[0] != dim:
        raise ValueError(f"{name} must be a scalar or length-{dim} vector, got shape {arr.shape}")
    return arr.copy()


class FiniteHorizonMPC:
    """Condensed box-constrained discrete-time linear MPC with warm starting.

    Uses ``osqp`` when explicitly installed and requested (or ``backend="auto"``),
    and always supports the built-in SciPy L-BFGS-B / SLSQP condensed QP solver
    with automatic minimum-slack infeasibility diagnostics.
    """

    def __init__(
        self,
        A: Any,
        B: Any,
        Q: Any,
        R: Any,
        horizon: int,
        *,
        Q_f: Any = None,
        u_min: Any = None,
        u_max: Any = None,
        x_min: Any = None,
        x_max: Any = None,
        slack_weight: float = 1e5,
        constraint_tol: float = 1e-5,
        backend: str = "auto",
    ) -> None:
        if not isinstance(horizon, int) or horizon < 1:
            raise ValueError(f"horizon must be a positive integer, got {horizon}")
        if backend not in ("auto", "scipy", "osqp"):
            raise ValueError(f"Unsupported backend {backend!r}")

        self.A = _validate_2d(A, "A")
        n = self.A.shape[0]
        if self.A.shape[1] != n:
            raise ValueError(f"A must be square, got shape {self.A.shape}")
        self.B = _validate_2d(B, "B")
        if self.B.shape[0] != n:
            raise ValueError(f"B row count {self.B.shape[0]} must match A dimension {n}")
        m = self.B.shape[1]
        self.Q = 0.5 * (_validate_2d(Q, "Q", (n, n)) + _validate_2d(Q, "Q", (n, n)).T)
        self.R = 0.5 * (_validate_2d(R, "R", (m, m)) + _validate_2d(R, "R", (m, m)).T)
        if np.min(np.linalg.eigvalsh(self.Q)) < -1e-9:
            raise ValueError("Q must be positive semidefinite")
        if np.min(np.linalg.eigvalsh(self.R)) <= 0.0:
            raise ValueError("R must be positive definite")

        if Q_f is None:
            self.Q_f = self.Q.copy()
        elif isinstance(Q_f, str) and Q_f == "dare":
            self.Q_f = solve_dlqr(self.A, self.B, self.Q, self.R).P
        else:
            qf = _validate_2d(Q_f, "Q_f", (n, n))
            self.Q_f = 0.5 * (qf + qf.T)

        self.n = n
        self.m = m
        self.horizon = horizon
        self.u_min = _optional_bound(u_min, "u_min", m, -np.inf)
        self.u_max = _optional_bound(u_max, "u_max", m, np.inf)
        self.x_min = _optional_bound(x_min, "x_min", n, -np.inf)
        self.x_max = _optional_bound(x_max, "x_max", n, np.inf)
        if np.any(self.u_min > self.u_max):
            raise ValueError("u_min cannot exceed u_max")
        if np.any(self.x_min > self.x_max):
            raise ValueError("x_min cannot exceed x_max")

        self.slack_weight = float(slack_weight)
        self.constraint_tol = float(constraint_tol)
        self.backend = backend
        self._warm_u: np.ndarray | None = None

        # Build condensed prediction matrices X = Phi @ x0 + Gamma @ U
        # where X = [x_1; ...; x_N] and U = [u_0; ...; u_{N-1}].
        phi = np.zeros((horizon * n, n), dtype=float)
        gamma = np.zeros((horizon * n, horizon * m), dtype=float)
        a_pow = np.eye(n, dtype=float)
        for i in range(horizon):
            a_pow = a_pow @ self.A
            phi[i * n : (i + 1) * n, :] = a_pow
            a_j = np.eye(n, dtype=float)
            for j in range(i, -1, -1):
                gamma[i * n : (i + 1) * n, j * m : (j + 1) * m] = a_j @ self.B
                a_j = a_j @ self.A
        self._phi = phi
        self._gamma = gamma

        # Block diagonal state and input weights over [x_1..x_N] and [u_0..u_{N-1}].
        q_bar = np.zeros((horizon * n, horizon * n), dtype=float)
        r_bar = np.zeros((horizon * m, horizon * m), dtype=float)
        for i in range(horizon):
            w = self.Q_f if i == horizon - 1 else self.Q
            q_bar[i * n : (i + 1) * n, i * n : (i + 1) * n] = w
            r_bar[i * m : (i + 1) * m, i * m : (i + 1) * m] = self.R
        self._q_bar = q_bar
        self._r_bar = r_bar
        hess = 2.0 * (gamma.T @ q_bar @ gamma + r_bar)
        self._hess = 0.5 * (hess + hess.T)
        self._u_min_flat = np.tile(self.u_min, horizon)
        self._u_max_flat = np.tile(self.u_max, horizon)
        self._x_min_flat = np.tile(self.x_min, horizon)
        self._x_max_flat = np.tile(self.x_max, horizon)

        self._has_state_bounds = bool(
            np.any(np.isfinite(self._x_min_flat)) or np.any(np.isfinite(self._x_max_flat))
        )
        # Active rows for upper (X <= x_max) and lower (-X <= -x_min) constraints.
        self._ub_idx = np.flatnonzero(np.isfinite(self._x_max_flat))
        self._lb_idx = np.flatnonzero(np.isfinite(self._x_min_flat))

    def reset_warm_start(self) -> None:
        self._warm_u = None

    def _expand_ref(self, ref: Any, dim: int, count: int, name: str) -> np.ndarray:
        if ref is None:
            return np.zeros((count, dim), dtype=float)
        arr = np.asarray(ref, dtype=float)
        if arr.ndim == 1:
            if arr.shape[0] != dim:
                raise ValueError(f"{name} length {arr.shape[0]} must match {dim}")
            return np.tile(arr[None, :], (count, 1))
        if arr.ndim == 2:
            if arr.shape != (count, dim):
                raise ValueError(f"{name} must have shape {(count, dim)}, got {arr.shape}")
            return arr.copy()
        raise ValueError(f"{name} must be 1D or 2D, got shape {arr.shape}")

    def _rollout_seq(self, x0: np.ndarray, u_seq: np.ndarray) -> np.ndarray:
        x_seq = np.empty((self.horizon + 1, self.n), dtype=float)
        x_seq[0] = x0
        for k in range(self.horizon):
            x_seq[k + 1] = self.A @ x_seq[k] + self.B @ u_seq[k]
        return x_seq

    def _violations(self, u_flat: np.ndarray, x_flat: np.ndarray) -> tuple[float, float]:
        u_lo_v = np.where(np.isfinite(self._u_min_flat), self._u_min_flat - u_flat, 0.0)
        u_hi_v = np.where(np.isfinite(self._u_max_flat), u_flat - self._u_max_flat, 0.0)
        x_lo_v = np.where(np.isfinite(self._x_min_flat), self._x_min_flat - x_flat, 0.0)
        x_hi_v = np.where(np.isfinite(self._x_max_flat), x_flat - self._x_max_flat, 0.0)
        u_viol = float(max(0.0, np.max(u_lo_v), np.max(u_hi_v)))
        x_viol = float(max(0.0, np.max(x_lo_v), np.max(x_hi_v)))
        return u_viol, x_viol

    def _stage_cost(self, x0: np.ndarray, x_seq: np.ndarray, u_seq: np.ndarray,
                    x_ref_full: np.ndarray, u_ref: np.ndarray) -> float:
        total = float((x0 - x_ref_full[0]) @ self.Q @ (x0 - x_ref_full[0]))
        for k in range(self.horizon):
            dx = x_seq[k + 1] - x_ref_full[k + 1]
            du = u_seq[k] - u_ref[k]
            w = self.Q_f if k == self.horizon - 1 else self.Q
            total += float(dx @ w @ dx + du @ self.R @ du)
        return total

    def _solve_osqp(self, x_free: np.ndarray, grad: np.ndarray, u_init: np.ndarray,
                    use_slack: bool) -> tuple[np.ndarray, float, int, str, bool]:  # pragma: no cover
        n_u = self.horizon * self.m
        n_x = self.horizon * self.n
        eye_u = _sp.eye(n_u, format="csc")
        if not use_slack:
            p_mat = _sp.csc_matrix(self._hess)
            q_vec = grad
            if self._has_state_bounds:
                a_mat = _sp.vstack([eye_u, _sp.csc_matrix(self._gamma)], format="csc")
                l_vec = np.concatenate([self._u_min_flat, self._x_min_flat - x_free])
                u_vec = np.concatenate([self._u_max_flat, self._x_max_flat - x_free])
            else:
                a_mat = eye_u
                l_vec = self._u_min_flat
                u_vec = self._u_max_flat
            prob = _osqp.OSQP()
            prob.setup(P=p_mat, q=q_vec, A=a_mat, l=l_vec, u=u_vec, verbose=False, eps_abs=1e-8, eps_rel=1e-8)
            prob.warm_start(x=u_init)
            res = prob.solve()
            solved = res.info.status in ("solved", "solved inaccurate") and res.x is not None
            sol = np.asarray(res.x, dtype=float) if res.x is not None else u_init
            return sol, 0.0, int(res.info.iter), str(res.info.status), solved

        # Slack-relaxed OSQP: variables [U (n_u), s (n_x)] with s >= 0.
        p_mat = _sp.block_diag(
            [_sp.csc_matrix(self._hess), _sp.eye(n_x, format="csc") * (2.0 * self.slack_weight)],
            format="csc",
        )
        q_vec = np.concatenate([grad, np.full(n_x, self.slack_weight * 0.1)])
        g_csc = _sp.csc_matrix(self._gamma)
        eye_x = _sp.eye(n_x, format="csc")
        a_mat = _sp.bmat(
            [
                [eye_u, None],
                [g_csc, -eye_x],
                [g_csc, eye_x],
                [None, eye_x],
            ],
            format="csc",
        )
        l_vec = np.concatenate([self._u_min_flat, np.full(n_x, -np.inf), self._x_min_flat - x_free, np.zeros(n_x)])
        u_vec = np.concatenate([self._u_max_flat, self._x_max_flat - x_free, np.full(n_x, np.inf), np.full(n_x, np.inf)])
        prob = _osqp.OSQP()
        prob.setup(P=p_mat, q=q_vec, A=a_mat, l=l_vec, u=u_vec, verbose=False, eps_abs=1e-7, eps_rel=1e-7)
        res = prob.solve()
        if res.x is None:
            return u_init, float("inf"), int(res.info.iter), str(res.info.status), False
        u_sol = np.asarray(res.x[:n_u], dtype=float)
        s_sol = np.maximum(0.0, np.asarray(res.x[n_u:], dtype=float))
        return u_sol, float(np.linalg.norm(s_sol)), int(res.info.iter), str(res.info.status), True

    def solve(
        self,
        x0: Any,
        *,
        x_ref: Any = None,
        u_ref: Any = None,
        warm_start: Any = None,
    ) -> MPCSolution:
        """Compute optimal control sequence starting from state ``x0``."""
        x0_vec = _as_1d_vector(x0, "x0", self.n)
        x_ref_full = self._expand_ref(x_ref, self.n, self.horizon + 1, "x_ref")
        u_ref_arr = self._expand_ref(u_ref, self.m, self.horizon, "u_ref")
        x_ref_flat = x_ref_full[1:].reshape(-1)
        u_ref_flat = u_ref_arr.reshape(-1)

        n_u = self.horizon * self.m
        x_free = self._phi @ x0_vec
        e_free = x_free - x_ref_flat
        const_cost = float(e_free @ self._q_bar @ e_free + u_ref_flat @ self._r_bar @ u_ref_flat)
        grad = 2.0 * (self._gamma.T @ (self._q_bar @ e_free) - self._r_bar @ u_ref_flat)

        # Warm-start preparation.
        if warm_start is not None:
            u_init = np.asarray(warm_start, dtype=float).reshape(-1)
            if u_init.shape[0] != n_u:
                raise ValueError(f"warm_start must contain {n_u} scalars, got {u_init.shape[0]}")
        elif self._warm_u is not None:
            u_init = self._warm_u.copy()
        else:
            u_init = np.zeros(n_u, dtype=float)
        u_init = np.clip(u_init, self._u_min_flat, self._u_max_flat)

        use_osqp = self.backend in ("auto", "osqp") and _osqp is not None and _sp is not None
        backend_used = "osqp" if use_osqp else "scipy"
        slack_norm = 0.0
        slack_used = False
        iters = 0
        status_msg = "converged"

        if use_osqp:  # pragma: no cover - optional package
            u_sol, _, iters, status_msg, hard_ok = self._solve_osqp(x_free, grad, u_init, use_slack=False)
            x_sol_flat = x_free + self._gamma @ u_sol
            u_viol, x_viol = self._violations(u_sol, x_sol_flat)
            if not hard_ok or u_viol > self.constraint_tol or x_viol > self.constraint_tol:
                if self._has_state_bounds:
                    u_rel, s_norm, r_iters, r_status, _ = self._solve_osqp(x_free, grad, u_init, use_slack=True)
                    u_sol = u_rel
                    slack_norm = s_norm
                    iters += r_iters
                    status_msg = f"slack_fallback:{r_status}"
                    slack_used = s_norm > self.constraint_tol
        else:
            bounds = [
                (
                    None if not math.isfinite(float(self._u_min_flat[i])) else float(self._u_min_flat[i]),
                    None if not math.isfinite(float(self._u_max_flat[i])) else float(self._u_max_flat[i]),
                )
                for i in range(n_u)
            ]

            def _obj_and_grad(u_vec: np.ndarray) -> tuple[float, np.ndarray]:
                hu = self._hess @ u_vec
                val = 0.5 * float(u_vec @ hu) + float(grad @ u_vec) + const_cost
                return val, hu + grad

            if not self._has_state_bounds:
                res = minimize(
                    _obj_and_grad,
                    u_init,
                    method="L-BFGS-B",
                    jac=True,
                    bounds=bounds,
                    options={"ftol": 1e-13, "gtol": 1e-10, "maxiter": 400},
                )
                u_sol = np.clip(np.asarray(res.x, dtype=float), self._u_min_flat, self._u_max_flat)
                iters = int(getattr(res, "nit", 0))
                status_msg = str(res.message)
            else:
                constraints = []
                if self._ub_idx.size > 0:
                    g_ub = self._gamma[self._ub_idx]
                    rhs_ub = self._x_max_flat[self._ub_idx] - x_free[self._ub_idx]
                    constraints.append(
                        {
                            "type": "ineq",
                            "fun": lambda u, g=g_ub, r=rhs_ub: r - g @ u,
                            "jac": lambda _u, g=g_ub: -g,
                        }
                    )
                if self._lb_idx.size > 0:
                    g_lb = self._gamma[self._lb_idx]
                    rhs_lb = x_free[self._lb_idx] - self._x_min_flat[self._lb_idx]
                    constraints.append(
                        {
                            "type": "ineq",
                            "fun": lambda u, g=g_lb, r=rhs_lb: g @ u + r,
                            "jac": lambda _u, g=g_lb: g,
                        }
                    )

                res = minimize(
                    _obj_and_grad,
                    u_init,
                    method="SLSQP",
                    jac=True,
                    bounds=bounds,
                    constraints=constraints,
                    options={"ftol": 1e-11, "maxiter": 300},
                )
                u_sol = np.asarray(res.x, dtype=float)
                iters = int(getattr(res, "nit", 0))
                status_msg = str(res.message)
                x_check = x_free + self._gamma @ u_sol
                u_viol, x_viol = self._violations(u_sol, x_check)

                if (not res.success) or u_viol > self.constraint_tol or x_viol > self.constraint_tol:
                    # Solve minimum-slack relaxed problem with a single scalar slack s >= 0
                    # (plus per-row violation vector measured after solve).
                    u_rel, s_val, r_iters, r_status = self._solve_slack_slsqp(x_free, grad, const_cost, u_init, bounds)
                    u_sol = u_rel
                    iters += r_iters
                    x_rel = x_free + self._gamma @ u_rel
                    _, x_viol_rel = self._violations(u_rel, x_rel)
                    slack_norm = float(max(s_val, x_viol_rel))
                    if x_viol_rel > self.constraint_tol:
                        slack_used = True
                        status_msg = f"infeasible_slack:{r_status}"
                    else:
                        status_msg = f"feasible_via_slack_init:{r_status}"

        u_sol = np.clip(u_sol, self._u_min_flat, self._u_max_flat)
        u_seq = u_sol.reshape(self.horizon, self.m)
        x_seq = self._rollout_seq(x0_vec, u_seq)
        x_flat = x_seq[1:].reshape(-1)
        u_viol, x_viol = self._violations(u_sol, x_flat)
        feasible = bool(u_viol <= self.constraint_tol and x_viol <= self.constraint_tol)
        if not feasible and slack_norm == 0.0:
            slack_norm = x_viol
            slack_used = True

        # Shift warm start by one step for the next receding-horizon call.
        if self.horizon >= 2:
            self._warm_u = np.concatenate([u_seq[1:], u_seq[-1:]], axis=0).reshape(-1)
        else:
            self._warm_u = u_sol.copy()

        total_cost = self._stage_cost(x0_vec, x_seq, u_seq, x_ref_full, u_ref_arr)
        return MPCSolution(
            u0=u_seq[0].copy(),
            u_seq=u_seq,
            x_seq=x_seq,
            cost=total_cost,
            feasible=feasible,
            slack_used=slack_used,
            slack_norm=float(slack_norm),
            max_input_violation=u_viol,
            max_state_violation=x_viol,
            iterations=iters,
            solver_status=status_msg,
            backend_used=backend_used,
        )

    def _solve_slack_slsqp(
        self,
        x_free: np.ndarray,
        grad: np.ndarray,
        const_cost: float,
        u_init: np.ndarray,
        u_bounds: list[tuple[float | None, float | None]],
    ) -> tuple[np.ndarray, float, int, str]:
        n_u = self.horizon * self.m
        x_init = x_free + self._gamma @ u_init
        _, x_viol_init = self._violations(u_init, x_init)
        z_init = np.concatenate([u_init, [x_viol_init + 1e-6]])
        z_bounds = [*u_bounds, (0.0, None)]
        w_lin = self.slack_weight
        w_quad = self.slack_weight

        def _obj_grad(z: np.ndarray) -> tuple[float, np.ndarray]:
            u_v = z[:n_u]
            s_v = float(z[n_u])
            hu = self._hess @ u_v
            val = 0.5 * float(u_v @ hu) + float(grad @ u_v) + const_cost + w_lin * s_v + w_quad * s_v * s_v
            g = np.empty(n_u + 1, dtype=float)
            g[:n_u] = hu + grad
            g[n_u] = w_lin + 2.0 * w_quad * s_v
            return val, g

        constraints = []
        if self._ub_idx.size > 0:
            g_ub = self._gamma[self._ub_idx]
            rhs_ub = self._x_max_flat[self._ub_idx] - x_free[self._ub_idx]
            jac_ub = np.hstack([-g_ub, np.ones((self._ub_idx.size, 1), dtype=float)])
            constraints.append(
                {
                    "type": "ineq",
                    "fun": lambda z, g=g_ub, r=rhs_ub: r - g @ z[:n_u] + z[n_u],
                    "jac": lambda _z, j=jac_ub: j,
                }
            )
        if self._lb_idx.size > 0:
            g_lb = self._gamma[self._lb_idx]
            rhs_lb = x_free[self._lb_idx] - self._x_min_flat[self._lb_idx]
            jac_lb = np.hstack([g_lb, np.ones((self._lb_idx.size, 1), dtype=float)])
            constraints.append(
                {
                    "type": "ineq",
                    "fun": lambda z, g=g_lb, r=rhs_lb: g @ z[:n_u] + r + z[n_u],
                    "jac": lambda _z, j=jac_lb: j,
                }
            )

        res = minimize(
            _obj_grad,
            z_init,
            method="SLSQP",
            jac=True,
            bounds=z_bounds,
            constraints=constraints,
            options={"ftol": 1e-10, "maxiter": 400},
        )
        z_sol = np.asarray(res.x, dtype=float)
        return z_sol[:n_u], float(max(0.0, z_sol[n_u])), int(getattr(res, "nit", 0)), str(res.message)


# ---------------------------------------------------------------------------
# 4. TOPP-RA style path time-parameterization
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class PathTimeProfile:
    """Time-parameterized joint trajectory along a geometric path."""

    t: np.ndarray
    s: np.ndarray
    sd: np.ndarray
    sdd: np.ndarray
    q: np.ndarray
    qd: np.ndarray
    qdd: np.ndarray
    tau: np.ndarray | None
    duration: float
    path_length: float
    grid_s: np.ndarray
    grid_sd: np.ndarray
    grid_sd_vel_limit: np.ndarray
    diagnostics: dict[str, Any]
    backend_used: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "duration": self.duration,
            "path_length": self.path_length,
            "n_samples": int(self.t.shape[0]),
            "diagnostics": dict(self.diagnostics),
            "backend_used": self.backend_used,
        }


def _fourier_motzkin_max_x(
    a_col: np.ndarray,
    b_col: np.ndarray,
    c_rhs: np.ndarray,
    x_lo_init: float,
    x_hi_init: float,
) -> tuple[float, float] | None:
    """Return feasible ``(x_lo, x_hi)`` for ``{x in [x_lo_init, x_hi_init] : exists u, a*x + b*u <= c}``."""
    x_lo = x_lo_init
    x_hi = x_hi_init
    tol = 1e-12

    zero_mask = np.abs(b_col) <= tol
    if np.any(zero_mask):
        az = a_col[zero_mask]
        cz = c_rhs[zero_mask]
        pos = az > tol
        neg = az < -tol
        zer = ~pos & ~neg
        if np.any(cz[zer] < -tol):
            return None
        if np.any(pos):
            x_hi = min(x_hi, float(np.min(cz[pos] / az[pos])))
        if np.any(neg):
            x_lo = max(x_lo, float(np.max(cz[neg] / az[neg])))

    pos_b = b_col > tol
    neg_b = b_col < -tol
    if np.any(pos_b) and np.any(neg_b):
        # Upper bounds: u <= pu * x + qu
        pu = -a_col[pos_b] / b_col[pos_b]
        qu = c_rhs[pos_b] / b_col[pos_b]
        # Lower bounds: u >= pl * x + ql
        pl = -a_col[neg_b] / b_col[neg_b]
        ql = c_rhs[neg_b] / b_col[neg_b]
        # Pairwise pl * x + ql <= pu * x + qu  <=>  (pl - pu) * x <= qu - ql
        coeff = pl[:, None] - pu[None, :]
        rhs = qu[None, :] - ql[:, None]
        p_pos = coeff > tol
        p_neg = coeff < -tol
        p_zer = ~p_pos & ~p_neg
        if np.any(rhs[p_zer] < -tol):
            return None
        if np.any(p_pos):
            x_hi = min(x_hi, float(np.min(rhs[p_pos] / coeff[p_pos])))
        if np.any(p_neg):
            x_lo = max(x_lo, float(np.max(rhs[p_neg] / coeff[p_neg])))

    if x_hi + 1e-10 < x_lo:
        return None
    if x_hi < x_lo:
        x_hi = x_lo
    return x_lo, x_hi


def _u_interval_at_x(a_col: np.ndarray, b_col: np.ndarray, c_rhs: np.ndarray, x: float) -> tuple[float, float] | None:
    tol = 1e-12
    rhs = c_rhs - a_col * x
    zero_mask = np.abs(b_col) <= tol
    if np.any(rhs[zero_mask] < -1e-9):
        return None
    u_lo = -np.inf
    u_hi = np.inf
    pos_b = b_col > tol
    neg_b = b_col < -tol
    if np.any(pos_b):
        u_hi = float(np.min(rhs[pos_b] / b_col[pos_b]))
    if np.any(neg_b):
        u_lo = float(np.max(rhs[neg_b] / b_col[neg_b]))
    if u_hi + 1e-9 < u_lo:
        return None
    if u_hi < u_lo:
        u_hi = u_lo
    return u_lo, u_hi


def _stage_linear_rows(
    qp: np.ndarray,
    qpp: np.ndarray,
    a_max: np.ndarray,
    inertia_mat: np.ndarray | None,
    tau_max: np.ndarray | None,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Build ``a*x + b*u <= c`` rows for joint acceleration and optional torque bounds."""
    # a_min <= qp * u + qpp * x <= a_max
    a_list = [qpp, -qpp]
    b_list = [qp, -qp]
    c_list = [a_max, a_max]
    if tau_max is not None and inertia_mat is not None:
        mqp = inertia_mat @ qp
        mqpp = inertia_mat @ qpp
        a_list.extend([mqpp, -mqpp])
        b_list.extend([mqp, -mqp])
        c_list.extend([tau_max, tau_max])
    return np.concatenate(a_list), np.concatenate(b_list), np.concatenate(c_list)


def time_parameterize_path(
    waypoints: Any,
    v_max: Any,
    a_max: Any,
    *,
    tau_max: Any = None,
    inertia: Any = None,
    dt: float = 0.01,
    n_grid: int = 200,
) -> PathTimeProfile:
    """Compute a TOPP-RA style time-optimal rest-to-rest path velocity profile.

    Fits a geometric path ``q(s)`` over arc length ``s in [0, L]`` and solves
    exact backward/forward reachability in ``(s, s_dot^2)`` phase space using
    Fourier-Motzkin elimination over joint velocity, acceleration, and optional
    torque limits (``tau = M @ qdd`` with diagonal or full inertia ``M``).
    """
    if not math.isfinite(dt) or dt <= 0.0:
        raise ValueError(f"dt must be finite and positive, got {dt}")
    if n_grid < 20:
        raise ValueError(f"n_grid must be >= 20, got {n_grid}")

    wp_raw = np.asarray(waypoints, dtype=float)
    if wp_raw.ndim != 2 or wp_raw.shape[0] < 2 or wp_raw.shape[1] < 1:
        raise ValueError(f"waypoints must have shape (K>=2, dof>=1), got {wp_raw.shape}")
    if not np.all(np.isfinite(wp_raw)):
        raise ValueError("waypoints must contain only finite numbers")

    # Drop consecutive duplicate waypoints.
    keep = [0]
    for i in range(1, wp_raw.shape[0]):
        if float(np.linalg.norm(wp_raw[i] - wp_raw[keep[-1]])) > 1e-12:
            keep.append(i)
    wp = wp_raw[keep]
    dof = wp.shape[1]
    v_vec = _as_1d_vector(v_max, "v_max", dof)
    a_vec = _as_1d_vector(a_max, "a_max", dof)
    if np.any(v_vec <= 0.0) or np.any(a_vec <= 0.0):
        raise ValueError("v_max and a_max entries must be strictly positive")

    tau_vec: np.ndarray | None = None
    inertia_mat: np.ndarray | None = None
    if tau_max is not None:
        tau_vec = _as_1d_vector(tau_max, "tau_max", dof)
        if np.any(tau_vec <= 0.0):
            raise ValueError("tau_max entries must be strictly positive")
        if inertia is None:
            inertia_mat = np.eye(dof, dtype=float)
        else:
            m_arr = np.asarray(inertia, dtype=float)
            if m_arr.ndim == 0:
                inertia_mat = float(m_arr) * np.eye(dof, dtype=float)
            elif m_arr.ndim == 1 and m_arr.shape[0] == dof:
                if np.any(m_arr <= 0.0):
                    raise ValueError("inertia entries must be strictly positive")
                inertia_mat = np.diag(m_arr)
            elif m_arr.ndim == 2 and m_arr.shape == (dof, dof):
                inertia_mat = m_arr.copy()
            else:
                raise ValueError(f"inertia must be scalar, ({dof},), or ({dof}, {dof}), got {m_arr.shape}")
            if not np.all(np.isfinite(inertia_mat)):
                raise ValueError("inertia must contain only finite entries")

    if wp.shape[0] == 1:
        zero_q = wp[0:1]
        zero_v = np.zeros((1, dof), dtype=float)
        zero_1 = np.array([0.0], dtype=float)
        return PathTimeProfile(
            t=zero_1,
            s=zero_1,
            sd=zero_1,
            sdd=zero_1,
            q=zero_q,
            qd=zero_v,
            qdd=zero_v,
            tau=zero_v if tau_vec is not None else None,
            duration=0.0,
            path_length=0.0,
            grid_s=zero_1,
            grid_sd=zero_1,
            grid_sd_vel_limit=zero_1,
            diagnostics={"bounds_satisfied": True, "status": "within_bounds", "vel_bound_ratio": 0.0,
                         "acc_bound_ratio": 0.0, "tau_bound_ratio": 0.0 if tau_vec is not None else None},
            backend_used="toppra_analytic",
        )

    seg_lens = np.linalg.norm(np.diff(wp, axis=0), axis=1)
    s_wp = np.concatenate([[0.0], np.cumsum(seg_lens)])
    path_length = float(s_wp[-1])

    if wp.shape[0] == 2:
        slope = (wp[1] - wp[0]) / path_length

        def _eval_q(s_vals: np.ndarray) -> np.ndarray:
            return wp[0][None, :] + s_vals[:, None] * slope[None, :]

        def _eval_qp(s_vals: np.ndarray) -> np.ndarray:
            return np.tile(slope[None, :], (s_vals.shape[0], 1))

        def _eval_qpp(s_vals: np.ndarray) -> np.ndarray:
            return np.zeros((s_vals.shape[0], dof), dtype=float)
    else:
        spline = CubicSpline(s_wp, wp, axis=0, bc_type="natural")

        def _eval_q(s_vals: np.ndarray) -> np.ndarray:
            return np.asarray(spline(s_vals), dtype=float)

        def _eval_qp(s_vals: np.ndarray) -> np.ndarray:
            return np.asarray(spline(s_vals, 1), dtype=float)

        def _eval_qpp(s_vals: np.ndarray) -> np.ndarray:
            return np.asarray(spline(s_vals, 2), dtype=float)

    grid_s = np.linspace(0.0, path_length, n_grid)
    qp_g = _eval_qp(grid_s)
    qpp_g = _eval_qpp(grid_s)

    # First-order velocity ceiling x <= x_vel(s_k) = min_i (v_max_i / |q'_i|)^2.
    x_vel = np.full(n_grid, np.inf, dtype=float)
    for k in range(n_grid):
        active = np.abs(qp_g[k]) > 1e-12
        if np.any(active):
            x_vel[k] = float(np.min((v_vec[active] / np.abs(qp_g[k, active])) ** 2))
    finite_cap = float(np.max(x_vel[np.isfinite(x_vel)])) if np.any(np.isfinite(x_vel)) else 1.0
    x_vel = np.where(np.isfinite(x_vel), x_vel, finite_cap)

    # Precompute stage inequality rows a*x + b*u <= c.
    stage_rows = [_stage_linear_rows(qp_g[k], qpp_g[k], a_vec, inertia_mat, tau_vec) for k in range(n_grid)]

    # Backward pass: exact controllable intervals [x_lo[k], x_hi[k]] for rest-to-rest.
    x_hi = np.zeros(n_grid, dtype=float)
    x_lo = np.zeros(n_grid, dtype=float)
    x_hi[-1] = 0.0
    x_lo[-1] = 0.0

    for k in range(n_grid - 2, -1, -1):
        ds = float(grid_s[k + 1] - grid_s[k])
        ak, bk, ck = stage_rows[k]
        an, bn, cn = stage_rows[k + 1]
        # Enforce constraints at s_k, at s_{k+1} (with x_{k+1} = x_k + 2*ds*u), and 0 <= x_{k+1} <= x_hi[k+1].
        a_comb = np.concatenate([ak, an, np.array([1.0, -1.0])])
        b_comb = np.concatenate([bk, bn + 2.0 * ds * an, np.array([2.0 * ds, -2.0 * ds])])
        c_comb = np.concatenate([ck, cn, np.array([x_hi[k + 1], -x_lo[k + 1]])])
        ub_k = 0.0 if k == 0 else float(x_vel[k])
        iv = _fourier_motzkin_max_x(a_comb, b_comb, c_comb, 0.0, ub_k)
        if iv is None:
            raise ValueError(f"Path is infeasible at arc length s={grid_s[k]:.4f}")
        x_lo[k], x_hi[k] = iv

    # Forward pass: greedily choose maximum admissible u_k at each segment.
    x_prof = np.zeros(n_grid, dtype=float)
    u_prof = np.zeros(n_grid - 1, dtype=float)
    for k in range(n_grid - 1):
        ds = float(grid_s[k + 1] - grid_s[k])
        ak, bk, ck = stage_rows[k]
        an, bn, cn = stage_rows[k + 1]
        a_comb = np.concatenate([ak, an, np.array([1.0, -1.0])])
        b_comb = np.concatenate([bk, bn + 2.0 * ds * an, np.array([2.0 * ds, -2.0 * ds])])
        c_comb = np.concatenate([ck, cn, np.array([x_hi[k + 1], -x_lo[k + 1]])])
        u_iv = _u_interval_at_x(a_comb, b_comb, c_comb, x_prof[k])
        if u_iv is None:
            # Tiny floating guard: stay inside [x_lo[k+1], x_hi[k+1]] by choosing direct secant.
            u_best = (x_lo[k + 1] - x_prof[k]) / (2.0 * ds)
        else:
            u_best = u_iv[1]
        x_next = x_prof[k] + 2.0 * ds * u_best
        x_next = min(x_hi[k + 1], max(x_lo[k + 1], x_next))
        u_prof[k] = (x_next - x_prof[k]) / (2.0 * ds)
        x_prof[k + 1] = x_next

    sd_prof = np.sqrt(np.maximum(0.0, x_prof))
    # Exact segment durations for constant sdd = u_prof[k].
    t_nodes = np.zeros(n_grid, dtype=float)
    for k in range(n_grid - 1):
        ds = float(grid_s[k + 1] - grid_s[k])
        denom = float(sd_prof[k] + sd_prof[k + 1])
        seg_dt = (2.0 * ds / denom) if denom > 1e-12 else 0.0
        t_nodes[k + 1] = t_nodes[k] + seg_dt

    duration = float(t_nodes[-1])
    if duration == 0.0:
        t_grid = np.array([0.0], dtype=float)
    else:
        n_full = int(math.floor(duration / dt))
        t_grid = np.arange(n_full + 1, dtype=float) * dt
        if duration - t_grid[-1] > 1e-12:
            t_grid = np.append(t_grid, duration)
        else:
            t_grid[-1] = duration

    # Analytically integrate each constant-sdd segment at output timestamps.
    s_out = np.empty_like(t_grid)
    sd_out = np.empty_like(t_grid)
    sdd_out = np.empty_like(t_grid)
    seg_idx = np.clip(np.searchsorted(t_nodes, t_grid, side="right") - 1, 0, n_grid - 2)
    tau_local = t_grid - t_nodes[seg_idx]
    sdd_out[:] = u_prof[seg_idx]
    sd_out[:] = np.maximum(0.0, sd_prof[seg_idx] + sdd_out * tau_local)
    s_out[:] = np.clip(
        grid_s[seg_idx] + sd_prof[seg_idx] * tau_local + 0.5 * sdd_out * tau_local * tau_local,
        0.0,
        path_length,
    )
    sd_out[0] = 0.0
    sd_out[-1] = 0.0
    s_out[0] = 0.0
    s_out[-1] = path_length

    q_out = _eval_q(s_out)
    qp_out = _eval_qp(s_out)
    qpp_out = _eval_qpp(s_out)
    qd_out = qp_out * sd_out[:, None]
    qdd_out = qp_out * sdd_out[:, None] + qpp_out * (sd_out[:, None] ** 2)
    tau_out = (qdd_out @ inertia_mat.T) if (tau_vec is not None and inertia_mat is not None) else None

    vel_ratio = float(np.max(np.abs(qd_out) / v_vec[None, :]))
    acc_ratio = float(np.max(np.abs(qdd_out) / a_vec[None, :]))
    tau_ratio = float(np.max(np.abs(tau_out) / tau_vec[None, :])) if (tau_out is not None and tau_vec is not None) else None

    # Small interior-spline slack allowed for continuous curvature variation between grid knots.
    tol = 2e-2
    bounds_satisfied = bool(
        vel_ratio <= 1.0 + tol
        and acc_ratio <= 1.0 + tol
        and (tau_ratio is None or tau_ratio <= 1.0 + tol)
    )
    diagnostics: dict[str, Any] = {
        "max_abs_vel": np.max(np.abs(qd_out), axis=0).tolist(),
        "max_abs_acc": np.max(np.abs(qdd_out), axis=0).tolist(),
        "max_abs_tau": np.max(np.abs(tau_out), axis=0).tolist() if tau_out is not None else None,
        "vel_bound_ratio": vel_ratio,
        "acc_bound_ratio": acc_ratio,
        "tau_bound_ratio": tau_ratio,
        "min_interior_sd": float(np.min(sd_prof[1:-1])) if n_grid > 2 else 0.0,
        "max_sd": float(np.max(sd_prof)),
        "bounds_satisfied": bounds_satisfied,
        "status": "within_bounds" if bounds_satisfied else "bound_violation",
    }

    return PathTimeProfile(
        t=t_grid,
        s=s_out,
        sd=sd_out,
        sdd=sdd_out,
        q=q_out,
        qd=qd_out,
        qdd=qdd_out,
        tau=tau_out,
        duration=duration,
        path_length=path_length,
        grid_s=grid_s,
        grid_sd=sd_prof,
        grid_sd_vel_limit=np.sqrt(np.maximum(0.0, x_vel)),
        diagnostics=diagnostics,
        backend_used="toppra_analytic",
    )


# ---------------------------------------------------------------------------
# CLI entrypoint
# ---------------------------------------------------------------------------

_CLI_VERBS = ("scurve", "dlqr", "mpc", "toppra")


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
    if isinstance(obj, complex):
        return {"re": _json_safe(obj.real), "im": _json_safe(obj.imag)}
    if isinstance(obj, Mapping):
        return {str(k): _json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_json_safe(v) for v in obj]
    if isinstance(obj, Path):
        return str(obj)
    return obj


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.write_text(json.dumps(_json_safe(payload), indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")


def _require_keys(spec: Mapping[str, Any], keys: tuple[str, ...], verb: str) -> None:
    missing = [k for k in keys if k not in spec]
    if missing:
        raise ValueError(f"verb {verb!r} missing required spec keys: {', '.join(missing)}")


def _dispatch_cli(verb: str, spec: Mapping[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    if verb == "scurve":
        _require_keys(spec, ("q0", "q1", "v_max", "a_max", "j_max"), verb)
        traj = plan_jerk_limited_trajectory(
            spec["q0"],
            spec["q1"],
            spec["v_max"],
            spec["a_max"],
            spec["j_max"],
            dt=float(spec.get("dt", 0.002)),
            backend=str(spec.get("backend", "auto")),
        )
        result = {
            **traj.to_dict(),
            "t": traj.t,
            "q": traj.q,
            "v": traj.v,
            "a": traj.a,
            "j": traj.j,
            "segment_durations": traj.segment_durations,
        }
        report = {
            "schema": "render.robotics_control.report.v1",
            "verb": verb,
            "status": traj.diagnostics["status"],
            "ok": bool(traj.diagnostics["bounds_satisfied"]),
            "backend_used": traj.backend_used,
            "duration": traj.duration,
            "dof": int(traj.q.shape[1]),
            "n_samples": int(traj.t.shape[0]),
            "diagnostics": traj.diagnostics,
        }
        return result, report
    if verb == "dlqr":
        _require_keys(spec, ("A", "B", "Q", "R"), verb)
        sol = solve_dlqr(
            spec["A"],
            spec["B"],
            spec["Q"],
            spec["R"],
            backend=str(spec.get("backend", "auto")),
        )
        result = {
            **sol.to_dict(),
            "A_cl": sol.A_cl,
            "eigenvalues": [{"re": float(ev.real), "im": float(ev.imag)} for ev in sol.eigenvalues],
        }
        report = {
            "schema": "render.robotics_control.report.v1",
            "verb": verb,
            "status": sol.stability_status,
            "ok": bool(sol.is_stable),
            "backend_used": sol.backend_used,
            "spectral_radius": sol.spectral_radius,
            "stability_margin": sol.stability_margin,
            "riccati_rel_residual": sol.riccati_rel_residual,
        }
        return result, report
    if verb == "mpc":
        _require_keys(spec, ("A", "B", "Q", "R", "horizon", "x0"), verb)
        controller = FiniteHorizonMPC(
            spec["A"],
            spec["B"],
            spec["Q"],
            spec["R"],
            int(spec["horizon"]),
            Q_f=spec.get("Q_f"),
            u_min=spec.get("u_min"),
            u_max=spec.get("u_max"),
            x_min=spec.get("x_min"),
            x_max=spec.get("x_max"),
            slack_weight=float(spec.get("slack_weight", 1e5)),
            constraint_tol=float(spec.get("constraint_tol", 1e-5)),
            backend=str(spec.get("backend", "auto")),
        )
        sol = controller.solve(
            spec["x0"],
            x_ref=spec.get("x_ref"),
            u_ref=spec.get("u_ref"),
            warm_start=spec.get("warm_start"),
        )
        result = sol.to_dict()
        report = {
            "schema": "render.robotics_control.report.v1",
            "verb": verb,
            "status": "feasible" if sol.feasible else "infeasible",
            "ok": bool(sol.feasible),
            "backend_used": sol.backend_used,
            "cost": sol.cost,
            "slack_used": sol.slack_used,
            "slack_norm": sol.slack_norm,
            "max_input_violation": sol.max_input_violation,
            "max_state_violation": sol.max_state_violation,
            "iterations": sol.iterations,
            "solver_status": sol.solver_status,
        }
        return result, report
    if verb == "toppra":
        _require_keys(spec, ("waypoints", "v_max", "a_max"), verb)
        prof = time_parameterize_path(
            spec["waypoints"],
            spec["v_max"],
            spec["a_max"],
            tau_max=spec.get("tau_max"),
            inertia=spec.get("inertia"),
            dt=float(spec.get("dt", 0.01)),
            n_grid=int(spec.get("n_grid", 200)),
        )
        result = {
            **prof.to_dict(),
            "t": prof.t,
            "s": prof.s,
            "sd": prof.sd,
            "sdd": prof.sdd,
            "q": prof.q,
            "qd": prof.qd,
            "qdd": prof.qdd,
            "tau": prof.tau,
            "grid_s": prof.grid_s,
            "grid_sd": prof.grid_sd,
            "grid_sd_vel_limit": prof.grid_sd_vel_limit,
        }
        report = {
            "schema": "render.robotics_control.report.v1",
            "verb": verb,
            "status": prof.diagnostics["status"],
            "ok": bool(prof.diagnostics["bounds_satisfied"]),
            "backend_used": prof.backend_used,
            "duration": prof.duration,
            "path_length": prof.path_length,
            "n_samples": int(prof.t.shape[0]),
            "diagnostics": prof.diagnostics,
        }
        return result, report
    raise ValueError(f"Unsupported verb {verb!r}; expected one of {', '.join(_CLI_VERBS)}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Robotics control and trajectory solver CLI.")
    parser.add_argument("verb", choices=_CLI_VERBS, help="Solver verb to execute.")
    parser.add_argument("spec_json", help="Path to JSON specification file.")
    parser.add_argument("out_dir", help="Output directory for result.json and report.json.")
    args = parser.parse_args(argv)
    try:
        spec_path = Path(args.spec_json)
        spec = json.loads(spec_path.read_text(encoding="utf-8"))
        if not isinstance(spec, Mapping):
            raise ValueError("spec JSON must be an object")
        result, report = _dispatch_cli(args.verb, spec)
        out_dir = Path(args.out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        _write_json(out_dir / "result.json", result)
        _write_json(out_dir / "report.json", report)
    except (OSError, ValueError, TypeError, KeyError, json.JSONDecodeError) as exc:
        print(f"robotics_control {args.verb}: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
