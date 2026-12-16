"""``heat.grid``: rows of heat conduction on a regular grid of cells (a board, a heat sink, a wall, a battery pack, a
room), with materials, heat sources, fixed temperatures and convection to the air, by explicit finite volumes.

    python heat_grid.py run <spec json>

The LLM writes ``heat.json`` (``render.heat.v1``)::

    {"schema": "render.heat.v1", "cells": [40, 20, 1], "cell_m": 0.001, "T0": 20,
     "materials": [{"id": "alu", "k": 205, "rho": 2700, "cp": 900}, {"id": "fr4", "k": 0.3, "rho": 1850, "cp": 1100}],
     "regions": [{"material": "fr4", "box": [0, 0, 0, 40, 4, 1]}],
     "sources": [{"box": [18, 4, 0, 22, 6, 1], "power_W": 2.0}],
     "fixed": [{"box": [0, 19, 0, 40, 20, 1], "T": 20}],
     "boundary": {"default": {"type": "convection", "h": 10, "T_inf": 20}, "ymin": {"type": "insulated"}},
     "probes": [{"id": "chip", "cell": [20, 5, 0]}]}

A box is [i0, j0, k0, i1, j1, k1] in cell indices, end exclusive; the first material fills every cell no region names.
Each face between two cells conducts through the harmonic mean of their conductivities; a boundary face is insulated,
fixed at ``T``, or convects with ``h`` (W/m^2K) to ``T_inf``. A source spreads its ``power_W`` over its cells. The
step is explicit and chosen stable (0.45 of the largest stable step, or ``dt`` if smaller), so a run costs about
cells x steps.

Rows sweep one quantity: ``vary`` is ``power`` (``target`` a source index), ``k`` (``target`` a material id), ``h``
(``target`` a side or ``default``) or ``T0``, and ``values`` gives one row each (no ``vary``: one row).

Outputs: ``out/rows.npz`` (``row_id``, ``t``, ``probes`` [row, sample, probe], ``field`` [row, sample, x, y, z] float32
when the grid is at most ``FIELD_CELLS_MAX`` cells, else the final field only), ``out/measures.json`` (per row
``T_max``, ``T_min``, ``T_mean`` at the end, ``hot_cell``, ``energy_balance_rel`` (|heat in - heat out - heat
stored| / heat in; 0 for a run with no input), ``steady_at_s`` (first sample after which no cell changes faster than
``steady_K_per_s``), ``probe_final``, ``diverged``), ``out/report.json`` and with ``frames`` ``out/frames/
frame_NNN.png`` (the k = ``slice`` plane of the export row, a fixed colour scale with its bar and clock) for an
explainer film or a page.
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

SCHEMA = "render.heat.v1"
CELLS_MAX = 2_000_000
WORK_MAX = 4_000_000_000
ROWS_MAX = 32
FIELD_CELLS_MAX = 20_000
SIDES = ("xmin", "xmax", "ymin", "ymax", "zmin", "zmax")


def _num(v: Any, field: str, lo: float = -math.inf, strict: bool = False) -> float:
    if not isinstance(v, (int, float)) or isinstance(v, bool) or not math.isfinite(v) or v < lo or (strict and v <= lo):
        P.fail(f"{field} is a number {'above' if strict else 'of at least'} {lo:g}")
    return float(v)


def read_heat(path: str) -> dict[str, Any]:
    try:
        doc = json.loads(Path(path).read_text())
    except (OSError, ValueError) as e:
        P.fail(f"heat is not JSON: {str(e)[:200]}")
    if not isinstance(doc, dict) or doc.get("schema") != SCHEMA:
        P.fail(f"heat.json is a {SCHEMA} document")
    cells = doc.get("cells")
    if not (isinstance(cells, list) and len(cells) == 3 and all(isinstance(c, int) and c >= 1 for c in cells)):
        P.fail("cells is [nx, ny, nz], whole numbers of at least 1")
    if math.prod(cells) > CELLS_MAX:
        P.fail(f"{math.prod(cells):,} cells: at most {CELLS_MAX:,}")
    dx = _num(doc.get("cell_m"), "cell_m", 0, True)
    mats = doc.get("materials")
    if not isinstance(mats, list) or not mats:
        P.fail("materials lists at least one {id, k, rho, cp}")
    names = []
    for i, m in enumerate(mats):
        if not isinstance(m, dict) or not isinstance(m.get("id"), str) or m["id"] in names:
            P.fail(f"materials[{i}] has its own id")
        names.append(m["id"])
        for key in ("k", "rho", "cp"):
            _num(m.get(key), f"materials[{i}].{key}", 0, True)

    def box(b: Any, field: str) -> tuple[slice, slice, slice]:
        if not (isinstance(b, list) and len(b) == 6 and all(isinstance(x, int) for x in b)
                and all(0 <= b[a] < b[a + 3] <= cells[a] for a in range(3))):
            P.fail(f"{field} is [i0, j0, k0, i1, j1, k1] inside the grid, end exclusive")
        return slice(b[0], b[3]), slice(b[1], b[4]), slice(b[2], b[5])

    regions = []
    for i, r in enumerate(doc.get("regions", [])):
        if not isinstance(r, dict) or r.get("material") not in names:
            P.fail(f"regions[{i}].material names one of the materials")
        regions.append((names.index(r["material"]), box(r.get("box"), f"regions[{i}].box")))
    sources = [(box(s.get("box"), f"sources[{i}].box"), _num(s.get("power_W"), f"sources[{i}].power_W"))
               for i, s in enumerate(doc.get("sources", [])) if isinstance(s, dict) or P.fail(f"sources[{i}] is an object")]
    fixed = [(box(s.get("box"), f"fixed[{i}].box"), _num(s.get("T"), f"fixed[{i}].T"))
             for i, s in enumerate(doc.get("fixed", [])) if isinstance(s, dict) or P.fail(f"fixed[{i}] is an object")]
    bnd = doc.get("boundary", {})
    if not isinstance(bnd, dict) or set(bnd) - {"default", *SIDES}:
        P.fail(f"boundary names default or the sides {', '.join(SIDES)}")
    sides = {}
    for side in SIDES:
        b = bnd.get(side, bnd.get("default", {"type": "insulated"}))
        kind = b.get("type") if isinstance(b, dict) else None
        if kind == "insulated":
            sides[side] = ("insulated", 0.0, 0.0)
        elif kind == "fixed":
            sides[side] = ("fixed", math.inf, _num(b.get("T"), f"boundary.{side}.T"))
        elif kind == "convection":
            sides[side] = ("convection", _num(b.get("h"), f"boundary.{side}.h", 0), _num(b.get("T_inf"), f"boundary.{side}.T_inf"))
        else:
            P.fail(f"boundary.{side}.type is insulated, fixed or convection")
    probes = []
    for i, p in enumerate(doc.get("probes", [])):
        c = p.get("cell") if isinstance(p, dict) else None
        if not (isinstance(c, list) and len(c) == 3 and all(isinstance(x, int) and 0 <= x < n for x, n in zip(c, cells))):
            P.fail(f"probes[{i}].cell is [i, j, k] inside the grid")
        probes.append((str(p.get("id", f"p{i}")), tuple(c)))
    return {"cells": tuple(cells), "dx": dx, "T0": _num(doc.get("T0", 20.0), "T0"), "materials": mats, "names": names,
            "regions": regions, "sources": sources, "fixed": fixed, "sides": sides, "probes": probes}


def build(h: Mapping[str, Any]) -> dict[str, np.ndarray]:
    shape = h["cells"]
    index = np.zeros(shape, dtype=np.int64)
    for m, b in h["regions"]:
        index[b] = m
    k = np.array([m["k"] for m in h["materials"]])[index]
    c = np.array([m["rho"] * m["cp"] for m in h["materials"]])[index]
    q = np.zeros(shape)
    for b, power in h["sources"]:
        q[b] += power / q[b].size
    mask = np.zeros(shape, dtype=bool)
    tfix = np.zeros(shape)
    for b, t in h["fixed"]:
        mask[b] = True
        tfix[b] = t
    return {"k": k, "C": c * h["dx"] ** 3, "q": q, "mask": mask, "tfix": tfix}


def _faces(k: np.ndarray, axis: int, dx: float) -> np.ndarray:
    a = np.moveaxis(k, axis, 0)
    g = 2 * a[1:] * a[:-1] / (a[1:] + a[:-1]) * dx  # conductance k A / dx with A = dx^2
    return np.moveaxis(g, 0, axis)


def run_row(h: Mapping[str, Any], f: Mapping[str, np.ndarray], duration: float, nsample: int, dt_max: float | None,
            steady: float, start_field: np.ndarray | None = None) -> dict[str, Any]:
    """One row; ``start_field`` (the cells' first temperatures) replaces the uniform ``T0`` when given."""
    dx, shape = h["dx"], h["cells"]
    g = [_faces(f["k"], a, dx) if shape[a] > 1 else None for a in range(3)]
    side_g = {}
    for a in range(3):
        for end, side in ((0, SIDES[2 * a]), (-1, SIDES[2 * a + 1])):
            kind, hh, tinf = h["sides"][side]
            kk = np.take(f["k"], end, axis=a)
            if kind == "fixed":
                gb = 2 * kk * dx  # half a cell to the wall
            elif kind == "convection":
                gb = (dx * dx) / (1 / max(hh, 1e-300) + dx / (2 * kk)) if hh > 0 else np.zeros_like(kk)
            else:
                gb = np.zeros_like(kk)
            side_g[side] = (a, end, gb, tinf)
    total_g = np.zeros(shape)
    for a in range(3):
        if g[a] is not None:
            sl = [slice(None)] * 3
            sl[a] = slice(1, None)
            total_g[tuple(sl)] += g[a]
            sl[a] = slice(None, -1)
            total_g[tuple(sl)] += g[a]
    for a, end, gb, _ in side_g.values():
        sl = [slice(None)] * 3
        sl[a] = end
        total_g[tuple(sl)] += gb
    stable = 0.45 * 2 * float(np.min(f["C"] / np.maximum(total_g, 1e-300)))
    dt = min(stable, dt_max) if dt_max else stable
    steps = max(1, math.ceil(duration / dt))
    dt = duration / steps
    if math.prod(shape) * steps > WORK_MAX:
        P.fail(f"{steps:,} stable steps of {math.prod(shape):,} cells is past {WORK_MAX:,} cell steps: coarsen the "
               "cells or shorten the duration")
    T = np.full(shape, h["T0"]) if start_field is None else np.asarray(start_field, dtype=np.float64).reshape(shape).copy()
    T[f["mask"]] = f["tfix"][f["mask"]]
    every = max(1, steps // max(nsample - 1, 1))
    times, probes, fields = [0.0], [[T[c] for _, c in h["probes"]]], [T.astype(np.float32)]
    e_in = e_out = 0.0
    start = T.copy()
    steady_at = None
    for s in range(1, steps + 1):
        flow = f["q"].copy()
        for a in range(3):
            if g[a] is not None:
                d = np.diff(T, axis=a) * g[a]
                sl = [slice(None)] * 3
                sl[a] = slice(None, -1)
                flow[tuple(sl)] += d
                sl[a] = slice(1, None)
                flow[tuple(sl)] -= d
        lost_free = lost_fixed = 0.0
        for a, end, gb, tinf in side_g.values():
            sl = [slice(None)] * 3
            sl[a] = end
            out = gb * (T[tuple(sl)] - tinf)
            flow[tuple(sl)] -= out
            fixed_face = f["mask"][tuple(sl)]
            lost_free += float(np.sum(out[~fixed_face]))
            lost_fixed += float(np.sum(out[fixed_face]))
        rate = flow / f["C"]
        rate[f["mask"]] = 0.0
        # heat conducted from the free cells into the fixed ones (conduction among fixed cells cancels)
        into_fixed = float(np.sum(flow[f["mask"]])) - float(np.sum(f["q"][f["mask"]])) + lost_fixed
        T = T + dt * rate
        e_in += dt * float(np.sum(f["q"][~f["mask"]]))
        e_out += dt * (lost_free + into_fixed)
        if steady_at is None and float(np.abs(rate).max()) < steady:
            steady_at = s * dt
        if s % every == 0 or s == steps:
            times.append(s * dt)
            probes.append([T[c] for _, c in h["probes"]])
            fields.append(T.astype(np.float32))
    stored = float(np.sum((f["C"] * (T - start))[~f["mask"]]))
    return {"T": T, "t": np.asarray(times), "probes": np.asarray(probes).reshape(len(times), -1),
            "fields": np.stack(fields), "e_in": e_in, "e_out": e_out, "stored": stored, "steady_at": steady_at,
            "dt": dt, "steps": steps}


def measure(run: Mapping[str, Any], h: Mapping[str, Any]) -> dict[str, Any]:
    T = run["T"]
    if not np.all(np.isfinite(T)):
        return {"diverged": True, "T_max": None, "T_min": None, "T_mean": None, "hot_cell": None,
                "energy_balance_rel": None, "steady_at_s": None, "probe_final": None}
    gap = abs(run["e_in"] - run["e_out"] - run["stored"])
    return {"diverged": False, "T_max": P._f(T.max()), "T_min": P._f(T.min()), "T_mean": P._f(T.mean()),
            "hot_cell": [int(x) for x in np.unravel_index(int(np.argmax(T)), T.shape)],
            "energy_balance_rel": P._f(gap / run["e_in"]) if run["e_in"] > 0 else 0.0,
            "steady_at_s": P._f(run["steady_at"]) if run["steady_at"] is not None else None,
            "probe_final": {pid: P._f(T[c]) for pid, c in h["probes"]}}


def colour(x: np.ndarray) -> np.ndarray:
    """A blue-to-red ramp of values 0 to 1 (black-body-like, readable in greyscale)."""
    x = np.clip(x, 0, 1)[..., None]
    stops = np.array([[0.05, 0.05, 0.35], [0.1, 0.45, 0.85], [0.95, 0.85, 0.2], [0.85, 0.15, 0.1]])
    pos = x * (len(stops) - 1)
    i = np.minimum(pos.astype(int), len(stops) - 2)[..., 0]
    w = pos[..., 0] - i
    return ((stops[i] * (1 - w[..., None]) + stops[i + 1] * w[..., None]) * 255).astype(np.uint8)


def frames(run: Mapping[str, Any], k: int, folder: Path) -> list[str]:
    from PIL import Image, ImageDraw  # noqa: PLC0415 - only a call that asks for frames needs Pillow
    fields = run["fields"][..., k]
    lo, hi = float(fields.min()), float(fields.max())
    span = max(hi - lo, 1e-9)
    nx, ny = fields.shape[1:]
    scale = max(1, 480 // max(nx, ny))
    folder.mkdir(parents=True, exist_ok=True)
    names = []
    for s, field in enumerate(fields):
        img = colour((field.T[::-1] - lo) / span)
        pic = Image.fromarray(img).resize((nx * scale, ny * scale), Image.NEAREST)
        canvas = Image.new("RGB", (pic.width + 90, max(pic.height, 200) + 30), (255, 255, 255))
        canvas.paste(pic, (0, 30))
        bar = colour(np.linspace(1, 0, 160)[:, None].repeat(16, axis=1))
        canvas.paste(Image.fromarray(bar), (pic.width + 10, 30))
        draw = ImageDraw.Draw(canvas)
        draw.text((pic.width + 30, 28), f"{hi:.1f}", fill=(0, 0, 0))
        draw.text((pic.width + 30, 180), f"{lo:.1f}", fill=(0, 0, 0))
        draw.text((4, 8), f"t = {run['t'][s]:.2f} s", fill=(0, 0, 0))
        name = f"frame_{s:03d}.png"
        canvas.save(folder / name)
        names.append(name)
    return names


def simulate(spec: Mapping[str, Any]) -> dict[str, Any]:
    started = time.perf_counter()
    params = spec["params"]
    base = read_heat(params["heat"])
    duration = float(params["duration"])
    nsample = int(params.get("samples", 50))
    steady = float(params.get("steady_K_per_s", 1e-3))
    if not duration > 0 or not 2 <= nsample <= 1000:
        P.fail("params.duration is above 0 s and samples 2 to 1,000")
    vary, values = params.get("vary"), params.get("values")
    if (vary is None) != (values is None):
        P.fail("params.vary and params.values come together")
    values = values if values is not None else [None]
    if not 1 <= len(values) <= ROWS_MAX:
        P.fail(f"params.values lists 1 to {ROWS_MAX} values")
    runs, ids = [], []
    for i, v in enumerate(values):
        h = {**base, "sides": dict(base["sides"]), "materials": [dict(m) for m in base["materials"]],
             "sources": list(base["sources"])}
        if vary is not None:
            kind, name = str(vary), str(params.get("target", ""))
            if kind == "power" and name.isdigit() and int(name) < len(h["sources"]):
                b, _p = h["sources"][int(name)]
                h["sources"][int(name)] = (b, float(v))
            elif kind == "k" and name in h["names"]:
                h["materials"][h["names"].index(name)]["k"] = float(v)
            elif kind == "h" and name in ("default", *SIDES):
                for side in (SIDES if name == "default" else (name,)):
                    if h["sides"][side][0] == "convection":
                        h["sides"][side] = ("convection", float(v), h["sides"][side][2])
            elif kind == "T0" and not name:
                h["T0"] = float(v)
            else:
                P.fail("params.vary is power (target: a source index), k (target: a material id), h (target: a side or "
                       "default) or T0 (no target)")
        runs.append((h, run_row(h, build(h), duration, nsample, params.get("dt"), steady)))
        ids.append(f"r{i}")
    measured = [measure(r, h) for h, r in runs]
    small = math.prod(base["cells"]) <= FIELD_CELLS_MAX
    arrays = {"row_id": np.asarray(ids), "t": runs[0][1]["t"],
              "probes": np.stack([r["probes"] for _, r in runs]).astype(np.float64),
              "probe_ids": np.asarray([p for p, _ in base["probes"]] or [""]),
              "field": (np.stack([r["fields"] for _, r in runs]) if small
                        else np.stack([r["fields"][-1:] for _, r in runs])).astype(np.float32),
              "diverged": np.asarray([m["diverged"] for m in measured])}
    doc = P.measures_bytes(["heat"], ids, measured)
    P.OUT.mkdir(exist_ok=True)
    P.write_trace(arrays, P.OUT / "rows.npz")
    (P.OUT / "measures.json").write_bytes(doc)
    drawn = None
    if params.get("frames"):
        row = int(params.get("export_row", 0))
        k = int(params.get("slice", base["cells"][2] // 2))
        if not 0 <= row < len(runs) or not 0 <= k < base["cells"][2]:
            P.fail("params.export_row is a row index and slice a k index inside the grid")
        drawn = frames(runs[row][1], k, P.OUT / "frames")
    output = P.arrays_hash(arrays)
    output.update(doc)
    report = {"op": "heat.grid", "engine": "numpy explicit finite volumes", "versions": {"numpy": np.__version__},
              "units": {"length": "m", "time": "s", "temperature": "as given", "power": "W"},
              "cells": list(base["cells"]), "rows": len(runs), "dt": [r["dt"] for _, r in runs],
              "steps": [r["steps"] for _, r in runs], "frames": len(drawn) if drawn else 0,
              "s_call": round(time.perf_counter() - started, 4), "output_hash": output.hexdigest()}
    (P.OUT / "report.json").write_text(json.dumps(report, sort_keys=True, indent=1, default=str))
    return report


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] != "simulate":
        print("usage: heat_grid.py simulate <spec json>", file=sys.stderr)
        return 2
    spec = json.loads(argv[1])
    return P.run_verb(lambda: simulate(spec))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
