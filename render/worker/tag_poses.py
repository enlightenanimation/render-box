"""``video.tag_poses``: the 6-DoF pose over time of every AprilTag (36h11) in a clip, and the angle and travel between
pairs of tags: a door's or a drawer's joint read from a tag on each side, a moving part tracked for a fit, an object's
pose stream for a digital twin.

    python tag_poses.py track <spec json>

Each frame's tags come from OpenCV's ArUco detector with sub-pixel corners (``real2sim.tag_corners``, the same
reading ``real2sim`` anchors its scale with); each tag's pose is ``solvePnP`` with ``SOLVEPNP_IPPE_SQUARE`` on its four
corners, side ``size_m``, and the lens ``camera`` ({"fx", "fy", "cx", "cy"} in the clip's pixels, as
``video.camera_solve`` reports it, distortion assumed removed). With ``world_tag`` every pose is written in that fixed
tag's frame (its centre the origin, z out of it), else in the camera's (x right, y down, z forward). ``pairs`` lists tag ids two by two ([a, b, ...]),
[{"name", "a", "b"}]: each frame's relative rotation angle (degrees) and the distance between the tags' centres.

Outputs: ``out/cache/tracks.json`` (``render.tracks.v1``: ``pos`` and ``quat`` [w, x, y, z] a tag, ``tag<id>``, at the
read fps; a frame without the tag holds its last pose), ``out/tags.json`` (per tag ``seen_share``,
``reprojection_px_median``; per pair ``angle_deg`` and ``distance_m`` series, their ranges) and ``out/report.json``.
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
import sim_cache as SC  # noqa: E402

FRAMES_MAX = 20_000


def rotmat_to_quat(r: np.ndarray) -> np.ndarray:
    """[w, x, y, z] of a rotation matrix (Shepperd's method), w >= 0."""
    t = np.trace(r)
    if t > 0:
        s = math.sqrt(t + 1.0) * 2
        q = [0.25 * s, (r[2, 1] - r[1, 2]) / s, (r[0, 2] - r[2, 0]) / s, (r[1, 0] - r[0, 1]) / s]
    else:
        i = int(np.argmax(np.diag(r)))
        j, k = (i + 1) % 3, (i + 2) % 3
        s = math.sqrt(1.0 + r[i, i] - r[j, j] - r[k, k]) * 2
        q = [0.0] * 4
        q[0] = (r[k, j] - r[j, k]) / s
        q[1 + i] = 0.25 * s
        q[1 + j] = (r[j, i] + r[i, j]) / s
        q[1 + k] = (r[k, i] + r[i, k]) / s
    q = np.asarray(q)
    return q if q[0] >= 0 else -q


def relative(ra: np.ndarray, ta: np.ndarray, rb: np.ndarray, tb: np.ndarray) -> tuple[float, float]:
    """The angle (degrees) of b's rotation relative to a's, and the distance between their centres."""
    rel = ra.T @ rb
    angle = math.degrees(math.acos(max(-1.0, min(1.0, (np.trace(rel) - 1) / 2))))
    return angle, float(np.linalg.norm(tb - ta))


def to_world(r_w: np.ndarray, t_w: np.ndarray, r: np.ndarray, t: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """A camera-frame pose expressed in the frame of the world tag (camera-frame pose ``r_w``, ``t_w``)."""
    return r_w.T @ r, r_w.T @ (t - t_w)


def read_frames(path: str, fps: float, max_seconds: float):
    import cv2  # noqa: PLC0415 - the vision interpreter's OpenCV
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        P.fail("video cannot be opened")
    native = cap.get(cv2.CAP_PROP_FPS) or fps
    every = max(1, int(round(native / fps)))
    k = 0
    while True:
        ok, frame = cap.read()
        if not ok or k / native > max_seconds:
            break
        if k % every == 0:
            yield cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        k += 1
    cap = None   # dropping the last reference closes the file


def track(spec: Mapping[str, Any], frames: Any = None) -> dict[str, Any]:
    started = time.perf_counter()
    params = spec["params"]
    import cv2  # noqa: PLC0415
    import real2sim  # noqa: PLC0415 - its tag reading, the one the Real2Sim scale uses
    try:
        cam = json.loads(Path(params["camera"]).read_text())
        fx, fy, cx, cy = (float(cam[k]) for k in ("fx", "fy", "cx", "cy"))
    except (OSError, ValueError, KeyError, TypeError) as e:
        P.fail(f"camera is a .json with fx, fy, cx and cy in pixels: {str(e)[:200]}")
    k_mat = np.array([[fx, 0, cx], [0, fy, cy], [0, 0, 1]])
    size = float(params["size_m"])
    fps = float(params.get("fps", 15))
    half = size / 2
    obj = np.array([[-half, half, 0], [half, half, 0], [half, -half, 0], [-half, -half, 0]], dtype=np.float64)
    world = params.get("world_tag")
    frames = frames if frames is not None else read_frames(params["video"], fps, float(params.get("max_seconds", 120)))
    poses: list[dict[int, tuple[np.ndarray, np.ndarray, float]]] = []
    for f, rgb in enumerate(frames):
        if f >= FRAMES_MAX:
            P.fail(f"past {FRAMES_MAX:,} frames: lower params.fps or max_seconds")
        found = {}
        for tid, corners in real2sim.tag_corners(rgb).items():
            ok, rvec, tvec = cv2.solvePnP(obj, corners - 0.5, k_mat, None, flags=cv2.SOLVEPNP_IPPE_SQUARE)
            if not ok:
                continue
            proj = cv2.projectPoints(obj, rvec, tvec, k_mat, None)[0].reshape(4, 2)
            found[tid] = (cv2.Rodrigues(rvec)[0], tvec.reshape(3), float(np.median(np.linalg.norm(proj - (corners - 0.5), axis=1))))
        poses.append(found)
    if not poses or not any(poses):
        P.fail("no AprilTag 36h11 is seen in any frame: check the tag family, its size in the picture and the light")
    ids = sorted({t for p in poses for t in p})
    if world is not None and world not in ids:
        P.fail(f"params.world_tag {world} is never seen")
    last: dict[int, tuple[np.ndarray, np.ndarray]] = {}
    last_world = None
    series: dict[int, list[tuple[np.ndarray, np.ndarray]]] = {t: [] for t in ids}
    for p in poses:
        if world is not None and world in p:
            last_world = p[world][:2]
        for t in ids:
            if t in p:
                r, tv = p[t][:2]
                if world is not None and last_world is not None:
                    r, tv = to_world(*last_world, r, tv)
                last[t] = (r, tv)
            series[t].append(last.get(t, (np.eye(3), np.full(3, np.nan))))
    tracks, tags = {}, {}
    for t in ids:
        first = next(i for i, s in enumerate(series[t]) if np.all(np.isfinite(s[1])))
        rows = [series[t][max(i, first)] for i in range(len(series[t]))]
        tracks[f"tag{t}"] = {"pos": np.array([r[1] for r in rows]), "quat": np.array([rotmat_to_quat(r[0]) for r in rows])}
        errs = [p[t][2] for p in poses if t in p]
        tags[f"tag{t}"] = {"seen_share": P._f(len(errs) / len(poses)), "reprojection_px_median": P._f(float(np.median(errs)))}
    pairs = {}
    flat = [int(x) for x in params.get("pairs", [])]
    if len(flat) % 2:
        P.fail("params.pairs lists tag ids two by two: [a, b, a, b, ...]")
    for a, b in zip(flat[0::2], flat[1::2]):
        name = f"{a}-{b}"
        if a not in ids or b not in ids:
            P.fail(f"pair {name}: tags {a} and {b} must both be seen")
        both = [relative(series[a][i][0], series[a][i][1], series[b][i][0], series[b][i][1])
                for i in range(len(poses)) if a in poses[i] and b in poses[i]]
        if not both:
            P.fail(f"pair {name}: tags {a} and {b} are never seen in the same frame")
        ang = [x[0] for x in both]
        dist = [x[1] for x in both]
        pairs[name] = {"angle_deg": [P._f(x) for x in ang], "distance_m": [P._f(x) for x in dist],
                                                    "angle_range_deg": [P._f(min(ang)), P._f(max(ang))],
                                                    "travel_m": P._f(max(dist) - min(dist)), "frames": len(both)}
    folder = P.OUT / "cache"
    folder.mkdir(parents=True, exist_ok=True)
    SC.write_tracks(folder / "tracks.json", SC.tracks_doc(fps, tracks, up="y" if world is None else "z"))
    (P.OUT / "tags.json").write_text(json.dumps({"tags": tags, "pairs": pairs, "frames": len(poses), "fps": fps,
                                                 "frame": "world_tag" if world is not None else "camera"},
                                                sort_keys=True, indent=1))
    report = {"op": "video.tag_poses", "engine": f"OpenCV {cv2.__version__} ArUco + solvePnP IPPE_SQUARE",
              "frames": len(poses), "tags": len(ids), "pairs": len(pairs), "s_call": round(time.perf_counter() - started, 4)}
    (P.OUT / "report.json").write_text(json.dumps(report, sort_keys=True, indent=1))
    return report


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] != "track":
        print("usage: tag_poses.py track <spec json>", file=sys.stderr)
        return 2
    spec = json.loads(argv[1])
    return P.run_verb(lambda: track(spec))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
