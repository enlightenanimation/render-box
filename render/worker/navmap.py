"""``nav.map``: 2D mapping and localisation for a robot moving through a floor plan, NumPy only.

    python navmap.py run <spec json>

The LLM writes ``nav.json`` (``render.nav.v1``) with a ``method``:

* ``scan``: ``{"world": {"area": [x0, y0, x1, y1], "obstacles": [{"box": [x0, y0, x1, y1]} | {"center": [x, y],
  "radius": r}]}, "poses": [[x, y, yaw], ...], "beams": 180, "fov_deg": 360, "range_max": 10, "range_sd": 0.01,
  "odom_sd": [0.01, 0.005]}``, or a ``trace`` input (``vehicle.run``'s ``out/rows.npz``, row ``trace_row``) for the
  poses. Casts each beam against the plan's boxes, circles and outer walls exactly, adds seeded range noise, and
  integrates odometry with seeded noise on each step's motion. Writes ``out/scans.npz`` (``angles``, ``ranges``
  [pose, beam], ``pose_true``, ``pose_odom``).
* ``occupancy``: a ``scans`` input, ``resolution`` (0.05), ``match`` (true): an occupancy grid by log odds along each
  beam, each scan first matched to the map so far by a correlative search (``window`` [0.2 m, 0.1 rad]) that
  corrects the odometry (scan matching as in Olson 2009's correlative matcher, without its multi-resolution
  tables). With the ``world`` the map is scored against the plan (``iou``) and the corrected poses against
  ``pose_true``.
* ``localise``: a ``scans`` input and the ``world`` (the known map): Monte Carlo localisation (Thrun, Burgard and Fox,
  Probabilistic Robotics, chapter 8) with ``particles`` (500), a likelihood field (``hit_sd`` 0.1 m) and low-variance
  resampling, from ``start`` ([x, y, yaw], ``start_sd``) or a global spread (``global``: true).

Outputs ``out/metrics.json`` (pose error, map overlap, convergence, ``pass``) and ``out/map.npz`` or
``out/poses.json``. A seed repeats to the bit.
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

SCHEMA = "render.nav.v1"
METHODS = ("scan", "occupancy", "localise", "lanes")
POSES_MAX = 20_000
BEAMS_MAX = 2_048
PARTICLES_MAX = 20_000
CELLS_MAX = 4_000_000
L_OCC, L_FREE, L_MAX = 0.85, -0.4, 6.0


def _arr(v: Any, what: str, ndim: int | None = None) -> np.ndarray:
    try:
        a = np.asarray(v, dtype=np.float64)
    except (TypeError, ValueError):
        P.fail(f"{what} is numbers")
    if not np.isfinite(a).all() or (ndim is not None and a.ndim != ndim):
        P.fail(f"{what} has the wrong shape or a non-finite number")
    return a


class Plan:
    """The floor plan: outer walls of ``area``, boxes and circles; exact ray casts and distances."""

    def __init__(self, world: Mapping[str, Any]):
        if not isinstance(world, dict):
            P.fail("world is {\"area\", \"obstacles\"}")
        self.area = _arr(world.get("area"), "world.area", 1)
        if self.area.shape != (4,) or self.area[2] <= self.area[0] or self.area[3] <= self.area[1]:
            P.fail("world.area is [x0, y0, x1, y1]")
        self.boxes, self.circles = [], []
        for o in world.get("obstacles") or []:
            if "box" in o:
                self.boxes.append(_arr(o["box"], "obstacle box", 1))
            else:
                self.circles.append((_arr(o.get("center"), "obstacle center", 1), float(o.get("radius", 0.0))))

    def cast(self, x: float, y: float, ang: np.ndarray, rmax: float) -> np.ndarray:
        dx, dy = np.cos(ang), np.sin(ang)
        best = np.full(len(ang), rmax)
        x0, y0, x1, y1 = self.area
        with np.errstate(divide="ignore", invalid="ignore"):
            for t in ((x0 - x) / dx, (x1 - x) / dx, (y0 - y) / dy, (y1 - y) / dy):
                ok = np.isfinite(t) & (t > 1e-9)
                best = np.where(ok & (t < best), t, best)
            for b in self.boxes:
                tx1, tx2 = (b[0] - x) / dx, (b[2] - x) / dx
                ty1, ty2 = (b[1] - y) / dy, (b[3] - y) / dy
                tmin = np.maximum(np.minimum(tx1, tx2), np.minimum(ty1, ty2))
                tmax = np.minimum(np.maximum(tx1, tx2), np.maximum(ty1, ty2))
                hit = (tmax >= tmin) & (tmax > 1e-9)
                t = np.where(tmin > 1e-9, tmin, tmax)
                best = np.where(hit & (t < best), t, best)
        for c, r in self.circles:
            fx, fy = x - c[0], y - c[1]
            bq = fx * dx + fy * dy
            cq = fx * fx + fy * fy - r * r
            disc = bq * bq - cq
            ok = disc >= 0
            sq = np.sqrt(np.where(ok, disc, 0.0))
            t = np.where(-bq - sq > 1e-9, -bq - sq, -bq + sq)
            best = np.where(ok & (t > 1e-9) & (t < best), t, best)
        return best

    def distance(self, X: np.ndarray, Y: np.ndarray) -> np.ndarray:
        """Distance from each point to the nearest wall or obstacle edge (zero inside one)."""
        x0, y0, x1, y1 = self.area
        d = np.minimum.reduce([np.abs(X - x0), np.abs(X - x1), np.abs(Y - y0), np.abs(Y - y1)])
        for b in self.boxes:
            ox = np.maximum(np.maximum(b[0] - X, X - b[2]), 0.0)
            oy = np.maximum(np.maximum(b[1] - Y, Y - b[3]), 0.0)
            d = np.minimum(d, np.hypot(ox, oy))
        for c, r in self.circles:
            d = np.minimum(d, np.maximum(np.hypot(X - c[0], Y - c[1]) - r, 0.0))
        return d

    def occupied(self, X: np.ndarray, Y: np.ndarray, res: float) -> np.ndarray:
        """Cells holding a wall or obstacle boundary (within half a cell), the true map's occupied set."""
        return self.distance(X, Y) <= res * 0.75


