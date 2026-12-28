"""Small CPU engines for the media MuJoCo does not model: cloth and rope, liquids and granular material, waves, touch.

    python media_sim.py cloth|particles|waves|tactile <spec json>

Four ops share this file (NumPy only; the same call repeats to the bit whatever the number of threads):

- ``cloth.sim``: a cloth sheet or a rope as particles joined by stretch, shear and bend constraints, solved with
  extended position-based dynamics (XPBD, Jacobi passes averaged per particle), with pins, scripted anchor paths,
  a floor, spheres, boxes, capsules and closed meshes with friction, grips that close on a patch and let it go, wind on
  each triangle and self-collision through a uniform grid. Rows run side by side. ``solver`` gauss_seidel is
  the compiled one (``cloth_swept.py``): it stretches far less and runs on threads. A long run of the default solver
  runs compiled too (``cloth_averaged.py``: the same passes and sums as the NumPy loop, on threads).
- ``particles.cpu``: a 2D box of particles. ``water`` and ``honey`` are position-based fluids (a density
  constraint a particle, XSPH viscosity); ``sand`` and ``powder`` are position-based granular contacts with static
  and kinetic Coulomb friction (``powder`` adds cohesion). Containers are boxes and circles; gates move along a
  schedule (a valve, a piston, a sweeping wall); inflow boxes add particles at a rate and drain boxes remove them;
  floating discs couple both ways with the particles.
- ``waves.solve``: the 2D scalar wave equation on a grid (second-order finite differences, leapfrog in time)
  with a refractive-index map (lenses, slabs), reflecting walls (slits, barriers), point and line sources, an
  absorbing sponge at the edges, a screen line that averages intensity and probes that time arrivals.
- ``tactile.patch``: contact forces (points and normal forces a sample) spread through an elastomer layer onto a
  grid of taxels (a Gaussian of the layer's thickness integrated over each taxel exactly), then latency, seeded
  noise and saturation: a fingertip pad's pressure image.

Rows: ``vary`` names one parameter and ``values`` gives one row each; otherwise ``count`` rows differ by ``seed``
(cloth and particles jitter their start by a hundredth of the spacing). ``fit`` names one parameter, ``bounds`` its
range and ``target`` a ``render.media_target.v1`` .json (``{"measures": {"<measure>": value}}``): a golden-section
search (log-spaced when the range spans 100 times or more) for up to ``max_evals`` runs finds the value whose first
row's measures are nearest, writes ``out/fit.json`` and keeps the best run's outputs. Every op writes
``out/rows.npz``, ``out/measures.json`` (a verdict and its failed blockers a row) and ``out/report.json``.
"""
from __future__ import annotations

import json
import math
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import physics as P  # noqa: E402
import sim_cache as SC  # noqa: E402

SCENE = "render.media_scene.v1"
TARGET = "render.media_target.v1"
CONTACTS = "render.contacts.v1"
ROWS_MAX = 32
STEPS_MAX = 100_000
CLOTH_POINTS_MAX = 16_384
PARTICLES_MAX = 20_000
GRID_CELLS_MAX = 1_000_000
TAXELS_MAX = 4096
#: Particle (or grid cell, or taxel) steps a call over every row and fit run.
WORK_MAX = 400_000_000
FRAMES_MAX = 300
THREADS_MAX = 16
#: The interpreter that holds numba, for cloth.sim's compiled solver: the command's last word.
KERNEL_PYTHON: list[str] = []

#: Cloth presets: area density kg/m² (rope: kg/m), stretch and bend compliance m/N, damping 1/s.
CLOTH_PRESETS = {"silk": (0.08, 2e-6, 2e-2, 0.3), "cotton": (0.15, 5e-7, 2e-3, 0.5),
                 "denim": (0.40, 1e-7, 2e-4, 0.8), "leather": (0.80, 5e-8, 2e-5, 1.0),
                 "rubber": (1.00, 5e-5, 1e-4, 0.5), "rope": (0.10, 1e-8, 1e-3, 0.5)}
#: Particle materials: area density kg/m² of one particle's square, kind, viscosity (XSPH), friction, cohesion.
MATERIALS = {"water": (1000.0, "fluid", 0.01, 0.0, 0.0), "honey": (1400.0, "fluid", 0.3, 0.0, 0.0),
             "sand": (1600.0, "granular", 0.0, 0.6, 0.0), "powder": (600.0, "granular", 0.0, 0.5, 0.15)}
VARY = {"cloth": ("stretch_compliance", "bend_compliance", "damping", "density", "friction", "seed"),
        "particles": ("friction", "viscosity", "cohesion", "gravity_y", "seed"),
        "waves": ("c", "frequency")}


# -- shared ------------------------------------------------------------------------------------------------------

def read_json(path: str | None, schema: str, what: str) -> dict[str, Any]:
    if not path:
        return {}
    try:
        doc = json.loads(Path(path).read_text())
    except (OSError, ValueError) as e:
        P.fail(f"params.{what} is not a readable .json ({e})")
    if not isinstance(doc, dict) or doc.get("schema") != schema:
        P.fail(f"params.{what} is a {schema} .json (its schema field)")
    return doc


def numbers(value: Any, size: int | None, what: str) -> np.ndarray:
    arr = np.asarray(value, dtype=np.float64)
    if (size is not None and arr.shape != (size,)) or not np.isfinite(arr).all():
        P.fail(f"{what} is {size if size else 'a list of'} finite numbers")
    return arr


def path_at(path: Sequence[Sequence[float]], t: float) -> np.ndarray:
    """A schedule ``[[t, a, b, ...], ...]`` read at time ``t`` (held before its first and after its last point)."""
    arr = np.asarray(path, dtype=np.float64)
    return np.array([np.interp(t, arr[:, 0], arr[:, k]) for k in range(1, arr.shape[1])])


def grid_pairs(pos: np.ndarray, reach: float) -> tuple[np.ndarray, np.ndarray]:
    """Every pair ``i < j`` closer than ``reach`` (2D or 3D), through a uniform grid of ``reach`` cells."""
    n, dim = pos.shape
    if n < 2:
        return np.zeros(0, np.int64), np.zeros(0, np.int64)
    cell = np.floor(pos / reach).astype(np.int64)
    cell -= cell.min(axis=0) - 1
    span = cell.max(axis=0) + 2
    stride = np.cumprod(np.r_[1, span[:-1]])
    key = cell @ stride
    order = np.argsort(key, kind="stable")
    sk = key[order]
    out_i, out_j = [], []
    for off in np.array(np.meshgrid(*[[-1, 0, 1]] * dim, indexing="ij")).reshape(dim, -1).T:
        nk = key + off @ stride
        lo, hi = np.searchsorted(sk, nk, "left"), np.searchsorted(sk, nk, "right")
        cnt = hi - lo
        total = int(cnt.sum())
        if not total:
            continue
        i = np.repeat(np.arange(n), cnt)
        j = order[np.repeat(lo, cnt) + np.arange(total) - np.repeat(np.cumsum(cnt) - cnt, cnt)]
        keep = i < j
        out_i.append(i[keep])
        out_j.append(j[keep])
    i, j = np.concatenate(out_i), np.concatenate(out_j)
    close = np.einsum("ij,ij->i", pos[i] - pos[j], pos[i] - pos[j]) < reach * reach
    return i[close], j[close]


def verdict(checks: Mapping[str, bool]) -> dict[str, Any]:
    failed = sorted(k for k, ok in checks.items() if not ok)
    return {"verdict": "fail" if failed else "pass", "failed": failed}


def rnd(x: Any, digits: int = 6) -> Any:
    if x is None:
        return None
    x = float(x)
    return round(x, digits) if math.isfinite(x) else None


def png(path: Path, rgb: np.ndarray) -> None:
    """An 8-bit RGB array written as a PNG with zlib alone."""
    h, w, _ = rgb.shape
    raw = b"".join(b"\x00" + rgb[y].astype(np.uint8).tobytes() for y in range(h))

    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                     + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


def rows_of(params: Mapping[str, Any], kind: str) -> list[dict[str, Any]]:
    vary, values = params.get("vary"), params.get("values")
    if (vary is None) != (values is None):
        P.fail("params.vary and params.values come together")
    if vary is not None:
        if vary not in VARY[kind]:
            P.fail(f"params.vary is one of {', '.join(VARY[kind])}")
        if not 1 <= len(values) <= ROWS_MAX:
            P.fail(f"params.values is 1 to {ROWS_MAX} numbers")
        return [{**params, vary: (int(v) if vary == "seed" else float(v))} for v in values]
    count = int(params.get("count", 1))
    if not 1 <= count <= ROWS_MAX:
        P.fail(f"params.count is 1 to {ROWS_MAX}")
    base = int(params.get("seed", 0))
    return [{**params, "seed": base + r} for r in range(count)]


def golden(run: Callable[[float], tuple[float, Any]], lo: float, hi: float, evals: int) -> tuple[float, Any, list]:
    """Minimise ``run(x)[0]`` on ``[lo, hi]`` by golden section in at most ``evals`` runs (log-spaced for a wide
    positive range); returns the best x, its run, and every (x, objective) tried."""
    logs = lo > 0 and hi / lo >= 100
    a, b = (math.log(lo), math.log(hi)) if logs else (lo, hi)
    to_x = (lambda u: math.exp(u)) if logs else (lambda u: u)
    seen: list[tuple[float, float]] = []
    best: list[Any] = [math.inf, None, None]

    def f(u: float) -> float:
        x = to_x(u)
        obj, out = run(x)
        seen.append((x, obj))
        if obj < best[0]:
            best[:] = [obj, x, out]
        return obj

    g = (math.sqrt(5) - 1) / 2
    c, d = b - g * (b - a), a + g * (b - a)
    fc, fd = f(c), f(d)
    while len(seen) < evals:
        if fc <= fd:
            b, d, fd = d, c, fc
            c = b - g * (b - a)
            fc = f(c)
        else:
            a, c, fc = c, d, fd
            d = a + g * (b - a)
            fd = f(d)
    return best[1], best[2], seen


def objective(measures: Mapping[str, Any], target: Mapping[str, float]) -> float:
    total = 0.0
    for name, want in target.items():
        got = measures.get(name)
        if isinstance(got, list):  # a per-probe list: a list target pairs element by element, a number takes the first
            wants = want if isinstance(want, list) else [want]
            if len(got) < len(wants) or any(g is None for g in got[:len(wants)]):
                return math.inf
            total += sum(((float(g) - float(w)) / max(abs(float(w)), 1e-9)) ** 2 for g, w in zip(got, wants))
            continue
        if got is None:
            return math.inf
        total += ((float(got) - float(want)) / max(abs(float(want)), 1e-9)) ** 2
    return total


def point_rms(final: np.ndarray, points: Mapping[str, Any]) -> float:
    """Root-mean-square distance of the last sample's points from captured positions (``{"<index>": [x, y, z]}``)."""
    final = np.asarray(final, dtype=np.float64).reshape(-1, 3)
    try:
        idx = np.array([int(k) for k in points], dtype=np.int64)
        want = np.array([numbers(v, 3, "params.target points") for v in points.values()])
    except (TypeError, ValueError):
        P.fail("params.target points maps a point index to [x, y, z]")
    if (idx < 0).any() or (idx >= len(final)).any():
        P.fail(f"params.target points name indices from 0 to {len(final) - 1}")
    return float(np.sqrt(np.mean(np.sum((final[idx] - want) ** 2, axis=1))))


def point_objective(final: np.ndarray, points: Mapping[str, Any]) -> float:
    """Squared point RMS over a centimetre squared, beside the measures' relative squares (0 without points)."""
    return (point_rms(final, points) / 0.01) ** 2 if points else 0.0


