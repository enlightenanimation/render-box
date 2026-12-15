"""Real2Sim: a filmed room as a reference world, and the AHa-3D loop that fits a Blender scene to it (tool venv, CPU).

    python real2sim.py reconstruct <spec json>   real2sim.reconstruct
    python real2sim.py xray <spec json>          measure.xray
    python real2sim.py fit_pose <spec json>      real2sim.fit_pose
    python real2sim.py fit_light <spec json>     real2sim.fit_light

Each runs in the tool venv (``python.vision``: NumPy, SciPy, OpenCV, Open3D and scikit-image, wave two's group
``real2sim``) and writes under ``out/``. The X-ray, the priority queue, the frame proposer and both solvers are
adapted from AHa-3D (https://github.com/KevinXu02/aha-3d, Apache-2.0, Copyright 2026 Congrong Xu: its
``group_xray``, ``coverage_queue``, ``view_quality`` and ``pose_icp``), rewritten for Render Box's files; no code of
it is copied.

**The world's frame and units.** ``video.camera_solve`` places the first solved camera at the origin looking along +Y,
up +Z, at an arbitrary scale. ``real2sim.reconstruct`` keeps that frame and makes it metric: ``image.geometry``'s metric
depth at the solve's own points gives each picture's ratio, their median is the scale, and their
spread is a blocker. Every later file (``world/cameras.json``, depths, point clouds, poses) is in metres in that frame,
with OpenCV's camera convention (``w2c``: x right, y down, z ahead) as ``render.camera_solve.v1`` writes it.

**reconstruct** writes ``out/world/`` for ``world_create`` (World v0): ``world.json`` (``render.real2sim.world.v1``),
``cameras.json`` (the solve, scaled), ``frames/``, ``depth/`` (each picture's depth aligned to the metric world,
``.npz`` float32, 0 where none), ``masks/<object>/``, ``reference/points.ply`` and ``reference/objects/<object>.ply``.
Given ``tag_size_m``, an AprilTag (36h11, OpenCV's own detector) seen in two or more pictures
anchors the scale: its corners triangulated from the solve's cameras give its side in the solve's units, so the scale
is a known size over a measured one, and the depths' median ratio is kept beside it as a check (``depth_scale``).

**xray** pairs each frame ``blender.render`` drew with ``passes: true`` to the reference frame taken from the same
camera (rotation within ``PAIR_DEG``, centre within ``PAIR_M``), and writes one overlay a pair, the objects ranked by
their 3D error (the queue) with the top-K frames that show each one best (the proposer), and ``metrics.json``.

**fit_pose** snaps one object's mesh onto its reference points: Open3D point-to-plane ICP from a few seeds, then
SciPy's bounded robust least squares over the free degrees (rigid, rigid with scale, or on the floor: x, y and yaw).
**fit_light** solves each light's power (and, asked, its colour) and the ambient's gain by bounded linear least
squares on renders of each light alone, since light adds linearly.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import shutil
import sys
import time
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import physics as P  # noqa: E402 - the runners' shared run_verb, notes and refusals
import physics_fit as PF  # noqa: E402 - run_record, loaded the one way the runners load it

rr = PF.rr
OUT = Path("out")
TOOL = "real2sim"
WORLD_SCHEMA = "render.real2sim.world.v1"
CAMERAS_SCHEMA = "render.camera_solve.v1"
PASSES_SCHEMA = "render.passes.v1"
#: The two refusals by name (protocol.ERROR_CODES, render_worker.OP_REFUSALS); every other fault is OP_FAILED with its
#: reason. A reconstruct that cannot scale the solve, or whose world fails a blocker, has no world to fit a scene to;
#: an X-ray whose renders were not drawn from the world's own cameras and lens has nothing to compare.
UNRELIABLE = "REAL2SIM_UNRELIABLE"
UNPAIRED = "XRAY_UNPAIRED"
#: A rendered frame and a reference frame are one camera when their rotations differ by at most PAIR_DEG degrees
#: and their centres by at most PAIR_M metres.
PAIR_DEG, PAIR_M = 0.5, 0.02
#: The most pictures and objects a reconstruct takes, and the most back-projected pixels a picture gives.
FRAMES_MAX, OBJECTS_MAX, PIXELS_A_FRAME = 32, 8, 200_000
#: The tag anchor: a side this far from the four sides' mean, or corners reprojected this many pixels off, is a warning.
TAG_SQUARE, TAG_REPROJECT_PX = 0.05, 2.0
#: fit_pose: the model's surface samples and the seeds' yaw step (degrees).
MODEL_SAMPLES, YAW_STEP_DEG = 20_000, 90.0
#: fit_light: the most pixels the solve reads, and the linear reference value from which a pixel counts as clipped.
LIGHT_PIXELS, CLIPPED = 200_000, 0.98


def fail(reason: str, code: str | None = None) -> None:
    P.fail(reason, code)


def code_digest() -> str:
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def _sha(path: str | Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _inputs(names: Sequence[str | Path]) -> dict[str, str]:
    return {str(n): _sha(n) for n in dict.fromkeys(str(n) for n in names)}


def write_json(path: Path, doc: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")


def write_metrics(doc: Mapping[str, Any]) -> None:
    """``out/metrics.json`` (studio.report.v1), and in the op's run folder when the worker gives one, with its
    ``measure.scored`` event, as ``physics_fit.write_metrics`` does for its own op."""
    problems = rr.metrics_problems(doc)
    if problems:
        fail(f"the report breaks its rules: {problems[0]}")
    text = json.dumps(doc, sort_keys=True, indent=1) + "\n"
    OUT.mkdir(exist_ok=True)
    (OUT / "metrics.json").write_text(text)
    folder = os.environ.get("RENDER_OP_RUN")
    if folder and Path(folder).is_dir():
        (Path(folder) / "metrics.json").write_text(text)
        rows = [rr.event(0, "measure.scored", doc["op"], {"score": doc["score"], "verdict": doc["verdict"]})]
        (Path(folder) / "events.jsonl").write_text(rr.events_text(rows))


# -- files ---------------------------------------------------------------------------------------------------------

PLY_ROW = np.dtype([("xyz", "<f4", 3), ("rgb", "u1", 3)])
PLY_HEAD = ("ply\nformat binary_little_endian 1.0\nelement vertex {n}\nproperty float x\nproperty float y\n"
            "property float z\nproperty uchar red\nproperty uchar green\nproperty uchar blue\nend_header\n")


def read_ply(path: str | Path) -> tuple[np.ndarray, np.ndarray | None]:
    """A PLY's vertices (n, 3) float64 and colours (n, 3) uint8 or None: ``camera_solve.write_ply``'s binary form and
    this module's read directly, any other through Open3D."""
    data = Path(path).read_bytes()
    end = data.find(b"end_header\n")
    if not data.startswith(b"ply\n") or end < 0:
        fail(f"{path} is not a PLY file")
    head = data[:end + len(b"end_header\n")].decode("ascii", "replace")
    count = next((int(line.split()[-1]) for line in head.split("\n") if line.startswith("element vertex")), -1)
    if head == PLY_HEAD.format(n=count):
        rows = np.frombuffer(data, dtype=PLY_ROW, count=count, offset=len(head))
        return rows["xyz"].astype(np.float64), rows["rgb"].copy()
    import open3d as o3d  # noqa: PLC0415

    cloud = o3d.io.read_point_cloud(str(path))
    xyz = np.asarray(cloud.points, dtype=np.float64)
    rgb = (np.asarray(cloud.colors) * 255).round().astype(np.uint8) if cloud.has_colors() else None
    return xyz, rgb


def write_ply(path: Path, xyz: np.ndarray, rgb: np.ndarray | None = None) -> None:
    """Binary little-endian float x, y, z and uchar red, green, blue (grey where none), as ``camera_solve`` writes."""
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = np.empty(len(xyz), dtype=PLY_ROW)
    rows["xyz"] = xyz.astype(np.float32)
    rows["rgb"] = np.full((len(xyz), 3), 200, np.uint8) if rgb is None else rgb.astype(np.uint8)
    path.write_bytes(PLY_HEAD.format(n=len(xyz)).encode() + rows.tobytes())


