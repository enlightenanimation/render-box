"""``blender.render``'s liquid check: a baked Mantaflow liquid read back from its cache and held to two facts.

``worker/blender_liquid.py`` bakes every Mantaflow liquid domain of the scene into a cache of its own (``UNI`` data,
resumable, so the level set ``phi`` is kept beside the FLIP particles ``pp``) and gives each frame to ``frame_row``;
``check`` then judges the domain. Blockers (a failed one stops the call before it renders: ``LIQUID_VOLUME_DRIFT`` or
``LIQUID_ESCAPED``):

- ``volume_held``: the liquid's volume, the cells inside the level set (``phi < 0``, the surface Blender meshes and
  renders) times a cell's world volume, stays within ``DRIFT`` of the first baked frame's on every frame. A scene
  whose liquid only falls, splashes and settles keeps its amount; a drift beyond that is the solver gaining or losing
  liquid, which the picture would show as water appearing or vanishing.
- ``inside_domain``: no live particle leaves the domain's grid, and no vertex of the rendered surface lies more than one
  cell outside the domain's box.

The cache's ``.uni`` files are gzip. Particles (``PB02``): six int32 (count, the grid's x, y and z size, element type,
bytes an element), 256 bytes of info and a uint64 timestamp, so records start at byte 292; each is float32 x, y, z in
grid cells and an int32 flag, 1024 marking a deleted particle. A grid (``MNT3``): the grid's x, y and z size in the
first three int32 after the magic, its float32 values last, x fastest. The grid's outer layer is the domain's boundary,
so volume counts the inner cells only.

NumPy and the standard library only, so the contract tests run it without Blender.
"""
from __future__ import annotations

import gzip
import hashlib
import struct
from pathlib import Path
from typing import Any

import numpy as np

SCHEMA = "render.liquid.v1"
#: The FLIP particle radius every bake uses, in cells. Mantaflow builds the level set from particle spheres of this
#: radius and re-seeds the cells inside it, so a radius too large grows the liquid every step and one too small lets
#: it drain away. Blender 5.3.0, the dam break of a 0.98 x 1.98 x 0.98 block in a 2 m domain at resolution 64, volume
#: at frame 120 against frame 1 (live 12-10): radius 0.5 -45 %, 0.6 -10 %, 0.65 +1 %, 0.7 +10 %, 1.0 (Blender's
#: default) +99 %.
PARTICLE_RADIUS = 0.65
#: The timestepping that radius was measured with, Blender's defaults: the gain comes a step at a time, so more steps
#: a frame tip the balance (CFL 1 with up to 8 steps: +18 % over the same 120 frames at radius 0.65).
CFL, TIMESTEPS_MIN, TIMESTEPS_MAX = 2.0, 1, 4
#: The most a frame's volume may differ from the first baked frame's, as a fraction.
DRIFT = 0.10
#: The flag Mantaflow sets on a deleted particle.
DELETED = 1024
PARTICLE_HEADER = 292
PARTICLE = np.dtype([("p", "<f4", 3), ("f", "<i4")])


def read_particles(path: Path) -> tuple[tuple[int, int, int], np.ndarray]:
    """A ``pp_####.uni`` file: the grid's size and the live particles' positions in cells (float32)."""
    data = gzip.open(path).read()
    if data[:4] != b"PB02":
        raise ValueError(f"{path.name} is not a Mantaflow particle file")
    count, nx, ny, nz = struct.unpack("<4i", data[4:20])
    records = data[PARTICLE_HEADER:PARTICLE_HEADER + count * PARTICLE.itemsize]
    rows = np.frombuffer(records, dtype=PARTICLE, count=count)
    return (nx, ny, nz), rows["p"][(rows["f"] & DELETED) == 0]


def particle_hash(live: np.ndarray) -> str:
    """The sha256 of the live positions in sorted order: Mantaflow's threads may store the same particles in another
    order (a bake at 8 threads and at 16 gave the same surface mesh, byte for byte, and other particle files)."""
    ordered = live[np.lexsort(live.T[::-1])] if len(live) else live
    return hashlib.sha256(np.ascontiguousarray(ordered, dtype="<f4").tobytes()).hexdigest()


def read_grid(path: Path) -> np.ndarray:
    """An ``MNT3`` grid file as a float array indexed [z, y, x]."""
    data = gzip.open(path).read()
    if data[:4] != b"MNT3":
        raise ValueError(f"{path.name} is not a Mantaflow grid file")
    nx, ny, nz = struct.unpack("<3i", data[4:16])
    size = nx * ny * nz * 4
    return np.frombuffer(data[len(data) - size:], dtype="<f4").reshape(nz, ny, nx)


def frame_row(data: Path, frame: int, cell_volume: float, mesh_outside: int = 0) -> dict[str, Any]:
    """One baked frame of a domain: its volume, live particles, particles outside the grid, the rendered surface's
    vertices outside the domain (counted by the Blender side) and the live particles' ``particle_hash``."""
    size, live = read_particles(data / f"pp_{frame:04d}.uni")
    phi = read_grid(data / f"phi_{frame:04d}.uni")
    if phi.shape != (size[2], size[1], size[0]):
        raise ValueError(f"frame {frame}: the level set is {phi.shape[::-1]}, the particles' grid {size}")
    inside = phi[1:-1, 1:-1, 1:-1] < 0
    outside = int(((live < 0) | (live > np.array(size, dtype=np.float32))).any(axis=1).sum()) if len(live) else 0
    return {"frame": frame, "volume": round(float(inside.sum()) * cell_volume, 6), "particles": int(len(live)),
            "particles_outside": outside, "mesh_outside": int(mesh_outside),
            "sha256": particle_hash(live)}


def check(name: str, grid: tuple[int, int, int], cell_volume: float, rows: list[dict[str, Any]]) -> dict[str, Any]:
    """One domain's entry: its frames and the two blockers."""
    first = rows[0]["volume"] if rows else 0.0
    ratios = [r["volume"] / first for r in rows] if first > 0 else []
    held = bool(ratios) and max(abs(r - 1.0) for r in ratios) <= DRIFT
    escaped = [r["frame"] for r in rows if r["particles_outside"] or r["mesh_outside"]]
    checks = {
        "volume_held": {"ok": held, "severity": "blocker", "code": "LIQUID_VOLUME_DRIFT",
                        "detail": ("no liquid in the first baked frame" if not ratios else
                                   f"volume {min(ratios):.3f} to {max(ratios):.3f} of frame {rows[0]['frame']}'s "
                                   f"{first:.4f}, allowed {1 - DRIFT:.2f} to {1 + DRIFT:.2f}")},
        "inside_domain": {"ok": not escaped, "severity": "blocker", "code": "LIQUID_ESCAPED",
                          "detail": (f"liquid outside the domain in frames {escaped[:8]}" if escaped
                                     else "every particle and surface vertex inside the domain")},
    }
    return {"domain": name, "grid": list(grid), "cell_volume": cell_volume, "particle_radius": PARTICLE_RADIUS,
            "volume_range": [round(min(ratios), 4), round(max(ratios), 4)] if ratios else None,
            "checks": checks, "ok": all(c["ok"] for c in checks.values()), "frames": rows}


def failure(entries: list[dict[str, Any]]) -> str | None:
    """The message a failed blocker stops the call with, its code first; None when every domain passed."""
    bad = [(e["domain"], c) for e in entries for c in e["checks"].values() if not c["ok"]]
    if not bad:
        return None
    return f"{bad[0][1]['code']}: " + "; ".join(f"{name}: {c['detail']}" for name, c in bad)
