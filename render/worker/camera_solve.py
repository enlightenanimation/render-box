"""``video.camera_solve``: a filmed plate's camera, solved from its own pictures, so CG can be laid on it.

AliceVision 3.3.0 (MPL-2.0, no learned weights; the release's own Linux build at ``/opt/tools/alicevision``) runs the
pipeline Meshroom's camera tracking runs, tuned in the 9 Dec 2026 bake-off (render-engine.md, "Camera solve"):

1. the frames, at most ``count`` (default 120), every ``step``-th (a clip's from ``start_s``), scaled to ``WORK_SIDE`` px on the
   long side (a clip through FFmpeg; a list of pictures through FFmpeg one by one, all one size);
2. ``cameraInit`` (one pinhole camera with a radial k1 lens for the whole plate, its first focal guess from
   ``hfov_deg``), ``featureExtraction`` (SIFT, the medium preset, on CPU), ``imageMatching`` (each frame with its
   ``NEIGHBOURS`` following frames), ``featureMatching`` (cascade hashing, at most ``MAX_MATCHES`` a pair, ``RANSAC_ITERATIONS``
   iterations) and ``globalSfM`` (rotations, then translations, then one bundle adjustment), which writes the scene
   as JSON;
3. this module reads that scene back: each solved frame's camera, the shared lens, the points and every observation,
   and measures each frame's reprojection error itself.

The world is put where a person laying CG expects it: the first solved frame's camera at the origin, looking along +Y
with its up as +Z (Blender's front view), and the points seen in that frame at a median depth of ``depth_m`` metres
(default 5): pictures alone never give the scale, so the scene is to that scale, not the world's. Writes:

* ``out/cameras.json`` (``render.camera_solve.v1``): the plate's size, rate and the lens at plate size (fx, fy, cx,
  cy in pixels and k1 on focal-normalised coordinates, ``x_d = x (1 + k1 r^2)``), and each frame's source frame, time,
  whether it solved, its ``matrix_world`` (Blender's camera: it looks along its -Z with +Y up) and ``w2c`` (OpenCV's
  3x4: x right, y down, z forward), and its own reprojection RMS (plate pixels) and point count;
* ``out/camera.blend``: an animated camera ``solve_camera`` (lens on a 36 mm sensor, shift from the principal point,
  one key a frame from ``frame_start``) on the plate's frame rate and size, and a mesh ``solve_points`` of the points;
  the camera is a pinhole: undistort the plate by k1 before laying CG at its edges when ``|k1|`` is not small;
* ``out/points.ply``: the points with their colours, in the same world;
* ``out/metrics.json`` (``studio.report.v1``): blockers on the share of frames solved (``min_solved``, 0.9), the
  reprojection RMS in working pixels (``max_rms_px``, 1.5) and the points (``min_points``, 100); warnings on the
  parallax (``min_parallax_deg``, 1) and the lens's bend (``max_abs_k1``, 0.2: on a camera moving straight ahead the
  focal and k1 trade off, as the bake-off's dolly showed).

A solve that fails a blocker writes all four, then the call fails ``CAMERA_SOLVE_UNRELIABLE`` naming the check, so a
bad camera never goes on to be laid under CG. Run by ``tool_run.py video_camera_solve``; Blender
builds the ``.blend`` with ``worker/camera_solve_blend.py`` (GPL-3.0-or-later, as every file that uses its Python API).
"""
from __future__ import annotations

import json
import math
import os
import struct
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

SCHEMA = "render.camera_solve.v1"
UNRELIABLE = "CAMERA_SOLVE_UNRELIABLE"
#: The working frames' long side: SIFT's medium preset at this size gave sub-pixel solves in the bake-off.
WORK_SIDE = 960
#: Each frame is matched with this many following frames (Sequential matching).
NEIGHBOURS = 3
MAX_MATCHES = 400
RANSAC_ITERATIONS = 2048
#: The solve's seed, and how many times it is run when too few frames are placed: global SfM's threads make a run
#: on the same features vary, and in the bake-off one run in about twelve on a good plate placed no frame at all.
SEED = 5489
SFM_ATTEMPTS = 2
#: How many pictures are read at once (one FFmpeg each).
PICTURE_THREADS = 8
#: The camera Blender gets: a 36 mm wide sensor, fitted horizontally.
SENSOR_MM = 36.0
DEFAULTS = {"count": 120, "step": 1, "start_s": 0.0, "hfov_deg": 45.0, "depth_m": 5.0, "min_solved": 0.9,
            "max_rms_px": 1.5, "min_points": 100, "min_parallax_deg": 1.0, "max_abs_k1": 0.2}