def read_exr(path: str | Path) -> np.ndarray:
    """An OpenEXR's first part as float32, (h, w) for one channel or (h, w, 3) RGB, through the OpenEXR binding
    (OpenCV's wheel carries no EXR codec): Blender's one-channel depth pass, or a render's R, G and B."""
    import OpenEXR  # noqa: PLC0415

    try:
        channels = OpenEXR.File(str(path)).channels()
    except Exception as exc:  # noqa: BLE001 - the binding raises its own errors for a file that is not an OpenEXR
        fail(f"{path} is not an OpenEXR file this machine reads ({exc})")
    for key in ("RGB", "RGBA"):
        if key in channels:
            return np.asarray(channels[key].pixels[..., :3], np.float32)
    if all(c in channels for c in "RGB"):
        return np.stack([np.asarray(channels[c].pixels, np.float32) for c in "RGB"], axis=2)
    if len(channels) != 1:
        fail(f"{path} holds channels {sorted(channels)}: one (a depth) or R, G and B")
    return np.asarray(next(iter(channels.values())).pixels, np.float32)


def _imread(path: str | Path) -> np.ndarray:
    import cv2  # noqa: PLC0415

    if str(path).lower().endswith(".exr"):
        raw = read_exr(path)
        return raw[..., ::-1] if raw.ndim == 3 else raw   # BGR, as OpenCV gives every other picture
    raw = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    if raw is None:
        fail(f"{path} is not a picture this machine reads")
    return raw


def read_picture(path: str | Path) -> np.ndarray:
    """A picture as RGB uint8 (png, jpg, tif, webp; a 16-bit picture is cut to 8)."""
    raw = _imread(path)
    if raw.dtype == np.uint16:
        raw = (raw // 257).astype(np.uint8)
    if raw.ndim == 2:
        return np.repeat(raw[..., None], 3, axis=2)
    return np.ascontiguousarray(raw[..., 2::-1])


def read_linear(path: str | Path) -> np.ndarray:
    """A picture as linear RGB float32: an OpenEXR as it is, an 8 or 16-bit picture through the sRGB curve."""
    if str(path).lower().endswith(".exr"):
        raw = read_exr(path)
        return np.ascontiguousarray(np.repeat(raw[..., None], 3, axis=2) if raw.ndim == 2 else raw)
    raw = _imread(path)
    raw = np.repeat(raw[..., None], 3, axis=2) if raw.ndim == 2 else raw[..., 2::-1]
    s = raw.astype(np.float32) / (65535.0 if raw.dtype == np.uint16 else 255.0)
    return np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4).astype(np.float32)


def read_single(path: str | Path) -> np.ndarray:
    """The first channel of an OpenEXR or a 16 or 8-bit picture as float64 (a depth, an object index or a mask)."""
    raw = _imread(path)
    return (raw[..., 0] if raw.ndim == 3 else raw).astype(np.float64)


def read_mask(path: str | Path) -> np.ndarray:
    """A mask (``image.segment``'s ``mask_NN.png``, or this module's): True where it is over half white."""
    raw = _imread(path)
    top = 65535 if raw.dtype == np.uint16 else 1.0 if raw.dtype.kind == "f" else 255
    return ((raw[..., 0] if raw.ndim == 3 else raw).astype(np.float64) / top) > 0.5


# -- cameras -----------------------------------------------------------------------------------------------------------

def intrinsics(lens: Mapping[str, Any], width: int, height: int) -> tuple[float, float, float, float]:
    """The solve's lens (at plate size) at a picture of ``width`` x ``height``: fx, fy, cx, cy in pixels."""
    kx, ky = width / float(lens["width"]), height / float(lens["height"])
    return float(lens["fx"]) * kx, float(lens["fy"]) * ky, float(lens["cx"]) * kx, float(lens["cy"]) * ky


def project(points: np.ndarray, w2c: np.ndarray, k: Sequence[float]) -> tuple[np.ndarray, np.ndarray]:
    """World points through a camera: pixel coordinates (n, 2; a pixel's centre at +0.5) and depth along the view."""
    cam = points @ w2c[:, :3].T + w2c[:, 3]
    z = cam[:, 2]
    with np.errstate(divide="ignore", invalid="ignore"):
        uv = np.stack([k[0] * cam[:, 0] / z + k[2], k[1] * cam[:, 1] / z + k[3]], axis=1)
    return uv, z


def backproject(depth: np.ndarray, w2c: np.ndarray, k: Sequence[float], keep: np.ndarray) -> np.ndarray:
    """The pixels ``keep`` marks, at their depth along the view, to world points: ``project``'s inverse."""
    v, u = np.nonzero(keep)
    z = depth[v, u]
    cam = np.stack([(u + 0.5 - k[2]) * z / k[0], (v + 0.5 - k[3]) * z / k[1], z], axis=1)
    return (cam - w2c[:, 3]) @ w2c[:, :3]


def pixels_seen(points: np.ndarray, w2c: np.ndarray, k: Sequence[float], shape: tuple[int, int]
                ) -> tuple[np.ndarray, np.ndarray]:
    """The integer pixels (n, 2: x, y) of the points in front of the camera and inside the picture, and their depths."""
    h, w = shape
    uv, z = project(points, w2c, k)
    inside = (z > 1e-9) & np.isfinite(uv).all(1) & (uv[:, 0] >= 0) & (uv[:, 0] < w) & (uv[:, 1] >= 0) & (uv[:, 1] < h)
    return np.floor(uv[inside]).astype(int), z[inside]


def camera_centre(w2c: np.ndarray) -> np.ndarray:
    return -w2c[:, :3].T @ w2c[:, 3]


def rotation_deg(a: np.ndarray, b: np.ndarray) -> float:
    cos = (np.trace(a @ b.T) - 1) / 2
    return math.degrees(math.acos(max(-1.0, min(1.0, float(cos)))))


def same_camera(a: np.ndarray, b: np.ndarray) -> bool:
    """Two ``w2c`` matrices are one camera: rotation within ``PAIR_DEG``, centre within ``PAIR_M``."""
    return (rotation_deg(a[:, :3], b[:, :3]) <= PAIR_DEG
            and float(np.linalg.norm(camera_centre(a) - camera_centre(b))) <= PAIR_M)


def scaled_cameras(cameras: Mapping[str, Any], scale: float) -> dict[str, Any]:
    """``render.camera_solve.v1`` with its world made metric: every camera's translation times ``scale``."""
    doc = json.loads(json.dumps(cameras))
    for row in doc["frames"]:
        if row.get("solved"):
            for r in row["matrix_world"][:3]:
                r[3] = round(r[3] * scale, 9)
            for r in row["w2c"]:
                r[3] = round(r[3] * scale, 9)
    world = doc.get("world") or {}
    doc["world"] = {**world, "depth_m": round(float(world.get("depth_m", 1.0)) * scale, 6), "metric_scale": round(scale, 9),
                    "units": "metres, from image.geometry's metric depth (real2sim.reconstruct)"}
    return doc


# -- real2sim.reconstruct ------------------------------------------------------------------------------------------------

def frame_ratios(points: np.ndarray, w2c: np.ndarray, k: Sequence[float], depth: np.ndarray) -> np.ndarray:
    """image.geometry's depth over the solve's depth at each of the solve's points this picture sees where its depth has a
    value."""
    px, z = pixels_seen(points, w2c, k, depth.shape)
    d = depth[px[:, 1], px[:, 0]]
    seen = d > 0
    return d[seen] / z[seen]


def align_scale(ratios: Sequence[np.ndarray], min_pairs: int) -> tuple[float, list[float | None], float]:
    """The world's scale (the median of the pictures' median ratios), each picture's ratio (None with fewer than
    ``min_pairs`` points) and the spread: the farthest picture's ratio from the scale, over the scale. (A median
    absolute deviation of three ratios read 0.8 per cent on a TUM office plate whose third picture sat 13 per cent off,
    10 Dec 2026: with a few pictures only the farthest says they disagree.)"""
    each = [float(np.median(r)) if len(r) >= min_pairs else None for r in ratios]
    used = [r for r in each if r is not None]
    if not used:
        fail(f"no picture sees {min_pairs} of the solve's points where its depth has a value: name pictures of the "
             "solved frames (indices) and image.geometry's file of each", UNRELIABLE)
    scale = float(np.median(used))
    spread = float(max(abs(r - scale) for r in used) / scale)
    return scale, each, spread


