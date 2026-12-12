"""``measure.mesh_match`` inside the graphics interpreter (``python.gfx``): how close one mesh is to a reference.

``mesh_match.py <candidate> <reference> <out> <params json>`` reads both meshes (OBJ, STL, PLY, glTF/GLB or OFF, each
read as ``mesh.collision`` reads one: ``mesh_collision.load``, so the same refusals by name), places the candidate
(``candidate_scale``, then ``align``), and measures it the two ways a 3D program's output is scored against a
reference (the 3D-as-code benchmarks' pair: multi-view silhouettes and Chamfer distance):

1. **Six views.** One pinhole camera (``FOV_DEG``) on each side of the pair (front, back, left, right, top, bottom:
   -Y, +Y, -X, +X, +Z, -Z, Z up), all aimed at the centre of the two meshes' joint box from ``DISTANCE`` times its
   half diagonal, so both meshes are framed the same in every view. Each mesh's triangles are filled into a mask of
   ``view_size`` pixels a side (Pillow), and a view's silhouette IoU is the masks' intersection over their union.
   Perspective, not orthographic: two opposite orthographic silhouettes are mirror images, so six would be three.
   ``out/views/<view>.png`` shows each view: grey where both are, red where only the reference is (missing), blue
   where only the candidate is (extra); ``out/views.png`` holds the six, three to a row, in that order.
2. **Chamfer.** ``samples`` points (default ``SAMPLES``) on each surface, area-weighted with a fixed seed, so the same
   meshes always give the same numbers; each point's distance to the other cloud's nearest (SciPy's KD-tree), the
   symmetric mean ``(mean c->r + mean r->c) / 2``, its share of the reference's box diagonal (``mean_rel``), the 95th
   percentile of the larger direction, and the F-score at ``FSCORE_SHARE`` of the diagonal.

``align``: ``none`` (default: the candidate is measured where it is, as a CAD part with real dimensions should be),
``centre`` (the candidate's box centre moved onto the reference's) or ``normalize`` (that, and the candidate scaled
so its box diagonal is the reference's). Nothing is rotated.

``out/facts.json`` (``render.mesh_match_facts.v1``) holds it all; ``mesh_match_check.py`` (standard library only)
judges it. A mesh ``mesh_collision.load`` refuses is written as ``{"schema", "refused": {"code", "reason", "file"}}``
and nothing else: ``tool_run.py`` fails the call with that code and reason.
"""
from __future__ import annotations

import json
import math
import os
import sys
import time
from pathlib import Path
from typing import Any

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mesh_collision as MC  # noqa: E402 - the one mesh reader and its refusals

SCHEMA = "render.mesh_match_facts.v1"
#: The six views: name and the camera's direction from the centre; up is +Z, and +Y for the two vertical views.
VIEWS = (("front", (0.0, -1.0, 0.0)), ("back", (0.0, 1.0, 0.0)), ("left", (-1.0, 0.0, 0.0)),
         ("right", (1.0, 0.0, 0.0)), ("top", (0.0, 0.0, 1.0)), ("bottom", (0.0, 0.0, -1.0)))
FOV_DEG = 30.0
#: The cameras stand this many joint half-diagonals from the centre: the joint box's bounding sphere fills the view
#: with a little margin (1 / sin(15 degrees) is 3.86).
DISTANCE = 4.2
VIEW_SIZE = 256
SAMPLES = 20_000
SEED = 0
#: The F-score's distance, as a share of the reference's box diagonal.
FSCORE_SHARE = 0.01
ALIGNS = ("none", "centre", "normalize")
#: The overlay's colours: both, reference only (missing), candidate only (extra), neither.
BOTH, MISSING, EXTRA = (200, 200, 200), (220, 40, 40), (40, 90, 230)


def place(vertices: Any, reference: Any, align: str) -> Any:
    """The candidate's vertices placed against the reference's by ``align`` (module docstring)."""
    import numpy as np  # noqa: PLC0415

    if align == "none":
        return vertices
    lo, hi = vertices.min(axis=0), vertices.max(axis=0)
    rlo, rhi = reference.min(axis=0), reference.max(axis=0)
    centred = vertices - (lo + hi) / 2
    if align == "normalize":
        own = float(np.linalg.norm(hi - lo))
        if own > 0:
            centred = centred * (float(np.linalg.norm(rhi - rlo)) / own)
    return centred + (rlo + rhi) / 2


