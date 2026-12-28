#!/usr/bin/env python3
"""Does the built scene still show what the approved storyboard picture shows? Per shot and person, as numbers.

``previs.render`` runs this in the image's MediaPipe interpreter after Blender, for every shot that names its ``picture``:
``set_match.py <validated scene.json> <out> <models>``. The scene's own side needs no reading: Blender says where each
joint is on the frame and where each face looks (``dump.json``, ``shots[].middle``). The picture's side is read with
MediaPipe's pose and face landmarkers (Apache-2.0). People are paired by where their heads are. Compared, each with its
limit in ``LIMITS``. The rendered frame is read by the same landmarkers, so that like is compared with like (a rig's
shoulder is not where MediaPipe marks one); a figure they do not find there keeps Blender's place and has no size:

- ``place``: how far the head is from where the picture has it, in frame widths;
- ``size``: the person's size in the frame against the picture's (neck to nose and shoulder to shoulder);
- ``gaze``: the angle between where the two look, head and eyes together, in degrees;
- ``light``: from which side the light comes to the face: the brightness of the face's right half against its left, in
  stops, in the picture and in the rendered frame at the same places.

Writes ``<out>/match.json``. A person the picture's reader does not find is named, never passed. A face turned away has
no gaze and no light to compare, and the row says so. The limits are design figures, not calibrated on films.
"""
from __future__ import annotations

import json
import math
import os
import sys
import traceback
from pathlib import Path
from typing import Any, Mapping, Sequence

SCHEMA = "render.set_match.v1"
LIMITS = {"place": 0.08, "size": 1.25, "gaze": 20.0, "light": 0.7}
#: MediaPipe's pose points.
NOSE, EAR_L, EAR_R, SHOULDER_L, SHOULDER_R = 0, 7, 8, 11, 12


def angle(a: Sequence[float], b: Sequence[float]) -> float:
    """Degrees between two directions."""
    na, nb = math.sqrt(sum(v * v for v in a)), math.sqrt(sum(v * v for v in b))
    return math.degrees(math.acos(max(-1.0, min(1.0, sum(x * y for x, y in zip(a, b)) / max(1e-9, na * nb)))))


def span(at: Mapping[str, Sequence[float]], aspect: float) -> float | None:
    """A person's size in frame heights: the longer of the shoulders' width and one and a half times neck to nose."""
    def far(a: str, b: str) -> float:
        return math.hypot((at[a][0] - at[b][0]) * aspect, at[a][1] - at[b][1]) if a in at and b in at else 0.0
    if "shoulder_l" not in at or "shoulder_r" not in at or "nose" not in at:
        return None
    neck = [(at["shoulder_l"][i] + at["shoulder_r"][i]) / 2 for i in (0, 1)]
    rise = math.hypot((at["nose"][0] - neck[0]) * aspect, at["nose"][1] - neck[1])
    return max(far("shoulder_l", "shoulder_r"), 1.5 * rise) or None


def paired(want: Sequence[Sequence[float]], got: Sequence[Sequence[float]]) -> list[int | None]:
    """For each wanted head the found head that is its own, by the least distance over all; ``None`` where none is left.
    Found heads come one after another, and of every set of wanted heads already paired only the best way is kept: 8 wanted
    and 12 found are 3,072 steps, where all orders are billions."""
    best: dict[int, tuple[float, tuple[int | None, ...]]] = {0: (0.7 * len(want), (None,) * len(want))}
    for k, head in enumerate(got):
        for mask, (cost, order) in list(best.items()):
            for i, own in enumerate(want):
                if mask >> i & 1:
                    continue
                total = cost - 0.7 + math.dist(own[:2], head[:2])
                if mask | 1 << i not in best or total < best[mask | 1 << i][0]:
                    best[mask | 1 << i] = (total, (*order[:i], k, *order[i + 1:]))
    return list(min(best.values(), key=lambda way: way[0])[1])


