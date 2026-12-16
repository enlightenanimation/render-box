"""``video.planar_track``: one flat surface followed through a clip with OpenCV, as four corners a frame.

``tool_run.py`` loads this file beside itself in the vision interpreter (numpy and OpenCV) and calls ``track`` with the
call's params. The surface is marked once, as four corners on ``ref_frame``. Corner features are taken on that frame
(inside the quad, in a ring around it, or both), followed frame to frame with pyramidal Lucas-Kanade and kept only
where the flow back to the frame before lands within half a pixel of where it started. The motion from the reference
frame to each frame is then fitted to the surviving points with RANSAC, as the model asked for.

A track that looks right can still slide. So each end of the clip is tracked a second time, backwards to the reference
frame from fresh features, and the quad it brings home is compared with the quad that was marked: ``drift_px`` is the
farthest corner. A drift over ``max_drift_px``, or a frame with too few points to fit, fails the call with the numbers.
"""
from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

OUT = Path("out")
#: The most frames a call follows.
FRAMES_MAX = 600
#: The fewest points a frame's motion is fitted to, and the most features taken on a frame.
POINTS_MIN, FEATURES_MAX = 12, 800
#: A point is kept when the flow forward then back returns within this many pixels.
BACK_ERROR_PX = 0.5
#: RANSAC's reprojection threshold in pixels.
RANSAC_PX = 2.0
MODELS = ("translation", "similarity", "affine", "homography")


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The clip gave no track worth using."""


def _cv() -> tuple[Any, Any]:
    try:
        import cv2  # noqa: PLC0415 - the vision interpreter's
        import numpy as np  # noqa: PLC0415
    except ImportError as error:
        raise Absent(f"this image carries no OpenCV: {error}") from None
    return cv2, np


def parse_quad(raw: Any) -> list[tuple[float, float]]:
    """``["x,y", "x,y", "x,y", "x,y"]`` as four points, clockwise from the top left as marked."""
    try:
        quad = [tuple(float(v) for v in str(item).split(",")) for item in raw]
    except (TypeError, ValueError):
        quad = []
    if len(quad) != 4 or any(len(point) != 2 for point in quad):
        raise Refusal("params.quad is four corners, each 'x,y' in pixels, clockwise from the top left")
    area = 0.5 * abs(sum(quad[i][0] * quad[(i + 1) % 4][1] - quad[(i + 1) % 4][0] * quad[i][1] for i in range(4)))
    if area < 64:
        raise Refusal(f"params.quad encloses {area:.0f} square pixels: a surface to follow is at least 64")
    return quad


def read_frames(path: str) -> tuple[list[Any], float]:
    """The clip's frames as grey images, and its frame rate. More than ``FRAMES_MAX`` frames is refused."""
    cv2, _ = _cv()
    capture = cv2.VideoCapture(path)
    if not capture.isOpened():
        raise Failure(f"{path} is not a video this image reads")
    fps = float(capture.get(cv2.CAP_PROP_FPS) or 0.0)
    frames = []
    while True:
        ok, frame = capture.read()
        if not ok:
            break
        if len(frames) == FRAMES_MAX:
            capture = None   # dropping the last reference closes the file
            raise Refusal(f"{path} has more than {FRAMES_MAX} frames: cut the shot with video.frames or ffmpeg.run first")
        frames.append(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY))
    capture = None   # dropping the last reference closes the file
    if len(frames) < 2:
        raise Failure(f"{path} holds {len(frames)} frames: a track needs at least two")
    return frames, fps


def region_mask(shape: tuple[int, int], quad: Any, region: str) -> Any:
    """Where features are taken: ``inside`` the quad, a ``ring`` around it (a screen's bezel, when what the surface
    shows changes), or ``both``. The ring is 15 percent of the quad's shorter side wide, at least 12 px, on each side of
    the edge."""
    cv2, np = _cv()
    polygon = np.round(quad).astype(np.int32)
    inside = np.zeros(shape, np.uint8)
    cv2.fillPoly(inside, [polygon], 255)
    if region == "inside":
        return inside
    sides = [float(np.linalg.norm(quad[i] - quad[(i + 1) % 4])) for i in range(4)]
    band = max(12, int(round(0.15 * min(sides))))
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * band + 1, 2 * band + 1))
    wide = cv2.dilate(inside, kernel)
    if region == "both":
        return wide
    return cv2.subtract(wide, cv2.erode(inside, kernel))


