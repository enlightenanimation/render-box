"""``flow.lbm``: incompressible flow in 2D by the lattice Boltzmann method (D2Q9, BGK collision), NumPy on CPU, and a long 2D
run without jets in ``flow_kernel.py``: the same lattice compiled, on threads (2D to the same bits, 3D to rounding).

A channel of ``size`` [nx, ny] lattice cells: a uniform velocity inflow on the left (Zou and He), a zero-gradient
outflow on the right, no-slip walls on the top and bottom rows (full-way bounce-back), and obstacles drawn from
``params.domain``'s 2D shapes (``rect``, ``circle``, ``polygon``, in lattice cells, the same shapes ``mesh.volume``
reads). The viscosity comes from ``reynolds`` with the obstacle's height (the channel's when there is none) as the
length. Forces on the obstacles come from momentum exchange, less the resting pressure
(``_resting``); the drag and lift coefficients use that height.

Writes ``out/flow.npz`` (``ux``, ``uy``, ``rho``, ``solid``; lattice units), ``out/forces.json`` (the force history and
its last-quarter means), ``out/field.png`` (speed, with a scalar bar), ``out/vorticity.png``, with ``frames`` also
``out/frames/frame_0000.png``... (vorticity at equal intervals, one colour range, for ``ffmpeg.run``) and ``out/metrics.json``
(``studio.report.v1``): blockers finite and stable (``tau`` above 0.5); warnings mach (peak speed below 0.3 of the
lattice sound speed, where the method stays incompressible to about one per cent) and steady (the velocity field moves
less than ``tolerance`` relative over the last tenth of the steps; an unsteady wake fails it honestly).

Turbulence and the GPU, in 3D. ``params.turbulence`` ``"smagorinsky"`` adds the Smagorinsky large-eddy model (Hou et
al. 1996): each cell's relaxation time grows with the local strain read from the non-equilibrium stress, tau_eff =
(tau + sqrt(tau^2 + 18 sqrt(2) C^2 Q / rho)) / 2 with C = ``params.smagorinsky`` (default 0.17) and Q the norm of that
stress, so a body at flight or road Reynolds number (up to 10,000,000) runs stably on a lattice that does not resolve its
smallest eddies; there is no wall model, so friction drag on a smooth surface is not resolved (pressure drag behind
sharp edges is). ``params.device`` ``"gpu"`` runs the same lattice through CuPy on a CUDA device in single precision
(the GPU image's simulation set), up to 24,000,000 cells and 400,000,000,000 cell steps; without CuPy or a device the
call is refused GPU_UNAVAILABLE. Jets and policies run on the CPU. ``metrics.json`` names the device, the model and the
lattice updates a second.

Scripted and closed-loop control, in 2D and 3D. ``params.schedule`` is a timed inflow: flat pairs ``[step, speed, ...]``
read piecewise linear and held past its ends (a gust, a ramp, a pulsed inlet). ``params.domain``'s ``jets`` are blowing
or suction slots on a body (Rabault et al. 2019's synthetic jets): each a ``shape`` whose cells become solid and push
the fluid next to them by moving-wall bounce-back (Ladd 1994) with ``velocity`` [ux, uy(, uz)] (magnitude at most 0.2)
times a scale in [-1, 1], from its own ``schedule`` ``[[step, scale], ...]`` or a ``control`` law
``{"signal": "lift"|"drag", "gain": g, "integral": k, "target": t, "limit": l}``: e = coefficient - t from the body's
force each step, scale = clip(-g e - k sum(e), -l, l), so a controller acts inside the flow. The body's force counts
the momentum the jets carry away (the moving-wall form of momentum exchange). A jet whose control is ``"policy"``
takes its scale from ``params.policy``, a policy.py whose ``act(obs)`` returns one number in [-1, 1] for each such jet,
asked every ``params.act_every`` steps (default 10) with obs ``{"step", "drag", "lift", "scales"}`` (coefficients). The scales are written in the force history.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Mapping

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fem  # noqa: E402
import physics as P  # noqa: E402

rr = fem.rr
TOOL = "render-box lbm d2q9 v1"
CELLS_MAX = 2_000_000
WORK_MAX = 6_000_000_000
#: The GPU lattice (single precision, about 400 bytes a cell at the peak of a step): 24 GB on an L4.
GPU_CELLS_MAX = 24_000_000
GPU_WORK_MAX = 400_000_000_000
#: The interpreter that holds numba, when the command names one: a run without jets or curved walls of at least
#: ``KERNEL_WORK`` cell steps goes to ``flow_kernel.py``, on threads (2D to the same bits, 3D to rounding); numba's
#: compiling costs a small run more than it saves. The compiled 3D lattice takes more cells and steps than NumPy can.
KERNEL_PYTHON: list[str] = []
KERNEL_WORK = 20_000_000
KERNEL_THREADS, KERNEL_THREADS_3D = 8, 16
KERNEL_CELLS_MAX, KERNEL_WORK_MAX = 8_000_000, 100_000_000_000
RE_MAX, RE_MAX_LES = 100_000, 10_000_000
E = np.array([[0, 0], [1, 0], [0, 1], [-1, 0], [0, -1], [1, 1], [-1, 1], [-1, -1], [1, -1]])
W = np.array([4 / 9] + [1 / 9] * 4 + [1 / 36] * 4)
OPP = np.array([0, 3, 4, 1, 2, 7, 8, 5, 6])
CS = 1 / math.sqrt(3)
#: D3Q19, for a size of three numbers: rest, the six faces, the twelve edges.
E3 = np.array([[0, 0, 0], [1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1],
               [1, 1, 0], [-1, -1, 0], [1, -1, 0], [-1, 1, 0], [1, 0, 1], [-1, 0, -1], [1, 0, -1], [-1, 0, 1],
               [0, 1, 1], [0, -1, -1], [0, 1, -1], [0, -1, 1]])
W3 = np.array([1 / 3] + [1 / 18] * 6 + [1 / 36] * 12)
OPP3 = np.array([int(np.where((E3 == -e).all(axis=1))[0][0]) for e in E3])


#: The six independent products e_a e_b of each D3Q19 direction (xx, yy, zz, xy, xz, yz) and their weights in Pi:Pi.
_PAIRS = ((0, 0), (1, 1), (2, 2), (0, 1), (0, 2), (1, 2))
QM3 = np.array([[float(e[a] * e[b]) for e in E3] for a, b in _PAIRS])
QW3 = np.array([1.0, 1.0, 1.0, 2.0, 2.0, 2.0])
_CONST: dict[tuple[str, str], dict[str, Any]] = {}


def backend(device: str) -> tuple[Any, Any]:
    """The array module and float type: NumPy in double precision, or CuPy on the first CUDA device in single."""
    if device == "cpu":
        return np, np.float64
    try:
        import cupy as cp  # noqa: PLC0415 - only the GPU image's simulation set holds it

        if cp.cuda.runtime.getDeviceCount() < 1:
            raise RuntimeError("no CUDA device")
    except Exception as exc:  # noqa: BLE001 - any import or driver fault means no GPU here
        P.fail(f"params.device gpu needs CuPy and a CUDA device ({type(exc).__name__}: {str(exc)[:120]})",
               "GPU_UNAVAILABLE")
    return cp, cp.float32


def consts(xp: Any, dtype: Any) -> dict[str, Any]:
    """E3, W3, OPP3 and the stress products as arrays of ``xp``, made once a module and type."""
    key = (xp.__name__, np.dtype(dtype).name)
    if key not in _CONST:
        _CONST[key] = {"e": xp.asarray(E3, dtype=dtype), "w": xp.asarray(W3, dtype=dtype),
                       "opp": xp.asarray(OPP3), "qm": xp.asarray(QM3, dtype=dtype), "qw": xp.asarray(QW3, dtype=dtype)}
    return _CONST[key]


def host(a: Any) -> np.ndarray:
    """A NumPy copy of a CuPy array (NumPy arrays pass through)."""
    return a.get() if hasattr(a, "get") and not isinstance(a, np.ndarray) else np.asarray(a)


def les_tau(f: Any, feq: Any, rho: Any, tau: float, cs: float, c: Mapping[str, Any], xp: Any) -> Any:
    """Smagorinsky: the relaxation time of each cell from the norm Q of its non-equilibrium stress Pi (Hou et al. 1996)."""
    pi = xp.tensordot(c["qm"], f - feq, axes=(1, 0))
    q = xp.sqrt(xp.tensordot(c["qw"], pi * pi, axes=(0, 0)))
    return 0.5 * (tau + xp.sqrt(tau * tau + 18 * math.sqrt(2) * cs * cs * q / rho))


def code_digest() -> str:
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def equilibrium(rho: np.ndarray, ux: np.ndarray, uy: np.ndarray) -> np.ndarray:
    eu = E[:, 0, None, None] * ux + E[:, 1, None, None] * uy
    usq = ux * ux + uy * uy
    return W[:, None, None] * rho * (1 + 3 * eu + 4.5 * eu * eu - 1.5 * usq)


def obstacles(doc: Mapping[str, Any] | None, nx: int, ny: int) -> np.ndarray:
    solid = np.zeros((ny, nx), bool)
    if not doc:
        return solid
    shapes = doc.get("shapes", [])
    if not isinstance(shapes, list) or len(shapes) > 64:
        P.fail("params.domain lists at most 64 obstacle shapes")
    gx, gy = np.meshgrid(np.arange(nx) + 0.5, np.arange(ny) + 0.5)
    pts = np.stack([gx.ravel(), gy.ravel()], 1)
    for s in shapes:
        solid |= (fem.shape_sdf(s, 2)(pts) <= 0).reshape(ny, nx)
    return solid


def schedule_at(pairs: list[list[float]] | None, default: float):
    """Piecewise linear over steps, held past both ends; ``default`` without pairs."""
    if not pairs:
        return lambda step: default
    at, val = [float(a) for a, _ in pairs], [float(b) for _, b in pairs]
    return lambda step: float(np.interp(step, at, val))


def pairs_of(flat: Any, what: str, low: float, high: float) -> list[list[float]]:
    """``[step, value, ...]`` (or ``[[step, value], ...]``) checked: steps rise, values within [low, high]."""
    if flat and isinstance(flat[0], list):
        flat = [v for pair in flat for v in pair]
    if (not isinstance(flat, list) or not 2 <= len(flat) <= 128 or len(flat) % 2
            or not all(isinstance(v, (int, float)) and math.isfinite(v) for v in flat)):
        P.fail(f"{what} is flat pairs [step, value, ...]: 1 to 64 pairs of finite numbers")
    pairs = [[float(flat[i]), float(flat[i + 1])] for i in range(0, len(flat), 2)]
    if any(b[0] <= a[0] for a, b in zip(pairs, pairs[1:])) or pairs[0][0] < 0:
        P.fail(f"{what}: steps start at 0 or later and rise")
    if not all(low <= v <= high for _, v in pairs):
        P.fail(f"{what}: values are {low} to {high}")
    return pairs


class PolicyBank:
    """The policy jets' scales: act(obs) is asked every ``every`` steps and its answer held between."""

    def __init__(self, path: str | None, every: int, count: int, dim: int, coef_scale: float):
        self.act, self.every, self.count, self.dim, self.coef = None, every, count, dim, coef_scale
        self.scales, self.asked = [0.0] * count, -1
        if count:
            if not path:
                P.fail("a jet with control \"policy\" needs params.policy (a policy.py with act(obs))")
            import importlib.util  # noqa: PLC0415

            spec = importlib.util.spec_from_file_location("flow_policy", path)
            mod = importlib.util.module_from_spec(spec)
            try:
                spec.loader.exec_module(mod)
            except Exception as e:  # noqa: BLE001 - the user's own file
                P.fail(f"params.policy did not load: {type(e).__name__}: {str(e)[:200]}")
            if not callable(getattr(mod, "act", None)):
                P.fail("params.policy defines no act(obs)")
            self.act = mod.act

    def scale(self, k: int, step: int, force: np.ndarray) -> float:
        if self.asked < 0 or step - self.asked >= self.every:
            obs = {"step": step, "drag": float(force[0]) * self.coef,
                   "lift": float(force[1 if self.dim == 2 else 2]) * self.coef, "scales": list(self.scales)}
            try:
                got = self.act(obs)
            except Exception as e:  # noqa: BLE001 - the user's own code
                P.fail(f"policy act(obs) raised {type(e).__name__}: {str(e)[:200]} at step {step}")
            got = [got] if isinstance(got, (int, float)) else got
            if (not isinstance(got, (list, tuple, np.ndarray)) or len(got) != self.count
                    or not all(isinstance(v, (int, float, np.floating)) and math.isfinite(v) for v in got)):
                P.fail(f"policy act(obs) returns {self.count} finite numbers (one a policy jet) at step {step}")
            self.scales = [float(np.clip(v, -1, 1)) for v in got]
            self.asked = step
        return self.scales[k]


