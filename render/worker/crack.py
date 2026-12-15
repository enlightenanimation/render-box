"""``fracture.crack``: a plate that cracks where the physics says, not where a cut was drawn (NumPy, CPU).

    python crack.py simulate <spec json>

A bond-based peridynamic solid in plane stress (Silling 2000; the 2D constants of Ha and Bobaru 2010): the plate is
a square lattice of material points ``dx`` apart, each bonded to every point within the horizon ``delta = m * dx``
(``m`` 3). A bond pulls with ``c * s`` per unit volume squared, ``s`` its stretch and ``c = 9 E / (pi t delta^3)``;
it breaks for good once ``s`` passes ``s0 = sqrt(4 pi G_c / (9 E delta))``, so the material's toughness ``G_c``
(J/m^2), not a drawn path, decides where and how far a crack goes, and a crack branches, curves around a hole or
stops by itself. Explicit velocity Verlet at a stable step (``dt_scale`` 0.7 of the lattice's critical step), serial,
so the same call repeats to the bit.

``params``: ``size`` [w, h] m, ``dx`` m, ``E`` Pa, ``density`` kg/m^3, ``thickness`` m, ``G_c`` J/m^2; ``notches``
x0, y0, x1, y1 a notch, flat (bonds that cross a segment start broken), ``holes`` x, y, r a hole, flat; ``load`` one of
``pull`` (the top and bottom ``grip`` m move apart at ``speed`` m/s each), ``shear`` (they slide sideways) or
``impact`` (the points within ``radius`` of ``at`` start at ``speed`` along ``direction``); ``duration`` s and
``frames``. A sweep gives ``G_c_values`` (up to 32 toughness values, one solve each); a fit gives
``target_crack_length_m`` or ``target_break_time_s`` and ``G_c_bounds`` [lo, hi]: bisection on the toughness, since a
tougher plate cracks later and less far.

Writes ``out/crack.npz`` (``t``, ``broken`` bonds a frame, ``damage`` [frame, point] the share of a point's bonds
broken, ``pos`` [frame, point, 2], ``points0``), ``out/crack.json`` (per solve: the crack length (the farthest damaged
point from the first broken bond), the first-break time, the path (broken bond midpoints in order), the pieces left
(connected parts of the intact bond graph), the peak grip force and, for a notched pull, the Griffith stress
``sqrt(E G_c / (pi a))``, ``a`` half the longest notch, beside the measured one), ``out/frames/*.png`` (damage over the deformed plate, one a frame)
and ``out/report.json``.
"""
from __future__ import annotations

import hashlib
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

POINTS_MAX = 60_000
STEPS_MAX = 400_000
VALUES_MAX = 32
FIT_EVALS = 14


def lattice(p: Mapping[str, Any]) -> dict[str, Any]:
    w, h = (float(v) for v in p["size"])
    dx = float(p["dx"])
    nx, ny = int(round(w / dx)), int(round(h / dx))
    if nx < 4 or ny < 4:
        P.fail("params.size is at least four dx each way")
    if nx * ny > POINTS_MAX:
        P.fail(f"the plate has at most {POINTS_MAX} points: raise dx or shrink size")
    xs, ys = np.meshgrid((np.arange(nx) + 0.5) * dx, (np.arange(ny) + 0.5) * dx, indexing="ij")
    x = np.stack([xs.ravel(), ys.ravel()], axis=1)
    keep = np.ones(len(x), bool)
    holes = list(p.get("holes", []))
    for cx, cy, r in (holes[k:k + 3] for k in range(0, len(holes) - 2, 3)):
        keep &= np.hypot(x[:, 0] - cx, x[:, 1] - cy) > r
    x = x[keep]
    m = float(p.get("horizon", 3.0))
    delta = m * dx + 1e-12 * dx
    reach = int(math.ceil(m))
    cell = np.floor(x / dx).astype(int)
    index = {(int(a), int(b)): k for k, (a, b) in enumerate(cell)}
    ii, jj = [], []
    for k, (a, b) in enumerate(cell):
        for da in range(0, reach + 1):
            for db in range(-reach, reach + 1):
                if da == 0 and db <= 0:
                    continue
                j = index.get((int(a) + da, int(b) + db))
                if j is not None and math.hypot(da, db) * dx <= delta:
                    ii.append(k)
                    jj.append(j)
    i, j = np.asarray(ii), np.asarray(jj)
    alive = np.ones(len(i), bool)
    for x0, y0, x1, y1 in notch_list(p):
        alive &= ~_crosses(x[i], x[j], np.array([x0, y0]), np.array([x1, y1]))
    return {"x0": x, "i": i, "j": j, "alive": alive, "dx": dx, "delta": delta, "w": w, "h": h}