def tag_corners(rgb: np.ndarray) -> dict[int, np.ndarray]:
    """Every AprilTag 36h11 OpenCV finds in a picture: its id and its four outer corners (pixels, the picture's corner
    at 0, as camera_solve's lens has it)."""
    import cv2  # noqa: PLC0415

    tags = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_APRILTAG_36h11)
    grey = cv2.cvtColor(np.ascontiguousarray(rgb), cv2.COLOR_RGB2GRAY)
    params = cv2.aruco.DetectorParameters()
    params.cornerRefinementMethod = cv2.aruco.CORNER_REFINE_SUBPIX   # the corners to a tenth of a pixel, not one
    corners, ids, _ = cv2.aruco.ArucoDetector(tags, params).detectMarkers(grey)
    if ids is None:
        return {}
    return {int(i): np.asarray(c, np.float64).reshape(4, 2) + 0.5 for i, c in zip(ids.ravel(), corners)}


def triangulate(views: Sequence[tuple[np.ndarray, Sequence[float], np.ndarray]]) -> np.ndarray:
    """One point from two or more views (``w2c`` 3x4, ``k`` (fx, fy, cx, cy), pixel ``uv``): the linear least squares
    of its projections (DLT)."""
    rows = []
    for w2c, k, uv in views:
        cam = np.array([[k[0], 0, k[2]], [0, k[1], k[3]], [0, 0, 1]]) @ np.asarray(w2c, np.float64)[:3]
        rows += [uv[0] * cam[2] - cam[0], uv[1] * cam[2] - cam[1]]
    x = np.linalg.svd(np.asarray(rows))[2][-1]
    return x[:3] / x[3]


def tag_anchor(views: Sequence[tuple[np.ndarray, Sequence[float], np.ndarray]], size_m: float) -> dict[str, float]:
    """The scale (metres per solve unit) that gives a square tag of side ``size_m`` its size: its four corners
    triangulated from each view's corners, their sides' mean in the solve's units, and how square and how well
    reprojected they are."""
    corners = np.array([triangulate([(w, k, c[j]) for w, k, c in views]) for j in range(4)])
    sides = np.linalg.norm(corners - np.roll(corners, -1, axis=0), axis=1)
    side = float(sides.mean())
    if not side > 0:
        fail("the tag's corners triangulate to one point: the pictures that see it were taken from one place", UNRELIABLE)
    errors = [float(np.linalg.norm(project(corners[j:j + 1], w, k)[0][0] - c[j])) for w, k, c in views for j in range(4)]
    return {"scale": size_m / side, "side_units": side, "square": float(np.abs(sides - side).max() / side),
            "reproject_px": float(np.median(errors)), "views": len(views)}


def read_objects(path: str | None, frames: Sequence[str]) -> list[dict[str, Any]]:
    """``params.objects``: ``{"objects": [{"name", "masks": {picture: mask}}]}``, each mask one of the call's inputs."""
    if not path:
        return []
    doc = json.loads(Path(path).read_text())
    rows = doc.get("objects") if isinstance(doc, Mapping) else None
    if not isinstance(rows, list) or not 1 <= len(rows) <= OBJECTS_MAX:
        fail(f"params.objects is a .json of {{\"objects\": [...]}} with 1 to {OBJECTS_MAX} objects")
    names: set[str] = set()
    for row in rows:
        name = row.get("name") if isinstance(row, Mapping) else None
        masks = row.get("masks") if isinstance(row, Mapping) else None
        if not isinstance(name, str) or not 1 <= len(name) <= 64 or name in names \
                or not name.replace("_", "").replace("-", "").isalnum():
            fail("each object has a name of its own: letters, digits, - and _, at most 64")
        names.add(name)
        if not isinstance(masks, Mapping) or not masks or set(masks) - set(frames):
            fail(f"object {name}: masks maps some of params.frames to their mask")
        for mask in masks.values():
            if not isinstance(mask, str) or mask.startswith("-") or not Path(mask).is_file():
                fail(f"object {name}: {mask} is not one of the call's inputs")
    return rows


def clean_cloud(xyz: np.ndarray, rgb: np.ndarray, voxel: float) -> tuple[np.ndarray, np.ndarray]:
    """Open3D: each voxel's mean point, then the statistical outliers left out (20 neighbours, 2 sigma)."""
    import open3d as o3d  # noqa: PLC0415

    if len(xyz) == 0:
        return xyz, rgb
    cloud = o3d.geometry.PointCloud(o3d.utility.Vector3dVector(xyz))
    cloud.colors = o3d.utility.Vector3dVector(rgb.astype(np.float64) / 255)
    cloud = cloud.voxel_down_sample(voxel)
    if len(cloud.points) > 40:
        cloud, _ = cloud.remove_statistical_outlier(nb_neighbors=20, std_ratio=2.0)
    return np.asarray(cloud.points), (np.asarray(cloud.colors) * 255).round().astype(np.uint8)


