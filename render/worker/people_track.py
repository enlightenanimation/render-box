"""``video.people_track``: several filmed people followed at once, each with body, feet, face and both hands.

``tool_run.py`` loads this file beside itself in the ML interpreter (ONNX Runtime) and calls ``track`` with the call's
params and the image's tools. rtmlib (Apache-2.0) runs a person detector (YOLOX-m) and RTMW whole-body (133 points a
person, both Apache-2.0, 0.31 GB together) on each frame; this file gives each person one id through the clip with
its own tracker, because the models read every frame on its own.

``Absent`` means the image holds no rtmlib or no model files; ``Refusal`` is a call that cannot be run as asked;
``Failure`` is a clip in which nobody was found.
"""
from __future__ import annotations

import json
import subprocess
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

OUT = Path("out")
FOLDER, DETECTOR, POSE = "rtmw", "yolox_m_humanart.onnx", "rtmw-dw-x-l_256x192.onnx"
#: The longest side frames are read at, the most frames a call reads, and the score under which a point is not trusted.
MAX_SIDE, FRAMES_MAX, POINT_MIN = 960, 3600, 0.3
#: A person keeps an id while the box overlaps where they were heading by this much; an id unseen this long is closed.
OVERLAP_MIN, LOST_AFTER = 0.2, 15
#: COCO-WholeBody's 133 points, as [first, one past last].
GROUPS = {"body": [0, 17], "feet": [17, 23], "face": [23, 91], "left_hand": [91, 112], "right_hand": [112, 133]}


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """Nobody could be followed in this clip."""