def cameras(points: Any) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """The six cameras framing ``points`` (both meshes' vertices together): each ``{name, eye, right, up, forward}``."""
    import numpy as np  # noqa: PLC0415

    lo, hi = points.min(axis=0), points.max(axis=0)
    centre = (lo + hi) / 2
    radius = max(float(np.linalg.norm(hi - lo)) / 2, 1e-9)
    out = []
    for name, direction in VIEWS:
        d = np.asarray(direction, dtype=np.float64)
        forward = -d
        up = np.array([0.0, 1.0, 0.0]) if abs(d[2]) > 0.5 else np.array([0.0, 0.0, 1.0])
        right = np.cross(forward, up)
        right /= np.linalg.norm(right)
        up = np.cross(right, forward)
        out.append({"name": name, "eye": centre + d * radius * DISTANCE, "right": right, "up": up, "forward": forward})
    return out, {"centre": [float(v) for v in centre], "radius": radius, "fov_deg": FOV_DEG, "distance": DISTANCE}


def silhouette(vertices: Any, faces: Any, camera: dict[str, Any], size: int) -> Any:
    """``size`` x ``size`` bool mask of the triangles seen by ``camera`` (row 0 at the top)."""
    import numpy as np  # noqa: PLC0415
    from PIL import Image, ImageDraw  # noqa: PLC0415

    rel = vertices - camera["eye"]
    x, y, z = rel @ camera["right"], rel @ camera["up"], rel @ camera["forward"]
    focal = (size / 2) / math.tan(math.radians(FOV_DEG) / 2)
    z = np.maximum(z, 1e-9)   # every vertex is in front: the camera stands outside the joint bounding sphere
    px = np.stack([size / 2 + focal * x / z, size / 2 - focal * y / z], axis=1)
    image = Image.new("1", (size, size), 0)
    draw = ImageDraw.Draw(image)
    tri = px[faces]
    for a, b, c in tri.tolist():
        draw.polygon([tuple(a), tuple(b), tuple(c)], fill=1)
    return np.asarray(image, dtype=bool)


def overlay(reference: Any, candidate: Any) -> Any:
    """One view's picture: grey both, red reference only, blue candidate only, black neither."""
    import numpy as np  # noqa: PLC0415

    out = np.zeros((*reference.shape, 3), dtype=np.uint8)
    out[reference & candidate] = BOTH
    out[reference & ~candidate] = MISSING
    out[~reference & candidate] = EXTRA
    return out


def iou(reference: Any, candidate: Any) -> float | None:
    """Intersection over union of two masks; None when both are empty."""
    union = int((reference | candidate).sum())
    return None if union == 0 else int((reference & candidate).sum()) / union


def surface_samples(vertices: Any, faces: Any, count: int, seed: int = SEED) -> Any:
    """``count`` points on the triangles, each triangle chosen by its area, at a uniform place inside it."""
    import numpy as np  # noqa: PLC0415

    tri = vertices[faces]
    area = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1) / 2
    total = float(area.sum())
    if not total > 0:
        return tri.reshape(-1, 3)[:count]   # a mesh with no area: its corners are all there is
    rng = np.random.default_rng(seed)
    pick = rng.choice(len(faces), size=count, p=area / total)
    u, v = rng.random(count), rng.random(count)
    flip = u + v > 1
    u[flip], v[flip] = 1 - u[flip], 1 - v[flip]
    t = tri[pick]
    return t[:, 0] + u[:, None] * (t[:, 1] - t[:, 0]) + v[:, None] * (t[:, 2] - t[:, 0])


def chamfer(candidate: Any, reference: Any, diagonal: float) -> dict[str, Any]:
    """The symmetric Chamfer distance of two point clouds and its shares of the reference's diagonal."""
    import numpy as np  # noqa: PLC0415
    from scipy.spatial import cKDTree  # noqa: PLC0415

    c_to_r = cKDTree(reference).query(candidate)[0]
    r_to_c = cKDTree(candidate).query(reference)[0]
    mean = (float(c_to_r.mean()) + float(r_to_c.mean())) / 2
    tau = FSCORE_SHARE * diagonal
    precision, recall = float((c_to_r <= tau).mean()), float((r_to_c <= tau).mean())
    scale = diagonal if diagonal > 0 else 1.0
    return {"samples": int(len(candidate)), "mean": mean, "mean_rel": mean / scale,
            "candidate_to_reference": float(c_to_r.mean()), "reference_to_candidate": float(r_to_c.mean()),
            "p95_rel": max(float(np.percentile(c_to_r, 95)), float(np.percentile(r_to_c, 95))) / scale,
            "tau_rel": FSCORE_SHARE, "precision": precision, "recall": recall,
            "fscore": 0.0 if precision + recall == 0 else 2 * precision * recall / (precision + recall)}