def verb_reconstruct(spec: Mapping[str, Any]) -> dict[str, Any]:
    import cv2  # noqa: PLC0415

    started, p = time.monotonic(), spec["params"]
    cameras = json.loads(Path(p["cameras"]).read_text())
    if cameras.get("schema") != CAMERAS_SCHEMA:
        fail(f"params.cameras is video.camera_solve's out/cameras.json ({CAMERAS_SCHEMA})")
    frames, geometry = list(p["frames"]), list(p["geometry"])
    indices = [int(i) for i in p["indices"]]
    rows = {int(r["index"]): r for r in cameras["frames"]}
    for i in indices:
        if not (rows.get(i) or {}).get("solved"):
            fail(f"index {i} is not a frame video.camera_solve placed: name solved frames")
    objects = read_objects(p.get("objects"), frames)
    sfm, _ = read_ply(p["points"])
    if len(sfm) < 8:
        fail("params.points holds fewer than 8 of the solve's points")
    min_pairs, max_spread = int(p.get("min_pairs", 20)), float(p.get("max_scale_spread", 0.15))
    max_error, voxel = float(p.get("max_depth_error", 0.1)), float(p.get("voxel_m", 0.01))
    tag_size = float(p["tag_size_m"]) if p.get("tag_size_m") is not None else None
    tag_id = int(p["tag_id"]) if p.get("tag_id") is not None else None

    shots = []
    for name, geo, index in zip(frames, geometry, indices):
        rgb = read_picture(name)
        h, w = rgb.shape[:2]
        with np.load(geo, allow_pickle=False) as npz:
            depth = np.asarray(npz["depth"], dtype=np.float64)
            valid = np.asarray(npz["mask"], dtype=bool) if "mask" in npz.files else depth > 0
        if depth.shape != (h, w):
            fail(f"{geo} is {depth.shape[1]}x{depth.shape[0]} and {name} {w}x{h}: run image.geometry on that picture")
        w2c = np.asarray(rows[index]["w2c"], dtype=np.float64)
        k = intrinsics(cameras["lens"], w, h)
        depth = np.where(valid & np.isfinite(depth), depth, 0.0)
        shots.append({"name": name, "index": index, "rgb": rgb, "depth": depth, "w2c": w2c, "k": k,
                      "ratios": frame_ratios(sfm, w2c, k, depth)})
    depth_scale, each, spread = align_scale([s["ratios"] for s in shots], min_pairs)
    scale, anchor = depth_scale, None
    if tag_size is not None:
        seen: dict[int, list[tuple[np.ndarray, Sequence[float], np.ndarray]]] = {}
        for shot in shots:
            for found, corners in tag_corners(shot["rgb"]).items():
                seen.setdefault(found, []).append((shot["w2c"], shot["k"], corners))
        twice = sorted(i for i, v in seen.items() if len(v) >= 2)
        if tag_id is None and len(twice) > 1:
            fail(f"AprilTags {twice} are each seen in two or more pictures: name the one of side tag_size_m as tag_id")
        chosen = tag_id if tag_id is not None else (twice[0] if twice else None)
        if chosen is None or len(seen.get(chosen, [])) < 2:
            fail(f"the AprilTag (36h11{'' if tag_id is None else f', id {tag_id}'}) is seen in "
                 f"{len(seen.get(chosen, [])) if chosen is not None else 0} of the pictures, not two or more: name "
                 "pictures that show it whole, from places apart", UNRELIABLE)
        anchor = {"id": chosen, "size_m": tag_size, **tag_anchor(seen[chosen], tag_size)}
        scale = anchor["scale"]

    world = OUT / "world"
    if world.exists():
        shutil.rmtree(world)
    (world / "frames").mkdir(parents=True)
    sfm_metric = sfm * scale
    xyz_parts, rgb_parts, frame_rows, errors = [], [], [], []
    for shot, ratio in zip(shots, each):
        w2c = shot["w2c"].copy()
        w2c[:, 3] *= scale
        shot["metric_w2c"] = w2c
        h, w = shot["depth"].shape
        row: dict[str, Any] = {
            "index": shot["index"], "picture": f"frames/{shot['index']:04d}{Path(shot['name']).suffix.lower()}",
            "source": shot["name"], "width": w, "height": h, "fx": round(shot["k"][0], 6), "fy": round(shot["k"][1], 6),
            "cx": round(shot["k"][2], 6), "cy": round(shot["k"][3], 6),
            "w2c": [[round(float(v), 9) for v in r] for r in w2c], "masks": {},
            "scale_ratio": None if ratio is None else round(ratio, 6), "pairs": int(len(shot["ratios"]))}
        shutil.copyfile(shot["name"], world / row["picture"])
        if ratio is not None:
            aligned = shot["depth"] * (scale / ratio)
            # how far the aligned depth sits from the metric solve at the solve's own points
            px, z = pixels_seen(sfm_metric, w2c, shot["k"], aligned.shape)
            d = aligned[px[:, 1], px[:, 0]]
            seen = d > 0
            rel = np.abs(d[seen] - z[seen]) / z[seen]
            row["depth_error"] = round(float(np.median(rel)), 5) if len(rel) else None
            if len(rel):
                errors.append(float(np.median(rel)))
            row["depth"] = f"depth/{shot['index']:04d}.npz"
            (world / "depth").mkdir(exist_ok=True)
            np.savez_compressed(world / row["depth"], depth=aligned.astype(np.float32))
            keep = aligned > 0
            stride = max(1, math.ceil(math.sqrt(keep.sum() / PIXELS_A_FRAME)))
            sub = np.zeros_like(keep)
            sub[::stride, ::stride] = keep[::stride, ::stride]
            xyz_parts.append(backproject(aligned, w2c, shot["k"], sub))
            rgb_parts.append(shot["rgb"][sub])
            shot["aligned"] = aligned
        frame_rows.append(row)

    empty = (np.zeros((0, 3)), np.zeros((0, 3), np.uint8))
    xyz, rgb = clean_cloud(np.concatenate(xyz_parts), np.concatenate(rgb_parts), voxel) if xyz_parts else empty
    write_ply(world / "reference" / "points.ply", xyz, rgb)
    object_rows, mask_names = [], []
    for obj in objects:
        parts, colours = [], []
        for shot, row in zip(shots, frame_rows):
            mask_name = obj["masks"].get(shot["name"])
            if not mask_name:
                continue
            mask_names.append(mask_name)
            mask = read_mask(mask_name)
            if mask.shape != shot["depth"].shape:
                fail(f"object {obj['name']}: {mask_name} is not the size of {shot['name']}")
            dest = f"masks/{obj['name']}/{shot['index']:04d}.png"
            (world / dest).parent.mkdir(parents=True, exist_ok=True)
            cv2.imwrite(str(world / dest), mask.astype(np.uint8) * 255)
            row["masks"][obj["name"]] = dest
            if "aligned" in shot:
                keep = mask & (shot["aligned"] > 0)
                parts.append(backproject(shot["aligned"], shot["metric_w2c"], shot["k"], keep))
                colours.append(shot["rgb"][keep])
        oxyz, orgb = clean_cloud(np.concatenate(parts), np.concatenate(colours), voxel) if parts else empty
        path = f"reference/objects/{obj['name']}.ply"
        write_ply(world / path, oxyz, orgb)
        object_rows.append({"name": obj["name"], "points": path, "count": int(len(oxyz)),
                            "centroid": [round(float(v), 5) for v in oxyz.mean(0)] if len(oxyz) else None,
                            "bounds": [[round(float(v), 5) for v in oxyz.min(0)], [round(float(v), 5) for v in oxyz.max(0)]]
                            if len(oxyz) else None,
                            "frames": sorted(int(s["index"]) for s in shots if s["name"] in obj["masks"])})
    write_json(world / "cameras.json", scaled_cameras(cameras, scale))
    k1 = cameras["lens"].get("k1")
    doc = {"schema": WORLD_SCHEMA, "units": "metres",
           "frame": "video.camera_solve's world: the first solved camera at the origin looking along +Y, up +Z; w2c is "
                    "OpenCV's (x right, y down, z ahead)",
           "scale": round(scale, 9), "depth_scale": round(depth_scale, 9),
           "anchor": None if anchor is None else {k: (round(v, 6) if isinstance(v, float) else v) for k, v in anchor.items()},
           "scale_spread": round(spread, 5), "cameras": "cameras.json",
           "points": "reference/points.ply", "point_count": int(len(xyz)), "voxel_m": voxel, "k1": k1,
           "frames": frame_rows, "objects": object_rows,
           "sources": {"cameras": _sha(p["cameras"]), "points": _sha(p["points"])}}
    write_json(world / "world.json", doc)

    err = float(np.median(errors)) if errors else None
    scaled = sum(r is not None for r in each)
    bent = k1 is not None and abs(float(k1)) > 0.05
    checks = [
        rr.check("scale_spread", "blocker", "pass" if spread <= max_spread else "fail", round(spread, 5), max_spread,
                 tool=TOOL, reason=None if spread <= max_spread else "the pictures' depths disagree on the scale"),
        rr.check("frames_scaled", "blocker", "pass" if scaled >= 2 else "fail", scaled, 2, tool=TOOL),
        (rr.check("depth_error", "blocker", "pass" if err <= max_error else "fail", round(err, 5), max_error, tool=TOOL)
         if err is not None else rr.not_measured("depth_error", "blocker", max_error, tool=TOOL, reason="no picture scaled")),
        rr.check("k1", "warning", "fail" if bent else "pass", k1, 0.05, tool=TOOL,
                 reason="the lens bends: depth near the picture's edges is off" if bent else None)]
    if anchor is not None:
        square, off = anchor["square"] <= TAG_SQUARE, anchor["reproject_px"] <= TAG_REPROJECT_PX
        checks += [rr.check("tag_square", "warning", "pass" if square else "fail", round(anchor["square"], 5), TAG_SQUARE,
                            tool=TOOL, reason=None if square else "the tag's triangulated sides differ: check its size"),
                   rr.check("tag_reproject_px", "warning", "pass" if off else "fail", round(anchor["reproject_px"], 3),
                            TAG_REPROJECT_PX, tool=TOOL,
                            reason=None if off else "the tag's corners do not reproject onto what was seen")]
    quality = {"scale_spread": max(0.0, 1 - spread / max_spread)}
    if err is not None:
        quality["depth_error"] = max(0.0, 1 - err / max_error)
    metrics = rr.metrics_doc("real2sim.reconstruct",
                             inputs=_inputs([p["cameras"], p["points"], *frames, *geometry, *mask_names,
                                             *([p["objects"]] if p.get("objects") else [])]),
                             thresholds={"max_scale_spread": max_spread, "max_depth_error": max_error, "min_pairs": min_pairs},
                             checks=checks, code_digest=code_digest(), quality=quality,
                             extra={"scale": doc["scale"], "depth_scale": doc["depth_scale"], "anchor": doc["anchor"],
                                    "points": doc["point_count"],
                                    "objects": [{k: o[k] for k in ("name", "count")} for o in object_rows]})
    write_metrics(metrics)
    report = {"op": "real2sim.reconstruct", "scale": doc["scale"], "depth_scale": doc["depth_scale"],
              "anchor": doc["anchor"], "scale_spread": doc["scale_spread"],
              "depth_error": err, "points": doc["point_count"], "frames": len(frame_rows), "objects": object_rows,
              "seconds": round(time.monotonic() - started, 3), "verdict": metrics["verdict"]}
    write_json(OUT / "report.json", report)
    if metrics["blockers_failed"]:
        fail(f"the reference world is not reliable: {', '.join(metrics['blockers_failed'])} (out/world is written for a "
             "look; out/metrics.json names the values)", UNRELIABLE)
    return report


# -- measure.xray: the overlay, the priority queue and the frame proposer -------------------------------------------------

