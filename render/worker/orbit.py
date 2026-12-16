"""``orbit.run``: rows of a many-body gravity system (planets, moons, spacecraft, star clusters) stepped by a
symplectic leapfrog, with scheduled impulsive burns.

    python orbit.py run <spec json>

The LLM writes ``orbit.json`` (``render.orbit.v1``)::

    {"schema": "render.orbit.v1", "G": 6.674e-11, "softening": 0.0,
     "bodies": [{"id": "earth", "mass": 5.972e24, "pos": [0, 0, 0], "vel": [0, 0, 0], "radius": 6.371e6},
                {"id": "sat", "mass": 500, "pos": [7.0e6, 0, 0], "vel": [0, 7546, 0], "radius": 2}],
     "burns": [{"body": "sat", "t": 3000, "dv": [0, 100, 0]}]}

SI units unless ``G`` says otherwise (``G`` 1 gives the dimensionless units of a toy or a cluster study). Every step is
kick-drift-kick (velocity Verlet: time-reversible and symplectic, so the energy error stays bounded over many orbits
rather than growing), with direct pairwise forces in NumPy (``softening`` adds a Plummer length so a close pass in a
cluster does not blow up). A burn adds its ``dv`` (m/s) to its body's velocity at the first step boundary at or after
``t``: impulsive, the textbook form of a manoeuvre plan.

Rows differ by ``seed`` (``seed + row``) only when ``jitter`` > 0: each body's velocity is scaled by ``1 + jitter * N(0,
1)`` (row 0 is always the file's own values), the Monte Carlo of an injection error or a cluster's initial draw.

Outputs: ``out/rows.npz`` (``row_id``, ``t``, ``positions`` [row, sample, body, xyz] float64, ``velocities``, ``ids``,
``mass``), ``out/measures.json`` (per row ``energy_drift_rel`` (largest |E - E0| / |E0|), ``momentum_drift_rel``
(angular momentum, the same way), ``min_separation_m`` and the pair, ``collisions`` (pairs closer than the sum of their
radii at any sample; the run does not merge them), ``escaped`` (bodies whose two-body energy relative to the barycentre
of the rest is positive at the end), ``periods_s`` (each body's period about the most massive body, from its osculating
elements at the end; null when unbound), ``diverged``), ``out/report.json`` (``state_hash``, ``output_hash``) and for
``export_row`` ``out/cache/tracks.json`` (``render.tracks.v1``: each body's position a sample, scaled by
``export_scale`` so a solar system fits a scene) for previs and matte to place a body along each track.
"""
from __future__ import annotations

import json
import math
import os
import sys
import time
from pathlib import Path
from typing import Any, Mapping

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import physics as P  # noqa: E402
import sim_cache as SC  # noqa: E402

SCHEMA = "render.orbit.v1"
G_SI = 6.674e-11
BODIES_MAX = 2_000
ROWS_MAX = 64
STEPS_MAX = 1_000_000
BURNS_MAX = 1_000
#: Pair steps a call (rows x bodies^2 x steps).
WORK_MAX = 4_000_000_000


def _vec(v: Any, field: str) -> list[float]:
    if not (isinstance(v, list) and len(v) == 3 and all(isinstance(x, (int, float)) and not isinstance(x, bool)
                                                        and math.isfinite(x) for x in v)):
        P.fail(f"{field} is [x, y, z], three finite numbers")
    return [float(x) for x in v]