def drive(spec: Mapping[str, Any], kind: str, simulate_rows: Callable[[list[dict[str, Any]]], dict[str, Any]],
          op: str) -> dict[str, Any]:
    """Rows, or a fit over rows, then the three common outputs (and ``out/fit.json`` for a fit)."""
    started = time.perf_counter()
    params = dict(spec["params"])
    fit_doc = None
    if params.get("fit"):
        name = params["fit"]
        if name not in VARY[kind] or name == "seed":
            P.fail(f"params.fit is one of {', '.join(v for v in VARY[kind] if v != 'seed')}")
        doc = read_json(params.get("target"), TARGET, "target")
        target, points = doc.get("measures") or {}, doc.get("points") or {}
        if not isinstance(target, dict) or not isinstance(points, dict) or not (target or points):
            P.fail("params.target names measures to match ({\"measures\": {\"<name>\": value}}) or, for cloth.sim, "
                   "point positions ({\"points\": {\"<index>\": [x, y, z]}})")
        if points and kind != "cloth":
            P.fail("params.target points are read by cloth.sim only")
        bounds = numbers(params.get("bounds"), 2, "params.bounds")
        if not bounds[0] < bounds[1]:
            P.fail("params.bounds is [low, high] with low below high")
        evals = int(params.get("max_evals", 20))
        base = {k: v for k, v in params.items() if k not in ("vary", "values")}
        base["count"] = 1

        def one(x: float) -> tuple[float, Any]:
            out = simulate_rows([{**base, name: x}])
            return objective(out["measures"][0], target) + point_objective(out["final"][0], points), out

        x, result, seen = golden(one, float(bounds[0]), float(bounds[1]), evals)
        if result is None:
            P.fail("no fit run produced every target measure", "FIT_NO_MEASURE")
        fit_doc = {"param": name, "value": rnd(x, 9),
                   "objective": rnd(objective(result["measures"][0], target) + point_objective(result["final"][0], points), 9),
                   "points_rms_m": rnd(point_rms(result["final"][0], points), 9) if points else None,
                   "target": target, "got": {k: result["measures"][0].get(k) for k in target},
                   "evals": [[rnd(a, 9), rnd(b, 9)] for a, b in seen]}
        rows = [{**base, name: x}]
    else:
        rows = rows_of(params, kind)
        result = simulate_rows(rows)
    ids = [f"r{i}" for i in range(len(rows))]
    measured = result["measures"]
    doc = P.measures_bytes(result["names"], ids, measured)
    P.OUT.mkdir(exist_ok=True)
    arrays = {"row_id": np.asarray(ids), **result["arrays"]}
    P.write_trace(arrays, P.OUT / "rows.npz")
    (P.OUT / "measures.json").write_bytes(doc)
    if fit_doc is not None:
        (P.OUT / "fit.json").write_text(json.dumps(fit_doc, sort_keys=True, indent=1))
    for write in result.get("writers", ()):
        write()
    output = P.arrays_hash(arrays)
    output.update(doc)
    final = np.asarray(result["final"], dtype=np.float64)
    report = {"op": op, "engine": result["engine"], "versions": {"numpy": np.__version__},
              "rows": len(rows), "verdicts": [m["verdict"] for m in measured], "fit": fit_doc,
              "determinism": "NumPy, whatever the number of threads: the same call repeats to the bit",
              "s_call": round(time.perf_counter() - started, 4), **result.get("report", {}),
              "state_hash": P.state_hash(final, np.zeros(1)), "output_hash": output.hexdigest()}
    (P.OUT / "report.json").write_text(json.dumps(report, sort_keys=True, indent=1, default=str))
    return report