#: Six colours readable on a darkened photograph (Okabe-Ito), one an object by its index.
PALETTE = ((0, 114, 178), (213, 94, 0), (0, 158, 115), (204, 121, 167), (136, 112, 219), (230, 159, 0))


def residual_colour(res: np.ndarray, scale_m: float) -> np.ndarray:
    """Signed depth residual (rendered minus filmed) as RGB: red where the model is nearer than the room (it stands in
    front of, or inside, what was filmed), blue where it is farther; full at ``scale_m``."""
    t = np.clip(np.abs(res) / scale_m, 0, 1)[..., None]
    red, blue = np.array([230.0, 40.0, 40.0]), np.array([40.0, 110.0, 240.0])
    return np.where((res < 0)[..., None], red, blue) * t


def view_score(visible: int, unoccluded: float, border: float) -> float:
    """How well a frame shows an object (AHa-3D's preference, never a gate): its visible pixels, weighted by the share
    the room does not hide and the share off the frame's edge."""
    return float(visible) * unoccluded * (1.0 - border)


def object_stats(res: np.ndarray, ids: np.ndarray, index: int, ref_valid: np.ndarray, occlusion_m: float,
                 ref_mask: np.ndarray | None) -> dict[str, Any] | None:
    """One object in one pair: its visible pixels, the share the room hides (the filmed depth nearer than the model by
    more than ``occlusion_m``), the share of its outline on the frame's edge, the residual over the rest, and its
    silhouette's IoU with the reference mask when there is one."""
    own = ids == index
    visible = int(own.sum())
    if not visible:
        return None
    measured = own & ref_valid & np.isfinite(res)
    hidden = measured & (np.nan_to_num(res) > occlusion_m)
    used = measured & ~hidden
    edge = np.zeros_like(own)
    edge[:2, :], edge[-2:, :], edge[:, :2], edge[:, -2:] = True, True, True, True
    row: dict[str, Any] = {"visible_px": visible,
                           "unoccluded": round(1 - float(hidden.sum()) / max(1, int(measured.sum())), 4),
                           "border": round(min(1.0, float((own & edge).sum()) / max(1.0, 4 * math.sqrt(visible))), 4),
                           "residual_px": int(used.sum())}
    if used.any():
        vals = res[used]
        row.update(median_abs_m=round(float(np.median(np.abs(vals))), 5), median_m=round(float(np.median(vals)), 5),
                   p90_abs_m=round(float(np.percentile(np.abs(vals), 90)), 5))
    if ref_mask is not None:
        union = int((own | ref_mask).sum())
        row["iou"] = round(float((own & ref_mask).sum()) / union, 4) if union else None
    row["score"] = round(view_score(visible, row["unoccluded"], row["border"]), 2)
    return row


def rank_queue(per_object: Mapping[str, list[dict[str, Any]]], scale_m: float, top_k: int) -> list[dict[str, Any]]:
    """The priority queue: each object's error over every pair (its pixel-weighted median absolute residual in units of
    ``scale_m``, plus one minus its mean IoU where masks were given; 1 with no residual measured), worst first, each
    with the ``top_k`` frames that show it best by ``view_score``."""
    queue = []
    for name, rows in per_object.items():
        measured = [r for r in rows if "median_abs_m" in r]
        weights = [r["residual_px"] for r in measured]
        med = float(np.average([r["median_abs_m"] for r in measured], weights=weights)) if measured else None
        ious = [r["iou"] for r in rows if r.get("iou") is not None]
        iou = float(np.mean(ious)) if ious else None
        error = (med / scale_m if med is not None else 1.0) + (1 - iou if iou is not None else 0.0)
        best = sorted(rows, key=lambda r: (-r["score"], r["frame"]))[:top_k]
        queue.append({"object": name, "error": round(error, 4), "median_abs_m": None if med is None else round(med, 5),
                      "iou": None if iou is None else round(iou, 4), "frames_seen": len(rows),
                      "inspect": [{"frame": r["frame"], "index": r["index"], "score": r["score"],
                                   "unoccluded": r["unoccluded"]} for r in best]})
    return sorted(queue, key=lambda q: (-q["error"], q["object"]))


def overlay(rgb: np.ndarray, res: np.ndarray, ids: np.ndarray, objects: Mapping[int, str], scale_m: float,
            ref_masks: Mapping[str, np.ndarray]) -> np.ndarray:
    """The X-ray: the filmed frame darkened, its Canny edges in white, the signed residual over the model, each object's
    rendered silhouette in its colour (3 px) and its reference mask's outline (1 px)."""
    import cv2  # noqa: PLC0415
    from skimage import feature  # noqa: PLC0415

    grey = rgb.astype(np.float64).mean(2) / 255
    out = rgb.astype(np.float64) * 0.45
    has = np.isfinite(res) & (ids > 0)
    out[has] = out[has] * 0.4 + residual_colour(np.nan_to_num(res), scale_m)[has] * 0.9
    out[feature.canny(grey, sigma=1.5)] = 255
    out = np.ascontiguousarray(np.clip(out, 0, 255).astype(np.uint8))
    for index, name in objects.items():
        colour = PALETTE[(index - 1) % len(PALETTE)]
        own = (ids == index).astype(np.uint8)
        if own.any():
            found, _ = cv2.findContours(own, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
            cv2.drawContours(out, found, -1, colour, 3)
        if name in ref_masks:
            found, _ = cv2.findContours(ref_masks[name].astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
            cv2.drawContours(out, found, -1, colour, 1)
    return out


def verb_xray(spec: Mapping[str, Any]) -> dict[str, Any]:
    import cv2  # noqa: PLC0415

    started, p = time.monotonic(), spec["params"]
    world = json.loads(Path(p["world"]).read_text())
    passes = json.loads(Path(p["passes"]).read_text())
    if world.get("schema") != WORLD_SCHEMA:
        fail(f"params.world is real2sim.reconstruct's out/world/world.json ({WORLD_SCHEMA})")
    if passes.get("schema") != PASSES_SCHEMA:
        fail(f"params.passes is blender.render's out/passes.json, rendered with passes: true ({PASSES_SCHEMA})")
    scale_m, occlusion_m = float(p.get("residual_scale_m", 0.10)), float(p.get("occlusion_m", 0.05))
    tolerance, top_k, min_iou = float(p.get("tolerance_m", 0.05)), int(p.get("top_k", 3)), float(p.get("min_iou", 0.8))
    no_depth = float(passes.get("depth_none_at_or_above", 1e9))
    objects = {int(o["index"]): str(o["name"]) for o in passes.get("objects", [])}
    world_root, pass_root = Path(p["world"]).parent, Path(p["passes"]).parent
    refs = [(f, np.asarray(f["w2c"], np.float64)) for f in world["frames"] if f.get("depth")]
    pairs, unpaired = [], []
    for row in passes.get("frames", []):
        match = next((f for f, ref in refs if same_camera(np.asarray(row["w2c"], np.float64), ref)), None)
        if match is None:
            unpaired.append(int(row["frame"]))
        else:
            pairs.append((row, match))
    if not pairs:
        fail("no rendered frame was drawn from a reference frame's camera: key the Blender camera from the world's "
             "cameras.json and render those frames", UNPAIRED)
    if len(pairs) > FRAMES_MAX:
        fail(f"{len(pairs)} rendered frames pair with reference frames: X-ray at most {FRAMES_MAX} at a time")
    for row, ref in pairs:
        # passes.json puts the top-left pixel's centre at (0, 0) and the world at its corner (camera_solve's lens):
        # one camera's principal point differs by half a pixel between the two.
        if abs(float(row["fx"]) - float(ref["fx"])) > 0.005 * float(ref["fx"]) \
                or abs(float(row["cx"]) + 0.5 - float(ref["cx"])) > 1.0 or abs(float(row["cy"]) + 0.5 - float(ref["cy"])) > 1.0:
            fail(f"frame {row['frame']} was rendered with fx {row['fx']}, cx {row['cx']}, cy {row['cy']} and its reference "
                 f"frame has fx {ref['fx']}, cx {ref['cx']}, cy {ref['cy']}: set the Blender camera from the world's "
                 "cameras.json (lens and sensor shift)", UNPAIRED)
    read = [p["world"], p["passes"]]

    def need(root: Path, rel: str) -> Path:
        path = root / rel
        if not path.is_file():
            fail(f"{path} is not among the call's inputs: send the files the world and passes.json name, under their "
                 "folders")
        read.append(path)
        return path

    per_object: dict[str, list[dict[str, Any]]] = {name: [] for name in objects.values()}
    all_res, frames_out = [], []
    (OUT / "xray").mkdir(parents=True, exist_ok=True)
    for row, ref in pairs:
        rgb = read_picture(need(world_root, ref["picture"]))
        with np.load(need(world_root, ref["depth"]), allow_pickle=False) as npz:
            ref_depth = np.asarray(npz["depth"], np.float64)
        rend = read_single(need(pass_root, row["depth"]))
        ids = np.rint(read_single(need(pass_root, row["object_id"]))).astype(np.int64)
        h, w = ref_depth.shape
        if rend.shape != (h, w) or ids.shape != (h, w) or rgb.shape[:2] != (h, w):
            fail(f"frame {row['frame']} is rendered at {rend.shape[1]}x{rend.shape[0]} and its reference is {w}x{h}: "
                 "render at the reference pictures' size")
        rend_valid = np.isfinite(rend) & (rend > 0) & (rend < no_depth)
        ref_valid = ref_depth > 0
        res = np.where(rend_valid & ref_valid, rend - ref_depth, np.nan)
        masks = {name: read_mask(need(world_root, path)) for name, path in (ref.get("masks") or {}).items()
                 if name in per_object}
        for index, name in objects.items():
            stats = object_stats(res, ids, index, ref_valid, occlusion_m, masks.get(name))
            if stats:
                per_object[name].append({"frame": int(row["frame"]), "index": int(ref["index"]), **stats})
        used = np.isfinite(res) & (ids > 0) & (np.nan_to_num(res) <= occlusion_m)
        all_res.append(res[used])
        picture = f"xray/{int(row['frame']):04d}.png"
        cv2.imwrite(str(OUT / picture), overlay(rgb, res, ids, objects, scale_m, masks)[..., ::-1])
        frames_out.append({"frame": int(row["frame"]), "index": int(ref["index"]), "xray": f"out/{picture}",
                           "median_abs_m": round(float(np.median(np.abs(res[used]))), 5) if used.any() else None})
    queue = rank_queue({k: v for k, v in per_object.items() if v}, scale_m, top_k)
    write_json(OUT / "queue.json", {"schema": "render.real2sim.queue.v1", "residual_scale_m": scale_m,
                                    "occlusion_m": occlusion_m, "queue": queue, "frames": frames_out,
                                    "unseen": sorted(k for k, v in per_object.items() if not v),
                                    "unpaired_frames": unpaired})
    flat = np.concatenate(all_res)
    med = float(np.median(np.abs(flat))) if len(flat) else None
    checks = [rr.check("paired", "blocker", "pass", len(pairs), 1, tool=TOOL),
              (rr.check("depth_m", "blocker", "pass" if med <= tolerance else "fail", round(med, 5), tolerance, tool=TOOL)
               if med is not None else rr.not_measured("depth_m", "blocker", tolerance, tool=TOOL,
                                                       reason="no object pixel has both depths"))]
    checks += [rr.check(f"iou:{q['object']}", "warning", "pass" if q["iou"] >= min_iou else "fail", q["iou"], min_iou,
                        tool=TOOL) for q in queue if q["iou"] is not None]
    if unpaired:
        checks.append(rr.check("unpaired", "warning", "fail", len(unpaired), 0, tool=TOOL,
                               reason="rendered frames from no reference camera were left out"))
    metrics = rr.metrics_doc("measure.xray", inputs=_inputs(read),
                             thresholds={"tolerance_m": tolerance, "occlusion_m": occlusion_m, "min_iou": min_iou},
                             checks=checks, code_digest=code_digest(),
                             quality={"depth_m": max(0.0, 1 - med / tolerance)} if med is not None else {},
                             extra={"queue": [{k: q[k] for k in ("object", "error")} for q in queue]})
    write_metrics(metrics)
    return {"op": "measure.xray", "pairs": len(pairs), "seconds": round(time.monotonic() - started, 3),
            "verdict": metrics["verdict"]}


# -- real2sim.fit_pose ------------------------------------------------------------------------------------------------

def rotation_z(yaw: float) -> np.ndarray:
    c, s = math.cos(yaw), math.sin(yaw)
    return np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])