def notch_list(p: Mapping[str, Any]) -> list[list[float]]:
    flat = [float(v) for v in p.get("notches", [])]
    return [flat[k:k + 4] for k in range(0, len(flat) - 3, 4)]


def _crosses(a: np.ndarray, b: np.ndarray, c: np.ndarray, d: np.ndarray) -> np.ndarray:
    """Which segments a-b cross the segment c-d."""
    def side(p, q, r):
        return np.sign((q[..., 0] - p[..., 0]) * (r[..., 1] - p[..., 1]) - (q[..., 1] - p[..., 1]) * (r[..., 0] - p[..., 0]))
    return (side(a, b, c) * side(a, b, d) < 0) & (side(c, d, a) * side(c, d, b) < 0)


def solve(lat: Mapping[str, Any], p: Mapping[str, Any], g_c: float, keep_frames: bool) -> dict[str, Any]:
    x0, i, j, dx, delta = lat["x0"], lat["i"], lat["j"], lat["dx"], lat["delta"]
    e_mod, rho, t = float(p["E"]), float(p["density"]), float(p.get("thickness", 0.001))
    vol = dx * dx * t
    c = 9.0 * e_mod / (math.pi * t * delta ** 3)
    s0 = math.sqrt(4.0 * math.pi * g_c / (9.0 * e_mod * delta))
    xi = x0[j] - x0[i]
    length0 = np.linalg.norm(xi, axis=1)
    n = len(x0)
    stiff = np.bincount(i, c * vol / length0, n) + np.bincount(j, c * vol / length0, n)
    dt = float(p.get("dt_scale", 0.7)) * math.sqrt(2.0 * rho / float(stiff.max()))
    duration = float(p["duration"])
    steps = int(math.ceil(duration / dt))
    if steps > STEPS_MAX:
        P.fail(f"the solve needs {steps} steps at dt {dt:.3g} s (at most {STEPS_MAX}): shorten duration or raise dx")
    nframes = int(p.get("frames", 48))
    marks = set(np.linspace(0, steps, nframes).round().astype(int).tolist())
    u, v = np.zeros_like(x0), np.zeros_like(x0)
    load = str(p.get("load", "pull"))
    grip = float(p.get("grip", 3 * dx))
    speed = float(p.get("speed", 1.0))
    top, bottom = x0[:, 1] > lat["h"] - grip, x0[:, 1] < grip
    held = top | bottom
    gv = np.zeros_like(x0)
    if load == "pull":
        gv[top, 1], gv[bottom, 1] = speed, -speed
    elif load == "shear":
        gv[top, 0], gv[bottom, 0] = speed, -speed
    elif load == "impact":
        at, r = np.asarray(p.get("at", [lat["w"] / 2, lat["h"]]), float), float(p.get("radius", 3 * dx))
        d = np.asarray(p.get("direction", [0, -1]), float)
        hit = np.hypot(*(x0 - at).T) <= r
        v[hit] = speed * d / max(np.linalg.norm(d), 1e-12)
        held = np.zeros(n, bool)
    else:
        P.fail("params.load is pull, shear or impact")
    alive = lat["alive"].copy()
    nb = np.bincount(i, None, n) + np.bincount(j, None, n)
    first_break, path, peak_force = None, [], 0.0
    out_t, out_broken, out_damage, out_pos = [], [], [], []
    energy_broken = 0.0

    def forces(u):
        y = xi + u[j] - u[i]
        ln = np.linalg.norm(y, axis=1)
        s = (ln - length0) / length0
        f = np.where(alive, c * s * vol * vol, 0.0)[:, None] * y / np.maximum(ln, 1e-30)[:, None]
        acc = np.zeros_like(u)
        np.add.at(acc, i, f)
        np.subtract.at(acc, j, f)
        return acc / (rho * vol), s, f

    acc, s, f = forces(u)
    for k in range(steps + 1):
        if k in marks:
            broken_per = nb - (np.bincount(i, alive, n) + np.bincount(j, alive, n))
            out_t.append(k * dt)
            out_broken.append(int((~alive).sum() - (~lat["alive"]).sum()))
            if keep_frames:
                out_damage.append((broken_per / np.maximum(nb, 1)).astype(np.float32))
                out_pos.append((x0 + u).astype(np.float32))
        if k == steps:
            break
        v += 0.5 * dt * acc
        if load != "impact":
            v[held] = gv[held]
        u += dt * v
        acc, s, f = forces(u)
        snap = alive & (s > s0)
        if snap.any():
            if first_break is None:
                first_break = (k + 1) * dt
            mids = (x0[i[snap]] + x0[j[snap]]) / 2
            path.extend(mids.round(6).tolist())
            energy_broken += float((0.5 * c * s[snap] ** 2 * length0[snap] * vol * vol).sum())
            alive &= ~snap
        if load != "impact":
            fy = np.zeros(n)
            np.add.at(fy, i, f[:, 1])
            np.subtract.at(fy, j, f[:, 1])
            peak_force = max(peak_force, float(abs(fy[top].sum())))
        v += 0.5 * dt * acc
        if not np.isfinite(u).all():
            P.fail("the solve diverged: lower dt_scale or speed")
    damage = (nb - (np.bincount(i, alive, n) + np.bincount(j, alive, n))) / np.maximum(nb, 1)
    hurt = x0[damage > 0.35]
    start = np.asarray(path[0]) if path else None
    crack_len = float(np.hypot(*(hurt - start).T).max()) if path and len(hurt) else 0.0
    measured = {"G_c": g_c, "s0": s0, "dt_s": dt, "steps": steps, "bonds": int(len(i)),
                "broken_bonds": int((~alive).sum() - (~lat["alive"]).sum()), "first_break_s": first_break,
                "crack_length_m": crack_len, "pieces": pieces(n, i[alive], j[alive]), "path": path[:: max(1, len(path) // 400)],
                "energy_broken_J": energy_broken, "peak_grip_force_N": peak_force if load != "impact" else None}
    notches = notch_list(p)
    if load == "pull" and notches:
        a = max(math.hypot(q[2] - q[0], q[3] - q[1]) for q in notches) / 2
        measured["griffith_stress_Pa"] = math.sqrt(e_mod * g_c / (math.pi * a))
        measured["measured_stress_Pa"] = peak_force / (lat["w"] * t)
    return {"measured": measured, "t": out_t, "broken": out_broken, "damage": out_damage, "pos": out_pos}


def pieces(n: int, i: np.ndarray, j: np.ndarray) -> int:
    """Connected parts of n points joined by bonds i-j (label propagation to the smallest index)."""
    label = np.arange(n)
    while True:
        lo = np.minimum(label[i], label[j])
        new = label.copy()
        np.minimum.at(new, i, lo)
        np.minimum.at(new, j, lo)
        new = new[new]
        if np.array_equal(new, label):
            return int(len(np.unique(label)))
        label = new


def draw(sol: Mapping[str, Any], lat: Mapping[str, Any], folder: Path) -> list[str]:
    from PIL import Image  # noqa: PLC0415 - only frames need Pillow
    folder.mkdir(parents=True, exist_ok=True)
    scale = max(1, int(480 / max(lat["w"], lat["h"]) * lat["dx"]))
    pad = 0.2 * max(lat["w"], lat["h"])
    wpx, hpx = int((lat["w"] + 2 * pad) / lat["dx"] * scale), int((lat["h"] + 2 * pad) / lat["dx"] * scale)
    names = []
    for k, (dmg, pos) in enumerate(zip(sol["damage"], sol["pos"])):
        img = np.full((hpx, wpx, 3), 255, np.uint8)
        px = ((pos[:, 0] + pad) / lat["dx"] * scale).astype(int).clip(0, wpx - scale)
        py = (hpx - (pos[:, 1] + pad) / lat["dx"] * scale).astype(int).clip(0, hpx - scale)
        col = np.stack([60 + 195 * dmg, 90 * (1 - dmg), 200 * (1 - dmg)], 1).astype(np.uint8)
        for a in range(scale):
            for b in range(scale):
                img[(py + b).clip(0, hpx - 1), (px + a).clip(0, wpx - 1)] = col
        name = f"frame_{k:04d}.png"
        Image.fromarray(img).save(folder / name)
        names.append(name)
    return names


def simulate(spec: Mapping[str, Any]) -> dict[str, Any]:
    started = time.perf_counter()
    p = spec["params"]
    lat = lattice(p)
    solves, fit = [], None
    aim = [k for k in ("crack_length_m", "break_time_s") if f"target_{k}" in p]
    if aim:
        kind, want = aim[0], float(p[f"target_{aim[0]}"])
        lo, hi = (float(v) for v in p.get("G_c_bounds", [1.0, 1e5]))
        history = []
        for _ in range(FIT_EVALS):
            mid = math.sqrt(lo * hi)
            m = solve(lat, p, mid, False)["measured"]
            got = m["crack_length_m"] if kind == "crack_length_m" else (m["first_break_s"] or float("inf"))
            history.append({"G_c": mid, kind: got})
            tougher = got > want if kind == "crack_length_m" else got < want
            lo, hi = (mid, hi) if tougher else (lo, mid)
        best = math.sqrt(lo * hi)
        fit = {"target": {kind: want}, "G_c": best, "bracket": [lo, hi], "evals": history}
        values = [best]
    else:
        values = [float(v) for v in p.get("G_c_values", [p.get("G_c")])]
        if values == [None]:
            P.fail("give params.G_c, G_c_values, target_crack_length_m or target_break_time_s")
        if len(values) > VALUES_MAX:
            P.fail(f"params.G_c_values holds at most {VALUES_MAX} values")
    keep = None
    for k, g in enumerate(values):
        sol = solve(lat, p, g, k == 0)
        keep = keep or sol
        solves.append(sol["measured"])
    P.OUT.mkdir(exist_ok=True)
    np.savez_compressed(P.OUT / "crack.npz", t=np.asarray(keep["t"]), broken=np.asarray(keep["broken"]),
                        damage=np.stack(keep["damage"]), pos=np.stack(keep["pos"]), points0=lat["x0"].astype(np.float32))
    doc = {"schema": "render.crack.v1", "solves": solves, "fit": fit, "points": int(len(lat["x0"])),
           "horizon_m": lat["delta"]}
    body = json.dumps(doc, sort_keys=True, indent=1, default=float)
    (P.OUT / "crack.json").write_text(body)
    drawn = draw(keep, lat, P.OUT / "frames") if p.get("draw", True) else []
    report = {"op": "fracture.crack", "engine": "numpy bond-based peridynamics (plane stress)",
              "output_hash": hashlib.sha256(body.encode()).hexdigest(), "solves": len(solves), "frames": len(drawn),
              "s_call": round(time.perf_counter() - started, 4)}
    (P.OUT / "report.json").write_text(json.dumps(report, sort_keys=True, indent=1))
    return report


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] != "simulate":
        print("usage: crack.py simulate <spec json>", file=sys.stderr)
        return 2
    spec = json.loads(argv[1])
    return P.run_verb(lambda: simulate(spec))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