def describe(vertices: Any, faces: Any) -> dict[str, Any]:
    import numpy as np  # noqa: PLC0415

    lo, hi = vertices.min(axis=0), vertices.max(axis=0)
    return {"faces": int(len(faces)), "vertices": int(len(vertices)),
            "bounds": [[float(v) for v in lo], [float(v) for v in hi]],
            "extents": [float(v) for v in hi - lo], "diagonal": float(np.linalg.norm(hi - lo))}


def sheet(pictures: list[Any], columns: int = 3) -> Any:
    """The views side by side, ``columns`` to a row in ``VIEWS`` order, a 2-pixel dark line between them."""
    import numpy as np  # noqa: PLC0415

    size = pictures[0].shape[0]
    rows = -(-len(pictures) // columns)
    gap = 2
    out = np.full((rows * size + (rows - 1) * gap, columns * size + (columns - 1) * gap, 3), 40, dtype=np.uint8)
    for k, picture in enumerate(pictures):
        r, c = divmod(k, columns)
        out[r * (size + gap):r * (size + gap) + size, c * (size + gap):c * (size + gap) + size] = picture
    return out


def measure(candidate: tuple[Any, Any], reference: tuple[Any, Any], out: Path, params: dict[str, Any]) -> dict:
    """The facts of one candidate (vertices, faces) against one reference, the views written under ``out``."""
    import numpy as np  # noqa: PLC0415
    from PIL import Image  # noqa: PLC0415

    align = params.get("align", ALIGNS[0])
    size = int(params.get("view_size", VIEW_SIZE))
    count = int(params.get("samples", SAMPLES))
    (cv, cf), (rv, rf) = candidate, reference
    cv = place(np.asarray(cv, dtype=np.float64), np.asarray(rv, dtype=np.float64), align)
    rv = np.asarray(rv, dtype=np.float64)
    facts: dict[str, Any] = {"schema": SCHEMA, "align": align, "view_size": size,
                             "candidate": describe(cv, cf), "reference": describe(rv, rf)}
    started = time.monotonic()
    cams, frame = cameras(np.concatenate([cv, rv]))
    facts["framing"] = frame
    views, pictures = [], []
    (out / "views").mkdir(parents=True, exist_ok=True)
    for cam in cams:
        rmask, cmask = silhouette(rv, rf, cam, size), silhouette(cv, cf, cam, size)
        picture = overlay(rmask, cmask)
        Image.fromarray(picture).save(out / "views" / f"{cam['name']}.png")
        pictures.append(picture)
        views.append({"name": cam["name"], "iou": iou(rmask, cmask), "reference_px": int(rmask.sum()),
                      "candidate_px": int(cmask.sum()), "file": f"views/{cam['name']}.png"})
    Image.fromarray(sheet(pictures)).save(out / "views.png")
    facts["views"] = views
    facts["views_s"] = round(time.monotonic() - started, 3)
    started = time.monotonic()
    facts["chamfer"] = chamfer(surface_samples(cv, cf, count), surface_samples(rv, rf, count),
                               facts["reference"]["diagonal"])
    facts["chamfer_s"] = round(time.monotonic() - started, 3)
    return facts


def build(candidate: Path, reference: Path, out: Path, params: dict[str, Any]) -> dict:
    try:
        import numpy as np  # noqa: PLC0415
        import PIL  # noqa: F401, PLC0415
        import scipy.spatial  # noqa: F401, PLC0415
        import trimesh  # noqa: PLC0415
    except ImportError as missing:
        raise MC.Refused("NOT_IN_IMAGE", f"this interpreter has no {missing.name}") from None
    meshes = []
    for path, scale in ((candidate, float(params.get("candidate_scale", 1.0))), (reference, 1.0)):
        mesh = MC.load(path, scale)
        meshes.append((np.asarray(mesh.vertices, dtype=np.float64), np.asarray(mesh.faces, dtype=np.int64)))
    facts = measure(meshes[0], meshes[1], out, params)
    facts["files"] = {"candidate": candidate.name, "reference": reference.name}
    facts["candidate_scale"] = float(params.get("candidate_scale", 1.0))
    facts["tools"] = {"trimesh": trimesh.__version__, "numpy": np.__version__}
    return facts


def main(argv: list[str]) -> int:
    if len(argv) != 4:
        print("usage: mesh_match.py <candidate> <reference> <out> <params json>", file=sys.stderr)
        return 2
    candidate, reference, out, params = Path(argv[0]), Path(argv[1]), Path(argv[2]), json.loads(argv[3])
    out.mkdir(parents=True, exist_ok=True)
    try:
        facts = build(candidate, reference, out, params)
    except MC.Refused as refusal:
        facts = {"schema": SCHEMA, "refused": {"code": refusal.code, "reason": str(refusal)}}
    (out / "facts.json").write_text(json.dumps(facts, indent=1, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