def _wrap(a):
    return (a + np.pi) % (2 * np.pi) - np.pi


def scan(doc: Mapping[str, Any], params: Mapping[str, Any], rng: np.random.Generator) -> dict:
    plan = Plan(doc.get("world"))
    if params.get("trace"):
        z = np.load(params["trace"], allow_pickle=False)
        row = int(doc.get("trace_row", 0))
        st = z["state"][row]
        poses = np.c_[st[:, 0], st[:, 1], st[:, 5]].astype(np.float64)
    else:
        poses = _arr(doc.get("poses"), "poses", 2)
    if poses.ndim != 2 or poses.shape[1] != 3 or not 1 <= len(poses) <= POSES_MAX:
        P.fail(f"poses are 1 to {POSES_MAX:,} [x, y, yaw]")
    beams = int(doc.get("beams", 180))
    fov = math.radians(float(doc.get("fov_deg", 360)))
    rmax = float(doc.get("range_max", 10.0))
    if not 1 <= beams <= BEAMS_MAX or not 0 < fov <= 2 * math.pi or rmax <= 0:
        P.fail(f"beams 1 to {BEAMS_MAX}, fov_deg up to 360, range_max above 0")
    angles = (np.arange(beams) * (fov / beams) - fov / 2) if fov < 2 * math.pi - 1e-9 else np.arange(beams) * (fov / beams)
    sd = float(doc.get("range_sd", 0.01))
    ranges = np.zeros((len(poses), beams))
    for i, (x, y, th) in enumerate(poses):
        r = plan.cast(x, y, angles + th, rmax)
        ranges[i] = np.clip(r + rng.normal(0, sd, beams) * (r < rmax), 0, rmax)
    osd = _arr(doc.get("odom_sd", [0.01, 0.005]), "odom_sd", 1)
    odom = poses.copy()
    for i in range(1, len(poses)):
        c, s = math.cos(poses[i - 1, 2]), math.sin(poses[i - 1, 2])
        d = poses[i, :2] - poses[i - 1, :2]
        local = np.array([c * d[0] + s * d[1], -s * d[0] + c * d[1]]) + rng.normal(0, osd[0], 2)
        dth = _wrap(poses[i, 2] - poses[i - 1, 2]) + rng.normal(0, osd[1])
        co, so = math.cos(odom[i - 1, 2]), math.sin(odom[i - 1, 2])
        odom[i] = [odom[i - 1, 0] + co * local[0] - so * local[1], odom[i - 1, 1] + so * local[0] + co * local[1],
                   _wrap(odom[i - 1, 2] + dth)]
    P.OUT.mkdir(exist_ok=True)
    np.savez(P.OUT / "scans.npz", angles=angles, ranges=ranges, pose_true=poses, pose_odom=odom,
             range_max=np.float64(rmax))
    drift = float(np.linalg.norm(odom[-1, :2] - poses[-1, :2]))
    return {"poses": len(poses), "beams": beams, "odometry_drift_m": P._f(drift), "files": ["out/scans.npz"], "pass": True}