def verdict(scene: Mapping[str, Any], picture: Mapping[str, Any], aspect: float) -> dict[str, Any]:
    """One person's numbers: ``{at, look, light}`` as the scene has them against the picture's."""
    a, b = scene["at"], picture["at"]
    sizes = span(a, aspect), span(b, aspect)
    row: dict[str, Any] = {
        "place": round(math.hypot(a["nose"][0] - b["nose"][0], (a["nose"][1] - b["nose"][1]) / aspect), 4),
        "size": round(sizes[0] / sizes[1], 3) if all(sizes) else None,
        "gaze": round(angle(scene["look"], picture["look"]), 1) if scene.get("look") and picture.get("look") else None,
        "light": round(scene["light"] - picture["light"], 2) if None not in (scene.get("light"), picture.get("light")) else None}
    row["off"] = [k for k, bad in (
        ("place", row["place"] > LIMITS["place"]),
        ("size", row["size"] is not None and max(row["size"], 1 / max(1e-6, row["size"])) > LIMITS["size"]),
        ("gaze", row["gaze"] is not None and row["gaze"] > LIMITS["gaze"]),
        ("light", row["light"] is not None and abs(row["light"]) > LIMITS["light"])) if bad]
    return row


def as_read(who: Mapping[str, Any], frame: Sequence[Mapping[str, Any]], k: int | None) -> dict[str, Any]:
    """A figure of the scene as the reader sees it in the rendered frame, or its nose alone when it is not found there."""
    if k is not None and math.dist(who["at"]["nose"], frame[k]["at"]["nose"]) < 0.12:
        return dict(frame[k])
    return {**who, "at": {"nose": who["at"]["nose"]}}


def side_light(rgb: Any, left: Sequence[float], right: Sequence[float], nose: Sequence[float]) -> float | None:
    """Stops by which the frame's right half of a face is brighter than its left, sampled round the cheeks."""
    import numpy as np  # noqa: PLC0415
    h, w = rgb.shape[:2]
    a, b = sorted((left, right), key=lambda p: p[0])
    wide = abs(b[0] - a[0]) * w
    if wide < 12:
        return None
    levels = []
    for x in (a[0] * 0.55 + nose[0] * 0.45, b[0] * 0.55 + nose[0] * 0.45):
        r = max(2, round(wide * 0.10))
        cx, cy = round(x * w), round((nose[1] + 0.02 * wide / h) * h)
        spot = rgb[max(0, cy - r):cy + r, max(0, cx - r):cx + r].reshape(-1, 3).astype(np.float64) / 255
        if not len(spot):
            return None
        levels.append(float(((spot ** 2.2) @ (0.2126, 0.7152, 0.0722)).mean()) + 0.003)
    return math.log2(levels[1] / levels[0])


#: The landmarkers in use: held here to the process's end, because a function that returns would let its own go.
HELD: list[Any] = []


def landmarkers(models: Path) -> tuple[Any, Any]:
    """The pose and the face landmarker, loaded once for all pictures: letting one go takes 20 s on a machine without
    internet (measured 22 Dec 2026)."""
    import mediapipe as mp  # noqa: PLC0415
    vision, base = mp.tasks.vision, mp.tasks.BaseOptions
    HELD[:] = (vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(
                base_options=base(model_asset_path=str(models / "pose_landmarker_full.task")), num_poses=6)),
            vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
                base_options=base(model_asset_path=str(models / "face_landmarker.task")), num_faces=6, output_face_blendshapes=True,
                output_facial_transformation_matrixes=True)))
    return HELD[0], HELD[1]


