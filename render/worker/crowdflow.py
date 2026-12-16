"""``crowd.flow``: walls and doors for a crowd, and the density and flow it produced.

``crowdflow.py run <spec>``. ``params.flow`` is a ``render.crowd_flow.v1`` .json:

- ``method: walls`` turns wall segments (``walls``: ``[[x0, y0, x1, y1], ...]``) into the circle obstacles
  ``crowd.run`` takes, overlapping so no agent slips between two (social forces are soft), with ``doors`` (segments of the
  same form) left clear to their full width; writes ``out/obstacles.json`` (``{"obstacles": [...]}``) to paste into the crowd.json.
- ``method: measure`` reads ``params.rows`` (``crowd.run``'s ``rows.npz``) and reports per row: the density on a
  grid (persons per square metre, the peak over cells of ``cell`` metres, and the time share above each Fruin
  level-of-service bound), the flow through each door line (crossings in each direction, persons per metre per
  second), the speed and density pairs of a fundamental diagram over the ``zones``, and the closest approach of any
  agent centre to a wall (``wall_clearance_min_m``; below the agent radius means it passed through).

Writes ``out/flow.json`` (``measure``) and ``out/metrics.json``. NumPy only.
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path
from typing import Any, Mapping

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import physics as P  # noqa: E402

SCHEMA = "render.crowd_flow.v1"
WALLS_MAX, DOORS_MAX, ZONES_MAX = 256, 32, 32
#: Fruin's walkway level-of-service bounds (persons per square metre, upper edge of A to E).
FRUIN = {"A": 0.31, "B": 0.43, "C": 0.72, "D": 1.08, "E": 2.17}


def _segs(v: Any, what: str, cap: int) -> np.ndarray:
    a = np.asarray(v if v is not None else [], dtype=np.float64).reshape(-1, 4) if v is not None else np.zeros((0, 4))
    if len(a) > cap or not np.isfinite(a).all():
        P.fail(f"{what} lists at most {cap} segments [x0, y0, x1, y1]")
    return a


def seg_dist(px: np.ndarray, py: np.ndarray, s: np.ndarray) -> np.ndarray:
    """Distance from points (any shape) to the nearest of segments ``s`` (N x 4)."""
    best = np.full(np.shape(px), np.inf)
    for x0, y0, x1, y1 in s:
        dx, dy = x1 - x0, y1 - y0
        L2 = dx * dx + dy * dy
        u = np.clip(((px - x0) * dx + (py - y0) * dy) / L2, 0, 1) if L2 > 0 else 0.0
        best = np.minimum(best, np.hypot(px - (x0 + u * dx), py - (y0 + u * dy)))
    return best


def walls(doc: Mapping[str, Any]) -> dict[str, Any]:
    w, doors = _segs(doc.get("walls"), "walls", WALLS_MAX), _segs(doc.get("doors"), "doors", DOORS_MAX)
    if not len(w):
        P.fail("walls lists at least one segment")
    rmin = float(doc.get("radius_min", 0.2))
    r = float(doc.get("post_radius", 0.2))
    if not 0.05 <= rmin <= 2 or not 0.02 <= r <= 2:
        P.fail("radius_min is 0.05 to 2 m and post_radius 0.02 to 2 m")
    step = 1.8 * r   # posts overlap: social forces are soft, so any gap between posts leaks agents
    posts = []
    for x0, y0, x1, y1 in w:
        n = max(1, int(math.ceil(math.hypot(x1 - x0, y1 - y0) / step)))
        for u in np.linspace(0, 1, n + 1):
            x, y = x0 + u * (x1 - x0), y0 + u * (y1 - y0)
            if len(doors) and float(seg_dist(np.array(x), np.array(y), doors)) < r:
                continue
            posts.append([round(float(x), 5), round(float(y), 5)])
    uniq = sorted({tuple(p) for p in posts})
    if len(uniq) > 512:
        P.fail(f"{len(uniq)} posts: crowd.run takes at most 512 obstacles; shorten the walls or raise post_radius")
    obstacles = [{"center": list(p), "radius": r} for p in uniq]
    P.OUT.mkdir(exist_ok=True)
    (P.OUT / "obstacles.json").write_text(json.dumps({"obstacles": obstacles}))
    return {"posts": len(obstacles), "post_radius": r, "spacing_m": P._f(step), "doors": int(len(doors)),
            "files": ["out/obstacles.json"], "pass": True}


def measure(doc: Mapping[str, Any], rows_path: str) -> dict[str, Any]:
    try:
        z = np.load(rows_path, allow_pickle=False)
        pos, t = np.asarray(z["positions"], dtype=np.float64), np.asarray(z["t"], dtype=np.float64)
        ids = [str(v) for v in z["row_id"]] if "row_id" in z else [f"r{i}" for i in range(len(pos))]
    except (OSError, ValueError, KeyError) as e:
        P.fail(f"params.rows is not crowd.run's rows.npz: {e}")
    if pos.ndim != 4 or pos.shape[-1] != 2 or len(t) != pos.shape[1]:
        P.fail("rows.npz positions are rows x samples x agents x 2")
    area = doc.get("area")
    if not (isinstance(area, list) and len(area) == 4):
        P.fail("area is [x0, y0, x1, y1]")
    x0, y0, x1, y1 = (float(v) for v in area)
    cell = float(doc.get("cell", 1.0))
    if cell <= 0 or (x1 - x0) * (y1 - y0) / cell ** 2 > 1e6:
        P.fail("cell is positive and the grid at most 1,000,000 cells")
    w, doors = _segs(doc.get("walls"), "walls", WALLS_MAX), _segs(doc.get("doors"), "doors", DOORS_MAX)
    zones = doc.get("zones", [])
    if not isinstance(zones, list) or len(zones) > ZONES_MAX:
        P.fail(f"zones lists at most {ZONES_MAX} boxes [x0, y0, x1, y1]")
    radius = float(doc.get("radius", 0.25))
    nx, ny = max(1, int(round((x1 - x0) / cell))), max(1, int(round((y1 - y0) / cell)))
    rows = []
    for r in range(len(pos)):
        p = pos[r]
        ok = np.isfinite(p).all(-1)
        ix = np.clip(((p[..., 0] - x0) / cell).astype(int), 0, nx - 1)
        iy = np.clip(((p[..., 1] - y0) / cell).astype(int), 0, ny - 1)
        inside = ok & (p[..., 0] >= x0) & (p[..., 0] < x1) & (p[..., 1] >= y0) & (p[..., 1] < y1)
        peak = np.zeros(len(t))
        for k in range(len(t)):
            h = np.bincount(iy[k][inside[k]] * nx + ix[k][inside[k]], minlength=nx * ny)
            peak[k] = h.max() / cell ** 2 if h.size else 0.0
        los = {lv: P._f(float((peak > b).mean())) for lv, b in FRUIN.items()}
        doors_out = []
        for d, (a0, b0, a1, b1) in enumerate(doors):
            nvec = np.array([b1 - b0, -(a1 - a0)])
            L = float(np.hypot(*nvec))
            side = (p[..., 0] - a0) * nvec[0] + (p[..., 1] - b0) * nvec[1]
            u = ((p[..., 0] - a0) * (a1 - a0) + (p[..., 1] - b0) * (b1 - b0)) / max(L * L, 1e-12)
            s0, s1 = side[:-1], side[1:]
            within = (u[:-1] >= 0) & (u[:-1] <= 1) & ok[:-1] & ok[1:]
            fwd = int(((s0 < 0) & (s1 >= 0) & within).sum())
            back = int(((s0 >= 0) & (s1 < 0) & within).sum())
            span = float(t[-1] - t[0]) if len(t) > 1 else 1.0
            doors_out.append({"door": d, "forward": fwd, "backward": back,
                              "specific_flow_per_m_s": P._f((fwd + back) / max(L, 1e-9) / max(span, 1e-9))})
        fd = []
        if len(t) > 1:
            dt = np.diff(t)[:, None]
            spd = np.linalg.norm(np.diff(p, axis=0), axis=-1) / dt
            for zi, zb in enumerate(zones):
                a, b, c, e = (float(v) for v in zb)
                inz = (p[:-1, :, 0] >= a) & (p[:-1, :, 0] < c) & (p[:-1, :, 1] >= b) & (p[:-1, :, 1] < e) & ok[:-1]
                cnt = inz.sum(1)
                dens = cnt / max((c - a) * (e - b), 1e-12)
                v = np.where(cnt > 0, (spd * inz).sum(1) / np.maximum(cnt, 1), np.nan)
                fd.append({"zone": zi, "density": np.round(dens, 4).tolist(),
                           "speed": [None if not np.isfinite(x) else round(float(x), 4) for x in v]})
        clear = float(seg_dist(p[..., 0][ok], p[..., 1][ok], w).min()) if len(w) and ok.any() else None
        rows.append({"row": ids[r], "density_peak_per_m2": P._f(float(peak.max())), "time_above_los": los,
                     "doors": doors_out, "fundamental_diagram": fd,
                     "wall_clearance_min_m": P._f(clear) if clear is not None else None,
                     "through_wall": bool(clear is not None and clear < radius * 0.5)})
    P.OUT.mkdir(exist_ok=True)
    (P.OUT / "flow.json").write_text(json.dumps({"schema": SCHEMA, "cell": cell, "rows": rows}, sort_keys=True))
    worst = max(r["density_peak_per_m2"] for r in rows)
    limit = float(doc.get("density_max", FRUIN["E"]))
    return {"rows": len(rows), "density_peak_max_per_m2": worst, "density_max": limit,
            "through_wall_rows": sum(r["through_wall"] for r in rows), "files": ["out/flow.json"],
            "pass": bool(worst <= limit and not any(r["through_wall"] for r in rows))}


def run(spec: Mapping[str, Any]) -> dict[str, Any]:
    started = time.perf_counter()
    params = spec["params"]
    try:
        doc = json.loads(Path(params["flow"]).read_text())
    except (OSError, ValueError) as e:
        P.fail(f"params.flow is not a readable .json: {e}")
    if not isinstance(doc, dict) or doc.get("schema") != SCHEMA or doc.get("method") not in ("walls", "measure"):
        P.fail(f"params.flow is a {SCHEMA} document with method walls or measure")
    if doc["method"] == "walls":
        out = walls(doc)
    else:
        if "rows" not in params:
            P.fail("method measure reads params.rows (crowd.run's rows.npz)")
        out = measure(doc, params["rows"])
    metrics = {"op": "crowd.flow", "method": doc["method"], **out, "engine": "numpy",
               "versions": {"numpy": np.__version__}, "s_call": round(time.perf_counter() - started, 4)}
    metrics["files"] = out["files"] + ["out/metrics.json"]
    P.OUT.mkdir(exist_ok=True)
    (P.OUT / "metrics.json").write_text(json.dumps(metrics, sort_keys=True, indent=1, default=str))
    return metrics


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] != "simulate":
        print("usage: crowdflow.py simulate <spec json>", file=sys.stderr)
        return 2
    spec = json.loads(argv[1])
    return P.run_verb(lambda: run(spec))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
