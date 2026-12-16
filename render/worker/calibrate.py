"""``image.calibrate``: a camera's focal length, roll and pitch from one photograph, with GeoCalib (ETH Zurich, code
Apache-2.0, weights CC-BY-4.0, 0.12 GB pulled on demand as the set ``geocalib-pinhole``). The network predicts a
field of up directions and latitudes over the picture and a Levenberg-Marquardt solve fits a pinhole camera and the
gravity direction to it, so it needs no straight lines a person marked, unlike ``image.perspective``.

The answer is written in ``image.perspective``'s own terms (``render.perspective.v1``'s fields): the horizon is the
line of the picture whose points look at right angles to gravity, ``K^-T g``, and roll, pitch and the horizon's ends
are read from that line by the same formulas, so the two operations' numbers mean the same thing. pitch positive looks
down; roll positive when the horizon's right end is lower in the picture. torch and kornia on the CPU."""
from __future__ import annotations

import importlib.util
import json
import math
from pathlib import Path
from typing import Any, Mapping

OUT = Path("out")
WEIGHTS = "geocalib-pinhole"
CHECKPOINT = "geocalib-pinhole.tar"
MAX_PIXELS = 40_000_000
SUFFIXES = (".png", ".jpg", ".jpeg", ".webp", ".tif", ".tiff")


class Absent(Exception):
    """The image does not hold GeoCalib, torch or kornia."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The picture gave no answer worth using."""


class WeightsMissing(Exception):
    """The weight set is not on this machine: ``WEIGHTS_NOT_MIRRORED:<set>``."""


def _beside(name: str) -> Any:
    """A module beside this file, loaded by path: ``tool_run.py`` loads this file with no package around it."""
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(f"{name}.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _weights_dir(name: str) -> Path:
    """The folder of the weight set, checked by hash (``worker/weights.py``)."""
    try:
        return Path(_beside("weights").ensure(name))
    except Exception as unavailable:  # noqa: BLE001 - only the cache's own refusal means "not mirrored"
        if type(unavailable).__name__ == "WeightsUnavailable":
            raise WeightsMissing(name) from None
        raise


def horizon_terms(up: Any, focal: float, width: int, height: int) -> dict[str, Any]:
    """``image.perspective``'s horizon, roll and pitch from the vertical direction ``up`` in camera coordinates (x
    right, y down, z forward; either sign) and a focal length in px, with the lens axis at the picture's middle."""
    cx, cy = width / 2.0, height / 2.0
    # The horizon is K^-T up: the image points x with (K^-1 x) . up = 0.
    h = [up[0] / focal, up[1] / focal, up[2] - (up[0] * cx + up[1] * cy) / focal]
    if abs(h[1]) <= 1e-12:
        return {"horizon_y_at_left_and_right": None, "roll_deg": None, "pitch_deg": None}
    size = math.hypot(h[0], h[1])
    h = [value / size * (1.0 if h[1] > 0 else -1.0) for value in h]

    def at(x: float) -> float:
        return -(h[0] * x + h[2]) / h[1]

    return {"horizon_y_at_left_and_right": [round(at(0.0), 2), round(at(float(width)), 2)],
            "roll_deg": round(math.degrees(math.atan2(-h[0], h[1])), 3),
            "pitch_deg": round(math.degrees(math.atan((h[0] * cx + h[1] * cy + h[2]) / focal)), 3)}


def calibrate(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """The call: ``out/calibration.json`` and ``out/horizon.png`` (the picture with its horizon drawn)."""
    source = Path(str(params["image"]))
    if source.suffix.lower() not in SUFFIXES:
        raise Refusal(f"params.image is one of {', '.join(SUFFIXES)}")
    try:
        import numpy as np  # noqa: PLC0415
        import torch  # noqa: PLC0415
        from geocalib import GeoCalib  # noqa: PLC0415
        from PIL import Image, ImageDraw  # noqa: PLC0415
    except ImportError as missing:
        raise Absent(f"{missing.name} is not in this image") from None
    try:
        with Image.open(source) as opened:
            picture = opened.convert("RGB")
    except OSError:
        raise Failure(f"{source} is not a picture") from None
    width, height = picture.size
    if width * height > MAX_PIXELS or min(width, height) < 64:
        raise Refusal("params.image is 64 px or more on its short side and at most 40 megapixels")
    torch.set_num_threads(max(1, torch.get_num_threads()))
    model = GeoCalib(weights=str(_weights_dir(WEIGHTS) / CHECKPOINT))
    tensor = torch.from_numpy(np.asarray(picture, dtype=np.float32) / 255.0).permute(2, 0, 1)
    priors = {}
    if "focal_px" in params:
        priors["focal"] = torch.tensor(float(params["focal_px"]))
    result = model.calibrate(tensor, camera_model="pinhole", priors=priors)
    camera, gravity = result["camera"], result["gravity"]
    focal = float(camera.f[0, 1]) if camera.f.ndim == 2 else float(camera.f[1])
    up = [float(v) for v in gravity.vec3d.reshape(-1)[:3]]
    if not all(math.isfinite(v) for v in [focal, *up]) or focal <= 0:
        raise Failure("the solve gave no finite camera")
    terms = horizon_terms(up, focal, width, height)
    # The solve's covariance: roll and pitch first, then the focal length when it was free (2x2 with focal_px given).
    covariance = result["covariance"].reshape(-1)
    side = int(round(math.sqrt(covariance.numel())))
    variance = [float(v) for v in torch.diagonal(covariance[: side * side].reshape(side, side))]
    sigma = [math.degrees(math.sqrt(max(v, 0.0))) for v in variance[:2]]
    focal_sigma = float(result.get("focal_uncertainty", torch.zeros(1)).reshape(-1)[0])
    report = {"schema": "render.perspective.v1", "op": "image.calibrate", "method": "geocalib-pinhole",
              "size": [width, height], **terms, "focal_px": round(focal, 2),
              "fov_x_deg": round(math.degrees(2 * math.atan(width / 2 / focal)), 3),
              "fov_y_deg": round(math.degrees(2 * math.atan(height / 2 / focal)), 3),
              "focal_given": "focal_px" in params,
              "uncertainty": {"roll_deg": round(sigma[0], 3), "pitch_deg": round(sigma[1], 3),
                              "focal_px": round(focal_sigma, 2)},
              "gravity_camera": [round(v, 6) for v in up], "unknown": [] if terms["roll_deg"] is not None else
              ["horizon: the camera looks straight up or down"],
              "assumes": "a pinhole lens with its axis at the picture's middle, square pixels and no lens distortion"}
    OUT.mkdir(exist_ok=True)
    (OUT / "calibration.json").write_text(json.dumps(report, indent=2, sort_keys=True))
    drawn = picture.copy()
    if terms["horizon_y_at_left_and_right"]:
        left, right = terms["horizon_y_at_left_and_right"]
        ImageDraw.Draw(drawn).line([(0, left), (width, right)], fill=(255, 40, 40), width=max(2, width // 400))
    drawn.save(OUT / "horizon.png")
    return {"focal_px": report["focal_px"], "roll_deg": terms["roll_deg"], "pitch_deg": terms["pitch_deg"]}
