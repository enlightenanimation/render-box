"""``measure.printability``: whether a mesh can be printed on a filament printer as it lies, read from its STL in numpy
with no slicer. Five checks, each with its number and its limit: the bed fit, a closed surface, the thinnest wall, the
area that hangs past the overhang angle, and the longest flat ceiling a printer would have to bridge. STL carries no
unit, so every length is read as millimetres, and the part is judged in the pose the file holds it, Z up."""
from __future__ import annotations

import json
import math
import re
import struct
from pathlib import Path
from typing import Any, Mapping

OUT = Path("out")
#: The most triangles one call reads, and the most faces a wall ray starts from.
MAX_TRIANGLES = 500_000
RAYS = 400
#: Vertices closer than this (mm) are one vertex when edges are counted.
WELD = 1e-5
DEFAULTS = {"bed_x": 220.0, "bed_y": 220.0, "bed_z": 250.0, "min_wall_mm": 0.8, "max_overhang_deg": 45.0,
            "max_bridge_mm": 10.0}


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The mesh gave no result worth using."""


def read_stl(path: str) -> Any:
    """The file's triangles as an (n, 3, 3) array: binary STL by its length, else ASCII by its vertex lines."""
    try:
        import numpy as np
    except ImportError:
        raise Absent("this image carries no numpy") from None
    raw = Path(path).read_bytes()
    if len(raw) >= 84:
        count = struct.unpack_from("<I", raw, 80)[0]
        if count and 84 + 50 * count == len(raw):
            kind = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
            return np.frombuffer(raw, dtype=kind, count=count, offset=84)["v"].astype(np.float64)
    found = re.findall(rb"vertex\s+(\S+)\s+(\S+)\s+(\S+)", raw)
    if not found or len(found) % 3:
        raise Failure(f"{path} is not an STL mesh")
    try:
        return np.array([[float(x) for x in row] for row in found], dtype=np.float64).reshape(-1, 3, 3)
    except ValueError:
        raise Failure(f"{path} is not an STL mesh") from None


def _check(id: str, ok: bool, value: Any, limit: Any, note: str, where: Any = None) -> dict[str, Any]:
    return {"id": id, "ok": bool(ok), "value": value, "limit": limit, "note": note, **({"where": where} if where else {})}


def wall(tris: Any, normal: Any, starts: Any) -> tuple[float | None, list[float] | None]:
    """The thinnest wall among the faces ``starts`` names: from each face's centre a ray goes inward and stops at the
    first other face it meets (Moller-Trumbore over every triangle). ``(mm, the centre it was found at)``."""
    import numpy as np
    v0, e1, e2 = tris[:, 0], tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0]
    span = float(np.linalg.norm(tris.reshape(-1, 3).max(0) - tris.reshape(-1, 3).min(0))) or 1.0
    near, best, at = 1e-6 * span, None, None
    for i in starts:
        origin, way = tris[i].mean(0), -normal[i]
        h = np.cross(way, e2)
        a = np.einsum("ij,ij->i", e1, h)
        hit = np.abs(a) > 1e-12
        f = np.where(hit, 1.0 / np.where(hit, a, 1.0), 0.0)
        s = origin - v0
        u = f * np.einsum("ij,ij->i", s, h)
        q = np.cross(s, e1)
        v = f * (q @ way)
        t = f * np.einsum("ij,ij->i", e2, q)
        hit &= (u >= -1e-9) & (v >= -1e-9) & (u + v <= 1 + 1e-9) & (t > near)
        if hit.any():
            thick = float(t[hit].min())
            if best is None or thick < best:
                best, at = thick, [round(float(x), 3) for x in origin]
    return best, at