def jets_of(doc: Mapping[str, Any] | None, dim: int, pts: np.ndarray, shape: tuple[int, ...],
            coef_scale: float, policy: str | None = None, act_every: int = 10, cells_only: bool = False
            ) -> list[tuple[np.ndarray, np.ndarray, Any, dict]]:
    """``domain.jets`` as (cells, velocity, scale(step, force), record); their cells join the obstacles."""
    jets = (doc or {}).get("jets") or []
    if not isinstance(jets, list) or len(jets) > 8:
        P.fail("params.domain's jets list at most 8 jets")
    out = []
    learned = [k for k, j in enumerate(jets) if isinstance(j, dict) and j.get("control") == "policy"]
    # the first reading only takes the cells (the body's size sets the coefficients); the policy loads after it
    bank = None if cells_only else PolicyBank(policy, act_every, len(learned), dim, coef_scale)
    for k, j in enumerate(jets):
        vel = np.asarray(j.get("velocity", []), float) if isinstance(j, dict) else np.zeros(0)
        if vel.shape != (dim,) or not np.isfinite(vel).all() or float(np.linalg.norm(vel)) > 0.2:
            P.fail(f"jet {k}: velocity is {dim} numbers of magnitude at most 0.2 (lattice units)")
        cells = (fem.shape_sdf(j.get("shape"), dim)(pts) <= 0).reshape(shape)
        if not cells.any():
            P.fail(f"jet {k}: its shape covers no cell")
        ctl = j.get("control")
        if ctl is not None and j.get("schedule") is not None:
            P.fail(f"jet {k}: a schedule or a control law, not both")
        if ctl == "policy":
            slot = learned.index(k)
            scale = (lambda step, force, i=slot: bank.scale(i, step, force)) if bank else (lambda step, force: 0.0)
        elif ctl is not None:
            if not isinstance(ctl, dict):
                P.fail(f"jet {k}: control is \"policy\" or a law {{signal, gain, integral, target, limit}}")
            signal, gain, ki = ctl.get("signal"), ctl.get("gain", 0.0), ctl.get("integral", 0.0)
            target, limit = float(ctl.get("target", 0.0)), float(ctl.get("limit", 1.0))
            if (signal not in ("lift", "drag") or not all(isinstance(v, (int, float)) and math.isfinite(v)
                                                          for v in (gain, ki)) or not 0 < limit <= 1):
                P.fail(f"jet {k}: control is {{signal: lift or drag, gain, integral, target, limit in (0, 1]}}")
            axis = {"drag": 0, "lift": 1 if dim == 2 else 2}[signal]
            scale = _pi_law(axis, float(gain), float(ki), target, limit, coef_scale)
        else:
            scale = schedule_at(pairs_of(j["schedule"], f"jet {k}'s schedule", -1, 1), 0.0) \
                if j.get("schedule") is not None else (lambda step: 1.0)
            scale = (lambda step, force, fn=scale: fn(step))
        out.append((cells, vel, scale, {"control": ctl is not None}))
    return out