PARAMS = frozenset({"video", "frames", "fps", *DEFAULTS})
TOOL = "alicevision-3.3.0"
#: OpenCV's camera axes to the output world for the first camera: x stays x, forward (z) becomes +Y, down (y) -Z.
AXES = ((1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, -1.0, 0.0))


class SolveFailure(Exception):
    """The call cannot be solved as asked (bad params, unreadable frames, a step that crashed)."""


class SolveUnreliable(Exception):
    """The solve ran but a blocker failed: the outputs are written, the call fails by name."""


# -- small linear algebra on 3-vectors and 3x3 row-major matrices (the module needs no numpy) -------------------------

def mat_mul(a: Sequence[Sequence[float]], b: Sequence[Sequence[float]]) -> list[list[float]]:
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def mat_vec(a: Sequence[Sequence[float]], v: Sequence[float]) -> list[float]:
    return [sum(a[i][k] * v[k] for k in range(3)) for i in range(3)]


def transpose(a: Sequence[Sequence[float]]) -> list[list[float]]:
    return [[a[j][i] for j in range(3)] for i in range(3)]


def sub(a: Sequence[float], b: Sequence[float]) -> list[float]:
    return [a[i] - b[i] for i in range(3)]


def median(values: Sequence[float]) -> float:
    s = sorted(values)
    n = len(s)
    return float("nan") if n == 0 else (s[n // 2] if n % 2 else 0.5 * (s[n // 2 - 1] + s[n // 2]))


# -- AliceVision's scene ------------------------------------------------------------------------------------------------

def read_scene(doc: Mapping[str, Any], frame_count: int) -> dict[str, Any]:
    """AliceVision 3.3's ``.sfm`` JSON to plain numbers: the lens (working size), each frame's world-to-camera rotation
    and centre by its index (the frame file's number), and each point with its colour and observations.

    AliceVision stores a pose's ``rotation`` as camera-to-world, row-major (so world-to-camera is its transpose), its
    ``center`` in the world, the focal in millimetres on ``sensorWidth``, the principal point as an offset from the
    image centre, and radial k1 on focal-normalised coordinates."""
    intrinsics = doc.get("intrinsics") or []
    if len(intrinsics) != 1:
        raise SolveFailure(f"the solve has {len(intrinsics)} lenses, not the one camera the plate was given")
    lens = intrinsics[0]
    width, height = float(lens["width"]), float(lens["height"])
    focal = float(lens["focalLength"]) / float(lens["sensorWidth"]) * width
    offset = [float(x) for x in lens.get("principalPoint") or (0, 0)]
    k1 = [float(x) for x in lens.get("distortionParams") or (0,)][0]
    poses = {p["poseId"]: p["pose"]["transform"] for p in doc.get("poses") or []}
    frames: dict[int, dict[str, Any]] = {}
    view_frame: dict[str, int] = {}
    for view in doc.get("views") or []:
        index = int(Path(view["path"]).stem)
        view_frame[str(view["viewId"])] = index
        pose = poses.get(view.get("poseId"))
        if pose is None or not 0 <= index < frame_count:
            continue
        c2w = [[float(x) for x in pose["rotation"][r * 3:r * 3 + 3]] for r in range(3)]
        frames[index] = {"w2c": transpose(c2w), "center": [float(x) for x in pose["center"]]}
    points = []
    for landmark in doc.get("structure") or []:
        obs = [(view_frame[str(o["observationId"])], float(o["x"][0]), float(o["x"][1]))
               for o in landmark.get("observations") or [] if view_frame.get(str(o["observationId"])) in frames]
        if len(obs) >= 2:
            points.append({"X": [float(x) for x in landmark["X"]], "rgb": [int(c) for c in landmark.get("color") or (0, 0, 0)],
                           "obs": obs})
    return {"width": width, "height": height, "f": focal, "cx": width / 2 + offset[0], "cy": height / 2 + offset[1],
            "k1": k1, "frames": frames, "points": points}


def project(scene: Mapping[str, Any], frame: Mapping[str, Any], X: Sequence[float]) -> tuple[float, float] | None:
    """A world point in a frame's picture at working size, through the lens's k1; None behind the camera."""
    xc = mat_vec(frame["w2c"], sub(X, frame["center"]))
    if xc[2] <= 1e-9:
        return None
    x, y = xc[0] / xc[2], xc[1] / xc[2]
    d = 1 + scene["k1"] * (x * x + y * y)
    return scene["f"] * x * d + scene["cx"], scene["f"] * y * d + scene["cy"]


def residuals(scene: Mapping[str, Any]) -> dict[int, list[float]]:
    """Each solved frame's reprojection errors in working pixels, one an observation."""
    found: dict[int, list[float]] = {i: [] for i in scene["frames"]}
    for point in scene["points"]:
        for index, u, v in point["obs"]:
            p = project(scene, scene["frames"][index], point["X"])
            found[index].append(1e6 if p is None else math.hypot(p[0] - u, p[1] - v))
    return found


def parallax_deg(scene: Mapping[str, Any]) -> float:
    """The median, over the points, of the widest angle between the rays from the cameras that saw each point: near 0
    on a nodal pan (the rotations hold, the depths do not)."""
    angles = []
    for point in scene["points"]:
        rays = []
        for index, _, _ in point["obs"]:
            d = sub(point["X"], scene["frames"][index]["center"])
            n = math.sqrt(sum(c * c for c in d)) or 1.0
            rays.append([c / n for c in d])
        first, widest = rays[0], 0.0
        for ray in rays[1:]:
            widest = max(widest, math.degrees(math.acos(max(-1.0, min(1.0, sum(a * b for a, b in zip(first, ray)))))))
        angles.append(widest)
    return median(angles) if angles else 0.0


def to_output_world(scene: Mapping[str, Any], depth_m: float) -> dict[str, Any]:
    """The similarity that puts the first solved camera at the origin looking along +Y (up +Z) and the median depth of
    its points at ``depth_m``: ``X' = s A R0 (X - C0)``. Returns its rotation (``A R0``), ``C0`` and ``s``."""
    first = min(scene["frames"])
    frame = scene["frames"][first]
    depths = []
    for point in scene["points"]:
        if any(index == first for index, _, _ in point["obs"]):
            z = mat_vec(frame["w2c"], sub(point["X"], frame["center"]))[2]
            if z > 0:
                depths.append(z)
    if not depths:
        depths = [z for z in (mat_vec(frame["w2c"], sub(p["X"], frame["center"]))[2] for p in scene["points"]) if z > 0]
    scale = depth_m / median(depths) if depths else 1.0
    return {"first": first, "R": mat_mul(AXES, frame["w2c"]), "C0": frame["center"], "s": scale}


def place(world: Mapping[str, Any], X: Sequence[float]) -> list[float]:
    return [world["s"] * c for c in mat_vec(world["R"], sub(X, world["C0"]))]


def camera_matrices(world: Mapping[str, Any], frame: Mapping[str, Any]) -> tuple[list[list[float]], list[list[float]]]:
    """A frame's Blender ``matrix_world`` (4x4; the camera looks along its -Z, +Y up) and OpenCV ``w2c`` (3x4) in the
    output world."""
    c2w = mat_mul(world["R"], transpose(frame["w2c"]))   # OpenCV camera axes in the output world
    centre = place(world, frame["center"])
    blender = [[c2w[r][0], -c2w[r][1], -c2w[r][2], centre[r]] for r in range(3)] + [[0.0, 0.0, 0.0, 1.0]]
    w2c = transpose(c2w)
    t = [-v for v in mat_vec(w2c, centre)]
    return blender, [[*w2c[r], t[r]] for r in range(3)]


# -- the frames -----------------------------------------------------------------------------------------------------------

def _probe(ffprobe: str, path: str, capture: Callable[[list[str]], str]) -> dict[str, Any]:
    """A picture's or clip's size and rate through FFprobe (``capture`` runs it with ``tool_run``'s input guard)."""
    text = capture([ffprobe, "-v", "error", "-select_streams", "v:0", "-show_entries",
                    "stream=width,height,avg_frame_rate,r_frame_rate", "-of", "json", path])
    streams = json.loads(text or "{}").get("streams") or []
    if not streams or not streams[0].get("width"):
        raise SolveFailure(f"{Path(path).name} has no picture FFprobe can read")
    s = streams[0]

    def rate(text: str) -> float:
        num, _, den = (text or "0/1").partition("/")
        return float(num) / float(den) if float(den or 0) else 0.0
    return {"width": int(s["width"]), "height": int(s["height"]),
            "fps": rate(s.get("avg_frame_rate")) or rate(s.get("r_frame_rate"))}


def work_size(width: int, height: int) -> tuple[int, int]:
    """The working frames' size: the long side ``WORK_SIDE`` (never enlarged), both sides even."""
    k = min(1.0, WORK_SIDE / max(width, height))
    return max(2, int(round(width * k / 2)) * 2), max(2, int(round(height * k / 2)) * 2)


def extract(params: Mapping[str, Any], job: Mapping[str, Any], folder: Path) -> dict[str, Any]:
    """The working frames as ``folder/0000.jpg`` on, and the plate they came from: its size, rate and each working
    frame's source frame. A clip is read by one FFmpeg; pictures by one FFmpeg each, ``PICTURE_THREADS`` at a time."""
    folder.mkdir(parents=True, exist_ok=True)
    ffmpeg, ffprobe, run, capture = job["ffmpeg"], job["ffprobe"], job["execute"], job["capture"]
    count, step = int(params["count"]), int(params["step"])
    quality = ["-q:v", "2"]
    if "video" in params:
        plate = _probe(ffprobe, params["video"], capture)
        fps = float(params.get("fps") or plate["fps"] or 0)
        if fps <= 0:
            raise SolveFailure("the clip names no frame rate: give params.fps")
        plate["fps"] = fps
        w, h = work_size(plate["width"], plate["height"])
        first = int(round(float(params["start_s"]) * fps))
        run([ffmpeg, "-v", "error", "-nostdin", "-ss", f"{float(params['start_s']):.6f}", "-i", params["video"],
             "-vf", f"select='not(mod(n\\,{step}))',scale={w}:{h}:flags=area", "-fps_mode", "passthrough",
             "-frames:v", str(count), *quality, "-start_number", "0", "-y", str(folder / "%04d.jpg")])
        made = sorted(folder.glob("*.jpg"))
        source = [first + i * step for i in range(len(made))]
    else:
        names = list(params["frames"])[::step][:count]
        plate = _probe(ffprobe, names[0], capture)
        plate["fps"] = float(params.get("fps") or 24)
        w, h = work_size(plate["width"], plate["height"])

        def one(item: tuple[int, str]) -> None:
            i, name = item
            size = _probe(ffprobe, name, capture)
            if (size["width"], size["height"]) != (plate["width"], plate["height"]):
                raise SolveFailure(f"{name} is {size['width']}x{size['height']}, not the plate's "
                                   f"{plate['width']}x{plate['height']}: every frame is one size")
            run([ffmpeg, "-v", "error", "-nostdin", "-i", name, "-vf", f"scale={w}:{h}:flags=area", "-frames:v", "1",
                 *quality, "-y", str(folder / f"{i:04d}.jpg")])
        with ThreadPoolExecutor(PICTURE_THREADS) as pool:
            list(pool.map(one, enumerate(names)))
        made = sorted(folder.glob("*.jpg"))
        source = [i * step for i in range(len(made))]
    if len(made) < 8:
        raise SolveFailure(f"only {len(made)} frames came out of the plate: a camera solve needs at least 8")
    return {"width": plate["width"], "height": plate["height"], "fps": plate["fps"], "work": [w, h],
            "source_frames": source, "count": len(made)}


# -- AliceVision ----------------------------------------------------------------------------------------------------------

def steps(root: Path, frames: Path, work: Path, hfov_deg: float) -> list[tuple[str, list[str]]]:
    """The four AliceVision programs before the solve and their arguments, in order (the bake-off's settings)."""
    b = str(root / "bin" / "aliceVision_")
    init, feat, match = work / "init.sfm", work / "features", work / "matches"
    quiet = ["-v", "warning"]
    return [
        ("cameraInit", [b + "cameraInit", "--imageFolder", str(frames), "-s",
                        str(root / "share" / "aliceVision" / "cameraSensors.db"), "--defaultFieldOfView", f"{hfov_deg:g}",
                        "--defaultCameraModel", "pinhole", "--defaultDistortionModel", "radialk1",
                        "--groupCameraFallback", "global", "--viewIdMethod", "filename", "--viewIdRegex", r".*?(\d+)",
                        "--allowSingleView", "1", "-o", str(init), *quiet]),
        ("featureExtraction", [b + "featureExtraction", "-i", str(init), "-o", str(feat), "-d", "sift", "-p", "medium",
                               "--forceCpuExtraction", "1", *quiet]),
        ("imageMatching", [b + "imageMatching", "-i", str(init), "-f", str(feat), "--method", "Sequential",
                           "--nbNeighbors", str(NEIGHBOURS), "-o", str(work / "pairs.txt"), *quiet]),
        ("featureMatching", [b + "featureMatching", "-i", str(init), "-f", str(feat), "-l", str(work / "pairs.txt"),
                             "-o", str(match), "-d", "sift", "-p", "CASCADE_HASHING_L2", "--maxMatches",
                             str(MAX_MATCHES), "--maxIteration", str(RANSAC_ITERATIONS), *quiet]),
    ]


def sfm_step(root: Path, work: Path, attempt: int) -> tuple[str, list[str]]:
    """``globalSfM``, the solve itself, for one attempt: each attempt its own seed and its own scene file."""
    return (f"globalSfM.{attempt}", [str(root / "bin" / "aliceVision_globalSfM"), "-i", str(work / "init.sfm"),
                                     "-f", str(work / "features"), "-m", str(work / "matches"),
                                     "-o", str(work / f"scene.{attempt}.sfm"), "--randomSeed", str(SEED + attempt),
                                     "--extraInfoFolder", str(work), "-v", "warning"])


def alicevision(root: Path, name: str, argv: list[str], seconds: dict[str, float]) -> None:
    """One AliceVision program, its seconds kept; one that exits non-zero fails the call with its last lines."""
    env = {**os.environ, "ALICEVISION_ROOT": str(root),
           "LD_LIBRARY_PATH": ":".join(p for p in (str(root / "lib"), os.environ.get("LD_LIBRARY_PATH")) if p)}
    began = time.monotonic()
    print("$ " + " ".join(argv)[:2000], flush=True)
    done = subprocess.run(argv, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True)
    seconds[name] = round(time.monotonic() - began, 2)
    sys.stdout.write(done.stdout[-4000:])
    sys.stderr.write(done.stderr[-4000:])
    if done.returncode != 0:
        tail = (done.stderr or done.stdout).strip().splitlines()[-3:]
        raise SolveFailure(f"AliceVision {name} exited {done.returncode}: {' | '.join(tail)[:400]}")


def solve(root: Path, frames: Path, work: Path, hfov_deg: float, count: int, min_solved: float,
          seconds: dict[str, float]) -> dict[str, Any]:
    """The four programs, then the solve; when it places fewer than ``min_solved`` of the frames, the solve once more
    with the next seed, and the scene that placed more frames (the first on a tie). Returns the read scene."""
    for folder in ("features", "matches"):
        (work / folder).mkdir(parents=True, exist_ok=True)
    for name, argv in steps(root, frames, work, hfov_deg):
        alicevision(root, name, argv, seconds)
    best = None
    for attempt in range(SFM_ATTEMPTS):
        alicevision(root, *sfm_step(root, work, attempt), seconds)
        scene = read_scene(json.loads((work / f"scene.{attempt}.sfm").read_text()), count)
        if best is None or len(scene["frames"]) > len(best["frames"]):
            best = scene
        if len(best["frames"]) >= min_solved * count:
            break
    return best


# -- the outputs ----------------------------------------------------------------------------------------------------------

def write_ply(path: Path, points: Sequence[tuple[Sequence[float], Sequence[int]]]) -> None:
    """A binary little-endian PLY of float x, y, z and uchar red, green, blue."""
    head = ("ply\nformat binary_little_endian 1.0\n"
            f"element vertex {len(points)}\nproperty float x\nproperty float y\nproperty float z\n"
            "property uchar red\nproperty uchar green\nproperty uchar blue\nend_header\n").encode()
    with path.open("wb") as out:
        out.write(head)
        for xyz, rgb in points:
            out.write(struct.pack("<fffBBB", *xyz, *(max(0, min(255, int(c))) for c in rgb)))


def blender_camera(lens: Mapping[str, float], width: int) -> dict[str, float]:
    """Blender's lens (mm on a 36 mm sensor fitted horizontally) and shifts (in widths) for the plate's lens."""
    return {"lens_mm": lens["fx"] / width * SENSOR_MM, "shift_x": (width / 2 - lens["cx"]) / width,
            "shift_y": (lens["cy"] - lens["height"] / 2) / width}


def judge(solved: int, count: int, rms: float, points: int, parallax: float, k1: float | None,
          p: Mapping[str, Any], rr: Any) -> list[dict[str, Any]]:
    """The report's checks: blockers on the share of frames solved, the reprojection RMS (working pixels) and the point
    count; warnings on the parallax and the lens's k1."""
    share = solved / count if count else 0.0

    def row(id: str, kind: str, ok: bool, value: Any, limit: Any, reason: str) -> dict[str, Any]:
        return rr.check(id, kind, "pass" if ok else "fail", value, limit, tool=TOOL, reason=None if ok else reason)
    return [
        row("frames_solved", "blocker", share >= p["min_solved"], round(share, 4), {"min": p["min_solved"]},
            f"{solved} of {count} frames solved: too little texture, too much blur, or a camera that only turns"),
        row("reprojection_rms_px", "blocker", rms <= p["max_rms_px"], round(rms, 4) if math.isfinite(rms) else None,
            {"max": p["max_rms_px"]}, "the points do not land where they were seen: the camera does not fit the plate"),
        row("points", "blocker", points >= p["min_points"], points, {"min": p["min_points"]},
            "too few points were tracked through the plate to hold the camera"),
        row("parallax_deg", "warning", parallax >= p["min_parallax_deg"], round(parallax, 3),
            {"min": p["min_parallax_deg"]}, "the camera turns more than it moves: its rotations hold, but the depths "
            "and the path's scale are weak"),
        row("lens_k1", "warning", k1 is not None and abs(k1) <= p["max_abs_k1"], None if k1 is None else round(k1, 4),
            {"max_abs": p["max_abs_k1"]}, "the solve bent the lens strongly: on a camera moving straight ahead the "
            "focal and the bend trade off, so the focal may be wrong; give hfov_deg when it is known"),
    ]


def run(job: Mapping[str, Any]) -> dict[str, Any]:
    """The call: ``{params, ffmpeg, ffprobe, alicevision, blender, blend_script, rr, execute, capture, out, work,
    code_digest, inputs}``
    (``execute`` runs a tool and ``capture`` returns its output, both through ``tool_run``'s FFmpeg input guard). Writes
    ``out/`` and returns the report; raises ``SolveUnreliable`` after writing when a blocker fails."""
    raw = dict(job["params"])
    if unknown := sorted(set(raw) - PARAMS):
        raise SolveFailure(f"video.camera_solve takes no params {', '.join(unknown)}")
    p = {**DEFAULTS, **raw}
    out, work = Path(job["out"]), Path(job["work"])
    out.mkdir(parents=True, exist_ok=True)
    began = time.monotonic()
    plate = extract(p, job, work / "frames")
    extract_s = round(time.monotonic() - began, 2)
    seconds = {"frames": extract_s}
    scene = solve(Path(job["alicevision"]), work / "frames", work, float(p["hfov_deg"]), plate["count"],
                  float(p["min_solved"]), seconds)
    return finish(job, p, plate, scene, seconds)


def finish(job: Mapping[str, Any], p: Mapping[str, Any], plate: Mapping[str, Any], scene: Mapping[str, Any],
           seconds: Mapping[str, float]) -> dict[str, Any]:
    """The four outputs from a read scene, then ``SolveUnreliable`` when a blocker failed."""
    rr, out = job["rr"], Path(job["out"])
    count, solved = plate["count"], len(scene["frames"])
    errors = residuals(scene) if solved else {}
    every = [e for errs in errors.values() for e in errs]
    rms = math.sqrt(sum(e * e for e in every) / len(every)) if every else float("inf")
    parallax = parallax_deg(scene) if solved else 0.0
    k = plate["width"] / plate["work"][0]
    lens = {"width": plate["width"], "height": plate["height"], "fx": scene["f"] * k if solved else None,
            "fy": scene["f"] * k if solved else None, "cx": scene["cx"] * k if solved else None,
            "cy": scene["cy"] * k if solved else None, "k1": scene["k1"] if solved else None}
    world = to_output_world(scene, float(p["depth_m"])) if solved else None
    fps = plate["fps"]
    frames, keys = [], []
    for i in range(count):
        row: dict[str, Any] = {"index": i, "source_frame": plate["source_frames"][i],
                               "time_s": round(plate["source_frames"][i] / fps, 6), "solved": i in scene["frames"]}
        if row["solved"]:
            blender, w2c = camera_matrices(world, scene["frames"][i])
            errs = errors[i]
            row.update(matrix_world=[[round(v, 9) for v in r] for r in blender],
                       w2c=[[round(v, 9) for v in r] for r in w2c],
                       rms_px=round(k * math.sqrt(sum(e * e for e in errs) / len(errs)), 4) if errs else None,
                       points=len(errs))
            keys.append({"frame": i, "matrix_world": blender})
        frames.append(row)
    points = [(place(world, pt["X"]), pt["rgb"]) for pt in scene["points"]] if solved else []
    cameras = {"schema": SCHEMA, "tool": TOOL, "plate": {"width": plate["width"], "height": plate["height"],
                                                         "fps": fps, "work": plate["work"]},
               "lens": {**lens, **(blender_camera(lens, plate["width"]) if solved else {}), "sensor_mm": SENSOR_MM},
               "world": {"origin": "the first solved frame's camera", "forward": "+Y", "up": "+Z",
                         "depth_m": p["depth_m"], "first_solved": world["first"] if world else None},
               "frames": frames}
    (out / "cameras.json").write_text(json.dumps(cameras, indent=1) + "\n")
    write_ply(out / "points.ply", points)
    if solved:
        spec = Path(job["work"]) / "blend.json"
        spec.write_text(json.dumps({"out": str((out / "camera.blend").resolve()), "fps": fps,
                                    "width": plate["width"], "height": plate["height"],
                                    "camera": blender_camera(lens, plate["width"]), "keys": keys,
                                    "points": [xyz for xyz, _ in points]}))
        job["execute"]([job["blender"], "-b", "--factory-startup", "--disable-autoexec", "-noaudio", "--python-exit-code", "3", "--python",
                    str(job["blend_script"]), "--", str(spec.resolve())])
        if not (out / "camera.blend").is_file():
            raise SolveFailure("Blender wrote no out/camera.blend")
    checks = judge(solved, count, rms, len(points), parallax, lens["k1"], p, rr)
    thresholds = {key: p[key] for key in ("min_solved", "max_rms_px", "min_points", "min_parallax_deg", "max_abs_k1")}
    quality = {"reprojection_rms_px": max(0.0, 1 - rms / p["max_rms_px"])} if every else {}
    doc = rr.metrics_doc("video.camera_solve", inputs=job.get("inputs") or {}, thresholds=thresholds, checks=checks,
                         code_digest=job.get("code_digest") or "", quality=quality,
                         extra={"facts": {"frames": count, "solved": solved, "points": len(points),
                                          "work_size": plate["work"],
                                          "reprojection_rms_px": round(rms, 4) if every else None,
                                          "reprojection_median_px": round(median(every), 4) if every else None,
                                          "reprojection_rms_plate_px": round(k * rms, 4) if every else None,
                                          "parallax_deg": round(parallax, 3), "lens": lens,
                                          "solve_attempts": sum(1 for name in seconds if name.startswith("globalSfM.")),
                                          "seconds": dict(seconds)}})
    (out / "metrics.json").write_text(json.dumps(doc, sort_keys=True, indent=1) + "\n")
    report = {"frames": count, "solved": solved, "points": len(points), "metrics": doc}
    if doc["blockers_failed"]:
        failed = [c for c in checks if c["id"] in doc["blockers_failed"]]
        raise SolveUnreliable("; ".join(f"{c['id']} {c['value']} (limit {c['limit']}): {c['reason']}" for c in failed))
    return report