def features(frame: Any, mask: Any) -> Any:
    cv2, np = _cv()
    found = cv2.goodFeaturesToTrack(frame, maxCorners=FEATURES_MAX, qualityLevel=0.01, minDistance=5, mask=mask)
    return np.empty((0, 1, 2), np.float32) if found is None else found.astype(np.float32)


def fit(model: str, source: Any, target: Any) -> tuple[Any, int]:
    """The 3x3 motion taking ``source`` points to ``target`` points under ``model``, and how many points agree."""
    cv2, np = _cv()
    if len(source) < POINTS_MIN:
        return None, len(source)
    if model == "homography":
        matrix, kept = cv2.findHomography(source, target, cv2.RANSAC, RANSAC_PX)
    elif model == "translation":
        shift = np.median(target.reshape(-1, 2) - source.reshape(-1, 2), axis=0)
        error = np.linalg.norm(target.reshape(-1, 2) - source.reshape(-1, 2) - shift, axis=1)
        return np.array([[1, 0, shift[0]], [0, 1, shift[1]], [0, 0, 1]], np.float64), int((error <= RANSAC_PX).sum())
    else:
        estimate = cv2.estimateAffinePartial2D if model == "similarity" else cv2.estimateAffine2D
        part, kept = estimate(source, target, method=cv2.RANSAC, ransacReprojThreshold=RANSAC_PX)
        matrix = None if part is None else np.vstack([part, [0, 0, 1]])
    return matrix, 0 if kept is None else int(kept.sum())


def follow(frames: Sequence[Any], order: Sequence[int], quad: Any, region: str, model: str) -> dict[int, tuple[Any, int]]:
    """The motion from ``order[0]`` to each later frame of ``order``: ``{frame: (3x3 matrix, agreeing points)}``.
    Points are followed frame to frame and each fit is from the first frame's own points, so errors do not add up."""
    cv2, np = _cv()
    first = order[0]
    start = features(frames[first], region_mask(frames[first].shape[:2], quad, region))
    if len(start) < POINTS_MIN:
        raise Failure(f"frame {first} has {len(start)} corner features in the {region} region: fewer than {POINTS_MIN}. "
                      "Mark a larger quad, or use feature_region both")
    home, now, out = start, start, {}
    for before, after in zip(order, order[1:]):
        ahead, ok, _ = cv2.calcOpticalFlowPyrLK(frames[before], frames[after], now, None, winSize=(21, 21), maxLevel=3)
        back, ok_back, _ = cv2.calcOpticalFlowPyrLK(frames[after], frames[before], ahead, None, winSize=(21, 21),
                                                    maxLevel=3)
        good = (ok.ravel() == 1) & (ok_back.ravel() == 1) \
            & (np.linalg.norm((back - now).reshape(-1, 2), axis=1) <= BACK_ERROR_PX)
        home, now = home[good], ahead[good]
        matrix, agreeing = fit(model, home, now)
        if matrix is None or agreeing < POINTS_MIN:
            raise Failure(f"frame {after} keeps {agreeing} of the surface's points: fewer than {POINTS_MIN}. The surface "
                          "left the frame, was covered or blurred; cut the shot there or mark the quad on a nearer frame")
        out[after] = (matrix, agreeing)
    return out


def corners(matrix: Any, quad: Any) -> Any:
    cv2, np = _cv()
    return cv2.perspectiveTransform(quad.reshape(-1, 1, 2).astype(np.float64), matrix).reshape(4, 2)


