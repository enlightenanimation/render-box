"""``image.match``: the points two pictures share, with LightGlue (ETH Zurich and Microsoft, Apache-2.0) matching DISK
features (EPFL, Apache-2.0) through kornia (Apache-2.0), both networks' weights 0.05 GB pulled on demand as the set
``lightglue-disk``. DISK finds up to ``max_points`` keypoints in each picture; LightGlue pairs them with a confidence;
a RANSAC fit (OpenCV) of a homography or a fundamental matrix then keeps the pairs one camera motion explains and names
the rest as outliers, so the answer says how much of the match one geometry accounts for.

kornia's ``LightGlue("disk")`` and ``DISK.from_pretrained("depth")`` read their checkpoints through ``torch.hub``'s
cache; the call points ``TORCH_HOME`` at a folder whose ``hub/checkpoints`` holds the pulled files under the names
those calls ask for, so neither reaches the network. torch, kornia and OpenCV on the CPU."""
from __future__ import annotations

import importlib.util
import json
import os
import tempfile
from pathlib import Path
from typing import Any, Mapping

OUT = Path("out")
WEIGHTS = "lightglue-disk"
#: The set's files and the names kornia 0.9.2's cache looks for them by: LightGlue's own ``file_name`` (its ".pth"
#: turned into "-pth" by kornia's ``replace(".", "-")``, measured on the farm 14 Dec 2026) and DISK's link's last part.
CHECKPOINTS = {"disk_lightglue.pth": "disk_lightglue_v0-1_arxiv-pth", "depth-save.pth": "depth-save.pth"}
MAX_PIXELS = 40_000_000
SUFFIXES = (".png", ".jpg", ".jpeg", ".webp", ".tif", ".tiff")
KNOWN = {"image_a", "image_b", "max_points", "long_side", "model", "min_confidence", "ransac_px"}
MODELS = ("homography", "fundamental", "none")
DRAWN = 300


class Absent(Exception):
    """The image does not hold torch, kornia or OpenCV."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The pictures gave no answer worth using."""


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


def hub_home(weights: Path) -> Path:
    """A ``TORCH_HOME`` whose ``hub/checkpoints`` links each pulled file under the name ``torch.hub`` asks for."""
    home = Path(tempfile.mkdtemp(prefix="lightglue-hub-"))
    checkpoints = home / "hub" / "checkpoints"
    checkpoints.mkdir(parents=True)
    for path, name in CHECKPOINTS.items():
        (checkpoints / name).symlink_to(weights / path)
    return home


def _number(params: Mapping[str, Any], key: str, default: float, low: float, high: float, kind: type = float) -> Any:
    value = params.get(key, default)
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not low <= value <= high:
        raise Refusal(f"params.{key} is a number from {low} to {high}")
    if kind is int and int(value) != value:
        raise Refusal(f"params.{key} is a whole number")
    return kind(value)


def _picture(params: Mapping[str, Any], key: str, image: Any) -> Any:
    source = Path(str(params.get(key, "")))
    if source.suffix.lower() not in SUFFIXES:
        raise Refusal(f"params.{key} is one of {', '.join(SUFFIXES)}")
    try:
        with image.open(source) as opened:
            picture = opened.convert("RGB")
    except OSError:
        raise Failure(f"{source} is not a picture") from None
    width, height = picture.size
    if width * height > MAX_PIXELS or min(width, height) < 32:
        raise Refusal(f"params.{key} is 32 px or more on its short side and at most 40 megapixels")
    return picture