def overlap(a: Sequence[float], b: Sequence[float]) -> float:
    """Intersection over union of two boxes [x0, y0, x1, y1]."""
    w, h = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])
    if w <= 0 or h <= 0:
        return 0.0
    both = w * h
    return both / ((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - both)


def assign_ids(frames: Sequence[Sequence[Sequence[float]]]) -> list[list[int]]:
    """One id for each box of each frame, kept while a person stays in view. A person's next box is looked for where
    they were heading (their last box moved by their last step), so two people who cross keep their own ids; the best
    overlaps are paired first. A box that matches nobody opens a new id; an id unseen for ``LOST_AFTER`` frames closes."""
    known: dict[int, dict[str, Any]] = {}
    ids, following = [], 0
    for t, boxes in enumerate(frames):
        for pid in [pid for pid, k in known.items() if t - k["seen"] > LOST_AFTER]:
            del known[pid]
        pairs = []
        for pid, k in known.items():
            ahead = [k["box"][i] + k["step"][i % 2] * (t - k["seen"]) for i in range(4)]
            for j, box in enumerate(boxes):
                share = overlap(ahead, box)
                if share >= OVERLAP_MIN:
                    pairs.append((share, pid, j))
        row, taken = [-1] * len(boxes), set()
        for _, pid, j in sorted(pairs, reverse=True):
            if row[j] == -1 and pid not in taken:
                row[j] = pid
                taken.add(pid)
        for j, box in enumerate(boxes):
            if row[j] == -1:
                row[j], following = following, following + 1
                known[row[j]] = {"box": list(box), "step": (0.0, 0.0), "seen": t}
                continue
            k, gap = known[row[j]], max(1, t - known[row[j]]["seen"])
            k["step"] = (((box[0] + box[2]) - (k["box"][0] + k["box"][2])) / 2 / gap, ((box[1] + box[3]) - (k["box"][1] + k["box"][3])) / 2 / gap)
            k["box"], k["seen"] = list(box), t
        ids.append(row)
    return ids


def box_of(points: Sequence[Sequence[float]], scores: Sequence[float]) -> list[float] | None:
    """The box round a person's trusted body points (the first 17), or None when fewer than four are trusted."""
    kept = [p for p, s in zip(points[:17], scores[:17]) if s >= POINT_MIN]
    if len(kept) < 4:
        return None
    xs, ys = [p[0] for p in kept], [p[1] for p in kept]
    return [float(min(xs)), float(min(ys)), float(max(xs)), float(max(ys))]


def people_doc(found: Sequence[Sequence[tuple[Sequence[Sequence[float]], Sequence[float]]]], fps: float, size: Sequence[int],
               most: int) -> dict[str, Any]:
    """The clip's people from each frame's (points, scores) per person: the ``most`` largest a frame, an id each."""
    frames = []
    for people in found:
        boxed = [(box_of(points, scores), points, scores) for points, scores in people]
        boxed = sorted((b for b in boxed if b[0] is not None), key=lambda b: -(b[0][2] - b[0][0]) * (b[0][3] - b[0][1]))[:most]
        frames.append(boxed)
    ids = assign_ids([[b[0] for b in frame] for frame in frames])
    out, seen, hands = [], {}, {}
    for t, (frame, row) in enumerate(zip(frames, ids)):
        people = []
        for (box, points, scores), pid in zip(frame, row):
            people.append({"id": pid, "box": [round(v, 1) for v in box],
                           "keypoints": [[round(float(p[0]), 1), round(float(p[1]), 1), round(float(s), 3)] for p, s in zip(points, scores)]})
            seen[pid] = seen.get(pid, 0) + 1
            for side in ("left_hand", "right_hand"):
                a, b = GROUPS[side]
                hands.setdefault(pid, []).append(sum(float(s) for s in scores[a:b]) / (b - a))
        out.append({"t": round(t / fps, 4), "people": people})
    return {"schema": "render.people_track.v1", "fps": fps, "size": list(size), "groups": GROUPS, "point_min": POINT_MIN,
            "frames": out,
            "people": [{"id": pid, "frames": n, "mean_hand_score": round(sum(hands[pid]) / len(hands[pid]), 3)}
                       for pid, n in sorted(seen.items())]}


def _frames(path: str, tools: Mapping[str, str], fps: float, seconds: float) -> tuple[list[Any], tuple[int, int]]:
    import numpy as np  # noqa: PLC0415

    ffmpeg, ffprobe = tools.get("ffmpeg"), tools.get("ffprobe")
    if not ffmpeg or not ffprobe:
        raise Absent("this image carries no FFmpeg")
    probe = subprocess.run([ffprobe, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of",
                            "csv=p=0", path], capture_output=True, text=True)
    try:
        width, height = (int(v) for v in probe.stdout.strip().split(",")[:2])
    except ValueError:
        raise Failure("the video has no picture stream") from None
    scale = min(1.0, MAX_SIDE / max(width, height))
    w, h = max(2, round(width * scale / 2) * 2), max(2, round(height * scale / 2) * 2)
    done = subprocess.run([ffmpeg, "-v", "error", "-protocol_whitelist", "file,pipe", "-i", path, "-t", f"{seconds:g}", "-map", "0:v:0",
                           "-vf", f"fps={fps:g},scale={w}:{h}", "-pix_fmt", "bgr24", "-f", "rawvideo", "-"],
                          stdin=subprocess.DEVNULL, capture_output=True)
    if done.returncode != 0:
        raise Failure(f"FFmpeg could not read the video: {done.stderr.decode(errors='replace')[-300:]}")
    count = len(done.stdout) // (w * h * 3)
    if count == 0:
        raise Failure("the video has no frames")
    if count > FRAMES_MAX:
        raise Refusal(f"the call would read {count} frames, over {FRAMES_MAX}: lower fps or max_seconds")
    return list(np.frombuffer(done.stdout, dtype=np.uint8)[:count * w * h * 3].reshape(count, h, w, 3)), (w, h)


def track(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    folder = Path(str(tools.get("models") or "")) / FOLDER
    if not (folder / DETECTOR).exists() or not (folder / POSE).exists():
        raise Absent(f"this image does not carry the whole-body models ({FOLDER}/{DETECTOR}, {FOLDER}/{POSE})")
    try:
        from rtmlib import Wholebody  # noqa: PLC0415 - the ML interpreter's
    except ImportError as error:
        raise Absent(f"this image carries no rtmlib: {error}") from None
    fps, most = float(params.get("fps", 12)), int(params.get("people", 2))
    frames, size = _frames(str(params["video"]), tools, fps, float(params.get("max_seconds", 20)))
    reader = Wholebody(det=str(folder / DETECTOR), det_input_size=(640, 640), pose=str(folder / POSE), pose_input_size=(192, 256),
                       to_openpose=False, backend="onnxruntime", device="cpu")
    found = []
    for frame in frames:
        points, scores = reader(frame)
        found.append([(points[i], scores[i]) for i in range(len(points))])
    doc = people_doc(found, fps, size, most)
    if not doc["people"]:
        raise Failure("nobody was found in the clip: no frame holds four trusted body points of one person")
    OUT.mkdir(exist_ok=True)
    (OUT / "people.json").write_text(json.dumps(doc, separators=(",", ":")) + "\n")
    report = {"op": "video.people_track", "frames": len(doc["frames"]), "fps": fps, "size": list(size), "people": doc["people"],
              "most_in_a_frame": max(len(f["people"]) for f in doc["frames"]),
              "note": "points are in the pixels of size, the clip scaled to at most 960 on its long side; an id is kept "
                      "while a person stays in view and is not proof of who they are"}
    (OUT / "report.json").write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
    return {"frames": report["frames"], "people": len(doc["people"])}