def _load_scans(params: Mapping[str, Any]) -> dict:
    if not params.get("scans"):
        P.fail("this method needs params.scans (nav.map scan's out/scans.npz)")
    z = np.load(params["scans"], allow_pickle=False)
    return {k: z[k] for k in z.files}


def occupancy(doc: Mapping[str, Any], params: Mapping[str, Any]) -> dict:
    sc = _load_scans(params)
    res = float(doc.get("resolution", 0.05))
    rmax = float(sc.get("range_max", 10.0))
    poses = sc["pose_odom"].copy()
    true = sc.get("pose_true")
    world = Plan(doc["world"]) if doc.get("world") else None
    if world is not None:
        x0, y0, x1, y1 = world.area
    else:
        pts = poses[:, :2]
        x0, y0 = pts.min(0) - rmax
        x1, y1 = pts.max(0) + rmax
    nx, ny = int(math.ceil((x1 - x0) / res)), int(math.ceil((y1 - y0) / res))
    if res <= 0 or nx * ny > CELLS_MAX:
        P.fail(f"the map is at most {CELLS_MAX:,} cells: raise resolution")
    L = np.zeros((nx, ny))
    ang = sc["angles"]
    win = _arr(doc.get("window", [0.2, 0.1]), "window", 1)
    match = bool(doc.get("match", True))

    def cells(x, y):
        return ((x - x0) / res).astype(np.int64), ((y - y0) / res).astype(np.int64)

    def ends(pose, rng_):
        a = ang + pose[2]
        hit = rng_ < rmax - 1e-6
        return pose[0] + rng_ * np.cos(a), pose[1] + rng_ * np.sin(a), hit

    def score(pose, rng_):
        ex, ey, hit = ends(pose, rng_)
        i, j = cells(ex[hit], ey[hit])
        ok = (i >= 0) & (i < nx) & (j >= 0) & (j < ny)
        return float(np.clip(L[i[ok], j[ok]], 0, None).sum())

    for k in range(len(poses)):
        if k:
            # carry the last correction forward with the odometry step, then search a window around it
            c, s = math.cos(sc["pose_odom"][k - 1, 2]), math.sin(sc["pose_odom"][k - 1, 2])
            d = sc["pose_odom"][k, :2] - sc["pose_odom"][k - 1, :2]
            local = np.array([c * d[0] + s * d[1], -s * d[0] + c * d[1]])
            dth = _wrap(sc["pose_odom"][k, 2] - sc["pose_odom"][k - 1, 2])
            pc, ps = math.cos(poses[k - 1, 2]), math.sin(poses[k - 1, 2])
            poses[k] = [poses[k - 1, 0] + pc * local[0] - ps * local[1], poses[k - 1, 1] + ps * local[0] + pc * local[1],
                        _wrap(poses[k - 1, 2] + dth)]
            if match:
                best, bp = score(poses[k], sc["ranges"][k]), poses[k].copy()
                for dth_ in np.linspace(-win[1], win[1], 7):
                    for dx in np.linspace(-win[0], win[0], 9):
                        for dy in np.linspace(-win[0], win[0], 9):
                            cand = poses[k] + [dx, dy, dth_]
                            sv = score(cand, sc["ranges"][k])
                            if sv > best + 1e-9:
                                best, bp = sv, cand
                poses[k] = bp
        ex, ey, hit = ends(poses[k], sc["ranges"][k])
        # free cells along each beam, sampled at half a cell, then the hit cell
        for b in range(len(ang)):
            n = max(1, int(math.hypot(ex[b] - poses[k, 0], ey[b] - poses[k, 1]) / (res / 2)))
            fx = np.linspace(poses[k, 0], ex[b], n, endpoint=False)
            fy = np.linspace(poses[k, 1], ey[b], n, endpoint=False)
            i, j = cells(fx, fy)
            ok = (i >= 0) & (i < nx) & (j >= 0) & (j < ny)
            cells_free = np.unique(np.c_[i[ok], j[ok]], axis=0)
            L[cells_free[:, 0], cells_free[:, 1]] += L_FREE
        i, j = cells(ex[hit], ey[hit])
        ok = (i >= 0) & (i < nx) & (j >= 0) & (j < ny)
        np.add.at(L, (i[ok], j[ok]), L_OCC - L_FREE)
        np.clip(L, -L_MAX, L_MAX, out=L)
    occ = L > 0.5
    out = {"cells": [nx, ny], "resolution": res, "scans": len(poses), "occupied_cells": int(occ.sum())}
    if true is not None:
        err_odom = np.linalg.norm(sc["pose_odom"][:, :2] - true[:, :2], axis=1)
        err = np.linalg.norm(poses[:, :2] - true[:, :2], axis=1)
        out.update({"pose_error_rms_m": P._f(float(np.sqrt((err ** 2).mean()))),
                    "odometry_error_rms_m": P._f(float(np.sqrt((err_odom ** 2).mean())))})
    if world is not None:
        X, Y = np.meshgrid(x0 + (np.arange(nx) + 0.5) * res, y0 + (np.arange(ny) + 0.5) * res, indexing="ij")
        truth = world.occupied(X, Y, res)
        seen = L != 0
        # a hit within one cell of a true boundary counts (a dilated overlap), over the cells the robot saw
        from_truth = world.distance(X, Y) <= res * 1.5
        tp = float((occ & from_truth).sum())
        out["iou"] = P._f(tp / max(float((occ | (truth & seen)).sum()), 1.0))
        out["precision"] = P._f(tp / max(float(occ.sum()), 1.0))
    out["pass"] = bool(out.get("precision", 1.0) >= 0.8 and out.get("pose_error_rms_m", 0.0) <= max(4 * res, 0.1))
    P.OUT.mkdir(exist_ok=True)
    np.savez(P.OUT / "map.npz", log_odds=L.astype(np.float32), occupied=occ, origin=np.array([x0, y0]),
             resolution=np.float64(res), poses=poses)
    out["files"] = ["out/map.npz"]
    return out