def match(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """The call: ``out/matches.json`` (every kept pair, the geometry and its inliers) and ``out/matches.png``."""
    unknown = sorted(set(params) - KNOWN)
    if unknown:
        raise Refusal(f"params has no {', '.join(unknown)}")
    max_points = _number(params, "max_points", 2048, 64, 8192, int)
    long_side = _number(params, "long_side", 1024, 256, 2048, int)
    min_confidence = _number(params, "min_confidence", 0.2, 0.0, 0.99)
    ransac_px = _number(params, "ransac_px", 3.0, 0.5, 50.0)
    model = params.get("model", "homography")
    if model not in MODELS:
        raise Refusal(f"params.model is one of {', '.join(MODELS)}")
    try:
        import cv2  # noqa: PLC0415
        import numpy as np  # noqa: PLC0415
        import torch  # noqa: PLC0415
        from PIL import Image, ImageDraw  # noqa: PLC0415
    except ImportError as missing:
        raise Absent(f"{missing.name} is not in this image") from None
    a, b = _picture(params, "image_a", Image), _picture(params, "image_b", Image)
    home = hub_home(_weights_dir(WEIGHTS))
    os.environ["TORCH_HOME"] = str(home)
    try:
        import kornia.feature as kf  # noqa: PLC0415
    except ImportError as missing:
        raise Absent(f"{missing.name} is not in this image") from None
    torch.set_num_threads(max(1, torch.get_num_threads()))
    disk = kf.DISK.from_pretrained("depth").eval()
    glue = kf.LightGlue("disk").eval()

    def features(picture: Any) -> tuple[Any, Any, float]:
        scale = min(1.0, long_side / max(picture.size))
        size = (max(16, round(picture.size[0] * scale / 16) * 16), max(16, round(picture.size[1] * scale / 16) * 16))
        small = picture.resize(size, Image.BICUBIC)
        tensor = torch.from_numpy(np.asarray(small, dtype=np.float32) / 255.0).permute(2, 0, 1)[None]
        found = disk(tensor, n=max_points, pad_if_not_divisible=True)[0]
        ratio = np.array([picture.size[0] / size[0], picture.size[1] / size[1]], dtype=np.float32)
        return found, torch.tensor(size, dtype=torch.float32)[None], ratio

    with torch.inference_mode():
        fa, size_a, ratio_a = features(a)
        fb, size_b, ratio_b = features(b)
        out = glue({"image0": {"keypoints": fa.keypoints[None], "descriptors": fa.descriptors[None], "image_size": size_a},
                    "image1": {"keypoints": fb.keypoints[None], "descriptors": fb.descriptors[None], "image_size": size_b}})
    pairs = out["matches"][0].cpu().numpy()
    scores = out["scores"][0].cpu().numpy()
    keep = scores >= min_confidence
    pairs, scores = pairs[keep], scores[keep]
    pa = fa.keypoints.cpu().numpy()[pairs[:, 0]] * ratio_a if len(pairs) else np.zeros((0, 2), np.float32)
    pb = fb.keypoints.cpu().numpy()[pairs[:, 1]] * ratio_b if len(pairs) else np.zeros((0, 2), np.float32)
    geometry, inliers = None, np.ones(len(pairs), dtype=bool)
    if model != "none":
        need = 4 if model == "homography" else 8
        if len(pairs) < need:
            raise Failure(f"only {len(pairs)} pairs reached confidence {min_confidence}: a {model} needs {need}")
        if model == "homography":
            matrix, mask = cv2.findHomography(pa, pb, cv2.USAC_MAGSAC, ransac_px, confidence=0.999, maxIters=10000)
        else:
            matrix, mask = cv2.findFundamentalMat(pa, pb, cv2.USAC_MAGSAC, ransac_px, 0.999, 10000)
        if matrix is None or mask is None:
            raise Failure(f"no {model} explains the pairs within {ransac_px} px")
        inliers = mask.reshape(-1).astype(bool)
        geometry = {"model": model, "matrix": [[round(float(v), 9) for v in row] for row in matrix[:3]],
                    "ransac_px": ransac_px, "inliers": int(inliers.sum()),
                    "inlier_share": round(float(inliers.mean()), 4) if len(inliers) else 0.0}
        if model == "homography":
            moved = cv2.perspectiveTransform(pa[inliers][None].astype(np.float64), matrix)[0]
            errors = np.linalg.norm(moved - pb[inliers], axis=1)
            geometry["median_error_px"] = round(float(np.median(errors)), 3) if len(errors) else None
    report = {"schema": "render.match.v1", "op": "image.match", "method": "disk+lightglue",
              "sizes": [list(a.size), list(b.size)], "points": [int(len(fa.keypoints)), int(len(fb.keypoints))],
              "pairs": int(len(pairs)), "min_confidence": min_confidence, "geometry": geometry,
              "matches": [{"a": [round(float(x), 2) for x in pa[i]], "b": [round(float(x), 2) for x in pb[i]],
                           "confidence": round(float(scores[i]), 4), "inlier": bool(inliers[i])}
                          for i in range(len(pairs))]}
    OUT.mkdir(exist_ok=True)
    (OUT / "matches.json").write_text(json.dumps(report, indent=1, sort_keys=True))
    height = max(a.size[1], b.size[1])
    sheet = Image.new("RGB", (a.size[0] + b.size[0], height), (0, 0, 0))
    sheet.paste(a, (0, 0))
    sheet.paste(b, (a.size[0], 0))
    draw = ImageDraw.Draw(sheet)
    order = np.argsort(-scores)[:DRAWN]
    line = max(1, sheet.size[0] // 800)
    for i in order:
        colour = (40, 220, 90) if inliers[i] else (230, 50, 50)
        draw.line([tuple(pa[i]), (pb[i][0] + a.size[0], pb[i][1])], fill=colour, width=line)
    sheet.save(OUT / "matches.png")
    return {"pairs": report["pairs"], "inliers": geometry["inliers"] if geometry else None}