def read_orbit(path: str) -> dict[str, Any]:
    """``orbit.json`` checked, every failure naming its field."""
    try:
        doc = json.loads(Path(path).read_text())
    except (OSError, ValueError) as e:
        P.fail(f"orbit is not JSON: {str(e)[:200]}")
    if not isinstance(doc, dict) or doc.get("schema") != SCHEMA:
        P.fail(f"orbit.json is a {SCHEMA} document")
    g = doc.get("G", G_SI)
    soft = doc.get("softening", 0.0)
    if not isinstance(g, (int, float)) or isinstance(g, bool) or not g > 0:
        P.fail("G is a positive number")
    if not isinstance(soft, (int, float)) or isinstance(soft, bool) or soft < 0:
        P.fail("softening is a length of 0 or more")
    bodies = doc.get("bodies")
    if not isinstance(bodies, list) or not 2 <= len(bodies) <= BODIES_MAX:
        P.fail(f"bodies lists 2 to {BODIES_MAX:,} bodies")
    ids, mass, pos, vel, radius = [], [], [], [], []
    for i, b in enumerate(bodies):
        if not isinstance(b, dict):
            P.fail(f"bodies[{i}] is an object")
        bid = b.get("id", f"b{i}")
        if not isinstance(bid, str) or not bid or bid in ids:
            P.fail(f"bodies[{i}].id is a unique name")
        m = b.get("mass")
        if not isinstance(m, (int, float)) or isinstance(m, bool) or not m >= 0 or not math.isfinite(m):
            P.fail(f"bodies[{i}].mass is a number of 0 or more (0: a test particle)")
        r = b.get("radius", 0.0)
        if not isinstance(r, (int, float)) or isinstance(r, bool) or r < 0:
            P.fail(f"bodies[{i}].radius is a length of 0 or more")
        ids.append(bid)
        mass.append(float(m))
        radius.append(float(r))
        pos.append(_vec(b.get("pos"), f"bodies[{i}].pos"))
        vel.append(_vec(b.get("vel", [0, 0, 0]), f"bodies[{i}].vel"))
    if sum(mass) <= 0:
        P.fail("bodies carry some mass: at least one mass is above 0")
    burns = doc.get("burns", [])
    if not isinstance(burns, list) or len(burns) > BURNS_MAX:
        P.fail(f"burns lists at most {BURNS_MAX:,} burns")
    plan = []
    for i, burn in enumerate(burns):
        if not isinstance(burn, dict) or burn.get("body") not in ids:
            P.fail(f"burns[{i}].body names one of the bodies")
        t = burn.get("t")
        if not isinstance(t, (int, float)) or isinstance(t, bool) or t < 0:
            P.fail(f"burns[{i}].t is a time of 0 or more")
        plan.append((float(t), ids.index(burn["body"]), _vec(burn.get("dv"), f"burns[{i}].dv")))
    plan.sort(key=lambda x: (x[0], x[1]))
    return {"G": float(g), "softening": float(soft), "ids": ids, "mass": np.asarray(mass),
            "pos": np.asarray(pos), "vel": np.asarray(vel), "radius": np.asarray(radius), "burns": plan}


def accel(pos: np.ndarray, mass: np.ndarray, g: float, soft: float) -> np.ndarray:
    d = pos[None, :, :] - pos[:, None, :]
    r2 = np.einsum("ijk,ijk->ij", d, d) + soft * soft
    np.fill_diagonal(r2, np.inf)
    inv3 = r2 ** -1.5
    return g * np.einsum("ij,ijk->ik", inv3 * mass[None, :], d)


def energy_momentum(pos: np.ndarray, vel: np.ndarray, mass: np.ndarray, g: float, soft: float) -> tuple[float, float]:
    kinetic = 0.5 * float(np.sum(mass * np.einsum("ij,ij->i", vel, vel)))
    d = pos[None, :, :] - pos[:, None, :]
    r = np.sqrt(np.einsum("ijk,ijk->ij", d, d) + soft * soft)
    iu = np.triu_indices(len(mass), 1)
    potential = -g * float(np.sum(mass[iu[0]] * mass[iu[1]] / r[iu]))
    lvec = np.sum(mass[:, None] * np.cross(pos, vel), axis=0)
    return kinetic + potential, float(np.linalg.norm(lvec))