def localise(doc: Mapping[str, Any], params: Mapping[str, Any], rng: np.random.Generator) -> dict:
    sc = _load_scans(params)
    if not doc.get("world"):
        P.fail("localise needs the world (the known map)")
    plan = Plan(doc["world"])
    n = int(doc.get("particles", 500))
    if not 10 <= n <= PARTICLES_MAX:
        P.fail(f"particles is 10 to {PARTICLES_MAX:,}")
    rmax = float(sc.get("range_max", 10.0))
    hit_sd = float(doc.get("hit_sd", 0.1))
    stride = max(1, len(sc["angles"]) // int(doc.get("beams_used", 60)))
    ang = sc["angles"][::stride]
    x0, y0, x1, y1 = plan.area
    if doc.get("global", False):
        parts = np.c_[rng.uniform(x0, x1, n), rng.uniform(y0, y1, n), rng.uniform(-np.pi, np.pi, n)]
        free = plan.distance(parts[:, 0], parts[:, 1]) > 0
        parts = parts[free] if free.any() else parts
        parts = parts[rng.integers(0, len(parts), n)]
    else:
        st = _arr(doc.get("start", sc["pose_odom"][0]), "start", 1)
        ssd = _arr(doc.get("start_sd", [0.3, 0.3, 0.2]), "start_sd", 1)
        parts = st + rng.normal(0, 1, (n, 3)) * ssd
    msd = _arr(doc.get("motion_sd", [0.02, 0.01]), "motion_sd", 1)
    est = np.zeros((len(sc["ranges"]), 3))
    for k in range(len(sc["ranges"])):
        if k:
            c, s = math.cos(sc["pose_odom"][k - 1, 2]), math.sin(sc["pose_odom"][k - 1, 2])
            d = sc["pose_odom"][k, :2] - sc["pose_odom"][k - 1, :2]
            local = np.array([c * d[0] + s * d[1], -s * d[0] + c * d[1]])
            dth = _wrap(sc["pose_odom"][k, 2] - sc["pose_odom"][k - 1, 2])
            lx = local[0] + rng.normal(0, msd[0], n)
            ly = local[1] + rng.normal(0, msd[0], n)
            pc, ps = np.cos(parts[:, 2]), np.sin(parts[:, 2])
            parts = np.c_[parts[:, 0] + pc * lx - ps * ly, parts[:, 1] + ps * lx + pc * ly,
                          _wrap(parts[:, 2] + dth + rng.normal(0, msd[1], n))]
        r = sc["ranges"][k, ::stride]
        use = r < rmax - 1e-6
        a = ang[use][None, :] + parts[:, 2:3]
        ex = parts[:, 0:1] + r[use][None, :] * np.cos(a)
        ey = parts[:, 1:2] + r[use][None, :] * np.sin(a)
        dist = plan.distance(ex, ey)
        logw = -0.5 * (np.minimum(dist, 3 * hit_sd) / hit_sd) ** 2
        logw = logw.sum(1)
        w = np.exp(logw - logw.max())
        w /= w.sum()
        est[k] = [float(w @ parts[:, 0]), float(w @ parts[:, 1]),
                  math.atan2(float(w @ np.sin(parts[:, 2])), float(w @ np.cos(parts[:, 2])))]
        # low-variance resampling
        pos = (rng.random() + np.arange(n)) / n
        idx = np.minimum(np.searchsorted(np.cumsum(w), pos), n - 1)
        parts = parts[idx]
    out = {"particles": n, "scans": len(est)}
    if "pose_true" in sc:
        err = np.linalg.norm(est[:, :2] - sc["pose_true"][:, :2], axis=1)
        tail = err[len(err) // 2:]
        out.update({"pose_error_final_m": P._f(float(err[-1])), "pose_error_rms_late_m": P._f(float(np.sqrt((tail ** 2).mean()))),
                    "yaw_error_final_deg": P._f(math.degrees(abs(_wrap(est[-1, 2] - sc["pose_true"][-1, 2])))),
                    "converged": bool(float(np.sqrt((tail ** 2).mean())) < float(doc.get("tolerance_m", 0.2)))})
        out["pass"] = out["converged"]
    else:
        out["pass"] = True
    P.OUT.mkdir(exist_ok=True)
    (P.OUT / "poses.json").write_text(json.dumps({"poses": est.round(6).tolist()}))
    out["files"] = ["out/poses.json"]
    return out


# -- lanes: painted lines from a top-down intensity grid -------------------------------------------------------------

def _components(mask: np.ndarray) -> list[np.ndarray]:
    """8-connected components of a boolean grid, each as an (n, 2) array of (row, col)."""
    seen = np.zeros_like(mask, bool)
    out = []
    H, W = mask.shape
    for r0, c0 in np.argwhere(mask):
        if seen[r0, c0]:
            continue
        stack, comp = [(r0, c0)], []
        seen[r0, c0] = True
        while stack:
            r, c = stack.pop()
            comp.append((r, c))
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    rr, cc = r + dr, c + dc
                    if 0 <= rr < H and 0 <= cc < W and mask[rr, cc] and not seen[rr, cc]:
                        seen[rr, cc] = True
                        stack.append((rr, cc))
        out.append(np.asarray(comp))
    return out


def _axis(pts: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    c = pts.mean(0)
    _, _, vt = np.linalg.svd(pts - c, full_matrices=False)
    d = vt[0]
    s = (pts - c) @ d
    return c, d, np.array([c + s.min() * d, c + s.max() * d])


def lanes(doc: Mapping[str, Any], params: Mapping[str, Any]) -> dict:
    """Lane lines and centrelines from a top-down intensity grid (a point cloud's intensity on a grid, or an
    orthophoto): bright pixels, masked where moving traffic stands, grouped into marks, dashes chained into lines,
    a cubic fitted along each line, and a centreline between each pair of neighbouring lines a lane width apart."""
    if "grid" not in params:
        P.fail("method lanes reads params.grid: a .npz with intensity (rows x cols), origin [x, y] and cell")
    try:
        z = np.load(params["grid"], allow_pickle=False)
        I = np.asarray(z["intensity"], dtype=np.float64)
        ox, oy = (float(v) for v in z["origin"])
        cell = float(z["cell"])
    except (OSError, ValueError, KeyError) as e:
        P.fail(f"params.grid is not a .npz with intensity, origin and cell: {e}")
    if I.ndim != 2 or I.size > 4_000_000 or cell <= 0:
        P.fail("intensity is a 2D grid of at most 4,000,000 cells with a positive cell")
    I = I.copy()
    for k, b in enumerate(doc.get("mask", [])):   # moving traffic, from labels or tracks: [x0, y0, x1, y1]
        x0, y0, x1, y1 = (float(v) for v in b)
        c0, c1 = int((x0 - ox) / cell), int(math.ceil((x1 - ox) / cell))
        r0, r1 = int((y0 - oy) / cell), int(math.ceil((y1 - oy) / cell))
        I[max(r0, 0):max(r1, 0), max(c0, 0):max(c1, 0)] = np.nan
    v = I[np.isfinite(I)]
    med = float(np.median(v))
    mad = float(np.median(np.abs(v - med))) * 1.4826 + 1e-12
    thr = float(doc.get("threshold", med + float(doc.get("k_sigma", 4.0)) * mad))
    bright = np.nan_to_num(I, nan=-np.inf) > thr
    min_px = int(doc.get("min_pixels", max(3, int(0.5 / cell))))
    marks = []
    for comp in _components(bright):
        if len(comp) < min_px:
            continue
        pts = np.c_[ox + (comp[:, 1] + 0.5) * cell, oy + (comp[:, 0] + 0.5) * cell]
        c, d, ends = _axis(pts)
        marks.append({"pts": pts, "c": c, "d": d, "ends": ends, "len": float(np.linalg.norm(ends[1] - ends[0]))})
    gap, ang, lat = float(doc.get("link_gap_m", 8.0)), math.radians(float(doc.get("link_angle_deg", 15.0))), float(doc.get("link_lateral_m", 0.4))
    # chain marks whose ends meet along a common direction (dashes of one line)
    parent = list(range(len(marks)))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for i in range(len(marks)):
        for j in range(i + 1, len(marks)):
            a, b = marks[i], marks[j]
            if abs(float(a["d"] @ b["d"])) < math.cos(ang):
                continue
            dist = min(float(np.linalg.norm(p - q)) for p in a["ends"] for q in b["ends"])
            if dist > gap:
                continue
            dd = b["c"] - a["c"]
            off = abs(float(dd @ np.array([-a["d"][1], a["d"][0]])))
            off2 = abs(float(-dd @ np.array([-b["d"][1], b["d"][0]])))
            if min(off, off2) <= lat:
                parent[find(j)] = find(i)
    groups: dict[int, list[int]] = {}
    for i in range(len(marks)):
        groups.setdefault(find(i), []).append(i)
    min_len = float(doc.get("min_line_m", 5.0))
    lines = []
    for idx in groups.values():
        pts = np.vstack([marks[i]["pts"] for i in idx])
        c, d, ends = _axis(pts)
        if float(np.linalg.norm(ends[1] - ends[0])) < min_len:
            continue
        n = np.array([-d[1], d[0]])
        s, w = (pts - c) @ d, (pts - c) @ n
        coef = np.polyfit(s, w, min(3, max(1, len(np.unique(np.round(s, 1))) - 1)))
        ss = np.arange(s.min(), s.max() + 1e-9, float(doc.get("sample_m", 1.0)))
        poly = c + np.outer(ss, d) + np.outer(np.polyval(coef, ss), n)
        painted = sum(marks[i]["len"] for i in idx) / max(float(s.max() - s.min()), 1e-9)
        lines.append({"points": np.round(poly, 4), "dashed": bool(len(idx) > 2 and painted < 0.8), "marks": len(idx),
                      "length_m": float(s.max() - s.min())})
    lines.sort(key=lambda L: -L["length_m"])
    lanes_out = []
    if lines:
        ref = lines[0]["points"]

        def side(pts: np.ndarray) -> float:
            m = pts.mean(0)
            k = int(np.argmin(np.linalg.norm(ref - m, axis=1)))
            t = ref[min(k + 1, len(ref) - 1)] - ref[max(k - 1, 0)]
            u, w = t / (np.linalg.norm(t) + 1e-12), m - ref[k]
            return float(u[0] * w[1] - u[1] * w[0])
        lines.sort(key=lambda L: side(L["points"]))
        wmin, wmax = float(doc.get("lane_width_min_m", 2.5)), float(doc.get("lane_width_max_m", 4.8))
        for a, b in zip(lines, lines[1:]):
            dists = np.linalg.norm(a["points"][:, None] - b["points"][None], axis=-1)
            j = dists.argmin(1)
            wid = dists[np.arange(len(j)), j]
            keep = (wid >= wmin) & (wid <= wmax)
            if keep.sum() < 2:
                continue
            centre = (a["points"][keep] + b["points"][j[keep]]) / 2
            lanes_out.append({"center": np.round(centre, 4).tolist(), "width_m": P._f(float(np.median(wid[keep])))})
    out = {"lines": len(lines), "lanes": len(lanes_out), "threshold": P._f(thr),
           "lane_widths_m": [L["width_m"] for L in lanes_out]}
    truth = doc.get("truth_centers")
    if truth is not None and lanes_out:
        errs = []
        for tc in truth:
            tc = np.asarray(tc, float)
            best = min(float(np.linalg.norm(np.asarray(L["center"])[:, None] - tc[None], axis=-1).min(1).mean()) for L in lanes_out)
            errs.append(best)
        out["center_error_mean_m"] = P._f(float(np.mean(errs)))
        out["pass"] = bool(len(lanes_out) == len(truth) and max(errs) <= float(doc.get("tolerance_m", 0.2)))
    else:
        out["pass"] = bool(lanes_out)
    P.OUT.mkdir(exist_ok=True)
    (P.OUT / "lanes.json").write_text(json.dumps({"schema": SCHEMA, "lines": [
        {"points": L["points"].tolist(), "dashed": L["dashed"], "length_m": round(L["length_m"], 3)} for L in lines],
        "lanes": lanes_out}, sort_keys=True))
    out["files"] = ["out/lanes.json"]
    return out


def run(spec: Mapping[str, Any]) -> dict[str, Any]:
    started = time.perf_counter()
    params = spec["params"]
    try:
        doc = json.loads(Path(params["nav"]).read_text())
    except (OSError, ValueError) as e:
        P.fail(f"params.nav is not a readable .json: {e}")
    if not isinstance(doc, dict) or doc.get("schema") != SCHEMA or doc.get("method") not in METHODS:
        P.fail(f"params.nav says \"schema\": \"{SCHEMA}\" and a method: {', '.join(METHODS)}")
    rng = np.random.default_rng(int(params.get("seed", doc.get("seed", 0))))
    method = doc["method"]
    out = (scan(doc, params, rng) if method == "scan" else occupancy(doc, params) if method == "occupancy"
           else lanes(doc, params) if method == "lanes" else localise(doc, params, rng))
    metrics = {"op": "nav.map", "method": method, **out, "engine": "numpy", "versions": {"numpy": np.__version__},
               "s_call": round(time.perf_counter() - started, 4)}
    (P.OUT / "metrics.json").write_text(json.dumps(metrics, sort_keys=True, indent=1, default=str))
    return {"engine": "numpy mapping", **metrics}


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] != "simulate":
        print("usage: navmap.py simulate <spec json>", file=sys.stderr)
        return 2
    spec = json.loads(argv[1])
    return P.run_verb(lambda: run(spec))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