def compose(rot: np.ndarray, t: np.ndarray, scale: float, pivot: np.ndarray) -> np.ndarray:
    """The 4x4 world transform that scales and turns the model about ``pivot``, then moves it by ``t``."""
    m = np.eye(4)
    m[:3, :3] = rot * scale
    m[:3, 3] = pivot + t - m[:3, :3] @ pivot
    return m


def euler_xyz_deg(rot: np.ndarray) -> list[float]:
    """Blender's XYZ Euler angles, in degrees, of a rotation matrix (R = Rz Ry Rx)."""
    sy = -float(rot[2, 0])
    y = math.asin(max(-1.0, min(1.0, sy)))
    if abs(sy) < 0.999999:
        x, z = math.atan2(rot[2, 1], rot[2, 2]), math.atan2(rot[1, 0], rot[0, 0])
    else:
        x, z = math.atan2(-rot[1, 2], rot[1, 1]), 0.0
    return [round(math.degrees(v), 5) for v in (x, y, z)]


def pose_residuals(points: np.ndarray, tree: Any, surface: np.ndarray, normals: np.ndarray, cap: float) -> np.ndarray:
    """Each reference point, in the model's frame, to the model's nearest surface sample: the distance along that
    sample's normal with a quarter of the distance across it (so a flat patch cannot slide without cost), capped at
    ``cap`` so a point the model does not explain pulls no harder than that."""
    _, idx = tree.query(points)
    delta = points - surface[idx]
    along = np.einsum("ij,ij->i", delta, normals[idx])
    across = np.linalg.norm(delta - along[:, None] * normals[idx], axis=1)
    return np.minimum(np.sqrt(along ** 2 + (0.25 * across) ** 2), cap)


def obj_polygons(path: str | Path) -> int:
    """How many faces of an OBJ have more than three corners. Open3D reads OBJ through Assimp, which skips such a face
    without a word (a quad box came back with no triangles, 11 Dec 2026), so a quad mesh would fit on what is left."""
    if Path(path).suffix.lower() != ".obj":
        return 0
    with open(path, encoding="utf-8", errors="replace") as fh:
        return sum(1 for line in fh if line.startswith("f ") and len(line.split()) > 4)


def load_model(path: str) -> tuple[np.ndarray, np.ndarray]:
    """The model's surface in world coordinates: a mesh sampled evenly (``MODEL_SAMPLES``, seed 0) with its triangles'
    normals, or a point cloud with normals estimated. An OBJ with any face of more than three corners is refused by
    name (``obj_polygons``)."""
    polygons = obj_polygons(path)
    if polygons:
        fail(f"{path} has {polygons} faces with more than three corners, which the OBJ reader drops: export it "
             "triangulated (Blender: Triangulate Faces in the OBJ export, or a Triangulate modifier)")
    import open3d as o3d  # noqa: PLC0415

    o3d.utility.random.seed(0)
    mesh = o3d.io.read_triangle_mesh(path)
    if len(mesh.triangles):
        mesh.compute_triangle_normals()
        cloud = mesh.sample_points_uniformly(MODEL_SAMPLES, use_triangle_normal=True)
    else:
        cloud = o3d.io.read_point_cloud(path)
        if len(cloud.points) < 8:
            fail(f"{path} holds no triangles and fewer than 8 points")
        extent = float(np.linalg.norm(cloud.get_max_bound() - cloud.get_min_bound()))
        cloud.estimate_normals(o3d.geometry.KDTreeSearchParamHybrid(radius=extent / 20, max_nn=30))
    return np.asarray(cloud.points, np.float64), np.asarray(cloud.normals, np.float64)


