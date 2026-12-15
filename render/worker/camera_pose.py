"""``image.camera_pose``: where a camera stood, from points whose places in the scene are known, with PoseLib (BSD-3-Clause).

Given a pinhole camera (its focal lengths and centre in pixels) and four or more points with their 3D places (metres,
any right-handed scene frame) and their pixels in one picture, PoseLib's LO-RANSAC absolute pose solver (P3P inside,
then refinement) returns the rotation and translation that carry scene points into the camera. The call then measures
the answer itself: every point is projected with that pose and its distance from the marked pixel is the error. The
pose is refused when fewer than four points agree or when the inliers' median error is over ``max_error`` px.

Runs in the image's graphics Python (poselib, numpy).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping

#: The camera models read: PoseLib's names, with their parameters in PoseLib's (COLMAP's) order.
MODELS = {"SIMPLE_PINHOLE": ("f", "cx", "cy"), "PINHOLE": ("fx", "fy", "cx", "cy")}


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """The call cannot be run as asked."""


class Failure(Exception):
    """An input gave no answer worth using."""


def _only(params: Mapping[str, Any], allowed: set[str]) -> None:
    unknown = set(params) - allowed
    if unknown:
        raise Refusal(f"params.{sorted(unknown)[0]} is not one of this op's")


def matrix(camera: Mapping[str, Any]) -> Any:
    """The 3x3 intrinsic matrix of a SIMPLE_PINHOLE or PINHOLE camera."""
    import numpy as np
    p = [float(v) for v in camera["params"]]
    fx, fy, cx, cy = (p[0], p[0], p[1], p[2]) if camera["model"] == "SIMPLE_PINHOLE" else p
    return np.array([[fx, 0, cx], [0, fy, cy], [0, 0, 1]], dtype=float)


def errors(rotation: Any, translation: Any, k: Any, points3d: Any, points2d: Any) -> Any:
    """Each point's distance in pixels between its projection and its mark (infinite behind the camera)."""
    import numpy as np
    cam = points3d @ np.asarray(rotation).T + np.asarray(translation)
    seen = cam[:, 2] > 1e-9
    proj = (cam @ k.T)[:, :2] / np.where(seen, cam[:, 2], 1.0)[:, None]
    return np.where(seen, np.linalg.norm(proj - points2d, axis=1), np.inf)


def read(source: Path) -> tuple[dict[str, Any], Any, Any]:
    import numpy as np
    try:
        doc = json.loads(source.read_text(encoding="utf-8"))
        camera = doc["camera"]
        model = str(camera["model"])
        if model not in MODELS or len(camera["params"]) != len(MODELS[model]):
            raise Refusal(f"camera.model is one of {', '.join(MODELS)} with its params {MODELS}")
        camera = {"model": model, "width": int(camera["width"]), "height": int(camera["height"]),
                  "params": [float(v) for v in camera["params"]]}
        p2 = np.asarray(doc["points2d"], dtype=float)
        p3 = np.asarray(doc["points3d"], dtype=float)
    except Refusal:
        raise
    except (ValueError, KeyError, TypeError) as error:
        raise Refusal(f"{source.name} holds camera {{model, width, height, params}}, points2d [[x, y]...] and "
                      f"points3d [[x, y, z]...]: {error}"[:300]) from None
    if p2.ndim != 2 or p2.shape[1:] != (2,) or p3.ndim != 2 or p3.shape[1:] != (3,) or len(p2) != len(p3):
        raise Refusal("points2d is N x 2 and points3d N x 3, the same N")
    if len(p2) < 4:
        raise Refusal("at least four points are needed")
    if not (np.isfinite(p2).all() and np.isfinite(p3).all()):
        raise Refusal("every coordinate is a finite number")
    return camera, p2, p3


def pose(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/pose.json`` from ``params.points``."""
    import numpy as np
    _only(params, {"points", "max_error", "ransac_px"})
    source = Path(str(params.get("points") or ""))
    if source.suffix.lower() != ".json" or not source.is_file():
        raise Refusal("params.points names a .json file among the call's inputs")
    max_error = float(params.get("max_error", 2.0))
    ransac_px = float(params.get("ransac_px", 4.0))
    camera, p2, p3 = read(source)
    try:
        import poselib
    except ImportError:
        raise Absent("this image lacks poselib") from None
    found, info = poselib.estimate_absolute_pose(p2, p3, camera, {"max_reproj_error": ransac_px}, {})
    rotation, translation = np.asarray(found.R, dtype=float), np.asarray(found.t, dtype=float)
    k = matrix(camera)
    error = errors(rotation, translation, k, p3, p2)
    inliers = error <= ransac_px
    if int(inliers.sum()) < 4:
        raise Failure(f"only {int(inliers.sum())} of {len(p2)} points agree with the solved pose within {ransac_px} px")
    median = float(np.median(error[inliers]))
    if median > max_error:
        raise Failure(f"the inliers' median reprojection error is {median:.2f} px (at most {max_error} px)")
    centre = -rotation.T @ translation
    out = Path("out")
    out.mkdir(exist_ok=True)
    report = {"source": source.name, "camera": camera, "rotation": np.round(rotation, 6).tolist(),
              "translation": np.round(translation, 6).tolist(), "centre": np.round(centre, 6).tolist(),
              "quaternion_wxyz": [round(float(v), 6) for v in getattr(found, "q", [])],
              "points": len(p2), "inliers": int(inliers.sum()), "solver_inliers": int(info.get("num_inliers", 0)),
              "outliers": [int(i) for i in np.flatnonzero(~inliers)],
              "error_px": {"median": round(median, 4), "max": round(float(error[inliers].max()), 4),
                           "rms": round(float(np.sqrt((error[inliers] ** 2).mean())), 4)},
              "max_error": max_error, "ransac_px": ransac_px,
              "convention": "x_camera = rotation @ x_scene + translation; camera looks down +z, y down, x right"}
    (out / "pose.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    return {"inliers": report["inliers"], "median_error_px": report["error_px"]["median"]}