def run_row(sys_: Mapping[str, Any], vel0: np.ndarray, dt: float, steps: int, stride: int) -> dict[str, np.ndarray]:
    g, soft, mass = sys_["G"], sys_["softening"], sys_["mass"]
    pos, vel = sys_["pos"].copy(), vel0.copy()
    burns = list(sys_["burns"])
    nsample = steps // stride + 1
    ps = np.empty((nsample, len(mass), 3))
    vs = np.empty_like(ps)
    ps[0], vs[0] = pos, vel
    a = accel(pos, mass, g, soft)
    for k in range(steps):
        t = k * dt
        while burns and burns[0][0] <= t + 1e-12 * max(1.0, t):
            _, body, dv = burns.pop(0)
            vel[body] += dv
        vel += 0.5 * dt * a
        pos += dt * vel
        a = accel(pos, mass, g, soft)
        vel += 0.5 * dt * a
        if (k + 1) % stride == 0:
            ps[(k + 1) // stride], vs[(k + 1) // stride] = pos, vel
    return {"pos": ps, "vel": vs}


def period(r: np.ndarray, v: np.ndarray, mu: float) -> float | None:
    """The osculating period of a body at ``r``, ``v`` relative to a primary of gravitational parameter ``mu``."""
    energy = 0.5 * float(v @ v) - mu / float(np.linalg.norm(r))
    if energy >= 0 or mu <= 0:
        return None
    a = -mu / (2 * energy)
    return 2 * math.pi * math.sqrt(a ** 3 / mu)


def measure_row(run: Mapping[str, np.ndarray], sys_: Mapping[str, Any]) -> dict[str, Any]:
    g, soft, mass, radius, ids = sys_["G"], sys_["softening"], sys_["mass"], sys_["radius"], sys_["ids"]
    ps, vs = run["pos"], run["vel"]
    diverged = not (np.all(np.isfinite(ps)) and np.all(np.isfinite(vs)))
    out: dict[str, Any] = {"diverged": bool(diverged)}
    if diverged:
        return {**out, "energy_drift_rel": None, "momentum_drift_rel": None, "min_separation_m": None,
                "closest_pair": None, "collisions": None, "escaped": None, "periods_s": None}
    em = [energy_momentum(ps[s], vs[s], mass, g, soft) for s in range(len(ps))]
    e0, l0 = em[0]
    out["energy_drift_rel"] = P._f(max(abs(e - e0) for e, _ in em) / max(abs(e0), 1e-300))
    out["momentum_drift_rel"] = P._f(max(abs(m - l0) for _, m in em) / l0) if l0 > 0 else None
    n = len(mass)
    iu = np.triu_indices(n, 1)
    d = ps[:, iu[0]] - ps[:, iu[1]]
    sep = np.sqrt(np.einsum("spk,spk->sp", d, d))
    k = int(np.argmin(sep.min(axis=0)))
    out["min_separation_m"] = P._f(float(sep.min()))
    out["closest_pair"] = [ids[int(iu[0][k])], ids[int(iu[1][k])]]
    touching = (sep < (radius[iu[0]] + radius[iu[1]])[None, :]).any(axis=0)
    out["collisions"] = [[ids[int(iu[0][p])], ids[int(iu[1][p])]] for p in np.flatnonzero(touching)][:100]
    escaped, periods = [], {}
    pos, vel = ps[-1], vs[-1]
    primary = int(np.argmax(mass))
    for b in range(n):
        rest = np.arange(n) != b
        mr = float(mass[rest].sum())
        if mr <= 0:
            continue
        cr = (mass[rest, None] * pos[rest]).sum(0) / mr
        cv = (mass[rest, None] * vel[rest]).sum(0) / mr
        if 0.5 * float((vel[b] - cv) @ (vel[b] - cv)) - g * (mr + mass[b]) / float(np.linalg.norm(pos[b] - cr)) > 0:
            escaped.append(ids[b])
        if b != primary:
            p = period(pos[b] - pos[primary], vel[b] - vel[primary], g * (mass[primary] + mass[b]))
            periods[ids[b]] = P._f(p) if p is not None else None
    out["escaped"] = escaped
    out["periods_s"] = periods
    return out


def simulate(spec: Mapping[str, Any]) -> dict[str, Any]:
    started = time.perf_counter()
    params = spec["params"]
    sys_ = read_orbit(params["orbit"])
    dt = float(params["dt"])
    steps = int(params["steps"])
    stride = int(params.get("stride", max(1, steps // 200)))
    count = int(params.get("count", 1))
    jitter = float(params.get("jitter", 0.0))
    if not 1 <= steps <= STEPS_MAX or not 1 <= stride <= steps or not 1 <= count <= ROWS_MAX or not dt > 0:
        P.fail(f"params.steps is 1 to {STEPS_MAX:,}, stride 1 to steps, count 1 to {ROWS_MAX} and dt above 0")
    if not 0 <= jitter <= 1:
        P.fail("params.jitter is 0 to 1 (a fraction of each velocity)")
    if count > 1 and jitter == 0:
        P.fail("params.count above 1 needs params.jitter above 0: rows without jitter are the same run")
    n = len(sys_["ids"])
    if count * n * n * steps > WORK_MAX:
        P.fail(f"{count} rows of {n:,} bodies for {steps:,} steps is past {WORK_MAX:,} pair steps a call: split the "
               "rows over calls started together")
    base = int(params.get("seed", 0))
    ids = [f"r{i}" for i in range(count)]
    runs = []
    for i in range(count):
        vel0 = sys_["vel"].copy()
        if i > 0:
            vel0 *= 1 + jitter * np.random.default_rng(base + i).standard_normal((n, 1))
        runs.append(run_row(sys_, vel0, dt, steps, stride))
    nsample = steps // stride + 1
    t = np.arange(nsample, dtype=np.float64) * stride * dt
    measured = [measure_row(r, sys_) for r in runs]
    arrays = {"row_id": np.asarray(ids), "t": t, "ids": np.asarray(sys_["ids"]), "mass": sys_["mass"],
              "positions": np.stack([r["pos"] for r in runs]), "velocities": np.stack([r["vel"] for r in runs]),
              "diverged": np.asarray([m["diverged"] for m in measured])}
    doc = P.measures_bytes(["orbit"], ids, measured)
    P.OUT.mkdir(exist_ok=True)
    P.write_trace(arrays, P.OUT / "rows.npz")
    (P.OUT / "measures.json").write_bytes(doc)
    exported = None
    row = params.get("export_row")
    if row is not None:
        if not isinstance(row, int) or isinstance(row, bool) or not 0 <= row < count:
            P.fail(f"params.export_row is a row index from 0 to {count - 1}")
        scale = float(params.get("export_scale", 1.0))
        tracks = {bid: {"pos": runs[row]["pos"][:, b] * scale, "radius": float(sys_["radius"][b]) * scale}
                  for b, bid in enumerate(sys_["ids"])}
        folder = P.OUT / "cache"
        folder.mkdir(exist_ok=True)
        SC.write_tracks(folder / "tracks.json", SC.tracks_doc(1.0 / (stride * dt), tracks))
        exported = {"row": row, "id": ids[row], "scale": scale,
                    "files": [{"path": "out/cache/tracks.json", "sha256": P._sha(folder / "tracks.json")}]}
    output = P.arrays_hash(arrays)
    output.update(doc)
    report = {"op": "orbit.run", "engine": "numpy direct-sum leapfrog (kick-drift-kick)",
              "versions": {"numpy": np.__version__}, "units": {"length": "m", "time": "s", "mass": "kg"},
              "G": sys_["G"], "bodies": n, "burns": len(sys_["burns"]), "rows": count, "steps": steps,
              "stride": stride, "samples": nsample, "dt": dt, "export": exported,
              "energy_drift_rel": [m["energy_drift_rel"] for m in measured],
              "determinism": "NumPy on one thread: the same file and seed repeat to the bit",
              "s_call": round(time.perf_counter() - started, 4),
              "state_hash": P.state_hash(arrays["positions"][:, -1], arrays["velocities"][:, -1]),
              "output_hash": output.hexdigest()}
    (P.OUT / "report.json").write_text(json.dumps(report, sort_keys=True, indent=1, default=str))
    return report


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] != "simulate":
        print("usage: orbit.py simulate <spec json>", file=sys.stderr)
        return 2
    spec = json.loads(argv[1])
    return P.run_verb(lambda: simulate(spec))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