def fit_pose(model: np.ndarray, normals: np.ndarray, reference: np.ndarray, *, dof: str, max_shift: float,
             max_rotation_deg: float, max_scale: float, tolerance: float) -> dict[str, Any]:
    """The move that lays ``model`` on ``reference`` (both world points): Open3D point-to-plane ICP from each seed (the
    identity and yaw turns of ``YAW_STEP_DEG`` within the bound, each shifted by the centroids' offset), then SciPy's
    bounded soft-L1 least squares over the free degrees. The best by its robust cost wins; it is ambiguous when another
    solution at least 30 degrees away costs within 8 per cent (or 0.002)."""
    import open3d as o3d  # noqa: PLC0415
    from scipy.optimize import least_squares  # noqa: PLC0415
    from scipy.spatial import cKDTree  # noqa: PLC0415
    from scipy.spatial.transform import Rotation  # noqa: PLC0415

    pivot = (model.min(0) + model.max(0)) / 2
    surface = model - pivot
    tree = cKDTree(surface)
    ref_local = reference - pivot
    cap = 4 * tolerance
    scaled = dof == "rigid_scale"

    def unpack(x: np.ndarray) -> tuple[np.ndarray, np.ndarray, float]:
        if dof == "floor":
            return rotation_z(float(x[2])), np.array([x[0], x[1], 0.0]), 1.0
        return Rotation.from_rotvec(x[:3]).as_matrix(), np.asarray(x[3:6]), math.exp(float(x[6])) if scaled else 1.0

    def residual(x: np.ndarray) -> np.ndarray:
        rot, t, s = unpack(x)
        local = (ref_local - t) @ rot / s     # the reference into the model's frame: p = s R q + t about the pivot
        return pose_residuals(local, tree, surface, normals, cap) * s

    def cost(x: np.ndarray) -> float:
        return float(np.mean(np.sqrt(1 + (residual(x) / tolerance) ** 2) - 1))

    turn = math.radians(max_rotation_deg)
    if dof == "floor":
        lo, hi = np.array([-max_shift, -max_shift, -turn]), np.array([max_shift, max_shift, turn])
    else:
        lo = np.array([-turn] * 3 + [-max_shift] * 3 + ([-math.log(max_scale)] if scaled else []))
        hi = np.array([turn] * 3 + [max_shift] * 3 + ([math.log(max_scale)] if scaled else []))
    shift = np.clip(reference.mean(0) - model.mean(0), -max_shift, max_shift)
    yaws = [0.0] + [math.radians(a if a <= 180 else a - 360) for a in np.arange(YAW_STEP_DEG, 360, YAW_STEP_DEG)
                    if min(a, 360 - a) <= max_rotation_deg]
    ref_cloud = o3d.geometry.PointCloud(o3d.utility.Vector3dVector(reference))
    model_cloud = o3d.geometry.PointCloud(o3d.utility.Vector3dVector(model))
    model_cloud.normals = o3d.utility.Vector3dVector(normals)
    estimation = o3d.pipelines.registration.TransformationEstimationPointToPlane(
        o3d.pipelines.registration.TukeyLoss(k=2 * tolerance))
    solutions = []
    for yaw in yaws:
        seed = np.array([shift[0], shift[1], yaw]) if dof == "floor" else \
            np.concatenate([[0.0, 0.0, yaw], shift, [0.0] if scaled else []])
        rot, t, s = unpack(np.clip(seed, lo, hi))
        # ICP moves the reference onto the model (whose normals it uses), so the model's move is its inverse. ICP is
        # rigid; the scale stays the seed's until the least squares.
        icp = o3d.pipelines.registration.registration_icp(
            ref_cloud, model_cloud, cap + 0.1 * max_shift, np.linalg.inv(compose(rot, t, s, pivot)), estimation,
            o3d.pipelines.registration.ICPConvergenceCriteria(max_iteration=60))
        moved = np.linalg.inv(icp.transformation)
        u, _, vt = np.linalg.svd(moved[:3, :3] / s)
        m_rot = u @ vt
        m_t = moved[:3, 3] - pivot + s * (m_rot @ pivot)
        if dof == "floor":
            start = np.array([m_t[0], m_t[1], math.atan2(m_rot[1, 0], m_rot[0, 0])])
        else:
            start = np.concatenate([Rotation.from_matrix(m_rot).as_rotvec(), m_t, [math.log(s)] if scaled else []])
        start = np.clip(start, lo + 1e-9, hi - 1e-9)
        fit = least_squares(residual, start, bounds=(lo, hi), loss="soft_l1", f_scale=tolerance, max_nfev=200)
        solutions.append((cost(fit.x), fit.x, int(fit.nfev)))
    best_cost, best, _ = min(solutions, key=lambda row: row[0])
    rot, t, s = unpack(best)
    before = residual(np.zeros(len(lo)))
    final = residual(best)
    ambiguous = any(c <= best_cost + max(0.002, 0.08 * best_cost) and rotation_deg(unpack(x)[0], rot) >= 30
                    for c, x, _ in solutions)
    bound = bool(np.any((best <= lo + 1e-3 * (hi - lo)) | (best >= hi - 1e-3 * (hi - lo))))
    transform = compose(rot, t, s, pivot)
    return {"transform": [[round(float(v), 9) for v in r] for r in transform],
            "translation_m": [round(float(v), 6) for v in transform[:3, 3]],
            "rotation_euler_xyz_deg": euler_xyz_deg(rot), "scale": round(s, 6),
            "pivot": [round(float(v), 6) for v in pivot], "dof": dof,
            "before": {"rms_m": round(float(np.sqrt(np.mean(before ** 2))), 6),
                       "fitness": round(float(np.mean(before <= tolerance)), 4)},
            "after": {"rms_m": round(float(np.sqrt(np.mean(final ** 2))), 6),
                      "fitness": round(float(np.mean(final <= tolerance)), 4), "cost": round(best_cost, 6)},
            "ambiguous": bool(ambiguous), "bound_reached": bound,
            "seeds": [{"cost": round(c, 6), "evaluations": n} for c, _, n in solutions]}


def verb_fit_pose(spec: Mapping[str, Any]) -> dict[str, Any]:
    started, p = time.monotonic(), spec["params"]
    tolerance, min_fit = float(p.get("tolerance_m", 0.02)), float(p.get("min_fitness", 0.6))
    min_points = int(p.get("min_points", 200))
    model, normals = load_model(p["mesh"])
    reference, _ = read_ply(p["reference"])
    reference = reference[np.isfinite(reference).all(1)]
    if len(reference) < min_points:
        fail(f"params.reference holds {len(reference)} points, fewer than min_points ({min_points})")
    dof = p.get("dof", "rigid")
    result = fit_pose(model, normals, reference, dof=dof, max_shift=float(p.get("max_shift_m", 0.5)),
                      max_rotation_deg=float(p.get("max_rotation_deg", 180.0 if dof == "floor" else 45.0)),
                      max_scale=float(p.get("max_scale", 1.5)), tolerance=tolerance)
    write_json(OUT / "pose.json", {"schema": "render.real2sim.pose.v1", **result,
                                   "apply": "new matrix_world = transform @ old matrix_world; in Blender "
                                            "obj.matrix_world = Matrix(transform) @ obj.matrix_world"})
    after, before = result["after"], result["before"]
    checks = [rr.check("points", "blocker", "pass", len(reference), min_points, tool=TOOL),
              rr.check("fitness", "blocker", "pass" if after["fitness"] >= min_fit else "fail", after["fitness"],
                       min_fit, tool=TOOL),
              rr.check("rms_m", "blocker", "pass" if after["rms_m"] <= tolerance else "fail", after["rms_m"], tolerance,
                       tool=TOOL),
              rr.check("improved", "warning", "pass" if after["rms_m"] <= before["rms_m"] else "fail", after["rms_m"],
                       before["rms_m"], tool=TOOL),
              rr.check("ambiguous", "warning", "fail" if result["ambiguous"] else "pass", result["ambiguous"], False,
                       tool=TOOL, reason="another turn fits almost as well: check the object's front"
                       if result["ambiguous"] else None),
              rr.check("bound", "warning", "fail" if result["bound_reached"] else "pass", result["bound_reached"], False,
                       tool=TOOL, reason="a bound stopped the fit: widen it or start nearer"
                       if result["bound_reached"] else None)]
    metrics = rr.metrics_doc("real2sim.fit_pose", inputs=_inputs([p["mesh"], p["reference"]]),
                             thresholds={"tolerance_m": tolerance, "min_fitness": min_fit, "min_points": min_points},
                             checks=checks, code_digest=code_digest(),
                             quality={"rms_m": max(0.0, 1 - after["rms_m"] / tolerance), "fitness": after["fitness"]},
                             extra={"transform": result["transform"]})
    write_metrics(metrics)
    report = {"op": "real2sim.fit_pose", **{k: result[k] for k in ("translation_m", "rotation_euler_xyz_deg", "scale",
                                                                    "before", "after", "ambiguous")},
              "seconds": round(time.monotonic() - started, 3), "verdict": metrics["verdict"]}
    write_json(OUT / "report.json", report)
    return report


