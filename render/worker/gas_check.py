"""``blender.render``'s smoke check: a baked Mantaflow gas (smoke, fire or both) read back from its cache.

``worker/blender_smoke.py`` bakes every Mantaflow gas domain of the scene into a cache of its own (``UNI`` data) and
gives each frame to ``frame_row``; ``check`` judges the domain. Blockers (a failed one stops the call before it
renders: ``SMOKE_EMPTY`` or ``FIRE_AT_WALL``):

- ``density_present``: every baked frame after the first holds smoke (density above ``DENSITY_FLOOR`` in some inner
  cell). A flow that emits nothing, a domain that misses the flow or a cache that was never written shows here, as an
  empty or black render would.
- ``fire_inside`` (when a flow burns): no flame on the domain's outer cell layer on any frame, so the fire is not cut
  flat by the domain's wall; a fire that reaches it needs a taller domain or adaptive domain on.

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


def check(name: str, grid: list[int], fire: bool, rows: list[dict[str, Any]]) -> dict[str, Any]:
    """One domain's entry: its frames, the blockers and the warning."""
    empty = [r["frame"] for r in rows[1:] if not r["smoke_cells"]]
    walls = [r["frame"] for r in rows if r.get("flame_at_wall")]
    heights = [r["height"] for r in rows if r["height"] is not None]
    checks = {
        "density_present": {"ok": len(rows) > 1 and not empty, "severity": "blocker", "code": "SMOKE_EMPTY",
                            "detail": ("fewer than two baked frames" if len(rows) < 2 else
                                       f"no smoke in frames {empty[:8]}" if empty else "smoke in every frame after the first")},
        "rises": {"ok": len(heights) > 1 and heights[-1] > heights[0], "severity": "warning", "code": "SMOKE_DOES_NOT_RISE",
                  "detail": (f"height {heights[0]:.2f} to {heights[-1]:.2f} cells" if len(heights) > 1
                             else "too few frames with smoke to tell")},
    }
    if fire:
        burnt = sum(r.get("flame_cells", 0) for r in rows)
        checks["fire_inside"] = {"ok": burnt > 0 and not walls, "severity": "blocker", "code": "FIRE_AT_WALL",
                                 "detail": ("no flame in any frame" if not burnt else
                                            f"flame on the domain's wall in frames {walls[:8]}" if walls
                                            else "the flame stays inside the domain")}
    blockers = [c for c in checks.values() if c["severity"] == "blocker"]
    return {"domain": name, "grid": grid, "fire": fire, "checks": checks, "ok": all(c["ok"] for c in blockers),
            "frames": rows}


def failure(entries: list[dict[str, Any]]) -> str | None:
    """The message a failed blocker stops the call with, its code first; None when every domain passed."""
    bad = [(e["domain"], c) for e in entries for c in e["checks"].values() if not c["ok"] and c["severity"] == "blocker"]
    if not bad:
        return None
    return f"{bad[0][1]['code']}: " + "; ".join(f"{name}: {c['detail']}" for name, c in bad)