def _pi_law(axis: int, gain: float, ki: float, target: float, limit: float, coef_scale: float):
    """scale = clip(-gain e - integral sum(e), -limit, limit), e = coefficient - target, one step late; the sum is held
    inside the limit (no wind-up)."""
    held = [0.0]

    def scale(step: int, force: np.ndarray) -> float:
        err = float(force[axis]) * coef_scale - target
        if ki:
            held[0] = float(np.clip(held[0] - ki * err, -limit, limit))
        return float(np.clip(-gain * err + held[0], -limit, limit))
    return scale


POINTS_MAX, POINT_ROWS = 32, 2000


class Watch:
    """What a run gathers as it goes, beside its last instant: the time mean of the velocity and of the speed from step
    ``mean_from`` to the end with the speed's variation, and the velocity at named points (``domain.points``, cells) at
    most ``POINT_ROWS`` times. The velocities are those of the step itself, as the frames draw them."""

    def __init__(self, params: Mapping[str, Any], doc: Mapping[str, Any] | None, solid: np.ndarray, steps: int) -> None:
        self.since, dim = int(params.get("mean_from", 0)), solid.ndim
        if self.since and not 1 <= self.since <= steps:
            P.fail(f"params.mean_from is a step of the run, 1 to {steps}")
        listed = (doc or {}).get("points") or []
        if not isinstance(listed, list) or len(listed) > POINTS_MAX:
            P.fail(f"params.domain's points list at most {POINTS_MAX} {{name, at}}")
        self.names, cells = [], []
        for k, point in enumerate(listed):
            name, at = (point.get("name"), point.get("at")) if isinstance(point, dict) else (None, None)
            if (not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9_.-]{1,40}", name) or name in self.names
                    or not isinstance(at, list) or len(at) != dim
                    or not all(isinstance(v, (int, float)) and 0 <= v < n for v, n in zip(at, solid.shape[::-1]))):
                P.fail(f"params.domain's points[{k}] is {{name, at}}: a name of its own (letters, digits, _ . -) and "
                       f"{dim} cell coordinates inside params.size")
            cell = tuple(int(v) for v in at[::-1])
            if solid[cell]:
                P.fail(f"params.domain's point {name} lies in a wall or an obstacle")
            self.names.append(name)
            cells.append(cell)
        self.cells = np.array(cells, int).reshape(-1, dim)
        self.every = max(1, math.ceil(steps / POINT_ROWS)) if cells else 0
        self.steps, self.solid, self.sums, self.seen = steps, solid, None, []

    def scene(self) -> dict[str, Any]:
        return {"mean_from": self.since, "cells": self.cells, "point_every": self.every}

    def add(self, step: int, u: Any, xp: Any = np) -> None:
        """One step's velocity, components first."""
        if self.since and step >= self.since:
            fast = sum((v * v for v in u[1:]), u[0] * u[0])
            now = [*u, xp.sqrt(fast), fast]
            if self.sums is None:
                self.sums = [xp.zeros(v.shape, dtype=v.dtype) for v in now]
            for total, v in zip(self.sums, now):
                total += v
        if self.every and (step % self.every == 0 or step == self.steps):
            at = tuple(self.cells.T)
            self.seen.append([step, *np.stack([host(v[at]) for v in u], 1).ravel()])

    def fields(self) -> dict[str, np.ndarray]:
        """The mean velocity, the mean speed and its standard deviation (single precision, zero in walls), or nothing."""
        if not self.since:
            return {}
        count, dim = self.steps - self.since + 1, self.solid.ndim
        means = [np.where(self.solid, 0.0, host(v) / count) for v in self.sums]
        spread = np.sqrt(np.maximum(means[dim + 1] - means[dim] ** 2, 0.0))
        names = [*(f"mean_u{a}" for a in "xyz"[:dim]), "mean_speed", "speed_std"]
        return {k: v.astype(np.float32) for k, v in zip(names, [*means[:dim + 1], spread])}

    def report(self, fields: Mapping[str, np.ndarray]) -> dict[str, Any]:
        """The report's rows, and the points' speeds over time written to ``out/points.csv``."""
        out: dict[str, Any] = {}
        if fields:
            out["mean"] = {"from_step": self.since, "steps": self.steps - self.since + 1,
                           "peak_mean_speed": float(fields["mean_speed"].max()),
                           "peak_speed_std": float(fields["speed_std"].max())}
        if self.every:
            dim, rows = self.solid.ndim, np.array(self.seen, float)
            speeds = np.sqrt((rows[:, 1:].reshape(len(rows), -1, dim) ** 2).sum(axis=2))
            late = rows[:, 0] >= (self.since or 1)
            out["point_every"] = self.every
            out["points"] = [{"name": name, "cell": [int(v) for v in cell[::-1]], "samples": int(late.sum()),
                              "mean_speed": float(speeds[late, k].mean()), "speed_std": float(speeds[late, k].std()),
                              "peak_speed": float(speeds[late, k].max())}
                             for k, (name, cell) in enumerate(zip(self.names, self.cells))]
            (P.OUT / "points.csv").write_text("\n".join(
                [",".join(["step", *self.names]), *(f"{int(r[0])}," + ",".join(f"{v:.6g}" for v in s)
                                                    for r, s in zip(rows, speeds))]) + "\n")
        return out