# -- real2sim.fit_light ------------------------------------------------------------------------------------------------

def mccamy_kelvin(rgb_linear: Sequence[float]) -> float | None:
    """The correlated colour temperature of a linear sRGB colour (McCamy's cubic on its CIE xy); None for black."""
    r, g, b = (float(v) for v in rgb_linear)
    x_ = 0.4124 * r + 0.3576 * g + 0.1805 * b
    y_ = 0.2126 * r + 0.7152 * g + 0.0722 * b
    z_ = 0.0193 * r + 0.1192 * g + 0.9505 * b
    total = x_ + y_ + z_
    if total <= 0:
        return None
    x, y = x_ / total, y_ / total
    n = (x - 0.3320) / (0.1858 - y)
    return round(449 * n ** 3 + 3525 * n ** 2 + 6823.3 * n + 5520.33, 1)


def solve_lights(reference: np.ndarray, basis: Sequence[np.ndarray], keep: np.ndarray, *, colour: bool,
                 max_gain: float) -> dict[str, Any]:
    """Gains (one a light, or one a light and channel with ``colour``) that make the sum of gain times basis render
    the reference over the pixels ``keep`` marks, each in [0, max_gain], by bounded linear least squares (SciPy's
    lsq_linear, BVLS). The design's condition number says whether two lights can be told apart from this view."""
    from scipy.optimize import lsq_linear  # noqa: PLC0415

    idx = np.flatnonzero(keep.ravel())
    if len(idx) > LIGHT_PIXELS:
        idx = idx[np.linspace(0, len(idx) - 1, LIGHT_PIXELS).round().astype(int)]
    ref = reference.reshape(-1, 3)[idx].astype(np.float64)
    cols = np.stack([b.reshape(-1, 3)[idx] for b in basis], axis=-1).astype(np.float64)   # (n, 3, lights)
    if colour:
        gains, conds = np.zeros((len(basis), 3)), []
        for c in range(3):
            gains[:, c] = lsq_linear(cols[:, c, :], ref[:, c], bounds=(0, max_gain), method="bvls").x
            conds.append(float(np.linalg.cond(cols[:, c, :])))
        cond = max(conds)
    else:
        design = cols.reshape(-1, len(basis))
        g = lsq_linear(design, ref.reshape(-1), bounds=(0, max_gain), method="bvls").x
        gains = np.repeat(g[:, None], 3, axis=1)
        cond = float(np.linalg.cond(design))
    model = np.einsum("ncl,lc->nc", cols, gains)
    rel = float(np.sqrt(np.mean((model - ref) ** 2)) / max(1e-12, float(np.sqrt(np.mean(ref ** 2)))))
    return {"gains": gains, "rel_rmse": rel, "cond": cond, "pixels": int(len(idx))}


def to_srgb(lin: np.ndarray) -> np.ndarray:
    lin = np.clip(lin, 0, 1)
    return (np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055) * 255).round().astype(np.uint8)


def verb_fit_light(spec: Mapping[str, Any]) -> dict[str, Any]:
    import cv2  # noqa: PLC0415

    started, p = time.monotonic(), spec["params"]
    names, files = list(p["lights"]), list(p["basis"])
    reference = read_linear(p["reference"])
    basis = [read_linear(b) for b in files]
    if p.get("ambient"):
        basis.append(read_linear(p["ambient"]))
        names.append("(ambient)")
    for name, b in zip(names, basis):
        if b.shape != reference.shape:
            fail(f"the render of {name} is {b.shape[1]}x{b.shape[0]} and the reference {reference.shape[1]}x"
                 f"{reference.shape[0]}: render at the reference's size")
    keep = np.isfinite(reference).all(2) & (reference.max(2) < CLIPPED)
    for b in basis:
        keep &= np.isfinite(b).all(2)
    if p.get("mask"):
        mask = read_mask(p["mask"])
        if mask.shape != keep.shape:
            fail("params.mask is not the reference's size")
        keep &= mask
    min_px, tol, max_gain = int(p.get("min_pixels", 1000)), float(p.get("tolerance", 0.1)), float(p.get("max_gain", 100))
    if keep.sum() < min_px:
        fail(f"{int(keep.sum())} usable pixels (unclipped and in the mask), fewer than min_pixels ({min_px})")
    colour = bool(p.get("colour", False))
    solved = solve_lights(reference, basis, keep, colour=colour, max_gain=max_gain)
    rows = []
    for name, g in zip(names, solved["gains"]):
        gain = float(np.dot(g, [0.2126, 0.7152, 0.0722]))
        row: dict[str, Any] = {"name": name, "gain": round(gain, 6),
                               "at_bound": bool(np.any(g <= 1e-9) or np.any(g >= max_gain * 0.999))}
        if colour and gain > 0:
            tint = g / float(g.max())
            row.update(colour=[round(float(v), 5) for v in tint], kelvin=mccamy_kelvin(tint))
        rows.append(row)
    lit = [r["gain"] for r in rows if r["gain"] > 0]
    doc = {"schema": "render.real2sim.lights.v1", "lights": [r for r in rows if r["name"] != "(ambient)"],
           "ambient": next((r for r in rows if r["name"] == "(ambient)"), None),
           "exposure_stops": round(math.log2(float(np.median(lit))), 4) if lit else None,
           "apply": "each light's energy (W) times its gain, and with colour its colour (linear RGB) set to colour; "
                    "exposure_stops is the one camera exposure that moves every light together",
           "rel_rmse": round(solved["rel_rmse"], 5), "condition": round(solved["cond"], 3), "pixels": solved["pixels"]}
    write_json(OUT / "lights.json", doc)
    model = sum(b * g[None, None, :] for b, g in zip(basis, solved["gains"]))
    diff = np.clip(np.abs(model - reference).mean(2) * 4, 0, 1)
    heat = (np.stack([diff, diff * 0.3, 1 - diff], axis=2) * 255).astype(np.uint8)
    cv2.imwrite(str(OUT / "fit.png"), np.concatenate([to_srgb(reference), to_srgb(model), heat], axis=1)[..., ::-1])
    bounded = [r["name"] for r in rows if r["at_bound"]]
    checks = [rr.check("pixels", "blocker", "pass", solved["pixels"], min_px, tool=TOOL),
              rr.check("rel_rmse", "blocker", "pass" if solved["rel_rmse"] <= tol else "fail", round(solved["rel_rmse"], 5),
                       tol, tool=TOOL),
              rr.check("conditioned", "warning", "pass" if solved["cond"] <= 1e4 else "fail", round(solved["cond"], 3),
                       1e4, tool=TOOL, reason=None if solved["cond"] <= 1e4
                       else "two lights light this view alike: their split is a guess"),
              rr.check("bound", "warning", "fail" if bounded else "pass", bounded, [], tool=TOOL)]
    metrics = rr.metrics_doc("real2sim.fit_light",
                             inputs=_inputs([p["reference"], *files, *[p[k] for k in ("ambient", "mask") if p.get(k)]]),
                             thresholds={"tolerance": tol, "min_pixels": min_px, "max_gain": max_gain}, checks=checks,
                             code_digest=code_digest(), quality={"rel_rmse": max(0.0, 1 - solved["rel_rmse"] / tol)},
                             extra={"lights": [{k: r[k] for k in ("name", "gain")} for r in rows]})
    write_metrics(metrics)
    report = {"op": "real2sim.fit_light", "lights": rows, "rel_rmse": doc["rel_rmse"], "condition": doc["condition"],
              "seconds": round(time.monotonic() - started, 3), "verdict": metrics["verdict"]}
    write_json(OUT / "report.json", report)
    return report


VERBS: dict[str, Callable[[Mapping[str, Any]], Mapping[str, Any]]] = {
    "reconstruct": verb_reconstruct, "xray": verb_xray, "fit_pose": verb_fit_pose, "fit_light": verb_fit_light}


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] not in VERBS:
        print(f"usage: real2sim.py <{'|'.join(VERBS)}> <spec json>", file=sys.stderr)
        return 2
    spec = json.loads(argv[1])
    return P.run_verb(lambda: VERBS[argv[0]](spec))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
