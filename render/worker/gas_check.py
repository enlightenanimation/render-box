"""``blender.render``'s smoke check: a baked Mantaflow gas (smoke, fire or both) read back from its cache.

``worker/blender_smoke.py`` bakes every Mantaflow gas domain of the scene into a cache of its own (``UNI`` data) and
gives each frame to ``frame_row``; ``check`` judges the domain. Blockers (a failed one stops the call before it
renders: ``SMOKE_EMPTY`` or ``FIRE_AT_WALL``):

- ``density_present``: every baked frame after the one where a flow starts to emit holds smoke (density above
  ``DENSITY_FLOOR`` in some inner cell). A flow that emits nothing, a domain that misses the flow or a cache that was
  never written shows here, as an empty or black render would. A burst that starts late (dust when a block lands,
  ``use_inflow`` keyed on at that frame) is held only from its start, and a range that ends before any flow starts
  passes with the warning ``SMOKE_NOT_STARTED``: a split call's first item may hold no smoke yet. With dissolve on,
  smoke may be gone again once the last flow has stopped. A scene may also state the frame itself in its domain's
  ``first_smoke_frame`` property (debris dust does): smoke is then due after that frame and wrong before it.
- ``fire_inside`` (when a flow burns): no flame on the domain's outer cell layer on any frame, so the fire is not cut
  flat by the domain's wall; a fire that reaches it needs a taller or wider domain, or less fuel.

Warning: ``rises``: the smoke's density-weighted height at the last frame is above the first's (a hot gas rises; one
that does not is often a flow with no temperature or a domain with buoyancy off).

A grid file (``MNT3``, gzip) is read by ``liquid_check.read_grid``; the outer layer is the boundary, so presence counts
inner cells. NumPy and the standard library only, so the contract tests run it without Blender.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np

try:
    from .liquid_check import read_grid  # imported as a package module (the contract tests)
except ImportError:  # beside this file, as blender_smoke.py puts it on the path
    from liquid_check import read_grid  # type: ignore[no-redef]

SCHEMA = "render.smoke.v1"
#: The density a cell needs to count as holding smoke.
DENSITY_FLOOR = 1e-3


def _grid(data: Path, stem: str, frame: int) -> np.ndarray | None:
    path = data / f"{stem}_{frame:04d}.uni"
    return read_grid(path) if path.exists() else None


def grid_size(data: Path, frame: int) -> list[int]:
    """The baked grid's cells along x, y and z, read from that frame's density grid."""
    density = _grid(data, "density", frame)
    return [int(n) for n in density.shape[::-1]] if density is not None else []


def frame_row(data: Path, frame: int) -> dict[str, Any]:
    """One baked frame: the smoke's inner cells, mass and density-weighted height (in cells), and flame cells inside
    and on the wall. Raises ``FileNotFoundError`` when the frame has no density grid (the cache was not written)."""
    density = _grid(data, "density", frame)
    if density is None:
        present = sorted(p.name for p in data.glob(f"*_{frame:04d}.uni"))[:12]
        raise FileNotFoundError(f"frame {frame}: no density grid in the cache (it holds {present})")
    inner = density[1:-1, 1:-1, 1:-1]
    mass = float(inner.sum())
    height = float((inner.sum(axis=(1, 2)) * np.arange(inner.shape[0])).sum() / mass) if mass > 0 else None
    flame = _grid(data, "flame", frame)
    row = {"frame": frame, "smoke_cells": int((inner > DENSITY_FLOOR).sum()), "mass": round(mass, 4),
           "height": round(height, 3) if height is not None else None}
    if flame is not None:
        wall = flame > DENSITY_FLOOR
        wall[1:-1, 1:-1, 1:-1] = False
        row["flame_cells"] = int((flame[1:-1, 1:-1, 1:-1] > DENSITY_FLOOR).sum())
        row["flame_at_wall"] = int(wall.sum())
    return row


def check(name: str, grid: list[int], fire: bool, rows: list[dict[str, Any]], first: int | None = None,
          emits: list[int] | None = None, dissolves: bool = False) -> dict[str, Any]:
    """One domain's entry: its frames, the blockers and the warnings. ``first`` is the frame the scene says its smoke
    starts at (the domain's ``first_smoke_frame``): every frame after it must hold smoke and none before it. Without
    it ``emits``, the frames a flow emits on (every frame when not given), says when smoke is due. ``dissolves`` says
    the domain's smoke fades away by itself."""
    if first is not None:
        return _from(name, grid, fire, rows, first, emits, dissolves)
    emits = [r["frame"] for r in rows] if emits is None else emits
    started = bool(emits)
    empty = [r["frame"] for r in rows if started and r["frame"] > emits[0] and not r["smoke_cells"]
             and not (dissolves and r["frame"] > emits[-1])]
    walls = [r["frame"] for r in rows if r.get("flame_at_wall")]
    heights = [r["height"] for r in rows if r["height"] is not None]
    checks = {
        "density_present": {"ok": len(rows) > 1 and not empty, "severity": "blocker", "code": "SMOKE_EMPTY",
                            "detail": ("fewer than two baked frames" if len(rows) < 2 else
                                       f"no smoke in frames {empty[:8]}, though a flow emits from frame {emits[0]}" if empty
                                       else f"smoke in every frame after frame {emits[0]}" if started
                                       else "no flow emits in these frames")},
        "rises": {"ok": len(heights) > 1 and heights[-1] > heights[0], "severity": "warning", "code": "SMOKE_DOES_NOT_RISE",
                  "detail": (f"height {heights[0]:.2f} to {heights[-1]:.2f} cells" if len(heights) > 1
                             else "too few frames with smoke to tell")},
    }
    if not started:
        checks["started"] = {"ok": False, "severity": "warning", "code": "SMOKE_NOT_STARTED",
                             "detail": f"no flow emits by frame {rows[-1]['frame'] if rows else 0}: these frames show no smoke"}
        del checks["rises"]
    if fire and started:
        burnt = sum(r.get("flame_cells", 0) for r in rows)
        lit = burnt > 0 or rows[-1]["frame"] <= emits[0]   # a fire that starts on the last frame has not burnt yet
        checks["fire_inside"] = {"ok": lit and not walls, "severity": "blocker", "code": "FIRE_AT_WALL",
                                 "detail": ("no flame in any frame" if not lit else
                                            f"flame on the domain's wall in frames {walls[:8]}" if walls
                                            else "the flame stays inside the domain")}
    blockers = [c for c in checks.values() if c["severity"] == "blocker"]
    return {"domain": name, "grid": grid, "fire": fire, "checks": checks, "ok": all(c["ok"] for c in blockers),
            "frames": rows}


def _from(name: str, grid: list[int], fire: bool, rows: list[dict[str, Any]], first: int, emits: list[int] | None,
          dissolves: bool) -> dict[str, Any]:
    due = [r for r in rows if r["frame"] >= first]
    early = [r["frame"] for r in rows if r["frame"] < first and r["smoke_cells"]]
    if len(due) > 1:                        # the scene's word stands: smoke is due from ``first``, whatever the flows' keys say
        entry = check(name, grid, fire, due, None, None if emits is None else [first, *(f for f in emits if f > first)], dissolves)
        present = entry["checks"]["density_present"]
    else:                                   # the call ends before the smoke is due: nothing to hold it to yet
        present = {"ok": True, "severity": "blocker", "code": "SMOKE_EMPTY", "detail": f"no smoke is due before frame {first}"}
        entry = {"domain": name, "grid": grid, "fire": fire, "checks": {"density_present": present}, "ok": True}
    if early:
        present.update(ok=False, detail=f"smoke in frames {early[:8]}, before frame {first} where it should start")
        entry["ok"] = False
    return {**entry, "first_smoke_frame": first, "frames": rows}


def failure(entries: list[dict[str, Any]]) -> str | None:
    """The message a failed blocker stops the call with, its code first; None when every domain passed."""
    bad = [(e["domain"], c) for e in entries for c in e["checks"].values() if not c["ok"] and c["severity"] == "blocker"]
    if not bad:
        return None
    return f"{bad[0][1]['code']}: " + "; ".join(f"{name}: {c['detail']}" for name, c in bad)