def judge(tris: Any, spec: Mapping[str, float]) -> dict[str, Any]:
    """The mesh's facts and the five checks against ``spec`` (``DEFAULTS``' keys)."""
    import numpy as np
    e1, e2 = tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0]
    cross = np.cross(e1, e2)
    twice = np.linalg.norm(cross, axis=1)
    tris, cross, twice = tris[twice > 1e-12], cross[twice > 1e-12], twice[twice > 1e-12]
    if not len(tris):
        raise Failure("the mesh has no triangle with an area")
    normal, area = cross / twice[:, None], twice / 2
    volume = float(np.einsum("ij,ij->i", tris[:, 0], np.cross(tris[:, 1], tris[:, 2])).sum() / 6)
    if volume < 0:
        normal = -normal
    points = tris.reshape(-1, 3)
    low, high = points.min(0), points.max(0)
    size = high - low
    _, ids = np.unique(np.round(points / WELD).astype(np.int64), axis=0, return_inverse=True)
    ids = np.asarray(ids).reshape(-1, 3)
    edges = np.sort(np.concatenate([ids[:, [0, 1]], ids[:, [1, 2]], ids[:, [2, 0]]]), axis=1)
    _, shared = np.unique(edges, axis=0, return_counts=True)
    open_edges = int((shared != 2).sum())
    nz, face_low = normal[:, 2], tris[:, :, 2].min(1)
    on_bed = (face_low <= low[2] + 1e-6) & (nz < -0.98)
    hangs = (nz < -math.sin(math.radians(spec["max_overhang_deg"]))) & ~on_bed
    hang_area = float(area[hangs].sum())
    flat, bridge, bridge_z = (nz < -0.98) & ~on_bed, 0.0, None
    for z in np.unique(np.round(face_low[flat], 2)):
        xy = tris[flat & (np.round(face_low, 2) == z)][:, :, :2].reshape(-1, 2)
        short = float((xy.max(0) - xy.min(0)).min())
        if short > bridge:
            bridge, bridge_z = short, float(z)
    starts = np.unique(np.linspace(0, len(tris) - 1, min(len(tris), RAYS)).astype(int))
    thin, thin_at = wall(tris, normal, starts)
    bed = sorted((spec["bed_x"], spec["bed_y"]))
    lies = sorted((float(size[0]), float(size[1])))
    r = lambda x: round(float(x), 3)   # noqa: E731
    checks = [
        _check("bed_fit", lies[0] <= bed[0] and lies[1] <= bed[1] and size[2] <= spec["bed_z"], [r(x) for x in size],
               [spec["bed_x"], spec["bed_y"], spec["bed_z"]], "the part's extents in mm against the bed, turned a quarter if that fits"),
        _check("watertight", open_edges == 0, open_edges, 0, "edges that do not join exactly two faces"),
        _check("min_wall", thin is not None and thin >= spec["min_wall_mm"], None if thin is None else r(thin),
               spec["min_wall_mm"], f"the thinnest wall in mm among {len(starts)} faces sampled evenly", thin_at),
        _check("overhang", hang_area <= 1.0, r(hang_area), 1.0,
               f"mm2 of surface that faces down past {spec['max_overhang_deg']:g} degrees from vertical, off the bed: it needs support"),
        _check("bridge", bridge <= spec["max_bridge_mm"], r(bridge), spec["max_bridge_mm"],
               "an estimate: the shorter side in mm of the widest flat ceiling's bounding box",
               None if bridge_z is None else {"z": bridge_z}),
    ]
    return {"op": "measure.printability", "unit": "mm (assumed: STL carries none)", "triangles": int(len(tris)),
            "size": [r(x) for x in size], "volume_mm3": r(abs(volume)), "surface_mm2": r(area.sum()), "spec": dict(spec),
            "checks": checks, "failed": [c["id"] for c in checks if not c["ok"]],
            "verdict": "pass" if all(c["ok"] for c in checks) else "fail"}


def printability(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    unknown = set(params) - {"mesh", *DEFAULTS}
    if unknown:
        raise Refusal(f"params.{sorted(unknown)[0]} is not one of this op's")
    tris = read_stl(str(params["mesh"]))
    if len(tris) > MAX_TRIANGLES:
        raise Failure(f"the mesh has {len(tris)} triangles: this check reads up to {MAX_TRIANGLES}")
    report = judge(tris, {k: float(params.get(k, v)) for k, v in DEFAULTS.items()})
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "printability.json").write_text(json.dumps(report, indent=1) + "\n")
    return {"verdict": report["verdict"], "failed": report["failed"], "triangles": report["triangles"]}