def read_picture(path: str, readers: tuple[Any, Any]) -> list[dict[str, Any]]:
    """The people of a picture: joints on the frame, the direction of the look (camera: x right, y up, z towards the
    viewer) and the side light."""
    import cv2  # noqa: PLC0415
    import mediapipe as mp  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415
    bgr = cv2.imread(path)
    if bgr is None:
        raise ValueError(f"{path} is no picture that can be read")
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
    poses, faces = (reader.detect(image) for reader in readers)
    people = []
    for marks in poses.pose_landmarks or []:
        at = {name: (marks[k].x, marks[k].y) for name, k in (("nose", NOSE), ("shoulder_l", SHOULDER_L),
                                                              ("shoulder_r", SHOULDER_R), ("ear_l", EAR_L), ("ear_r", EAR_R))}
        people.append({"at": at, "look": None, "light": None})
    for k, marks in enumerate(faces.face_landmarks or []):
        nose = (marks[1].x, marks[1].y)
        near = min(people, key=lambda p: math.dist(p["at"]["nose"], nose), default=None)
        if near is None or math.dist(near["at"]["nose"], nose) > 0.06 or near["look"]:
            near = {"at": {"nose": nose}, "look": None, "light": None}
            people.append(near)
        near["at"]["nose"] = nose
        turn = np.asarray(faces.facial_transformation_matrixes[k])[:3, :3]
        turn = turn / np.linalg.norm(turn, axis=0)
        score = {c.category_name: c.score for c in faces.face_blendshapes[k]}
        # the eyes turn up to about 35 degrees to a side and 25 up or down; x of the face is its own left
        side = ((score.get("eyeLookOutLeft", 0) + score.get("eyeLookInRight", 0))
                - (score.get("eyeLookInLeft", 0) + score.get("eyeLookOutRight", 0))) / 2 * math.radians(35)
        rise = ((score.get("eyeLookUpLeft", 0) + score.get("eyeLookUpRight", 0))
                - (score.get("eyeLookDownLeft", 0) + score.get("eyeLookDownRight", 0))) / 2 * math.radians(25)
        eyes = (math.sin(side) * math.cos(rise), math.sin(rise), math.cos(side) * math.cos(rise))
        near["look"] = [round(float(v), 4) for v in turn @ np.asarray(eyes)]
        near["light"] = side_light(rgb, (marks[234].x, marks[234].y), (marks[454].x, marks[454].y), nose)
    return people


def main(scene_file: str, out: str, models: str) -> None:
    import cv2  # noqa: PLC0415
    scene, dump = json.loads(Path(scene_file).read_text()), json.loads((Path(out) / "dump.json").read_text())
    aspect = scene["resolution"][0] / scene["resolution"][1]
    readers = landmarkers(Path(models))
    dumped, shots = {s["id"]: s for s in dump["shots"]}, []
    for shot in scene["shots"]:
        if not shot.get("picture"):
            continue
        middle = dumped[shot["id"]].get("middle") or {}
        frame = cv2.imread(str(Path(out) / middle["render"])) if middle.get("render") else None
        wanted = []
        for who, row in (middle.get("people") or {}).items():
            at = {k: v[:2] for k, v in row["joints"].items() if v[2] > 0}
            if "nose" not in at or not (0 <= at["nose"][0] <= 1 and 0 <= at["nose"][1] <= 1):
                continue
            seen = row["look"][2] > 0.35      # the face is turned to the camera far enough to be read
            light = side_light(frame[..., ::-1], at["ear_l"], at["ear_r"], at["nose"]) if frame is not None and seen \
                and {"ear_l", "ear_r"} <= set(at) else None
            wanted.append((who, {"at": at, "look": row["look"] if seen else None, "light": light}))
        mine = read_picture(str(Path(out) / middle["render"]), readers) if frame is not None else []
        own = paired([w["at"]["nose"] for _, w in wanted], [p["at"]["nose"] for p in mine])
        wanted = [(who, as_read(w, mine, k)) for (who, w), k in zip(wanted, own)]
        found = read_picture(shot["picture"], readers)
        order = paired([w["at"]["nose"] for _, w in wanted], [p["at"]["nose"] for p in found])
        rows = [{"who": who, **(verdict(want, found[k], aspect) if k is not None else {"off": ["not found in the picture"]})}
                for (who, want), k in zip(wanted, order)]
        shots.append({"id": shot["id"], "frame": middle.get("f"), "people": rows, "in_picture": len(found),
                      "in_scene": len(wanted), "matches": len(found) == len(wanted) and not any(r["off"] for r in rows)})
    (Path(out) / "match.json").write_text(json.dumps({"schema": SCHEMA, "limits": LIMITS, "shots": shots}, indent=1) + "\n")


if __name__ == "__main__":
    code = 0
    try:
        main(*sys.argv[1:4])
    except Exception:  # noqa: BLE001 - said in the log; the render goes on without the comparison
        traceback.print_exc()
        code = 1
    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(code)      # the landmarkers' own end would wait 20 s each