def side_by_side(run: Callable[[Any, int], Any], rows: Sequence[Any]) -> list[Any]:
    """Every row's result in order, each row in a process of its own when there is more than one."""
    cores = len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else 1
    if len(rows) == 1 or cores == 1:
        return [run(r, min(cores, THREADS_MAX)) for r in rows]
    import multiprocessing  # noqa: PLC0415
    made = {}
    with ThreadPoolExecutor(min(cores, len(rows))) as crew:
        context = multiprocessing.get_context("fork")

        def one(k: int) -> None:
            near, far = context.Pipe(duplex=False)

            def work() -> None:
                try:
                    far.send((True, run(rows[k], max(1, min(cores // len(rows), THREADS_MAX)))))
                except P.PhysicsFailure as e:
                    far.send((False, (str(e), e.code)))
                finally:
                    far.close()
            child = context.Process(target=work)
            child.start()
            far.close()
            try:
                made[k] = near.recv()
            except EOFError:
                made[k] = (False, (f"row {k} stopped without a result (exit {child.exitcode}): it may have run out of memory", None))
            child.join()
        list(crew.map(one, range(len(rows))))
    for k in range(len(rows)):
        if not made[k][0]:
            P.fail(*made[k][1])
    return [made[k][1] for k in range(len(rows))]


def work_check(rows: int, points: int, steps: int, params: Mapping[str, Any]) -> None:
    runs = int(params.get("max_evals", 20)) if params.get("fit") else rows
    if runs * points * steps > WORK_MAX:
        P.fail(f"{runs} runs of {points:,} points for {steps:,} steps is past {WORK_MAX:,} point steps a call: "
               "split the rows over calls started together")


# -- cloth.sim -----------------------------------------------------------------------------------------------------

def _parse_point(value: Any, nx: int, total: int, message: str) -> int:
    try:
        if isinstance(value, list):
            if len(value) != 2:
                raise ValueError
            p = int(value[1]) * nx + int(value[0])
        elif isinstance(value, bool):
            raise ValueError
        else:
            p = int(value)
    except (TypeError, ValueError):
        P.fail(message)
    if not 0 <= p < total:
        P.fail(message)
    return p


def _parse_point_list(values: Any, nx: int, total: int, where: str) -> np.ndarray:
    if not isinstance(values, (list, tuple)) or not values:
        P.fail(f"{where}: points is a non-empty list of point indices (or [column, row])")
    msg = f"{where}: each entry in points is a valid point index (or [column, row])"
    return np.asarray(sorted({_parse_point(v, nx, total, msg) for v in values}), dtype=np.int64)


def _pad_compliance(value: Any, where: str) -> float:
    try:
        comp = float(value)
    except (TypeError, ValueError):
        P.fail(f"{where}: pad_compliance is a finite number >= 0 (m/N)")
    if not math.isfinite(comp) or comp < 0.0:
        P.fail(f"{where}: pad_compliance is a finite number >= 0 (m/N)")
    return comp


def _pad_weights(coords: np.ndarray, ref: np.ndarray) -> np.ndarray:
    """Radial coupling weights in [0.5, 1.0]: strongest at pad centre, smoothly shared to the rim."""
    dists = np.linalg.norm(coords - ref, axis=1)
    dmax = float(np.max(dists, initial=0.0))
    if dmax <= 1e-12:
        return np.ones(len(coords), dtype=np.float64)
    return 1.0 - 0.5 * (dists / dmax) ** 2


def _resolve_pad_patch(x: np.ndarray, doc: Mapping[str, Any], nx: int, where: str) -> tuple[np.ndarray, np.ndarray, float | None]:
    has_pad_r = doc.get("pad_radius_m") is not None
    has_pts = doc.get("points") is not None
    if has_pad_r and has_pts:
        P.fail(f"{where}: set points or pad_radius_m, not both")
    if has_pts:
        patch = _parse_point_list(doc["points"], nx, len(x), where)
        if "point" in doc and doc["point"] is not None:
            ref_pt = _parse_point(doc["point"], nx, len(x), f"{where}: point is a valid index (or [column, row])")
            ref = x[ref_pt].copy()
        else:
            ref = np.mean(x[patch], axis=0)
        return patch, ref, None
    if "point" not in doc or doc["point"] is None:
        P.fail(f"{where}: name point (with optional pad_radius_m) or points")
    center = _parse_point(doc["point"], nx, len(x), f"{where}: point is a valid index (or [column, row])")
    ref = x[center].copy()
    if not has_pad_r:
        return np.asarray([center], dtype=np.int64), ref, None
    try:
        pad_r = float(doc["pad_radius_m"])
    except (TypeError, ValueError):
        P.fail(f"{where}: pad_radius_m is a finite number >= 0 (m)")
    if not math.isfinite(pad_r) or pad_r < 0.0:
        P.fail(f"{where}: pad_radius_m is a finite number >= 0 (m)")
    patch = np.flatnonzero(np.linalg.norm(x - ref, axis=1) <= pad_r + 1e-12)
    if not len(patch):
        patch = np.asarray([center], dtype=np.int64)
    return patch.astype(np.int64), ref, pad_r


def cloth_setup(scene: Mapping[str, Any], params: Mapping[str, Any]) -> dict[str, Any]:
    c = scene.get("cloth") or {}
    shape = c.get("shape", "sheet")
    origin = numbers(c.get("origin", [0, 0, 1]), 3, "scene cloth.origin")
    preset = params.get("preset") or ("rope" if shape == "rope" else "cotton")
    if preset not in CLOTH_PRESETS:
        P.fail(f"params.preset is one of {', '.join(CLOTH_PRESETS)}")
    density, stretch, bend, damping = CLOTH_PRESETS[preset]
    if shape == "rope":
        segs = int(c.get("segments", 40))
        length = float(c.get("length", 1.0))
        if not 2 <= segs <= CLOTH_POINTS_MAX - 1 or not 0 < length <= 100:
            P.fail(f"scene cloth.segments is 2 to {CLOTH_POINTS_MAX - 1} and length 0 to 100 m")
        nx, ny, spacing = segs + 1, 1, length / segs
        x = origin + np.c_[np.arange(nx) * spacing, np.zeros(nx), np.zeros(nx)]
        mass = np.full(nx, density * spacing)
        idx = np.arange(nx)
        stretch_e = np.c_[idx[:-1], idx[1:]]
        bend_e = np.c_[idx[:-2], idx[2:]]
        tris = np.zeros((0, 3), np.int64)
        pins = {"none": [], "start": [0], "ends": [0, nx - 1]}.get(c.get("pins", "start"))
    else:
        size = numbers(c.get("size", [1, 1]), 2, "scene cloth.size")
        res = c.get("resolution", [24, 24])
        nx, ny = int(res[0]), int(res[1])
        if nx < 2 or ny < 2 or nx * ny > CLOTH_POINTS_MAX or (size <= 0).any():
            P.fail(f"scene cloth.resolution is at least 2 x 2 points and at most {CLOTH_POINTS_MAX:,}; size positive")
        spacing = float(min(size[0] / (nx - 1), size[1] / (ny - 1)))
        u, v = np.meshgrid(np.linspace(0, size[0], nx), np.linspace(0, size[1], ny))
        vertical = c.get("orient", "vertical") == "vertical"
        x = origin + (np.c_[u.ravel(), np.zeros(u.size), -v.ravel()] if vertical
                      else np.c_[u.ravel(), v.ravel(), np.zeros(u.size)])
        mass = np.full(nx * ny, density * size[0] * size[1] / (nx * ny))
        g = np.arange(nx * ny).reshape(ny, nx)
        stretch_e = np.r_[np.c_[g[:, :-1].ravel(), g[:, 1:].ravel()], np.c_[g[:-1].ravel(), g[1:].ravel()],
                          np.c_[g[:-1, :-1].ravel(), g[1:, 1:].ravel()], np.c_[g[:-1, 1:].ravel(), g[1:, :-1].ravel()]]
        bend_e = np.r_[np.c_[g[:, :-2].ravel(), g[:, 2:].ravel()], np.c_[g[:-2].ravel(), g[2:].ravel()]]
        tris = np.r_[np.c_[g[:-1, :-1].ravel(), g[:-1, 1:].ravel(), g[1:, 1:].ravel()],
                     np.c_[g[:-1, :-1].ravel(), g[1:, 1:].ravel(), g[1:, :-1].ravel()]]
        pins = {"none": [], "top": list(g[0]), "corners": [int(g[0, 0]), int(g[0, -1])],
                "four_corners": [int(g[0, 0]), int(g[0, -1]), int(g[-1, 0]), int(g[-1, -1])]}.get(
            c.get("pins", "top" if vertical else "none"))
    if pins is None:
        P.fail("scene cloth.pins is none, start or ends for a rope; none, top, corners or four_corners for a sheet")
    anchors = []
    pad_anchors = []
    pad_anchor_meta = []
    for k, a in enumerate(scene.get("anchors") or []):
        where = f"scene anchors[{k}]"
        if not isinstance(a, Mapping) or len(a.get("path") or []) < 1:
            P.fail("scene anchors[].point is a point index (or [column, row]) and path [[t, x, y, z], ...]")
        path = np.asarray(a["path"], dtype=np.float64)
        if path.ndim != 2 or path.shape[1] != 4 or not np.isfinite(path).all():
            P.fail("scene anchors[].point is a point index (or [column, row]) and path [[t, x, y, z], ...]")
        coupling = a.get("coupling", "rigid")
        if coupling not in ("rigid", "distributed"):
            P.fail(f"{where}: coupling is rigid or distributed")
        has_pad_r = a.get("pad_radius_m") is not None
        has_pts = a.get("points") is not None
        if not has_pad_r and not has_pts and coupling == "rigid":
            if "point" not in a:
                P.fail("scene anchors[].point is a point index (or [column, row]) and path [[t, x, y, z], ...]")
            p = _parse_point(a["point"], nx, len(x), "scene anchors[].point is a point index (or [column, row]) and path [[t, x, y, z], ...]")
            anchors.append((p, path))
            continue
        patch, ref, pad_r = _resolve_pad_patch(x, a, nx, where)
        pad_anchor_meta.append({"points": patch.tolist(), "coupling": coupling, "pad_radius_m": pad_r})
        if coupling == "rigid":
            for q in patch.tolist():
                shifted = path.copy()
                shifted[:, 1:4] += x[q] - ref
                anchors.append((q, shifted))
        else:
            pad_comp = _pad_compliance(a.get("pad_compliance", 5e-2), where)
            pad_anchors.append({"patch": patch, "offsets": x[patch] - ref, "weights": _pad_weights(x[patch], ref),
                                "path": path, "pad_compliance": pad_comp, "pad_radius_m": pad_r})
    return {"shape": shape, "x": x, "mass": mass, "stretch_e": stretch_e, "bend_e": bend_e, "tris": tris,
            "pins": sorted(set(int(p) for p in pins) | {p for p, _ in anchors}), "anchors": anchors,
            "pad_anchors": pad_anchors, "pad_anchor_meta": pad_anchor_meta,
            "spacing": spacing, "nx": nx, "ny": ny, "preset": preset,
            "defaults": {"density": density, "stretch_compliance": stretch, "bend_compliance": bend,
                         "damping": damping}}


def capsules_at(scene: Mapping[str, Any], t: float) -> list[tuple[np.ndarray, np.ndarray, float]]:
    """The scene's capsules at time ``t``: each {"a": [x, y, z], "b": [x, y, z], "r": metres, "path": [[t, dx, dy, dz],
    ...]} is a segment with a radius (a limb, a torso, a neck: a moving body drawn as capsules, as game cloth does),
    carried by its optional path's offset, so cloth can drape over and be dragged by a body in motion."""
    out = []
    for k, c in enumerate(scene.get("capsules") or []):
        try:
            a, b, r = np.asarray(c["a"], float), np.asarray(c["b"], float), float(c["r"])
            path = c.get("path")
            if a.shape != (3,) or b.shape != (3,) or not (r > 0) or not np.isfinite([*a, *b, r]).all():
                raise ValueError
            if path:
                if np.asarray(path, float).shape[1:] != (4,):
                    raise ValueError
                shift = path_at(path, t)
                a, b = a + shift, b + shift
        except (KeyError, TypeError, ValueError, IndexError):
            P.fail(f"scene capsules[{k}] is {{a: [x, y, z], b: [x, y, z], r > 0, path: [[t, dx, dy, dz], ...] (optional)}}")
        out.append((a, b, r))
    return out


def capsule_gaps(x: np.ndarray, a: np.ndarray, b: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Each point's offset from its nearest point on the segment a-b, and that offset's length."""
    ab = b - a
    u = np.clip((x - a) @ ab / max(float(ab @ ab), 1e-12), 0.0, 1.0)
    d = x - (a + u[:, None] * ab)
    return d, np.linalg.norm(d, axis=1)


def grip_at(g: Mapping[str, Any], t: float) -> tuple[np.ndarray, np.ndarray]:
    import sph_fluid as F  # noqa: PLC0415
    pos, quat = g["body"].pose(t)
    return pos, F.matrix(quat)


def cloth_collide(x: np.ndarray, prev: np.ndarray, scene: Mapping[str, Any], friction: float, thick: float,
                  t: float = 0.0, solids: Sequence[Mapping[str, Any]] = (), h: float = 0.0) -> None:
    def contact(mask: np.ndarray, normal: np.ndarray, depth: np.ndarray) -> None:
        if not mask.any():
            return
        x[mask] += normal[mask] * depth[mask, None]
        d = x[mask] - prev[mask]
        dn = np.einsum("ij,ij->i", d, normal[mask])[:, None] * normal[mask]
        x[mask] = prev[mask] + dn + (1 - friction) * (d - dn)

    if scene.get("floor") is not None:
        depth = float(scene["floor"]) + thick * 0.5 - x[:, 2]
        n = np.zeros_like(x)
        n[:, 2] = 1
        contact(depth > 0, n, np.maximum(depth, 0))
    for s in scene.get("spheres") or []:
        c, r = np.asarray(s[:3], float), float(s[3]) + thick * 0.5
        d = x - c
        dist = np.linalg.norm(d, axis=1)
        n = d / np.maximum(dist, 1e-12)[:, None]
        contact(dist < r, n, r - dist)
    for b in scene.get("boxes") or []:
        lo, hi = np.asarray(b[:3], float) - thick * 0.5, np.asarray(b[3:], float) + thick * 0.5
        inside = ((x > lo) & (x < hi)).all(axis=1)
        if inside.any():
            gaps = np.c_[x - lo, hi - x]
            k = np.argmin(gaps, axis=1)
            n = np.zeros_like(x)
            axis = k % 3
            n[np.arange(len(x)), axis] = np.where(k < 3, -1.0, 1.0)
            contact(inside, n, gaps[np.arange(len(x)), k])
    for a, b, r in capsules_at(scene, t):
        d, dist = capsule_gaps(x, a, b)
        r += thick * 0.5
        contact(dist < r, d / np.maximum(dist, 1e-12)[:, None], r - dist)
    for s in solids:
        pos, turned = grip_at(s, t)
        local = (x - pos) @ turned
        gap, normal = s["solid"].at(local)
        hit = np.flatnonzero(gap < thick * 0.5)
        if not len(hit):
            continue
        # rub against the solid where it is now: what it moved this substep carries the cloth along
        before, was = grip_at(s, max(t - h, 0.0))
        base = prev[hit] + (local[hit] @ turned.T + pos) - (local[hit] @ was.T + before)
        n = normal[hit] @ turned.T
        x[hit] += n * (thick * 0.5 - gap[hit])[:, None]
        d = x[hit] - base
        dn = np.einsum("ij,ij->i", d, n)[:, None] * n
        x[hit] = base + dn + (1 - (friction if s["friction"] is None else s["friction"])) * (d - dn)


def cloth_penetration(x: np.ndarray, scene: Mapping[str, Any], t: float = 0.0, solids: Sequence[Mapping[str, Any]] = ()) -> float:
    worst = 0.0
    for s in solids:
        pos, turned = grip_at(s, t)
        worst = max(worst, float(np.max(-s["solid"].at((x - pos) @ turned)[0], initial=0)))
    if scene.get("floor") is not None:
        worst = max(worst, float(np.max(float(scene["floor"]) - x[:, 2], initial=0)))
    for s in scene.get("spheres") or []:
        worst = max(worst, float(np.max(float(s[3]) - np.linalg.norm(x - np.asarray(s[:3], float), axis=1), initial=0)))
    for b in scene.get("boxes") or []:
        lo, hi = np.asarray(b[:3], float), np.asarray(b[3:], float)
        gaps = np.min(np.c_[x - lo, hi - x], axis=1)
        worst = max(worst, float(np.max(gaps, initial=0)))
    for a, b, r in capsules_at(scene, t):
        worst = max(worst, float(np.max(r - capsule_gaps(x, a, b)[1], initial=0)))
    return worst


def grips(scene: Mapping[str, Any], params: Mapping[str, Any], inputs: Sequence[str],
          setup: Mapping[str, Any] | None = None) -> tuple[list, list]:
    """The scene's grips and mesh colliders. Both move like a container of ``fluid.sph``: ``path`` is a schedule of
    {t, pos, euler_deg or quat} about ``pivot``, or ``body`` names a body of params.trace."""
    held, solids = scene.get("grasps") or [], scene.get("meshes") or []
    if not (held or solids):
        if params.get("trace"):
            P.fail("params.trace moves nothing: name its body in scene grasps[].body or meshes[].body")
        return [], []
    import sph_fluid as F  # noqa: PLC0415 - its motion code; it imports this file
    from mesh_solid import Solid  # noqa: PLC0415
    move = ("pos", "euler_deg", "quat", "path", "pivot", "body")
    out: tuple[list, list] = ([], [])
    for kind, docs, own in ((0, held, {"radius", "pad_radius_m", "points", "coupling", "pad_compliance", "start", "stop"}),
                            (1, solids, {"mesh", "friction"})):
        for k, doc in enumerate(docs):
            where = f"scene {('grasps', 'meshes')[kind]}[{k}]"
            if not isinstance(doc, Mapping) or set(doc) - own - set(move):
                P.fail(f"{where} takes {', '.join((*sorted(own), *move))}")
            body = F.Body({"shape": "cup", "name": where, **{key: doc[key] for key in move if key in doc}}, k, [])
            if kind == 0:
                if "radius" in doc and "pad_radius_m" in doc:
                    P.fail(f"{where}: set radius or pad_radius_m, not both")
                if "points" in doc and ("radius" in doc or "pad_radius_m" in doc):
                    P.fail(f"{where}: set points or radius/pad_radius_m, not both")
                coupling = doc.get("coupling", "rigid")
                if coupling not in ("rigid", "distributed"):
                    P.fail(f"{where}: coupling is rigid or distributed")
                pad_comp = _pad_compliance(doc.get("pad_compliance", 5e-2), where)
                start, stop = float(doc.get("start", 0)), float(doc.get("stop", math.inf))
                if not (0 <= start < stop):
                    P.fail(f"{where}: radius (m) of the patch it closes on, and start before stop (s)")
                if "points" in doc:
                    if setup is None:
                        P.fail(f"{where}: explicit grasp points need cloth setup")
                    pts = _parse_point_list(doc["points"], setup["nx"], len(setup["x"]), where)
                    out[0].append({"where": where, "body": body, "radius": None, "points": pts,
                                   "coupling": coupling, "pad_compliance": pad_comp, "start": start, "stop": stop})
                else:
                    r_raw = doc["pad_radius_m"] if "pad_radius_m" in doc else doc.get("radius", 0)
                    r = float(r_raw)
                    if not (math.isfinite(r) and r > 0):
                        P.fail(f"{where}: radius (m) of the patch it closes on, and start before stop (s)")
                    out[0].append({"where": where, "body": body, "radius": r, "points": None,
                                   "coupling": coupling, "pad_compliance": pad_comp, "start": start, "stop": stop})
            else:
                if doc.get("mesh") not in inputs:
                    P.fail(f"{where}: mesh names a .obj or .stl among the call's inputs")
                friction = doc.get("friction")
                out[1].append({"body": body, "solid": Solid(*F.read_mesh(doc["mesh"]), where),
                               "friction": None if friction is None else float(friction)})
    F.follow_trace([g["body"] for side in out for g in side], params)
    return out


#: From this many passes times points on, a default run goes to ``cloth_averaged.py``: below it numba's compiling costs
#: more than NumPy's own loop. A pass costs NumPy about as much as 1,000 points do, however few points there are.
AVERAGED_WORK = 40_000_000


ENGINES = {None: "numpy XPBD (Jacobi, averaged)", "cloth_averaged.py": "numba XPBD (Jacobi, averaged)",
           "cloth_swept.py": "numba XPBD (Gauss-Seidel, coloured)"}


def compiled_solver(scene: Mapping[str, Any], setup: Mapping[str, Any], swept: bool, passes: int) -> str | None:
    """The compiled file one row runs in, or None for the NumPy loop."""
    has_dist = bool(setup.get("pad_anchors")) or any(g.get("coupling") == "distributed" for g in setup["grasps"])
    has_pts_grasp = any(g.get("points") is not None for g in setup["grasps"])
    if swept:
        if has_dist or has_pts_grasp:
            P.fail("distributed pad coupling and explicit grasp point groups use the default jacobi solver")
        return "cloth_swept.py"
    worth = KERNEL_PYTHON and not setup["grasps"] and not setup["solids"] and not has_dist
    return "cloth_averaged.py" if worth and passes * (1000 + len(setup["x"])) >= AVERAGED_WORK else None


def sweep(scene: Mapping[str, Any], setup: Mapping[str, Any], held: dict[str, Any], solver: str) -> dict[str, np.ndarray]:
    """One row by a compiled solver: every moving part's place at every substep, then ``solver``."""
    if not KERNEL_PYTHON:
        P.fail("solver gauss_seidel needs the interpreter that holds numba: this command names none", "TOOL_MISSING")
    times = np.arange(held["steps"] * held["substeps"] + 1) * held["h"]

    def tracks(movers: Sequence[Mapping[str, Any]]) -> tuple[np.ndarray, np.ndarray]:
        poses = [[grip_at(g, float(t)) for t in (times if g["body"].moving else times[:1])] for g in movers]
        pos, turned = np.zeros((len(times), len(movers), 3)), np.zeros((len(times), len(movers), 3, 3))
        for k, track in enumerate(poses):
            pos[:, k], turned[:, k] = np.array([p for p, _ in track]), np.array([r for _, r in track])
        return pos, turned

    grips_pos, grips_R = tracks(setup["grasps"])
    solids_pos, solids_R = tracks(setup["solids"])
    gaps = [s["solid"].gap for s in setup["solids"]]
    starts = np.cumsum([0] + [g.size for g in gaps])
    capsules = [capsules_at(scene, float(t)) for t in (times if scene.get("capsules") else times[:0])]
    caps = len(scene.get("capsules") or [])
    folder = Path(tempfile.mkdtemp(prefix="cloth"))
    np.savez(folder / "scene.npz", **held, anchors=np.array([p for p, _ in setup["anchors"]], np.int64),
             anchor_at=np.array([[path_at(path, float(t)) for _, path in setup["anchors"]] for t in times[1:]]).reshape(len(times) - 1, -1, 3),
             floor=-1e30 if scene.get("floor") is None else float(scene["floor"]),
             spheres=np.asarray(scene.get("spheres") or [], float).reshape(-1, 4),
             boxes=np.asarray(scene.get("boxes") or [], float).reshape(-1, 6),
             cap_a=np.array([[c[0] for c in at] for at in capsules]).reshape(-1, caps, 3) if caps else np.zeros((len(times), 0, 3)),
             cap_b=np.array([[c[1] for c in at] for at in capsules]).reshape(-1, caps, 3) if caps else np.zeros((len(times), 0, 3)),
             cap_r=np.array([c[2] for c in capsules[0]], float) if caps else np.zeros(0),
             gaps=np.concatenate([g.ravel() for g in gaps]) if gaps else np.zeros(0),
             gap_meta=np.array([[a, *g.shape] for a, g in zip(starts, gaps)], np.int64).reshape(-1, 4),
             gap_low=np.array([s["solid"].lo for s in setup["solids"]], float).reshape(-1, 3),
             gap_cell=np.array([s["solid"].h for s in setup["solids"]], float),
             solid_pos=solids_pos, solid_R=solids_R,
             solid_friction=np.array([held["friction"] if s["friction"] is None else s["friction"] for s in setup["solids"]], float),
             grip_pos=grips_pos, grip_R=grips_R, **{f"grip_{k}": np.array([g[k] for g in setup["grasps"]], float)
                                                   for k in ("radius", "start", "stop")})
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), solver)
    done = subprocess.run([KERNEL_PYTHON[0], "-I", here, str(folder)], capture_output=True, text=True)
    refused = folder / "refused.json"
    if refused.exists():
        P.fail(json.loads(refused.read_text()))
    if done.returncode or not (folder / "result.npz").exists():
        P.fail(f"the compiled cloth solver stopped (exit {done.returncode}): {done.stderr.strip()[-300:]}")
    with np.load(folder / "result.npz") as z:
        made = {k: z[k] for k in z.files}
    shutil.rmtree(folder, ignore_errors=True)
    return made


def cloth_row(scene: Mapping[str, Any], setup: Mapping[str, Any], p: Mapping[str, Any], threads: int = 1) -> dict[str, Any]:
    d = setup["defaults"]
    density = float(p.get("density", d["density"]))
    stretch_c = float(p.get("stretch_compliance", d["stretch_compliance"]))
    bend_c = float(p.get("bend_compliance", d["bend_compliance"]))
    damping = float(p.get("damping", d["damping"]))
    friction = float(p.get("friction", scene.get("friction", 0.5)))
    steps, dt = int(p["steps"]), float(p.get("dt", 1 / 60))
    swept = p.get("solver") == "gauss_seidel"
    subs, iters = int(p.get("substeps", 64 if swept else 8)), int(p.get("iterations", 1 if swept else 4))
    stride = int(p.get("stride", max(1, steps // 100)))
    gravity = numbers(p.get("gravity", [0, 0, -9.81]), 3, "params.gravity")
    wind = numbers(p.get("wind", [0, 0, 0]), 3, "params.wind")
    self_col = bool(p.get("self_collision", setup["shape"] != "rope"))
    thick = float(p.get("thickness", 0.5 * setup["spacing"]))
    if not 0 < thick < setup["spacing"]:
        P.fail("params.thickness is above 0 and below the spacing between neighbouring points")
    rng = np.random.default_rng(int(p.get("seed", 0)))
    x = setup["x"] + rng.normal(0, 0.01 * setup["spacing"], setup["x"].shape)
    x[setup["pins"]] = setup["x"][setup["pins"]]
    v = np.zeros_like(x)
    mass = setup["mass"] * density / d["density"]
    w = 1.0 / mass
    w[setup["pins"]] = 0.0
    edges = np.r_[setup["stretch_e"], setup["bend_e"]]
    comp = np.r_[np.full(len(setup["stretch_e"]), stretch_c), np.full(len(setup["bend_e"]), bend_c)]
    rest = np.linalg.norm(setup["x"][edges[:, 0]] - setup["x"][edges[:, 1]], axis=1)
    degree = np.maximum(np.bincount(edges.ravel(), minlength=len(x)), 1)[:, None]
    h = dt / subs
    alpha = comp / (h * h)
    free = w.copy()
    grasps, solids = setup["grasps"], setup["solids"]
    pad_anchors = setup.get("pad_anchors") or ()
    holds: dict[int, tuple[np.ndarray, np.ndarray, str, np.ndarray | None, float]] = {}
    held_by: list[int] = [0] * len(grasps)
    tris = setup["tris"]
    static = np.asarray(sorted(set(setup["pins"]) - {pt for pt, _ in setup["anchors"]}), np.int64)
    samples, strain_max = [x.copy()], 0.0
    ns = len(setup["stretch_e"])
    solver = compiled_solver(scene, setup, swept, steps * subs * iters)
    if solver:
        made = sweep(scene, setup, {"x": x, "mass": mass, "w": w, "edges": edges, "rest": rest, "alpha": alpha, "tris": tris,
                                    "static": static, "stretch": ns, "steps": steps, "substeps": subs, "iterations": iters,
                                    "stride": stride, "h": h, "thick": thick, "friction": friction, "damping": damping,
                                    "gravity": gravity, "wind": wind, "self": self_col, "threads": threads}, solver)
        samples, x, v, strain_max = list(made["pos"]), made["x"], made["v"], float(made["strain_max"])
        held_by = made["grasped"].tolist()
    for step in range(0 if solver else steps):
        for s in range(subs):
            t = (step * subs + s + 1) * h
            for k, g in enumerate(grasps):
                if k not in holds and not held_by[k] and g["start"] < t <= g["stop"]:
                    place, turned = grip_at(g, t - h)
                    local = (x - place) @ turned
                    if g.get("points") is not None:
                        patch = g["points"][w[g["points"]] > 0]
                        if not len(patch):
                            P.fail(f"{g['where']} closes at {g['start']} s on no free points: all named points are pinned or already held")
                    else:
                        dists = np.linalg.norm(local, axis=1)
                        patch = np.flatnonzero((dists <= g["radius"]) & (w > 0))
                        if not len(patch):
                            near = float(np.min(dists))
                            P.fail(f"{g['where']} closes at {g['start']} s on nothing: the nearest point is {near:.3f} m from it, "
                                   f"and its radius is {g['radius']} m")
                    coupling = g.get("coupling", "rigid")
                    if coupling == "distributed":
                        ref_local = np.mean(local[patch], axis=0)
                        holds[k] = (patch, local[patch], coupling, _pad_weights(local[patch], ref_local), g["pad_compliance"])
                    else:
                        holds[k] = (patch, local[patch], "rigid", None, 0.0)
                        w[patch] = 0.0
                    held_by[k] = len(patch)
                elif k in holds and t > g["stop"]:
                    patch, _, coupling, _, _ = holds.pop(k)
                    if coupling == "rigid":
                        w[patch] = free[patch]
            f = np.zeros_like(x)
            if len(tris) and wind.any():
                a, b, c3 = x[tris[:, 0]], x[tris[:, 1]], x[tris[:, 2]]
                nrm = np.cross(b - a, c3 - a)
                area2 = np.linalg.norm(nrm, axis=1)
                n_hat = nrm / np.maximum(area2, 1e-12)[:, None]
                vrel = wind - (v[tris[:, 0]] + v[tris[:, 1]] + v[tris[:, 2]]) / 3
                force = (0.5 * area2 * np.einsum("ij,ij->i", n_hat, vrel))[:, None] * n_hat / 3
                for k in range(3):
                    np.add.at(f, tris[:, k], force)
            v[w > 0] += (gravity + f[w > 0] / mass[w > 0, None]) * h
            v *= max(0.0, 1 - damping * h)
            prev = x.copy()
            x = x + v * h
            for pt, path in setup["anchors"]:
                x[pt] = path_at(path, t)
            carried = []
            dist_tethers = []
            for k, (patch, local, coupling, weights, pad_comp) in holds.items():
                pos_g, rot_g = grip_at(grasps[k], t)
                where_g = local @ rot_g.T + pos_g
                if coupling == "distributed":
                    dist_tethers.append((patch, where_g, pad_comp / (h * h * weights)))
                else:
                    carried.append((patch, where_g))
                    x[patch] = where_g
            for pa in pad_anchors:
                target = path_at(pa["path"], t) + pa["offsets"]
                dist_tethers.append((pa["patch"], target, pa["pad_compliance"] / (h * h * pa["weights"])))
            lam = np.zeros(len(edges))
            pad_lams = [np.zeros_like(x[patch]) for patch, _, _ in dist_tethers]
            for _ in range(iters):
                dvec = x[edges[:, 0]] - x[edges[:, 1]]
                ln = np.linalg.norm(dvec, axis=1)
                n_hat = dvec / np.maximum(ln, 1e-12)[:, None]
                wsum = w[edges[:, 0]] + w[edges[:, 1]] + alpha
                dl = (-(ln - rest) - alpha * lam) / np.maximum(wsum, 1e-30)
                lam += dl
                corr = np.zeros_like(x)
                np.add.at(corr, edges[:, 0], (w[edges[:, 0]] * dl)[:, None] * n_hat)
                np.add.at(corr, edges[:, 1], -(w[edges[:, 1]] * dl)[:, None] * n_hat)
                x += 1.5 * corr / degree
                for k_t, (patch, target, pad_alpha) in enumerate(dist_tethers):
                    wp = w[patch, None]
                    ap = pad_alpha[:, None]
                    dl_t = (-(x[patch] - target) - ap * pad_lams[k_t]) / np.maximum(wp + ap, 1e-30)
                    pad_lams[k_t] += dl_t
                    x[patch] += wp * dl_t
                cloth_collide(x, prev, scene, friction, thick, t, solids, h)
                x[static] = prev[static]
                for patch, where in carried:
                    x[patch] = where
            if self_col:
                i, j = grid_pairs(x, thick)
                if len(i):
                    dv = x[i] - x[j]
                    dist = np.linalg.norm(dv, axis=1)
                    nh = dv / np.maximum(dist, 1e-12)[:, None]
                    ws = np.maximum(w[i] + w[j], 1e-30)
                    push = (thick - dist)[:, None] * nh
                    c2 = np.zeros_like(x)
                    np.add.at(c2, i, push * (w[i] / ws)[:, None])
                    np.add.at(c2, j, -push * (w[j] / ws)[:, None])
                    x += c2
            cloth_collide(x, prev, scene, friction, thick, t, solids, h)
            x[static] = prev[static]
            for pt, path in setup["anchors"]:
                x[pt] = path_at(path, t)
            for patch, where in carried:
                x[patch] = where
            v = (x - prev) / h
        if (step + 1) % stride == 0:
            samples.append(x.copy())
            if step + 1 >= steps * 0.1:
                ln = np.linalg.norm(x[edges[:ns, 0]] - x[edges[:ns, 1]], axis=1)
                strain_max = max(strain_max, float(np.max(np.abs(ln / rest[:ns] - 1))))
    pos = np.stack(samples)
    finite = bool(np.isfinite(pos).all())
    speed = float(np.mean(np.linalg.norm(v, axis=1))) if finite else math.inf
    ln = np.linalg.norm(x[edges[:ns, 0]] - x[edges[:ns, 1]], axis=1)
    strain = np.abs(ln / rest[:ns] - 1)
    pen = cloth_penetration(x, scene, steps * dt, solids) if finite else math.inf
    hits = 0
    if self_col and finite:
        i, j = grid_pairs(x, 0.5 * thick)
        hits = int(len(i))
    pin_z = float(np.mean(setup["x"][setup["pins"], 2])) if setup["pins"] else float(np.max(setup["x"][:, 2]))
    limit = float(p.get("stretch_limit", 0.1))
    settle = float(p.get("settle_speed", 0.02))
    checks = {"finite": finite, "stretch": finite and strain_max <= limit, "penetration": pen <= thick,
              "self_collision": hits == 0}
    if p.get("require_settled"):
        checks["settled"] = speed <= settle
    m = {"strain_max": rnd(strain_max), "strain_final_p95": rnd(np.percentile(strain, 95)) if finite else None,
         "penetration_max_m": rnd(pen), "self_hits": hits, "speed_final": rnd(speed),
         "settled": bool(speed <= settle), "sag_m": rnd(pin_z - float(np.min(x[:, 2]))) if finite else None,
         "kinetic_j": rnd(0.5 * float(np.sum(mass * np.sum(v * v, axis=1)))) if finite else None,
         "diverged": not finite, **verdict(checks)}
    if grasps:
        m["grasped_points"] = held_by
    if setup.get("pad_anchor_meta"):
        m["pad_anchor_points"] = [len(meta["points"]) for meta in setup["pad_anchor_meta"]]
        m["pad_anchor_coupling"] = [meta["coupling"] for meta in setup["pad_anchor_meta"]]
    if any(g.get("coupling") == "distributed" for g in grasps):
        m["grasp_coupling"] = [g.get("coupling", "rigid") for g in grasps]
    return {"pos": pos.astype(np.float32), "measures": m, "final": x, "solver": solver}


def cloth_simulate(spec: Mapping[str, Any]) -> dict[str, Any]:
    params = spec["params"]
    scene = read_json(params.get("scene"), SCENE, "scene")
    setup = cloth_setup(scene, params)
    setup["grasps"], setup["solids"] = grips(scene, params, spec.get("inputs") or [], setup=setup)
    steps = int(params["steps"])
    if not 1 <= steps <= STEPS_MAX:
        P.fail(f"params.steps is 1 to {STEPS_MAX:,}")
    work_check(len(rows_of(params, "cloth")) if not params.get("fit") else 1, len(setup["x"]),
               steps * (int(params.get("substeps", 64)) * int(params.get("iterations", 1)) if params.get("solver") == "gauss_seidel"
                        else int(params.get("substeps", 8)) * int(params.get("iterations", 4))), params)

    def rows(rs: list[dict[str, Any]]) -> dict[str, Any]:
        runs = side_by_side(lambda r, threads: cloth_row(scene, setup, r, threads), rs)

        def export() -> None:
            row = params.get("export_row")
            if row is None:
                return
            if not 0 <= int(row) < len(runs):
                P.fail(f"params.export_row is a row index from 0 to {len(runs) - 1}")
            folder = P.OUT / "cache"
            folder.mkdir(exist_ok=True)
            pos = runs[int(row)]["pos"]
            lines = [f"v {a:.6f} {b:.6f} {c:.6f}" for a, b, c in pos[-1]]
            lines += [f"f {a + 1} {b + 1} {c + 1}" for a, b, c in setup["tris"]]
            if not len(setup["tris"]):
                lines += [f"l {k + 1} {k + 2}" for k in range(len(pos[-1]) - 1)]
            (folder / "cloth.obj").write_text("\n".join(lines) + "\n")
            fps = 1.0 / (int(params.get("stride", max(1, steps // 100))) * float(params.get("dt", 1 / 60)))
            tracks = {f"p{k:05d}": {"pos": pos[:, k].astype(np.float64), "yaw": np.zeros(len(pos)), "radius": 0.0}
                      for k in range(pos.shape[1])}
            SC.write_tracks(folder / "tracks.json", SC.tracks_doc(fps, tracks))

        return {"names": ["cloth"], "measures": [r["measures"] for r in runs],
                "arrays": {"positions": np.stack([r["pos"] for r in runs]), "tris": setup["tris"].astype(np.int32),
                           "pins": np.asarray(setup["pins"], np.int32)},
                "final": np.stack([r["final"] for r in runs]), "writers": [export],
                "engine": ENGINES[runs[0]["solver"]],
                "report": {"shape": setup["shape"], "points": len(setup["x"]), "preset": setup["preset"],
                           "steps": steps, "units": {"length": "m", "time": "s"}}}

    return drive(spec, "cloth", rows, "cloth.sim")


# -- particles.cpu -------------------------------------------------------------------------------------------------

def _box_push(x: np.ndarray, lo: np.ndarray, hi: np.ndarray, r: float) -> np.ndarray:
    """Points inside the box grown by r pushed out through its nearest face; returns the push applied."""
    lo, hi = lo - r, hi + r
    inside = ((x > lo) & (x < hi)).all(axis=1)
    push = np.zeros_like(x)
    if inside.any():
        gaps = np.c_[x[inside] - lo, hi - x[inside]]
        k = np.argmin(gaps, axis=1)
        sub = np.zeros((int(inside.sum()), 2))
        sub[np.arange(len(k)), k % 2] = np.where(k < 2, -1.0, 1.0) * gaps[np.arange(len(k)), k]
        push[inside] = sub
    return push


def particles_row(scene: Mapping[str, Any], p: Mapping[str, Any]) -> dict[str, Any]:
    material = p.get("material", "water")
    if material not in MATERIALS:
        P.fail(f"params.material is one of {', '.join(MATERIALS)}")
    rho_area, kind, visc0, fric0, coh0 = MATERIALS[material]
    sp = float(p.get("spacing", 0.02))
    box = numbers(scene.get("box", [0, 0, 1, 1]), 4, "scene box")
    viscosity = float(p.get("viscosity", visc0))
    friction = float(p.get("friction", fric0))
    cohesion = float(p.get("cohesion", coh0))
    gravity = np.array([0.0, float(p.get("gravity_y", -9.81))])
    steps, dt, iters = int(p["steps"]), float(p.get("dt", 0.002)), int(p.get("iterations", 4))
    stride = int(p.get("stride", max(1, steps // 100)))
    rng = np.random.default_rng(int(p.get("seed", 0)))
    start = []
    for b in scene.get("blocks") or []:
        x0, y0, x1, y1 = numbers(b, 4, "scene blocks[]")
        gx, gy = np.meshgrid(np.arange(x0 + sp / 2, x1, sp), np.arange(y0 + sp / 2, y1, sp))
        start.append(np.c_[gx.ravel(), gy.ravel()])
    start = np.concatenate(start) if start else np.zeros((0, 2))
    inflow = scene.get("inflow") or []
    budget = sum(int(math.ceil(float(f["rate"]) * (min(float(f.get("stop", 1e9)), steps * dt)
                                                   - float(f.get("start", 0))))) for f in inflow if f.get("rate"))
    cap = len(start) + max(budget, 0)
    if cap == 0 or cap > PARTICLES_MAX:
        P.fail(f"blocks and inflow make 1 to {PARTICLES_MAX:,} particles (this scene: {cap:,})")
    x = np.zeros((cap, 2))
    x[: len(start)] = start + rng.normal(0, 0.01 * sp, start.shape)
    v = np.zeros_like(x)
    alive = np.zeros(cap, bool)
    alive[: len(start)] = True
    n_used, inflow_count, outflow = len(start), 0, 0
    carry = [0.0] * len(inflow)
    m_p = rho_area * sp * sp
    bodies = []
    for b in scene.get("bodies") or []:
        r = float(b["radius"])
        bodies.append({"r": r, "x": numbers(b["center"], 2, "scene bodies[].center").copy(), "v": np.zeros(2),
                       "m": float(b.get("density", 500.0)) * math.pi * r * r})
    circles = [numbers(c, 3, "scene circles[]") for c in scene.get("circles") or []]
    boxes = [numbers(b, 4, "scene boxes[]") for b in scene.get("boxes") or []]
    gates = scene.get("gates") or []
    drains = [numbers(d, 4, "scene drains[]") for d in scene.get("drains") or []]
    h = 2.0 * sp
    poly = 4.0 / (math.pi * h ** 8)
    spiky = -30.0 / (math.pi * h ** 5)
    lat = np.array([[i, j] for i in range(-3, 4) for j in range(-3, 4)], float) * sp
    r2 = np.sum(lat * lat, axis=1)
    near = r2 < h * h
    rho0 = float(np.sum(poly * (h * h - r2[near]) ** 3))
    rr = np.sqrt(r2[near & (r2 > 0)])
    gw = (spiky * (h - rr) ** 2)[:, None] * lat[near & (r2 > 0)] / rr[:, None] / rho0
    eps = 0.1 * float(np.sum(gw * gw) + np.sum(np.sum(gw, axis=0) ** 2))
    samples, alive_s, body_s = [], [], []
    pen_max = 0.0

    def bounds_and_obstacles(q: np.ndarray, t: float) -> None:
        nonlocal pen_max
        lo, hi = box[:2] + sp / 2, box[2:] - sp / 2
        np.clip(q, lo, hi, out=q)
        for cx, cy, cr in circles:
            d = q - (cx, cy)
            dist = np.linalg.norm(d, axis=1)
            inside = dist < cr + sp / 2
            if inside.any():
                q[inside] += d[inside] / np.maximum(dist[inside], 1e-12)[:, None] * (cr + sp / 2 - dist[inside])[:, None]
        for b in boxes:
            q += _box_push(q, b[:2], b[2:], sp / 2)
        for g in gates:
            off = path_at(g["path"], t) if g.get("path") else np.zeros(2)
            b = np.asarray(g["box"], float)
            q += _box_push(q, b[:2] + off, b[2:] + off, sp / 2)

    for step in range(steps):
        t = (step + 1) * dt
        for k, f in enumerate(inflow):
            if not float(f.get("start", 0)) <= t <= float(f.get("stop", 1e9)):
                continue
            carry[k] += float(f["rate"]) * dt
            new = min(int(carry[k]), cap - n_used)
            carry[k] -= int(carry[k])
            if new > 0:
                fb = numbers(f["box"], 4, "scene inflow[].box")
                x[n_used:n_used + new] = fb[:2] + rng.random((new, 2)) * (fb[2:] - fb[:2])
                v[n_used:n_used + new] = numbers(f.get("velocity", [0, 0]), 2, "scene inflow[].velocity")
                alive[n_used:n_used + new] = True
                n_used += new
                inflow_count += new
        idx = np.flatnonzero(alive)
        xa, va = x[idx], v[idx] + gravity * dt
        q = xa + va * dt
        for body in bodies:
            body["v"] = body["v"] + gravity * dt
            body["q"] = body["x"] + body["v"] * dt
        for _ in range(iters):
            if kind == "fluid":
                i, j = grid_pairs(q, h)
                d = q[i] - q[j]
                r2p = np.sum(d * d, axis=1)
                wij = poly * (h * h - r2p) ** 3
                rho = np.full(len(q), poly * h ** 6)
                np.add.at(rho, i, wij)
                np.add.at(rho, j, wij)
                c = np.maximum(rho / rho0 - 1, 0)
                rp = np.sqrt(r2p)
                grad = (spiky * (h - rp) ** 2 / np.maximum(rp, 1e-12))[:, None] * d / rho0
                gs = np.zeros_like(q)
                np.add.at(gs, i, grad)
                np.add.at(gs, j, -grad)
                g2 = np.sum(gs * gs, axis=1)
                np.add.at(g2, i, np.sum(grad * grad, axis=1))
                np.add.at(g2, j, np.sum(grad * grad, axis=1))
                lam = -c / (g2 + eps)
                dq = np.zeros_like(q)
                np.add.at(dq, i, (lam[i] + lam[j])[:, None] * grad)
                np.add.at(dq, j, -(lam[i] + lam[j])[:, None] * grad)
                q += dq
            else:
                i, j = grid_pairs(q, sp * (1.0 + (0.25 if cohesion > 0 else 0.0)))
                d = q[i] - q[j]
                dist = np.sqrt(np.sum(d * d, axis=1))
                n_hat = d / np.maximum(dist, 1e-12)[:, None]
                pen = sp - dist
                touch = pen > 0
                dq = np.zeros_like(q)
                cnt = np.zeros(len(q))
                corr = np.where(touch, 0.5 * pen, -0.5 * cohesion * np.maximum(-pen, 0))[:, None] * n_hat
                rel = (q[i] - xa[i]) - (q[j] - xa[j])
                tan = rel - np.sum(rel * n_hat, axis=1)[:, None] * n_hat
                tl = np.linalg.norm(tan, axis=1)
                stick = tl < friction * np.maximum(pen, 0)
                scale = np.where(stick, 1.0, np.minimum(friction * 0.8 * np.maximum(pen, 0) / np.maximum(tl, 1e-12), 1.0))
                fr = (0.5 * scale * touch)[:, None] * tan
                np.add.at(dq, i, corr - fr)
                np.add.at(dq, j, -corr + fr)
                np.add.at(cnt, i, 1)
                np.add.at(cnt, j, 1)
                q += 1.5 * dq / np.maximum(cnt, 1)[:, None]
                floor = box[1] + sp / 2
                low = q[:, 1] < floor
                if low.any() and friction > 0:
                    pen_f = floor - q[low, 1]
                    dx = q[low, 0] - xa[low, 0]
                    q[low, 0] = xa[low, 0] + np.where(np.abs(dx) < friction * pen_f, 0.0,
                                                      dx - np.sign(dx) * friction * 0.8 * pen_f)
            for body in bodies:
                d = q - body["q"]
                dist = np.linalg.norm(d, axis=1)
                reach = body["r"] + sp / 2
                hit = dist < reach
                if hit.any():
                    nh = d[hit] / np.maximum(dist[hit], 1e-12)[:, None]
                    pen_b = (reach - dist[hit])[:, None] * nh
                    wp, wb = 1 / m_p, 1 / body["m"]
                    q[hit] += pen_b * wp / (wp + wb)
                    body["q"] = body["q"] - np.sum(pen_b, axis=0) * wb / (wp + wb)
                lo, hi = box[:2] + body["r"], box[2:] - body["r"]
                body["q"] = np.clip(body["q"], lo, hi)
            bounds_and_obstacles(q, t)
        va = (q - xa) / dt
        if kind == "fluid" and viscosity > 0:
            i, j = grid_pairs(q, h)
            d = q[i] - q[j]
            wij = poly * (h * h - np.sum(d * d, axis=1)) ** 3 / rho0
            dv = np.zeros_like(va)
            np.add.at(dv, i, (va[j] - va[i]) * wij[:, None])
            np.add.at(dv, j, (va[i] - va[j]) * wij[:, None])
            va = va + min(viscosity, 1.0) * dv
        x[idx], v[idx] = q, va
        for body in bodies:
            body["v"] = (body["q"] - body["x"]) / dt
            body["x"] = body["q"]
        for dbox in drains:
            gone = alive & ((x >= dbox[:2]) & (x <= dbox[2:])).all(axis=1)
            outflow += int(gone.sum())
            alive[gone] = False
        if (step + 1) % stride == 0 or step == 0:
            samples.append(x.copy())
            alive_s.append(alive.copy())
            body_s.append(np.array([b["x"] for b in bodies]).reshape(len(bodies), 2))
    final = x[alive]
    finite = bool(np.isfinite(x).all())
    for cx, cy, cr in circles:
        pen_max = max(pen_max, float(np.max(cr - np.linalg.norm(final - (cx, cy), axis=1), initial=0)))
    for b in boxes:
        pen_max = max(pen_max, float(np.max(np.min(np.c_[final - b[:2], b[2:] - final], axis=1), initial=0)))
    lost = int(np.sum(~((final >= box[:2] - 1e-9) & (final <= box[2:] + 1e-9)).all(axis=1)))
    balanced = len(start) + inflow_count - outflow == int(alive.sum())
    m: dict[str, Any] = {"particles_final": int(alive.sum()), "inflow": inflow_count, "outflow": outflow,
                         "lost": lost, "mass_balanced": balanced, "penetration_max_m": rnd(pen_max),
                         "speed_max": rnd(np.max(np.linalg.norm(v[alive], axis=1), initial=0)) if finite else None,
                         "kinetic_j": rnd(0.5 * m_p * float(np.sum(v[alive] ** 2))) if finite else None,
                         "front_x": rnd(np.max(final[:, 0], initial=box[0])) if finite else None,
                         "top_y": rnd(np.max(final[:, 1], initial=box[1])) if finite else None,
                         "bodies": [[rnd(b["x"][0]), rnd(b["x"][1])] for b in bodies], "diverged": not finite}
    checks = {"finite": finite, "mass_balanced": balanced, "inside_box": lost == 0, "obstacles": pen_max <= sp / 2}
    if kind == "fluid" and finite and len(final):
        i, j = grid_pairs(final, h)
        d = final[i] - final[j]
        wij = poly * (h * h - np.sum(d * d, axis=1)) ** 3
        rho = np.full(len(final), poly * h ** 6)
        np.add.at(rho, i, wij)
        np.add.at(rho, j, wij)
        err = float(np.mean(np.maximum(rho / rho0 - 1, 0)))
        m["density_error_mean"] = rnd(err)
        checks["density"] = err <= float(p.get("density_tolerance", 0.05))
        m["repose_angle_deg"] = None
    else:
        m["density_error_mean"] = None
        m["repose_angle_deg"] = repose_angle(final, box, sp) if finite else None
    m.update(verdict(checks))
    return {"pos": np.stack(samples).astype(np.float32), "alive": np.stack(alive_s), "bodies": np.stack(body_s),
            "measures": m, "final": x}


def repose_angle(pos: np.ndarray, box: np.ndarray, sp: float) -> float | None:
    """The pile's flank slope in degrees: the top particle a column two spacings wide, fitted by a line on each
    side of the peak between 20 % and 80 % of its height; the mean of the sides that have three columns."""
    if len(pos) < 10:
        return None
    edges = np.arange(box[0], box[2] + 2 * sp, 2 * sp)
    col = np.clip(np.digitize(pos[:, 0], edges) - 1, 0, len(edges) - 2)
    top = np.full(len(edges) - 1, np.nan)
    for k in np.unique(col):
        top[k] = np.max(pos[col == k, 1])
    centres = (edges[:-1] + edges[1:]) / 2
    filled = ~np.isnan(top)
    if filled.sum() < 4:
        return None
    floor = box[1]
    peak = int(np.nanargmax(top))
    height = top[peak] - floor
    angles = []
    for side in (slice(None, peak + 1), slice(peak, None)):
        cx, ty = centres[side], top[side]
        ok = ~np.isnan(ty) & (ty - floor >= 0.2 * height) & (ty - floor <= 0.8 * height)
        if ok.sum() >= 3:
            slope = np.polyfit(cx[ok], ty[ok], 1)[0]
            angles.append(math.degrees(math.atan(abs(slope))))
    return rnd(sum(angles) / len(angles), 3) if angles else None


def particles_simulate(spec: Mapping[str, Any]) -> dict[str, Any]:
    params = spec["params"]
    scene = read_json(params.get("scene"), SCENE, "scene")
    steps = int(params["steps"])
    if not 1 <= steps <= STEPS_MAX:
        P.fail(f"params.steps is 1 to {STEPS_MAX:,}")

    def rows(rs: list[dict[str, Any]]) -> dict[str, Any]:
        runs = [particles_row(scene, r) for r in rs]
        work_check(len(rs) if not params.get("fit") else 1, max(len(r["final"]) for r in runs),
                   steps * int(params.get("iterations", 4)), params)
        width = max(r["pos"].shape[1] for r in runs)
        def pad(a: np.ndarray, fill: Any) -> np.ndarray:
            return np.pad(a, [(0, 0), (0, width - a.shape[1])] + [(0, 0)] * (a.ndim - 2), constant_values=fill)
        return {"names": ["particles"], "measures": [r["measures"] for r in runs],
                "arrays": {"positions": np.stack([pad(r["pos"], 0) for r in runs]),
                           "alive": np.stack([pad(r["alive"], False) for r in runs]),
                           "bodies": np.stack([r["bodies"] for r in runs]).astype(np.float32)},
                "final": np.concatenate([r["final"].ravel() for r in runs]),
                "engine": "numpy position-based fluids and granular contacts (2D)",
                "report": {"material": params.get("material", "water"), "steps": steps,
                           "units": {"length": "m", "time": "s"}}}

    return drive(spec, "particles", rows, "particles.cpu")


# -- waves.solve ---------------------------------------------------------------------------------------------------

def _mask(shape: tuple[int, int], dx: float, region: Mapping[str, Any]) -> np.ndarray:
    ny, nx = shape
    yy, xx = np.mgrid[0:ny, 0:nx]
    x, y = (xx + 0.5) * dx, (yy + 0.5) * dx
    if "box" in region:
        x0, y0, x1, y1 = region["box"]
        return (x >= x0) & (x <= x1) & (y >= y0) & (y <= y1)
    if "circle" in region:
        cx, cy, r = region["circle"]
        return (x - cx) ** 2 + (y - cy) ** 2 <= r * r
    P.fail("a scene media[] or walls[] region is {\"box\": [x0, y0, x1, y1]} or {\"circle\": [x, y, r]}")
    return np.zeros(shape, bool)


def waves_row(scene: Mapping[str, Any], p: Mapping[str, Any], frames_out: bool) -> dict[str, Any]:
    g = scene.get("grid") or {}
    size = numbers(g.get("size", [1, 1]), 2, "scene grid.size")
    dx = float(g.get("dx", 0.005))
    nx, ny = int(round(size[0] / dx)), int(round(size[1] / dx))
    if nx < 8 or ny < 8 or nx * ny > GRID_CELLS_MAX:
        P.fail(f"scene grid makes 8 to {GRID_CELLS_MAX:,} cells a side product (this one: {nx} x {ny})")
    c0 = float(p.get("c", 1.0))
    freq_override = p.get("frequency")
    n_map = np.ones((ny, nx))
    for medium in scene.get("media") or []:
        n_map[_mask((ny, nx), dx, medium)] = float(medium.get("n", 1.0))
    if (n_map <= 0).any():
        P.fail("scene media[].n is above 0")
    c = c0 / n_map
    cfl = float(p.get("cfl", 0.5))
    if not 0 < cfl <= 1 / math.sqrt(2):
        P.fail("params.cfl is above 0 and at most 0.7071 (the 2D stability limit)")
    dt = cfl * dx / float(c.max())
    steps = int(p["steps"])
    walls = np.zeros((ny, nx), bool)
    for wall in scene.get("walls") or []:
        walls |= _mask((ny, nx), dx, wall)
    width = float(scene.get("sponge", 0.1 * min(size)))
    yy, xx = np.mgrid[0:ny, 0:nx]
    edge = np.minimum.reduce([(xx + 0.5) * dx, (nx - xx - 0.5) * dx, (yy + 0.5) * dx, (ny - yy - 0.5) * dx])
    sigma = np.where(edge < width, 3.0 * float(c.max()) / max(width, 1e-9) * (1 - edge / max(width, 1e-9)) ** 2, 0)
    s = sigma * dt / 2
    coef = (c * dt / dx) ** 2
    sources = []
    amp_max = 0.0
    for src in scene.get("sources") or []:
        f = float(freq_override if freq_override is not None else src.get("frequency", 5.0))
        a = float(src.get("amplitude", 1.0))
        amp_max = max(amp_max, a)
        if "point" in src:
            px, py = src["point"]
            cells = (np.array([min(ny - 1, int(py / dx))]), np.array([min(nx - 1, int(px / dx))]))
        elif "line" in src:
            x0, y0, x1, y1 = src["line"]
            k = max(2, int(math.hypot(x1 - x0, y1 - y0) / dx) + 1)
            cells = (np.clip((np.linspace(y0, y1, k) / dx).astype(int), 0, ny - 1),
                     np.clip((np.linspace(x0, x1, k) / dx).astype(int), 0, nx - 1))
        else:
            P.fail("scene sources[] has a point [x, y] or a line [x0, y0, x1, y1]")
        sources.append((cells, f, a, float(src.get("phase", 0)), float(src.get("start", 0)),
                        float(src.get("stop", 1e18))))
    if not sources:
        P.fail("scene sources[] names at least one source")
    screen = scene.get("screen") or {}
    probes = [(min(ny - 1, int(q[1] / dx)), min(nx - 1, int(q[0] / dx))) for q in scene.get("probes") or []]
    u = np.zeros((ny, nx))
    up = np.zeros_like(u)
    inten_x = int(screen["x"] / dx) if "x" in screen else None
    inten_y = int(screen["y"] / dx) if "y" in screen else None
    acc = np.zeros(ny if inten_x is not None else nx)
    acc_n = 0
    arrival = [None] * len(probes)
    peak_u = 0.0
    frames = int(p.get("frames", 0)) if frames_out else 0
    frame_at = set(np.linspace(0, steps - 1, frames).astype(int).tolist()) if frames else set()
    frame_list = []
    samples = []
    stride = int(p.get("stride", max(1, steps // 50)))
    for step in range(steps):
        t = (step + 1) * dt
        lap = np.zeros_like(u)
        lap[1:-1, 1:-1] = u[1:-1, 2:] + u[1:-1, :-2] + u[2:, 1:-1] + u[:-2, 1:-1] - 4 * u[1:-1, 1:-1]
        un = (2 * u - (1 - s) * up + coef * lap) / (1 + s)
        for cells, f, a, ph, t0, t1 in sources:
            if t0 <= t <= t1:
                un[cells] = a * min(1.0, (t - t0) * f) * math.sin(2 * math.pi * f * (t - t0) + ph)
        un[walls] = 0.0
        up, u = u, un
        peak_u = max(peak_u, float(np.max(np.abs(u))))
        for k, (py, px) in enumerate(probes):
            if arrival[k] is None and abs(u[py, px]) > 0.05 * amp_max:
                arrival[k] = t
        if step >= steps // 2 and (inten_x is not None or inten_y is not None):
            acc += (u[:, inten_x] if inten_x is not None else u[inten_y, :]) ** 2
            acc_n += 1
        if step in frame_at:
            frame_list.append(u.copy())
        if (step + 1) % stride == 0:
            samples.append(u.astype(np.float16))
    finite = bool(np.isfinite(u).all())
    stable = finite and peak_u <= 50 * max(amp_max, 1e-12)
    inten = acc / max(acc_n, 1)
    axis = (np.arange(len(inten)) + 0.5) * dx
    peaks = []
    if acc_n and inten.max() > 0:
        k = np.flatnonzero((inten[1:-1] > inten[:-2]) & (inten[1:-1] >= inten[2:]) & (inten[1:-1] > 0.2 * inten.max())) + 1
        peaks = axis[k].tolist()
    spacing = float(np.median(np.diff(peaks))) if len(peaks) >= 2 else None
    check = scene.get("check") or {}
    m: dict[str, Any] = {"cells": nx * ny, "dt": rnd(dt, 9), "cfl": rnd(cfl), "peak_u": rnd(peak_u),
                         "fringe_spacing_m": rnd(spacing), "peaks_m": [rnd(v) for v in peaks[:64]],
                         "arrival_s": [rnd(a) for a in arrival], "diverged": not finite}
    checks = {"finite": finite, "stable": stable}
    if check.get("kind") == "double_slit":
        f = float(freq_override if freq_override is not None else sources[0][1])
        wavelength = c0 / f
        predicted = wavelength * float(check["L"]) / float(check["d"])
        m["predicted_spacing_m"] = rnd(predicted)
        m["fringe_error"] = rnd(abs(spacing - predicted) / predicted) if spacing else None
        checks["theory"] = spacing is not None and abs(spacing - predicted) / predicted <= float(check.get("tolerance", 0.15))
    m.update(verdict(checks))
    return {"samples": np.stack(samples) if samples else np.zeros((0, ny, nx), np.float16), "intensity": inten,
            "measures": m, "final": u, "frames": frame_list, "walls": walls, "amp": max(amp_max, 1e-12)}


def colour(u: np.ndarray, amp: float, walls: np.ndarray) -> np.ndarray:
    v = np.clip(u / amp, -1, 1)[::-1]
    rgb = np.empty(v.shape + (3,))
    pos, neg = np.clip(v, 0, 1), np.clip(-v, 0, 1)
    rgb[..., 0] = 255 * (1 - neg)
    rgb[..., 1] = 255 * (1 - pos - neg)
    rgb[..., 2] = 255 * (1 - pos)
    rgb[walls[::-1]] = 0
    return rgb


def waves_simulate(spec: Mapping[str, Any]) -> dict[str, Any]:
    params = spec["params"]
    scene = read_json(params.get("scene"), SCENE, "scene")
    steps = int(params["steps"])
    if not 1 <= steps <= STEPS_MAX or not 0 <= int(params.get("frames", 0)) <= FRAMES_MAX:
        P.fail(f"params.steps is 1 to {STEPS_MAX:,} and frames 0 to {FRAMES_MAX}")
    g = scene.get("grid") or {}
    size = g.get("size", [1, 1])
    cells = (float(size[0]) / float(g.get("dx", 0.005))) * (float(size[1]) / float(g.get("dx", 0.005)))
    work_check(len(rows_of(params, "waves")) if not params.get("fit") else 1, int(cells), steps, params)

    def rows(rs: list[dict[str, Any]]) -> dict[str, Any]:
        runs = [waves_row(scene, r, k == 0) for k, r in enumerate(rs)]

        def pictures() -> None:
            first = runs[0]
            png(P.OUT / "field.png", colour(first["final"], first["amp"], first["walls"]))
            if first["frames"]:
                folder = P.OUT / "frames"
                folder.mkdir(exist_ok=True)
                for k, u in enumerate(first["frames"]):
                    png(folder / f"f{k:04d}.png", colour(u, first["amp"], first["walls"]))

        return {"names": ["waves"], "measures": [r["measures"] for r in runs],
                "arrays": {"field": np.stack([r["samples"] for r in runs]),
                           "intensity": np.stack([r["intensity"] for r in runs]).astype(np.float32)},
                "final": np.stack([r["final"] for r in runs]), "writers": [pictures],
                "engine": "numpy finite differences, leapfrog (2D scalar wave)",
                "report": {"steps": steps, "units": {"length": "m", "time": "s"}}}

    return drive(spec, "waves", rows, "waves.solve")


# -- tactile.patch -------------------------------------------------------------------------------------------------

def erf(x: np.ndarray) -> np.ndarray:
    """Abramowitz and Stegun 7.1.26 (error under 1.5e-7)."""
    sgn = np.sign(x)
    a = np.abs(x)
    t = 1 / (1 + 0.3275911 * a)
    y = 1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * np.exp(-a * a)
    return sgn * y


def tactile_simulate(spec: Mapping[str, Any]) -> dict[str, Any]:
    started = time.perf_counter()
    p = spec["params"]
    doc = read_json(p.get("contacts"), CONTACTS, "contacts")
    times = numbers(doc.get("t"), None, "contacts t")
    frames = doc.get("frames")
    if not isinstance(frames, list) or len(frames) != len(times) or not len(times):
        P.fail("contacts frames is one list of {\"p\": [x, y], \"f\": newtons} a time in t")
    rows_n, cols_n = int(p.get("rows", 16)), int(p.get("cols", 16))
    if not 1 <= rows_n * cols_n <= TAXELS_MAX:
        P.fail(f"params.rows x params.cols is 1 to {TAXELS_MAX}")
    pitch, thick = float(p.get("pitch_m", 0.002)), float(p.get("thickness_m", 0.002))
    sigma = 0.6 * thick
    noise, sat, latency = float(p.get("noise_n", 0.0)), p.get("saturation_n"), float(p.get("latency_s", 0.0))
    rng = np.random.default_rng(int(p.get("seed", 0)))
    xe = (np.arange(cols_n + 1) - cols_n / 2) * pitch
    ye = (np.arange(rows_n + 1) - rows_n / 2) * pitch
    clean = np.zeros((len(times), rows_n, cols_n))
    applied = np.zeros(len(times))
    cop_true = np.full((len(times), 2), np.nan)
    for k, frame in enumerate(frames):
        fs = []
        for c in frame:
            x, y = numbers(c.get("p"), 2, "contacts frames[][].p")
            f = float(c.get("f", 0))
            if f < 0 or not math.isfinite(f):
                P.fail("contacts frames[][].f is a normal force of 0 newtons or more")
            px = np.diff(0.5 * (1 + erf((xe - x) / (math.sqrt(2) * sigma))))
            py = np.diff(0.5 * (1 + erf((ye - y) / (math.sqrt(2) * sigma))))
            clean[k] += f * np.outer(py, px)
            fs.append((x, y, f))
        applied[k] = sum(f for _, _, f in fs)
        if applied[k] > 0:
            cop_true[k] = [sum(x * f for x, _, f in fs) / applied[k], sum(y * f for _, y, f in fs) / applied[k]]
    shift = np.array([np.interp(t - latency, times, np.arange(len(times))) for t in times])
    delayed = np.array([clean[int(np.floor(s))] * (1 - (s % 1)) + clean[min(int(np.floor(s)) + 1, len(times) - 1)] * (s % 1)
                        for s in shift])
    sensed = delayed + rng.normal(0, noise, delayed.shape) if noise > 0 else delayed.copy()
    sensed = np.maximum(sensed, 0)
    saturated = 0.0
    if sat is not None:
        saturated = float(np.mean(sensed >= float(sat)))
        sensed = np.minimum(sensed, float(sat))
    sums = clean.sum(axis=(1, 2))
    loaded = applied > 0
    force_err = float(np.max(np.abs(sums[loaded] - applied[loaded]) / applied[loaded], initial=0))
    cx = (xe[:-1] + xe[1:]) / 2
    cy = (ye[:-1] + ye[1:]) / 2
    cop_err = 0.0
    for k in np.flatnonzero(loaded):
        tot = clean[k].sum()
        est = np.array([np.sum(clean[k].sum(axis=0) * cx) / tot, np.sum(clean[k].sum(axis=1) * cy) / tot])
        cop_err = max(cop_err, float(np.linalg.norm(est - cop_true[k])))
    tol = float(p.get("force_tolerance", 0.02))
    m = {"force_error_max": rnd(force_err), "cop_error_max_m": rnd(cop_err), "saturated_share": rnd(saturated),
         "peak_n": rnd(sensed.max()), "taxels": rows_n * cols_n, "samples": len(times),
         **verdict({"finite": bool(np.isfinite(sensed).all()), "force_conserved": force_err <= tol,
                    "cop": cop_err <= pitch})}
    measures = P.measures_bytes(["tactile"], ["r0"], [m])
    P.OUT.mkdir(exist_ok=True)
    arrays = {"row_id": np.asarray(["r0"]), "t": times, "taxels": sensed.astype(np.float32)[None],
              "clean": clean.astype(np.float32)[None], "applied": applied}
    P.write_trace(arrays, P.OUT / "rows.npz")
    (P.OUT / "measures.json").write_bytes(measures)
    output = P.arrays_hash(arrays)
    output.update(measures)
    report = {"op": "tactile.patch", "engine": "numpy Gaussian layer spread", "versions": {"numpy": np.__version__},
              "rows": 1, "verdicts": [m["verdict"]], "units": {"length": "m", "force": "N", "time": "s"},
              "determinism": "NumPy on one thread: the same call repeats to the bit",
              "s_call": round(time.perf_counter() - started, 4),
              "state_hash": P.state_hash(sensed[-1], np.zeros(1)), "output_hash": output.hexdigest()}
    (P.OUT / "report.json").write_text(json.dumps(report, sort_keys=True, indent=1))
    return report


# -- points.grid ---------------------------------------------------------------------------------------------------

PLY_TYPES = {"char": "i1", "int8": "i1", "uchar": "u1", "uint8": "u1", "short": "i2", "int16": "i2", "ushort": "u2",
             "uint16": "u2", "int": "i4", "int32": "i4", "uint": "u4", "uint32": "u4", "float": "f4", "float32": "f4",
             "double": "f8", "float64": "f8"}
POINTS_MAX = 20_000_000
GRID_MAX = 4_000_000


def read_points(path: str) -> np.ndarray:
    """x, y, z of a .ply's vertex element (ascii or binary, other properties skipped) or an .npz's ``points``."""
    if path.lower().endswith(".npz"):
        with np.load(path, allow_pickle=False) as z:
            name = next((n for n in ("points", "positions", "xyz") if n in z.files), None)
            if name is None:
                P.fail("params.points .npz holds an array named points (or positions, xyz) of shape [n, 3]")
            pts = np.asarray(z[name], dtype=np.float64).reshape(-1, 3)
    else:
        raw = Path(path).read_bytes()
        end = raw.find(b"end_header")
        if not raw.startswith(b"ply") or end < 0:
            P.fail("params.points is a .ply with a header or an .npz")
        head = raw[:end].decode("ascii", "replace").splitlines()
        body = raw[raw.index(b"\n", end) + 1:]
        fmt = next((ln.split()[1] for ln in head if ln.startswith("format")), "")
        elements, current = [], None
        for ln in head:
            w = ln.split()
            if w[:1] == ["element"]:
                current = [w[1], int(w[2]), []]
                elements.append(current)
            elif w[:1] == ["property"] and current is not None:
                if w[1] == "list":
                    P.fail("params.points .ply has list properties before or in its vertex element", "PLY_UNSUPPORTED")
                current[2].append((w[2], PLY_TYPES.get(w[1], "")))
        vertex = next((e for e in elements if e[0] == "vertex"), None)
        if vertex is None or elements[0] is not vertex or any(not t for _, t in vertex[2]):
            P.fail("params.points .ply starts with a vertex element of plain number properties", "PLY_UNSUPPORTED")
        names = [n for n, _ in vertex[2]]
        if not {"x", "y", "z"} <= set(names):
            P.fail("params.points .ply vertices have x, y and z")
        if fmt == "ascii":
            rows = np.loadtxt(body.decode("ascii").splitlines()[: vertex[1]], ndmin=2)
            pts = rows[:, [names.index("x"), names.index("y"), names.index("z")]]
        elif fmt in ("binary_little_endian", "binary_big_endian"):
            order = "<" if fmt.endswith("little_endian") else ">"
            dt = np.dtype([(n, order + t) for n, t in vertex[2]])
            arr = np.frombuffer(body, dtype=dt, count=vertex[1])
            pts = np.c_[arr["x"], arr["y"], arr["z"]].astype(np.float64)
        else:
            P.fail("params.points .ply is ascii or binary")
    pts = pts[np.isfinite(pts).all(axis=1)]
    if not 1 <= len(pts) <= POINTS_MAX:
        P.fail(f"params.points holds 1 to {POINTS_MAX:,} finite points")
    return pts


def write_hfield(h: np.ndarray, lo: Sequence[float], cell: float) -> tuple[float, float]:
    """A height grid (rows along y from ``lo[1]``, columns along x from ``lo[0]``) as MuJoCo's binary heightfield:
    ``out/hfield.bin`` (int32 rows, int32 columns, float32 heights normalised to 0..1), a grey ``out/hfield.png`` and
    ``out/hfield.xml`` (the asset and its geom at the grid's place). Returns the base height and the height range."""
    ny, nx = h.shape
    base = float(np.min(h))
    zmax = max(float(np.max(h)) - base, 1e-6)
    norm = ((h - base) / zmax).astype(np.float32)
    with open(P.OUT / "hfield.bin", "wb") as f:
        f.write(struct.pack("<ii", ny, nx))
        f.write(np.ascontiguousarray(norm[::-1]).astype("<f4").tobytes())
    grey = np.repeat((norm[::-1] * 255).round()[..., None], 3, axis=2)
    png(P.OUT / "hfield.png", grey)
    rx, ry = max(nx - 1, 1) * cell / 2, max(ny - 1, 1) * cell / 2
    cx, cy = lo[0] + rx, lo[1] + ry
    (P.OUT / "hfield.xml").write_text(
        f'<mujoco>\n  <asset>\n    <hfield name="terrain" file="hfield.bin" size="{rx:.6f} {ry:.6f} {zmax:.6f} {cell:.6f}"/>\n'
        f'  </asset>\n  <worldbody>\n    <geom name="terrain" type="hfield" hfield="terrain" pos="{cx:.6f} {cy:.6f} {base:.6f}"/>\n'
        f'  </worldbody>\n</mujoco>\n')
    return base, zmax


def grid_simulate(spec: Mapping[str, Any]) -> dict[str, Any]:
    started = time.perf_counter()
    p = spec["params"]
    pts = read_points(p["points"])
    mode, cell = p.get("mode", "heightfield"), float(p.get("cell_m", 0.05))
    if p.get("bounds") is not None:
        b = numbers(p["bounds"], 6, "params.bounds")
        keep = ((pts >= b[:3]) & (pts <= b[3:])).all(axis=1)
        pts = pts[keep]
        if not len(pts):
            P.fail("no point lies inside params.bounds")
    lo, hi = pts.min(axis=0), pts.max(axis=0)
    shape = np.round((hi - lo) / cell).astype(np.int64) + 1  # cells centred on lo + k * cell
    min_pts = int(p.get("min_points", 1))
    P.OUT.mkdir(exist_ok=True)
    ij = np.minimum(np.round((pts - lo) / cell).astype(np.int64), shape - 1)
    m: dict[str, Any] = {"points": len(pts), "cell_m": cell, "origin": [rnd(v) for v in lo]}
    arrays: dict[str, np.ndarray] = {}
    if mode == "heightfield":
        ny, nx = int(shape[1]), int(shape[0])
        if ny * nx > GRID_MAX:
            P.fail(f"the heightfield is {nx} x {ny} cells, past {GRID_MAX:,}: raise params.cell_m or set params.bounds")
        key = ij[:, 1] * nx + ij[:, 0]
        count = np.bincount(key, minlength=nx * ny)
        q = float(p.get("percentile", 100))
        order = np.lexsort((pts[:, 2], key))
        sk, sz = key[order], pts[order, 2]
        starts = np.searchsorted(sk, np.arange(nx * ny), "left")
        height = np.full(nx * ny, np.nan)
        has = count >= min_pts
        pick = starts[has] + np.minimum(np.floor((count[has] - 1) * q / 100).astype(np.int64), count[has] - 1)
        height[has] = sz[pick]
        h = height.reshape(ny, nx)
        holes = np.isnan(h)
        m["filled_share"] = rnd(holes.mean())
        passes = 0
        while np.isnan(h).any() and passes < max(nx, ny):
            pad = np.pad(h, 1, constant_values=np.nan)
            nb = np.stack([pad[:-2, 1:-1], pad[2:, 1:-1], pad[1:-1, :-2], pad[1:-1, 2:]])
            known = ~np.isnan(nb)
            fill = np.where(known.any(axis=0), np.where(known, nb, 0).sum(axis=0) / np.maximum(known.sum(axis=0), 1), np.nan)
            h = np.where(np.isnan(h), fill, h)
            passes += 1
        base, zmax = write_hfield(h, lo, cell)
        m.update({"rows": ny, "cols": nx, "base_z": rnd(base), "height_range_m": rnd(zmax),
                  "holes_left": int(np.isnan(h).sum())})
        if p.get("reference_z") is not None:
            m["reference_rms_m"] = rnd(float(np.sqrt(np.mean((h[~holes] - float(p["reference_z"])) ** 2))))
        arrays = {"height": h.astype(np.float32), "measured": (~holes)}
        checks = {"finite": bool(np.isfinite(h).all()), "filled": m["holes_left"] == 0}
        if "reference_rms_m" in m:
            checks["reference"] = m["reference_rms_m"] <= float(p.get("tolerance_m", 0.02))
    elif mode == "occupancy":
        nx, ny, nz = (int(v) for v in shape)
        if nx * ny * nz > GRID_MAX:
            P.fail(f"the grid is {nx} x {ny} x {nz} voxels, past {GRID_MAX:,}: raise params.cell_m or set params.bounds")
        count = np.zeros((nx, ny, nz), np.int64)
        np.add.at(count, (ij[:, 0], ij[:, 1], ij[:, 2]), 1)
        occ = count >= min_pts
        boxes = []
        for y in range(ny):
            for z in range(nz):
                row = occ[:, y, z]
                if not row.any():
                    continue
                d = np.diff(np.r_[0, row.astype(np.int8), 0])
                for a, b2 in zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)):
                    boxes.append((a, b2, y, z))
        geoms = []
        for k, (a, b2, y, z) in enumerate(boxes):
            half = np.array([(b2 - a) * cell / 2, cell / 2, cell / 2])
            centre = lo + np.array([(a + b2 - 1) * cell / 2, y * cell, z * cell])
            geoms.append(f'    <geom name="occ{k}" type="box" pos="{centre[0]:.6f} {centre[1]:.6f} {centre[2]:.6f}" '
                         f'size="{half[0]:.6f} {half[1]:.6f} {half[2]:.6f}"/>')
        (P.OUT / "boxes.xml").write_text("<mujoco>\n  <worldbody>\n" + "\n".join(geoms) + "\n  </worldbody>\n</mujoco>\n")
        m.update({"voxels": int(occ.sum()), "boxes": len(boxes), "dropped_points": int(count[(count > 0) & ~occ].sum()),
                  "shape": [nx, ny, nz]})
        arrays = {"occupancy": occ, "origin": lo, "cell": np.array([cell])}
        checks = {"finite": True, "occupied": bool(occ.any())}
    else:
        P.fail("params.mode is heightfield or occupancy")
    m.update(verdict(checks))
    doc = P.measures_bytes(["grid"], ["r0"], [m])
    arrays = {"row_id": np.asarray(["r0"]), **arrays}
    P.write_trace(arrays, P.OUT / "rows.npz")
    (P.OUT / "measures.json").write_bytes(doc)
    output = P.arrays_hash(arrays)
    output.update(doc)
    report = {"op": "points.grid", "engine": "numpy binning", "versions": {"numpy": np.__version__}, "mode": mode,
              "rows": 1, "verdicts": [m["verdict"]], "units": {"length": "m"},
              "s_call": round(time.perf_counter() - started, 4), "output_hash": output.hexdigest()}
    (P.OUT / "report.json").write_text(json.dumps(report, sort_keys=True, indent=1))
    return report


VERBS = {"cloth": cloth_simulate, "particles": particles_simulate, "waves": waves_simulate,
         "tactile": tactile_simulate, "grid": grid_simulate}


def main(argv: list[str]) -> int:
    if len(argv) not in (2, 3) or argv[0] not in VERBS:
        print(f"usage: media_sim.py {'|'.join(VERBS)} <spec json> [<kernel python>]", file=sys.stderr)
        return 2
    KERNEL_PYTHON[:] = argv[2:]
    spec = json.loads(argv[1])
    return P.run_verb(lambda: VERBS[argv[0]](spec))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