def write_check(path: Path, frames: Sequence[Any], shown: Sequence[int], quads: Mapping[int, Any]) -> None:
    """Three frames side by side (the first, the reference, the last) with the tracked quad drawn, to look at."""
    cv2, np = _cv()
    cells = []
    for index in shown:
        cell = cv2.cvtColor(frames[index], cv2.COLOR_GRAY2BGR)
        cv2.polylines(cell, [np.round(quads[index]).astype(np.int32)], True, (0, 255, 0), 2, cv2.LINE_AA)
        cv2.putText(cell, f"frame {index}", (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2, cv2.LINE_AA)
        cells.append(cell)
    sheet = np.hstack(cells)
    scale = min(1.0, 3840 / sheet.shape[1])
    if scale < 1:
        sheet = cv2.resize(sheet, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(path), sheet)


def track(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/track.json`` and ``out/check.png`` for ``params.video`` and ``params.quad``."""
    _, np = _cv()
    quad = np.array(parse_quad(params.get("quad")), np.float64)
    model = str(params.get("model") or "homography")
    region = str(params.get("feature_region") or "ring")
    limit = float(params.get("max_drift_px") or 1.5)
    frames, fps = read_frames(str(params["video"]))
    count, ref = len(frames), int(params.get("ref_frame") or 0)
    height, width = frames[0].shape[:2]
    if not 0 <= ref < count:
        raise Refusal(f"params.ref_frame is {ref}: the clip has frames 0 to {count - 1}")
    if not all(0 <= x <= width and 0 <= y <= height for x, y in quad):
        raise Refusal(f"params.quad has a corner outside the {width}x{height} frame")
    found: dict[int, tuple[Any, int]] = {ref: (np.eye(3), 0)}
    drifts: dict[str, float] = {}
    for name, order in (("to_last", list(range(ref, count))), ("to_first", list(range(ref, -1, -1)))):
        if len(order) < 2:
            continue
        found.update(follow(frames, order, quad, region, model))
        # The end frame tracked home again from its own fresh features: where the marked quad lands is the drift.
        end = order[-1]
        there = corners(found[end][0], quad)
        home = follow(frames, order[::-1], there, region, model)[ref][0]
        drifts[name] = float(np.linalg.norm(corners(home, there) - quad, axis=1).max())
    worst = max(drifts.values())
    quads = {index: corners(matrix, quad) for index, (matrix, _) in found.items()}
    rows = [{"frame": index, "corners": [[round(float(x), 3), round(float(y), 3)] for x, y in quads[index]],
             "matrix": [round(float(v), 8) for v in found[index][0].ravel()], "points": found[index][1]}
            for index in sorted(found)]
    OUT.mkdir(exist_ok=True)
    doc = {"op": "video.planar_track", "width": width, "height": height, "fps": round(fps, 4), "frames": count,
           "ref_frame": ref, "model": model, "feature_region": region, "drift_px": round(worst, 3),
           "drift": {k: round(v, 3) for k, v in drifts.items()}, "max_drift_px": limit,
           "points_min": min(row["points"] for row in rows if row["frame"] != ref), "track": rows}
    (OUT / "track.json").write_text(json.dumps(doc))
    write_check(OUT / "check.png", frames, sorted({0, ref, count - 1}), quads)
    if worst > limit:
        raise Failure(f"the track drifted {worst:.2f} px on the way back to frame {ref} (limit {limit:g}): "
                      f"{', '.join(f'{k} {v:.2f}' for k, v in drifts.items())}. Try feature_region both, a simpler "
                      "model, or a quad marked on a sharper frame")
    return {"frames": count, "drift_px": round(worst, 3), "points_min": doc["points_min"]}


# -- video.corner_pin ---------------------------------------------------------------------------------------------

FITS = ("cover", "contain", "stretch")
#: The mean difference (0 to 255) allowed between the planned picture and the written file inside the pinned quad.
READBACK_LEVELS = 16.0
PIN_KNOWN = {"video", "track", "insert", "fit", "feather", "opacity", "crf"}
INSERT_PICTURES = (".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff")


def read_track(path: str) -> dict[str, Any]:
    try:
        doc = json.loads(Path(path).read_text())
        rows = {int(row["frame"]): [[float(v) for v in corner] for corner in row["corners"]] for row in doc["track"]}
        facts = {"width": int(doc["width"]), "height": int(doc["height"]), "frames": int(doc["frames"]),
                 "ref_frame": int(doc.get("ref_frame") or 0)}
    except (OSError, ValueError, KeyError, TypeError):
        raise Refusal(f"{path} is not video.planar_track's out/track.json") from None
    if sorted(rows) != list(range(facts["frames"])) or any(len(q) != 4 for q in rows.values()):
        raise Refusal(f"{path} does not give four corners for each of its {facts['frames']} frames")
    return {**facts, "quads": rows}


def fitted(insert: Any, quad: Any, fit: str) -> Any:
    """The insert as BGRA, cut (``cover``) or padded with clear pixels (``contain``) to the quad's shape on the
    reference frame, so it is not stretched; ``stretch`` leaves it as it is."""
    cv2, np = _cv()
    if insert.ndim == 2:
        insert = cv2.cvtColor(insert, cv2.COLOR_GRAY2BGRA)
    elif insert.shape[2] == 3:
        insert = cv2.cvtColor(insert, cv2.COLOR_BGR2BGRA)
    if fit == "stretch":
        return insert
    side = lambda a, b: float(np.linalg.norm(np.subtract(quad[a], quad[b])))  # noqa: E731
    wide, tall = (side(0, 1) + side(3, 2)) / 2, (side(0, 3) + side(1, 2)) / 2
    aspect = wide / max(tall, 1e-6)
    height, width = insert.shape[:2]
    if fit == "cover":
        new_w, new_h = (width, round(width / aspect)) if width / height < aspect else (round(height * aspect), height)
        x, y = (width - new_w) // 2, (height - new_h) // 2
        return insert[y:y + max(new_h, 1), x:x + max(new_w, 1)]
    new_w, new_h = (round(height * aspect), height) if width / height < aspect else (width, round(width / aspect))
    padded = np.zeros((max(new_h, height), max(new_w, width), 4), insert.dtype)
    y, x = (padded.shape[0] - height) // 2, (padded.shape[1] - width) // 2
    padded[y:y + height, x:x + width] = insert
    return padded


def pinned(frame: Any, insert: Any, quad: Any, feather: float, opacity: float) -> tuple[Any, Any]:
    """The frame with the insert warped onto ``quad``, and the weight (0 to 1) the insert has at each pixel."""
    cv2, np = _cv()
    height, width = frame.shape[:2]
    ih, iw = insert.shape[:2]
    source = np.array([[0, 0], [iw, 0], [iw, ih], [0, ih]], np.float32)
    matrix = cv2.getPerspectiveTransform(source, np.asarray(quad, np.float32))
    warped = cv2.warpPerspective(insert, matrix, (width, height), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT,
                                 borderValue=(0, 0, 0, 0))
    weight = warped[:, :, 3].astype(np.float32) / 255.0
    if feather > 0:
        inside = np.zeros((height, width), np.uint8)
        cv2.fillConvexPoly(inside, np.round(np.asarray(quad)).astype(np.int32), 255, cv2.LINE_AA)
        reach = max(1, int(round(feather)))
        inside = cv2.erode(inside, np.ones((2 * reach + 1, 2 * reach + 1), np.uint8))
        weight *= cv2.GaussianBlur(inside, (0, 0), feather / 2).astype(np.float32) / 255.0
    weight = (weight * opacity)[:, :, None]
    out = frame.astype(np.float32) * (1 - weight) + warped[:, :, :3].astype(np.float32) * weight
    return np.clip(out + 0.5, 0, 255).astype(np.uint8), weight[:, :, 0]


def encoder(ffmpeg: str, crf: Any) -> tuple[str, list[str]]:
    import subprocess  # noqa: PLC0415

    listed = subprocess.run([ffmpeg, "-hide_banner", "-encoders"], stdin=subprocess.DEVNULL, capture_output=True,
                            text=True).stdout
    if " libx264 " in listed:
        return "pinned.mp4", ["-c:v", "libx264", "-preset", "medium", "-crf", str(int(crf if crf is not None else 16)),
                              "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-c:a", "aac", "-b:a", "128k"]
    if " libvpx-vp9 " in listed:
        return "pinned.webm", ["-c:v", "libvpx-vp9", "-deadline", "good", "-cpu-used", "2", "-row-mt", "1", "-crf",
                               str(int(crf if crf is not None else 28)), "-b:v", "0", "-pix_fmt", "yuv420p",
                               "-c:a", "libopus", "-b:a", "128k"]
    raise Absent("this image carries neither a libx264 nor a libvpx-vp9 encoder")


def pin(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``video.corner_pin``: a picture or a clip laid on the surface a track follows, frame by frame, and the plate's
    sound kept. The written file's last frame is read back and compared with the planned picture inside the quad."""
    import subprocess  # noqa: PLC0415

    cv2, np = _cv()
    unknown = sorted(set(params) - PIN_KNOWN)
    if unknown:
        raise Refusal(f"params.{unknown[0]} is not a setting of video.corner_pin")
    ffmpeg = tools.get("ffmpeg")
    if not ffmpeg:
        raise Absent("this image carries no FFmpeg")
    fit = str(params.get("fit") or "cover")
    if fit not in FITS:
        raise Refusal(f"params.fit is one of {', '.join(FITS)}")
    feather = float(params.get("feather", 1.0))
    opacity = float(params.get("opacity", 1.0))
    track = read_track(str(params["track"]))
    plate = cv2.VideoCapture(str(params["video"]))
    if not plate.isOpened():
        raise Failure(f"{params['video']} is not a video this image reads")
    fps = float(plate.get(cv2.CAP_PROP_FPS) or 0.0) or 24.0
    width, height = int(plate.get(cv2.CAP_PROP_FRAME_WIDTH)), int(plate.get(cv2.CAP_PROP_FRAME_HEIGHT))
    if (width, height) != (track["width"], track["height"]):
        raise Refusal(f"the track was made on a {track['width']}x{track['height']} clip and {params['video']} is "
                      f"{width}x{height}: track the clip you pin on")
    name = str(params["insert"])
    still = name.lower().endswith(INSERT_PICTURES)
    if still:
        picture = cv2.imread(name, cv2.IMREAD_UNCHANGED)
        if picture is None:
            raise Failure(f"{name} is not a picture this image reads")
        if picture.dtype != np.uint8:
            picture = (picture / 257).astype(np.uint8) if picture.dtype == np.uint16 else picture.astype(np.uint8)
        moving = None
    else:
        moving = cv2.VideoCapture(name)
        if not moving.isOpened():
            raise Failure(f"{name} is neither a picture nor a video this image reads")
        picture = None
    ref_quad = track["quads"][track["ref_frame"]]
    OUT.mkdir(exist_ok=True)
    target, encode = encoder(ffmpeg, params.get("crf"))
    even_w, even_h = width // 2 * 2, height // 2 * 2
    writer = subprocess.Popen(
        [ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s",
         f"{width}x{height}", "-r", f"{fps:.6f}", "-i", "-", "-i", str(params["video"]), "-map", "0:v", "-map", "1:a?",
         "-vf", f"crop={even_w}:{even_h}:0:0", *encode, "-shortest", str(OUT / target)],
        stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    shown, last, last_weight, insert_frames, held = {}, None, None, 0, None
    try:
        for index in range(track["frames"]):
            ok, frame = plate.read()
            if not ok:
                raise Failure(f"{params['video']} ends at frame {index} and the track has {track['frames']}: "
                              "track the clip you pin on")
            if moving is not None:
                got, fresh = moving.read()
                if got:
                    held, insert_frames = fresh, insert_frames + 1
                if held is None:
                    raise Failure(f"{name} holds no frame")
                picture = held                       # a clip shorter than the plate holds its last frame
            out, weight = pinned(frame, fitted(picture, ref_quad, fit), track["quads"][index], feather, opacity)
            writer.stdin.write(out.tobytes())
            if index in (0, track["ref_frame"], track["frames"] - 1):
                shown[index] = out
            last, last_weight = out, weight
        extra, _ = plate.read()
    except BrokenPipeError:
        raise Failure(f"FFmpeg stopped while encoding: {writer.stderr.read().decode(errors='replace')[-300:]}") from None
    finally:
        plate = None   # dropping the last reference closes the file
        if moving is not None:
            moving = None   # dropping the last reference closes the file
        if writer.stdin and not writer.stdin.closed:
            writer.stdin.close()
    errors = writer.stderr.read().decode(errors="replace")
    if writer.wait() != 0:
        raise Failure(f"FFmpeg did not encode the pinned clip: {errors[-300:]}")
    if extra:
        raise Failure(f"{params['video']} has more frames than the track's {track['frames']}: track the clip you pin on")
    # Read the written file back: its last frame, inside the quad, against the picture that was planned.
    back = cv2.VideoCapture(str(OUT / target))
    written, final = 0, None
    while True:
        ok, frame = back.read()
        if not ok:
            break
        written, final = written + 1, frame
    back = None   # dropping the last reference closes the file
    covered = last_weight[:even_h, :even_w] > 0.5
    if final is None or written != track["frames"]:
        raise Failure(f"the pinned clip holds {written} frames, not the track's {track['frames']}")
    if not covered.any():
        raise Failure("the insert covers no pixel of the last frame: the quad left the frame or the insert is clear")
    error = float(np.abs(final[:even_h, :even_w].astype(np.float32) - last[:even_h, :even_w].astype(np.float32))[covered].mean())
    sheet = np.hstack([shown[i] for i in sorted(shown)])
    scale = min(1.0, 3840 / sheet.shape[1])
    cv2.imwrite(str(OUT / "check.png"), cv2.resize(sheet, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA) if scale < 1 else sheet)
    report = {"op": "video.corner_pin", "output": f"out/{target}", "width": even_w, "height": even_h, "fps": round(fps, 4),
              "frames": written, "fit": fit, "feather": feather, "opacity": opacity,
              "insert": {"kind": "picture" if still else "video", "frames": 1 if still else insert_frames},
              "covered_share_last": round(float(covered.mean()), 4), "readback_levels": round(error, 2),
              "readback_limit": READBACK_LEVELS, "check_frames": sorted(shown)}
    (OUT / "pin.json").write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
    if error > READBACK_LEVELS:
        raise Failure(f"the written clip differs from the planned picture by {error:.1f} levels inside the quad "
                      f"(limit {READBACK_LEVELS:g}): lower crf")
    return {"frames": written, "readback_levels": round(error, 2), "video_encoder": encode[1]}