def simulate(nx: int, ny: int, solid_obj: np.ndarray, inflow: float, tau: float, steps: int,
             record_every: int, frames: int = 0, inflow_at: Any = None, jets: list | tuple = (),
             watch: Watch | None = None) -> dict[str, Any]:
    inflow_at = inflow_at or (lambda step: inflow)
    walls = np.zeros((ny, nx), bool)
    walls[0, :] = walls[-1, :] = True
    solid = solid_obj | walls
    rho = np.ones((ny, nx))
    ux = np.where(solid, 0.0, inflow_at(0))
    uy = np.zeros((ny, nx))
    f = equilibrium(rho, ux, uy)
    # populations arriving at an obstacle cell from a fluid neighbour carry the momentum the body takes
    fluid = ~solid
    incoming = np.stack([solid_obj & np.roll(fluid, (E[i, 1], E[i, 0]), axis=(0, 1)) for i in range(9)])
    history, snap, mass, shots = [], None, [], []
    frame_every = max(1, steps // frames) if frames else 0
    tail = max(1, steps // 10)
    every_step = any(rec["control"] for *_, rec in jets)
    force = np.zeros(2)
    corr = _jet_share(jets, incoming, E, W)
    still = _resting(_link_counts(solid_obj, solid, E), E, W)
    scales: list[float] = []
    compiled = KERNEL_PYTHON and not jets and steps * nx * ny >= KERNEL_WORK
    if compiled:
        made, history, mass = _compiled(
            KERNEL_THREADS, still, f=f, solid=solid, body=solid_obj, tau=tau, inflows=np.array([inflow_at(s) for s in range(steps + 1)], float),
            steps=steps, record_every=record_every, frames=frames, tail=tail, watch=watch)
        f, shots, snap = made["f"], list(made["shots"]), tuple(made["snap"]) if len(made["snap"]) else None
    for step in range(1, 0 if compiled else steps + 1):
        inflow = inflow_at(step)
        # inflow: Zou and He velocity condition on the first column's fluid cells
        col = fluid[:, 0]
        fc = f[:, col, 0]
        r_in = (fc[0] + fc[2] + fc[4] + 2 * (fc[3] + fc[6] + fc[7])) / (1 - inflow)
        fc[1] = fc[3] + 2 / 3 * r_in * inflow
        fc[5] = fc[7] - 0.5 * (fc[2] - fc[4]) + r_in * inflow / 6
        fc[8] = fc[6] + 0.5 * (fc[2] - fc[4]) + r_in * inflow / 6
        f[:, col, 0] = fc
        # outflow: copy the populations that enter from beyond the last column
        f[[3, 6, 7], :, -1] = f[[3, 6, 7], :, -2]
        rho = f.sum(axis=0)
        ux = (f * E[:, 0, None, None]).sum(axis=0) / rho
        uy = (f * E[:, 1, None, None]).sum(axis=0) / rho
        if watch:
            watch.add(step, (ux, uy))
        post = f - (f - equilibrium(rho, ux, uy)) / tau
        post[:, solid] = f[OPP][:, solid]
        scales = _push(post, jets, step, force, E, W)
        f = np.stack([np.roll(post[i], (E[i, 1], E[i, 0]), axis=(0, 1)) for i in range(9)])
        record = step % record_every == 0 or step == steps
        if record or every_step:
            force = 2 * np.array([[(f[i][incoming[i]]).sum() * E[i, 0], (f[i][incoming[i]]).sum() * E[i, 1]]
                                  for i in range(9)]).sum(axis=0) + sum((s * c for s, c in zip(scales, corr)), 0.0) - still
        if record:
            history.append({"step": step, "fx": float(force[0]), "fy": float(force[1]),
                            **({"inflow": inflow} if inflow_at(0) != inflow or step == steps else {}),
                            **({"jets": scales} if jets else {})})
            mass.append(float(rho[fluid].sum()))
            _still_flowing(mass[-1], step)
        if frame_every and step % frame_every == 0 and len(shots) < frames:
            # vorticity of this step's field, float32 to keep a film of frames in memory
            shots.append((np.gradient(uy, axis=1) - np.gradient(ux, axis=0)).astype(np.float32))
        if step == steps - tail:
            snap = (ux.copy(), uy.copy())
    rho = f.sum(axis=0)
    ux = np.where(solid, 0.0, (f * E[:, 0, None, None]).sum(axis=0) / rho)
    uy = np.where(solid, 0.0, (f * E[:, 1, None, None]).sum(axis=0) / rho)
    change = float("inf")
    if snap is not None:
        a, b = np.where(solid, 0.0, snap[0]), np.where(solid, 0.0, snap[1])
        change = float(np.sqrt(((ux - a) ** 2 + (uy - b) ** 2).sum()) / max(np.sqrt((ux ** 2 + uy ** 2).sum()), 1e-300))
    return {"ux": ux, "uy": uy, "rho": rho, "solid": solid, "history": history, "change": change, "mass": mass,
            "frames": shots}


def _still_flowing(mass: float, step: int) -> None:
    """A lattice that blew up stays blown up: the run ends at the record that shows it, not at its last step."""
    if not math.isfinite(mass):
        P.fail(f"the flow blew up by step {step}: lower params.reynolds or params.inflow, or give the obstacle more "
               "cells (params.size with a larger obstacle)", "UNSTABLE")


def _compiled(threads: int, still: np.ndarray, watch: Watch | None = None, **scene: Any) -> tuple[dict[str, np.ndarray], list, list[float]]:
    """A lattice's steps by ``flow_kernel.py``: what it saved (the last state, the frames, the late snapshot), the
    history of forces and the mass at each record."""
    import sph_fluid as F  # noqa: PLC0415 - its count of the cores this process may use

    folder = Path(tempfile.mkdtemp(prefix="flow"))
    scene |= watch.scene() if watch else {"mean_from": 0, "cells": np.zeros((0, scene["solid"].ndim), int), "point_every": 0}
    try:
        np.savez(folder / "scene.npz", threads=min(threads, F.cores()), **scene)
        kernel = os.path.join(os.path.dirname(os.path.abspath(__file__)), "flow_kernel.py")
        done = subprocess.run([KERNEL_PYTHON[0], "-I", kernel, str(folder)], capture_output=True, text=True)
        if (folder / "refused.json").exists():
            _still_flowing(math.nan, json.loads((folder / "refused.json").read_text())["step"])
        if done.returncode or not (folder / "result.npz").exists():
            P.fail(f"the compiled lattice stopped (exit {done.returncode}): {done.stderr.strip()[-300:]}")
        with np.load(folder / "result.npz") as z:
            made = {k: z[k] for k in z.files}
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    if watch:
        watch.sums, watch.seen = list(made["sums"]), made["seen"].tolist()
    inflows, steps = scene["inflows"], scene["steps"]
    history = [{"step": int(step), **{k: float(v) for k, v in zip(("fx", "fy", "fz"), np.array(force) - still)},
                **({"inflow": float(inflows[int(step)])} if inflows[0] != inflows[int(step)] or step == steps else {})}
               for step, *force in made["history"]]
    return made, history, [float(m) for m in made["mass"]]


def _push(post: np.ndarray, jets: list | tuple, step: int, force: np.ndarray, e: np.ndarray,
          w: np.ndarray) -> list[float]:
    """Moving-wall bounce-back on each jet's cells: the reflected populations carry 6 w_i rho (e_i . u_wall)."""
    scales = []
    for cells, vel, scale, _ in jets:
        s = scale(step, force)
        scales.append(round(s, 6))
        if s:
            post[:, cells] += (6 * w * s * (e @ vel))[:, None]
    return scales


def _resting(counts: list[int], e: np.ndarray, w: np.ndarray) -> np.ndarray:
    """The force still fluid at density 1 puts on a body, from its fluid links per direction (each brings 2 w_i e_i).
    It is exactly 0 with fluid all round; a body on the floor has no links below, so its top would feel the whole
    resting pressure as a downward force. Every force is given without it. Counted in 36ths, whole numbers."""
    share = np.round(np.asarray(w) * 36).astype(int) * np.array(counts, int)
    return (share[:, None] * np.asarray(e).astype(int)).sum(axis=0) / 18


def _link_counts(body: np.ndarray, solid: np.ndarray, e: np.ndarray) -> list[int]:
    """The links from fluid into ``body`` per direction; ``e`` is (x, y[, z]), the arrays (z,) y, x."""
    axes = tuple(range(body.ndim))
    return [int((body & np.roll(~solid, tuple(int(c) for c in v[::-1]), axis=axes)).sum()) for v in e]


def _jet_share(jets: list | tuple, incoming: np.ndarray, e: np.ndarray, w: np.ndarray) -> list[np.ndarray]:
    """Per unit scale, the momentum a jet's reflected populations carry away across fluid links: the body feels
    sum_i -6 w_i (e_i . u_wall) e_i over its links (the moving-wall form of momentum exchange)."""
    out = []
    for cells, vel, *_ in jets:
        links = np.array([(incoming[i] & cells).sum() for i in range(len(w))], float)
        out.append(-6 * ((links * w * (e @ vel))[:, None] * e).sum(axis=0))
    return out


def equilibrium3(rho: Any, u: Any, xp: Any = np) -> Any:
    """D3Q19 equilibrium; ``u`` is (3, nz, ny, nx)."""
    c = consts(xp, u.dtype)
    eu = xp.tensordot(c["e"], u, axes=(1, 0))
    usq = (u * u).sum(axis=0)
    return c["w"][:, None, None, None] * rho * (1 + 3 * eu + 4.5 * eu * eu - 1.5 * usq)


def obstacles3(doc: Mapping[str, Any] | None, nx: int, ny: int, nz: int) -> np.ndarray:
    solid = np.zeros((nz, ny, nx), bool)
    if not doc:
        return solid
    shapes = doc.get("shapes", [])
    if not isinstance(shapes, list) or len(shapes) > 64:
        P.fail("params.domain lists at most 64 obstacle shapes")
    gz, gy, gx = np.meshgrid(np.arange(nz) + 0.5, np.arange(ny) + 0.5, np.arange(nx) + 0.5, indexing="ij")
    pts = np.stack([gx.ravel(), gy.ravel(), gz.ravel()], 1)
    for s in shapes:
        solid |= (fem.shape_sdf(s, 3)(pts) <= 0).reshape(nz, ny, nx)
    return solid


def wall_links(doc: Mapping[str, Any], solid_obj: np.ndarray, nx: int, ny: int, nz: int) -> list[tuple]:
    """Interpolated bounce-back (Bouzidi, Firdaouss and Lallemand 2001): for each direction i, the fluid cells x whose
    neighbour x + e_i is inside an obstacle, the wall's fraction q along that link (from the shapes' signed distance at
    the two cell centres) and whether x - e_i is solid too (that link falls back to half-way bounce-back)."""
    gz, gy, gx = np.meshgrid(np.arange(nz) + 0.5, np.arange(ny) + 0.5, np.arange(nx) + 0.5, indexing="ij")
    pts = np.stack([gx.ravel(), gy.ravel(), gz.ravel()], 1)
    sdf = np.min([fem.shape_sdf(s, 3)(pts) for s in doc.get("shapes", [])], axis=0).reshape(nz, ny, nx)
    fluid = ~solid_obj
    out = []
    for i in range(1, 19):
        sh = (int(E3[i, 2]), int(E3[i, 1]), int(E3[i, 0]))
        ahead = np.roll(solid_obj, tuple(-v for v in sh), axis=(0, 1, 2))
        mask = fluid & ahead
        mask[:, :, [0, -1]] = False
        if not mask.any():
            continue
        d_f, d_s = sdf[mask], np.roll(sdf, tuple(-v for v in sh), axis=(0, 1, 2))[mask]
        q = np.clip(d_f / np.maximum(d_f - d_s, 1e-12), 1e-3, 1.0)
        back = np.roll(solid_obj, sh, axis=(0, 1, 2))[mask]
        out.append((i, mask, q, back))
    return out


def _kernel3(cells: int, steps: int, jets: Any, device: str, links: Any) -> bool:
    """Whether a 3D run goes to the compiled lattice: a long one for its time, and any of more than ``CELLS_MAX`` cells for
    its memory (NumPy holds about seven copies of the populations in a step, some 8 GB at 8 million cells; it holds two)."""
    return (bool(KERNEL_PYTHON) and not jets and device == "cpu" and not links
            and (cells > CELLS_MAX or cells * steps >= KERNEL_WORK))


def _change3(xp: Any, solid: Any, snap: Any, u: Any) -> float:
    """How far the velocity moved since ``snap``; the end columns hold the boundary's populations after streaming, so
    the change is read inside them."""
    if snap is None:
        return float("inf")
    a, b = xp.where(solid, 0.0, snap)[..., 1:-1], u[..., 1:-1]
    return float(xp.sqrt(((b - a) ** 2).sum()) / max(float(xp.sqrt((b ** 2).sum())), 1e-300))


def simulate3(nx: int, ny: int, nz: int, solid_obj: np.ndarray, inflow: float, tau: float, steps: int,
              record_every: int, frames: int = 0, inflow_at: Any = None, jets: list | tuple = (),
              device: str = "cpu", smagorinsky: float = 0.0, links: list | None = None,
              watch: Watch | None = None) -> dict[str, Any]:
    """A duct: walls on the four long sides (y and z ends), a uniform inflow at x = 0 set to its equilibrium at the
    neighbouring density, an outflow held at density 1 with the velocity of the column before it, full-way bounce-back on obstacles; forces by momentum exchange.
    ``device`` gpu runs it in CuPy (single precision); ``smagorinsky`` above 0 is the large-eddy constant C."""
    xp, dtype = backend(device)
    c = consts(xp, dtype)
    e, w = c["e"], c["w"]
    walls = np.zeros((nz, ny, nx), bool)
    walls[:, [0, -1], :] = True
    walls[[0, -1], :, :] = True
    solid_np = solid_obj | walls
    still = _resting(_link_counts(solid_obj, solid_np, E3), E3, W3)
    if _kernel3(nx * ny * nz, steps, jets, device, links):
        at = inflow_at or (lambda step: inflow)
        start = time.monotonic()
        made, history, mass = _compiled(
            KERNEL_THREADS_3D, still, solid=solid_np, body=solid_obj, tau=tau, les=18 * math.sqrt(2) * smagorinsky * smagorinsky,
            inflows=np.array([at(s) for s in range(steps + 1)], float), steps=steps, record_every=record_every,
            frames=frames, tail=max(1, steps // 10), watch=watch, e=E3, w=W3, opp=OPP3, qm=QM3)
        u = np.where(solid_np, 0.0, made["u"])
        return {"ux": u[0], "uy": u[1], "uz": u[2], "rho": made["rho"], "solid": solid_np, "history": history,
                "change": _change3(np, solid_np, made["snap"] if made["snap"].size else None, u), "mass": mass,
                "frames": list(made["shots"]), "seconds": time.monotonic() - start}
    solid_obj = xp.asarray(solid_obj)
    solid = xp.asarray(solid_np)
    fluid = ~solid
    rho = xp.ones((nz, ny, nx), dtype=dtype)
    u = xp.zeros((3, nz, ny, nx), dtype=dtype)
    inflow_at = inflow_at or (lambda step: inflow)
    u[0] = xp.where(solid, 0.0, inflow_at(0)).astype(dtype)
    f = equilibrium3(rho, u, xp)
    shift = [(int(v[2]), int(v[1]), int(v[0])) for v in E3]
    incoming = xp.stack([solid_obj & xp.roll(fluid, shift[i], axis=(0, 1, 2)) for i in range(19)])
    inlet = fluid[:, :, 0]
    history, snap, mass, shots = [], None, [], []
    frame_every = max(1, steps // frames) if frames else 0
    tail = max(1, steps // 10)
    k = nz // 2
    every_step = any(rec["control"] for *_, rec in jets)
    force = np.zeros(3)
    corr = _jet_share(jets, incoming, E3, W3) if jets else []
    first = inflow_at(0)
    ones = xp.ones((1, nz, ny), dtype=dtype)
    # curved walls: per direction, the link mask, q, the fallback and the two Bouzidi weights (q < 1/2 and q >= 1/2)
    curved = [(i, int(OPP3[i]), xp.asarray(m), xp.asarray(q, dtype=dtype), xp.asarray(b)) for i, m, q, b in links or []]
    if curved:
        counts = {i: int(m.sum()) for i, _o, m, _q, _b in curved}
        still = _resting([counts.get(i, 0) for i in range(19)], E3, W3)
    start = time.monotonic()
    for step in range(1, steps + 1):
        inflow = inflow_at(step)
        # outflow: the equilibrium at density 1 and the velocity of the column before it (a pressure outlet)
        near = f[:, :, :, -2]
        u_near = xp.tensordot(e.T, near, axes=(1, 0)) / near.sum(axis=0)
        f[:, :, :, -1] = xp.where(fluid[None, :, :, -1], equilibrium3(ones, u_near[:, None], xp)[:, 0],
                                  f[:, :, :, -1])
        rho_next = f[:, :, :, 1].sum(axis=0)[inlet]
        f[:, inlet, 0] = w[:, None] * rho_next * (1 + 3 * (e[:, 0:1] * inflow) + 4.5 * (e[:, 0:1] * inflow) ** 2
                                                  - 1.5 * inflow * inflow)
        rho = f.sum(axis=0)
        u = xp.tensordot(e.T, f, axes=(1, 0)) / rho
        if watch:
            watch.add(step, u, xp)
        feq = equilibrium3(rho, u, xp)
        relax = les_tau(f, feq, rho, tau, smagorinsky, c, xp) if smagorinsky > 0 else tau
        post = f - (f - feq) / relax
        del feq
        post = xp.where(solid[None], f[c["opp"]], post)
        scales = _push(post, jets, step, force, E3, W3)
        f = xp.stack([xp.roll(post[i], shift[i], axis=(0, 1, 2)) for i in range(19)])
        record = step % record_every == 0 or step == steps
        link_sums = []
        for i, o, m, q, back in curved:
            a, b, cpost = post[i][m], f[i][m], post[o][m]
            val = xp.where(q < 0.5, 2 * q * a + (1 - 2 * q) * b, a / (2 * q) + (2 * q - 1) / (2 * q) * cpost)
            val = xp.where(back, a, val)
            f[o][m] = val
            if record or every_step:
                link_sums.append((i, (a.sum() + val.sum())))
        del post
        if record or every_step:
            if curved:
                force = sum((float(v) * E3[i] for i, v in link_sums), np.zeros(3)) - still
            else:
                sums = host(xp.stack([f[i][incoming[i]].sum() for i in range(19)])).astype(float)
                force = 2 * (sums[:, None] * E3).sum(axis=0) + sum((s * cc for s, cc in zip(scales, corr)), 0.0) - still
        if record:
            history.append({"step": step, "fx": float(force[0]), "fy": float(force[1]), "fz": float(force[2]),
                            **({"inflow": inflow} if first != inflow or step == steps else {}),
                            **({"jets": scales} if jets else {})})
            mass.append(float(rho[fluid].sum()))
            _still_flowing(mass[-1], step)
        if frame_every and step % frame_every == 0 and len(shots) < frames:
            shots.append(host(xp.gradient(u[1][k], axis=1) - xp.gradient(u[0][k], axis=0)).astype(np.float32))
        if step == steps - tail:
            snap = u.copy()
    rho = f.sum(axis=0)
    u = xp.where(solid, 0.0, xp.tensordot(e.T, f, axes=(1, 0)) / rho)
    change = _change3(xp, solid, snap, u)
    u, rho = host(u), host(rho)
    seconds = time.monotonic() - start
    return {"ux": u[0], "uy": u[1], "uz": u[2], "rho": rho, "solid": solid_np, "history": history, "change": change,
            "mass": mass, "frames": shots, "seconds": seconds}


def run(params: Mapping[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    size = params.get("size")
    if (not isinstance(size, list) or len(size) not in (2, 3)
            or not all(isinstance(v, (int, float)) and float(v).is_integer() and 8 <= v <= 4000 for v in size)):
        P.fail("params.size is [nx, ny] (2D) or [nx, ny, nz] (3D) lattice cells, whole numbers 8 to 4000")
    if len(size) == 3:
        return run3(params, [int(v) for v in size])
    if params.get("device", "cpu") != "cpu" or params.get("turbulence", "none") != "none":
        P.fail("params.device gpu and params.turbulence run in 3D: give size three numbers [nx, ny, nz]")
    nx, ny = int(size[0]), int(size[1])
    if nx * ny > CELLS_MAX:
        P.fail(f"params.size holds more than {CELLS_MAX:,} cells", "TOO_LARGE")
    steps = int(params.get("steps", 4000))
    if not 1 <= steps <= 400_000 or steps * nx * ny > WORK_MAX:
        P.fail(f"params.steps is 1 to 400000 and steps times cells at most {WORK_MAX:,}", "TOO_LARGE")
    inflow, pairs = _inflow(params)
    doc = json.loads(Path(params["domain"]).read_text()) if params.get("domain") else None
    solid_obj = obstacles(doc, nx, ny)
    gx, gy = np.meshgrid(np.arange(nx) + 0.5, np.arange(ny) + 0.5)
    jet_cells = [c for c, *_ in jets_of(doc, 2, np.stack([gx.ravel(), gy.ravel()], 1), (ny, nx), 1.0, cells_only=True)]
    for c in jet_cells:
        solid_obj |= c
    solid_obj[[0, -1], :] = False
    solid_obj[:, 0] = False
    rows = np.where(solid_obj.any(axis=1))[0]
    length = float(rows.max() - rows.min() + 1) if len(rows) else float(ny - 2)
    reynolds = float(params.get("reynolds", 100))
    if not 0 < reynolds <= RE_MAX:
        P.fail("params.reynolds is above 0 and at most 100000 (up to 10,000,000 in 3D with turbulence smagorinsky)")
    nu = inflow * length / reynolds
    tau = 3 * nu + 0.5
    if tau <= 0.5 + 1e-3:
        P.fail(f"tau {tau:.5f} is too close to 0.5 for a stable run: lower reynolds, raise inflow or use more cells",
               "UNSTABLE")
    record = max(1, steps // 200)
    frames = int(params.get("frames", 0))
    if not 0 <= frames <= 600 or frames * nx * ny > 50_000_000:
        P.fail("params.frames is 0 to 600, and frames times cells at most 50,000,000", "TOO_LARGE")
    dyn = 0.5 * inflow * inflow * length
    jets = jets_of(doc, 2, np.stack([gx.ravel(), gy.ravel()], 1), (ny, nx), 1 / dyn, *_policy(params))
    watch = Watch(params, doc, solid_obj | _rim((ny, nx)), steps)
    sim = simulate(nx, ny, solid_obj, inflow, tau, steps, record, frames, schedule_at(pairs, inflow), jets, watch)
    sim["watch"] = watch
    quarter = sim["history"][len(sim["history"]) * 3 // 4:]
    fx = float(np.mean([h["fx"] for h in quarter])) if quarter else 0.0
    fy = float(np.mean([h["fy"] for h in quarter])) if quarter else 0.0
    facts = {"size": [nx, ny], "steps": steps, "inflow": inflow, "reynolds": reynolds, "length": length, "tau": tau,
             **_control_facts(pairs, jets, sim),
             "viscosity": nu, "obstacle_cells": int(solid_obj.sum()), "fx": fx, "fy": fy,
             "drag_coefficient": fx / dyn if solid_obj.any() else None,
             "lift_coefficient": fy / dyn if solid_obj.any() else None,
             "peak_speed": float(np.sqrt(sim["ux"] ** 2 + sim["uy"] ** 2).max()), "change_last_tenth": sim["change"]}
    return sim, facts


def _rim(shape: tuple[int, ...]) -> np.ndarray:
    """The channel's or the duct's own no-slip cells: every end but those along x."""
    walls = np.zeros(shape, bool)
    for axis in range(len(shape) - 1):
        np.moveaxis(walls, axis, 0)[[0, -1]] = True
    return walls


def _inflow(params: Mapping[str, Any]) -> tuple[float, list[list[float]] | None]:
    """The reference inflow (viscosity, coefficients) and the timed schedule, if any; the reference defaults to the
    schedule's peak."""
    pairs = pairs_of(params["schedule"], "params.schedule", 0, 0.2) if params.get("schedule") is not None else None
    inflow = float(params.get("inflow", max(v for _, v in pairs) if pairs else 0.05))
    if not 0 < inflow <= 0.2:
        P.fail("params.inflow is the inflow speed in lattice units, above 0 and at most 0.2")
    return inflow, pairs


def _policy(params: Mapping[str, Any]) -> tuple[str | None, int]:
    every = int(params.get("act_every", 10))
    if not 1 <= every <= 10_000:
        P.fail("params.act_every is 1 to 10000 steps")
    return params.get("policy"), every


def _control_facts(pairs: Any, jets: list, sim: Mapping[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    if pairs:
        out["schedule"] = pairs
    if jets:
        last = sim["history"][-1].get("jets", []) if sim["history"] else []
        out["jets"] = [{"cells": int(c.sum()), "velocity": v.tolist(), "control": rec["control"],
                        "scale_last": last[k] if k < len(last) else None} for k, (c, v, _, rec) in enumerate(jets)]
    return out


def _common(params: Mapping[str, Any], cells: int, work_max: int = WORK_MAX,
            re_max: float = RE_MAX) -> tuple[int, float, float, int]:
    steps = int(params.get("steps", 4000))
    if not 1 <= steps <= 400_000 or steps * cells > work_max:
        P.fail(f"params.steps is 1 to 400000 and steps times cells at most {work_max:,}", "TOO_LARGE")
    inflow, _ = _inflow(params)
    reynolds = float(params.get("reynolds", 100))
    if not 0 < reynolds <= re_max:
        P.fail(f"params.reynolds is above 0 and at most {re_max:,.0f}"
               + ("" if re_max > RE_MAX else " (up to 10,000,000 with turbulence smagorinsky)"))
    frames = int(params.get("frames", 0))
    if not 0 <= frames <= 600 or frames * cells > 50_000_000:
        P.fail("params.frames is 0 to 600, and frames times cells at most 50,000,000", "TOO_LARGE")
    return steps, inflow, reynolds, frames


def run3(params: Mapping[str, Any], size: list[int]) -> tuple[dict[str, Any], dict[str, Any]]:
    """The 3D duct: the same parameters, D3Q19; the reference length is the obstacles' height (z) or the duct's."""
    nx, ny, nz = size
    device = str(params.get("device", "cpu"))
    turbulence = str(params.get("turbulence", "none"))
    if device not in ("cpu", "gpu"):
        P.fail("params.device is cpu or gpu")
    if turbulence not in ("none", "smagorinsky"):
        P.fail("params.turbulence is none or smagorinsky")
    cs = float(params.get("smagorinsky", 0.17)) if turbulence == "smagorinsky" else 0.0
    if turbulence == "smagorinsky" and not 0.05 <= cs <= 0.3:
        P.fail("params.smagorinsky is the model constant, 0.05 to 0.3")
    gpu = device == "gpu"
    doc = json.loads(Path(params["domain"]).read_text()) if params.get("domain") else None
    compiled = bool(KERNEL_PYTHON) and not (doc or {}).get("jets") and params.get("walls") != "curved"
    cells_max, work_max = ((GPU_CELLS_MAX, GPU_WORK_MAX) if gpu else (KERNEL_CELLS_MAX, KERNEL_WORK_MAX) if compiled
                           else (CELLS_MAX, WORK_MAX))
    if nx * ny * nz > cells_max:
        P.fail(f"params.size holds more than {cells_max:,} cells" + ("" if gpu else " (24,000,000 with device gpu)"),
               "TOO_LARGE")
    steps, inflow, reynolds, frames = _common(params, nx * ny * nz, work_max, RE_MAX_LES if cs else RE_MAX)
    _, pairs = _inflow(params)
    solid_obj = obstacles3(doc, nx, ny, nz)
    gz, gy, gx = np.meshgrid(np.arange(nz) + 0.5, np.arange(ny) + 0.5, np.arange(nx) + 0.5, indexing="ij")
    pts = np.stack([gx.ravel(), gy.ravel(), gz.ravel()], 1)
    for c, *_ in jets_of(doc, 3, pts, (nz, ny, nx), 1.0, cells_only=True):
        solid_obj |= c
    solid_obj[:, [0, -1], :] = False
    solid_obj[[0, -1], :, :] = False
    solid_obj[:, :, 0] = False
    layers = np.where(solid_obj.any(axis=(1, 2)))[0]
    length = float(layers.max() - layers.min() + 1) if len(layers) else float(nz - 2)
    nu = inflow * length / reynolds
    tau = 3 * nu + 0.5
    # the large-eddy model adds viscosity where the flow shears, so tau itself may sit closer to 0.5
    if tau <= 0.5 + (1e-7 if cs else 1e-3):
        P.fail(f"tau {tau:.8f} is too close to 0.5 for a stable run: lower reynolds, raise inflow, use more cells"
               + ("" if cs else " or turbulence smagorinsky"), "UNSTABLE")
    area = float(solid_obj.any(axis=2).sum())
    dyn = 0.5 * inflow * inflow * area
    jets = jets_of(doc, 3, pts, (nz, ny, nx), 1 / max(dyn, 1e-300), *_policy(params))
    if gpu and jets:
        P.fail("jets and policies run on the CPU: drop params.device gpu")
    walls = str(params.get("walls", "staircase"))
    if walls not in ("staircase", "curved"):
        P.fail("params.walls is staircase or curved")
    if walls == "curved" and (jets or not doc or not doc.get("shapes")):
        P.fail("params.walls curved needs obstacle shapes in params.domain and no jets")
    links = wall_links(doc, solid_obj, nx, ny, nz) if walls == "curved" else None
    watch = Watch(params, doc, solid_obj | _rim((nz, ny, nx)), steps)
    sim = simulate3(nx, ny, nz, solid_obj, inflow, tau, steps, max(1, steps // 200), frames,
                    schedule_at(pairs, inflow), jets, device, cs, links, watch)
    sim["watch"] = watch
    quarter = sim["history"][len(sim["history"]) * 3 // 4:]
    mean = {k: float(np.mean([h[k] for h in quarter])) if quarter else 0.0 for k in ("fx", "fy", "fz")}
    speed = np.sqrt(sim["ux"] ** 2 + sim["uy"] ** 2 + sim["uz"] ** 2)
    facts = {"size": [nx, ny, nz], "steps": steps, "inflow": inflow, "reynolds": reynolds, "length": length,
             "tau": tau, **_control_facts(pairs, jets, sim), "viscosity": nu, "obstacle_cells": int(solid_obj.sum()), "frontal_area": area, **mean,
             "drag_coefficient": mean["fx"] / dyn if solid_obj.any() else None,
             "lift_coefficient": mean["fz"] / dyn if solid_obj.any() else None,
             "side_coefficient": mean["fy"] / dyn if solid_obj.any() else None,
             "peak_speed": float(speed.max()), "change_last_tenth": sim["change"], "device": device,
             "turbulence": turbulence, **({"smagorinsky": cs} if cs else {}), "walls": walls,
             "seconds": round(sim["seconds"], 3),
             "lattice_updates_per_second": round(nx * ny * nz * steps / max(sim["seconds"], 1e-9))}
    return sim, facts


def report(sim: Mapping[str, Any], facts: Mapping[str, Any], tolerance: float, inputs: Mapping[str, str]) -> dict[str, Any]:
    finite = all(bool(np.isfinite(sim[k]).all()) for k in ("ux", "uy", "uz") if k in sim)
    mach = facts["peak_speed"] / CS if finite else float("inf")
    checks = [rr.check("finite", "blocker", "pass" if finite else "fail", finite, True, tool=TOOL),
              rr.check("stable", "blocker", "pass" if facts["tau"] > 0.5 else "fail", round(facts["tau"], 6), 0.5,
                       tool=TOOL),
              rr.check("mach", "warning", "pass" if mach < 0.3 else "fail", round(mach, 4), 0.3, tool=TOOL),
              rr.check("steady", "warning", "pass" if sim["change"] <= tolerance else "fail",
                       float(f"{sim['change']:.4g}") if math.isfinite(sim["change"]) else None, tolerance, tool=TOOL)]
    out = rr.metrics_doc("flow.lbm", inputs=inputs, thresholds={"tolerance": tolerance, "mach": 0.3},
                         checks=checks, code_digest=code_digest(),
                         quality={"mach": max(0.0, 1 - mach / 0.3) if math.isfinite(mach) else 0.0},
                         extra={"flow": dict(facts)})
    problems = rr.metrics_problems(out)
    if problems:
        raise P.PhysicsFailure(f"the report breaks its rules: {problems[0]}")
    return out


def verb_flow(spec: Mapping[str, Any]) -> dict[str, Any]:
    params = spec["params"]
    tolerance = float(params.get("tolerance", 0.001))
    sim, facts = run(params)
    inputs = {}
    if params.get("domain"):
        path = Path(params["domain"])
        inputs[path.name] = P._sha(path)
    P.OUT.mkdir(exist_ok=True)
    fields = sim["watch"].fields()
    out = report(sim, {**facts, **sim["watch"].report(fields)}, tolerance, inputs)
    np.savez_compressed(P.OUT / "flow.npz", **{k: sim[k] for k in ("ux", "uy", "uz", "rho", "solid") if k in sim}, **fields)
    (P.OUT / "forces.json").write_text(json.dumps({"history": sim["history"], "mean_last_quarter":
                                                   {k: facts[k] for k in ("fx", "fy", "fz") if k in facts},
                                                   "drag_coefficient": facts["drag_coefficient"],
                                                   "lift_coefficient": facts["lift_coefficient"]}, indent=1) + "\n")
    # a 3D run is drawn on its middle z plane
    plane = {k: (sim[k][sim[k].shape[0] // 2] if sim["solid"].ndim == 3 else sim[k]) for k in ("ux", "uy", "solid")}
    speed = np.where(plane["solid"], np.nan, np.sqrt(plane["ux"] ** 2 + plane["uy"] ** 2))[::-1]
    fem.field_png(P.OUT / "field.png", speed, "speed (lattice units)")
    vort = np.gradient(plane["uy"], axis=1) - np.gradient(plane["ux"], axis=0)
    fem.field_png(P.OUT / "vorticity.png", np.where(plane["solid"], np.nan, vort)[::-1], "vorticity (1/step)")
    if sim["frames"]:
        # one colour range for every frame: the 99th percentile of the last frame's magnitude, symmetric about zero
        last = np.abs(sim["frames"][-1][~plane["solid"]])
        top = float(np.percentile(last, 99)) if last.size else 1.0
        (P.OUT / "frames").mkdir(exist_ok=True)
        for k, frame in enumerate(sim["frames"]):
            fem.field_png(P.OUT / "frames" / f"frame_{k:04d}.png", np.where(plane["solid"], np.nan, frame)[::-1],
                          f"vorticity, step {(k + 1) * max(1, facts['steps'] // len(sim['frames']))}", (-top, top))
        out["flow"]["frames"] = len(sim["frames"])
    (P.OUT / "metrics.json").write_text(json.dumps(out, sort_keys=True, indent=1) + "\n")
    return out


def main(argv: list[str]) -> int:
    if len(argv) not in (2, 3) or argv[0] != "flow":
        print("usage: lbm.py flow <spec json> [<python with numba>]", file=sys.stderr)
        return 2
    KERNEL_PYTHON[:] = argv[2:]
    spec = json.loads(argv[1])
    return P.run_verb(lambda: verb_flow(spec))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
