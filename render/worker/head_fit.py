"""face.head_fit: a 3D face mesh and the head's pose from one picture or a clip, with MediaPipe's Face Landmarker.

The model is MediaPipe's ``face_landmarker.task`` (Apache-2.0, about 3.7 MB, the one ``video.pose_track`` reads), on
CPU. It answers each picture with 478 landmarks in 3D (468 face points of MediaPipe's canonical face mesh and 10 iris
points), the 52 ARKit blendshape scores and a 4x4 facial transformation matrix: the canonical face model (centimetres)
placed in the camera's space. Nothing here is a parametric whole-head model: FLAME and the Basel Face Model, the open
whole-head fits' bases, are licensed for non-commercial use only, so the back of the head and the hair are not fitted.

``run`` writes ``out/head.obj`` (the face mesh of the first picture with a face: vertices in picture pixels, x right, y
up, z toward the camera, scaled like x; the canonical mesh's triangles) and ``out/fit.json`` (``render.head_fit.v1``:
the size, every picture's found flag and transformation matrix, the mesh picture's landmarks and blendshapes). A
source where no face is found writes only ``out/fit.json``, which says so.
"""
from __future__ import annotations

import json
import subprocess
from collections.abc import Iterable, Iterator, Mapping
from pathlib import Path
from typing import Any

import numpy as np

OUT = Path("out")
FACE_MODEL = "face_landmarker.task"
SCHEMA = "render.head_fit.v1"
MAX_SIDE = 1280
IMAGE_SUFFIXES = (".png", ".jpg", ".jpeg", ".webp")


class FitAbsent(Exception):
    """The image lacks the model: the op is not in this image."""


class FitFailure(Exception):
    """The source cannot be read."""


def triangles_from_edges(edges: Iterable[tuple[int, int]]) -> list[tuple[int, int, int]]:
    """The triangles of a mesh given only its edges (MediaPipe's tessellation list): every three vertices that are
    pairwise joined, each once, lowest index first."""
    near: dict[int, set[int]] = {}
    for a, b in edges:
        if a != b:
            near.setdefault(a, set()).add(b)
            near.setdefault(b, set()).add(a)
    found = set()
    for a, others in near.items():
        for b in others:
            if b > a:
                for c in others & near[b]:
                    if c > b:
                        found.add((a, b, c))
    return sorted(found)


def canonical_faces(package: Path) -> list[tuple[int, int, int]] | None:
    """The canonical face model's triangles (0-based) where the installed MediaPipe carries its OBJ, else None."""
    for obj in package.rglob("canonical_face_model.obj"):
        faces = []
        for line in obj.read_text().splitlines():
            if line.startswith("f "):
                faces.append(tuple(int(v.split("/")[0]) - 1 for v in line.split()[1:4]))
        if faces:
            return faces
    return None


def mesh_obj(points: np.ndarray, faces: list[tuple[int, int, int]], width: int, height: int) -> str:
    """The OBJ text: normalized landmarks to picture pixels (x right, y up, z toward the camera, z scaled like x)."""
    lines = ["# face.head_fit: MediaPipe Face Landmarker (Apache-2.0); units are picture pixels"]
    for x, y, z in points:
        lines.append(f"v {x * width:.3f} {(1.0 - y) * height:.3f} {-z * width:.3f}")
    lines += [f"f {a + 1} {b + 1} {c + 1}" for a, b, c in faces if max(a, b, c) < len(points)]
    return "\n".join(lines) + "\n"


def _probe(spec: Mapping[str, Any], path: str) -> tuple[int, int, float]:
    done = subprocess.run([spec["ffprobe"], "-v", "error", "-select_streams", "v:0", "-show_entries",
                           "stream=width,height,avg_frame_rate", "-of", "json", path], capture_output=True, text=True)
    try:
        stream = json.loads(done.stdout)["streams"][0]
        num, _, den = str(stream.get("avg_frame_rate") or "30/1").partition("/")
        rate = float(num) / float(den or 1) if float(den or 1) else 30.0
        return int(stream["width"]), int(stream["height"]), rate or 30.0
    except (KeyError, IndexError, ValueError, ZeroDivisionError):
        raise FitFailure(f"{path} has no video stream ffprobe can read") from None


def _frames(spec: Mapping[str, Any], path: str, width: int, height: int, most: int) -> Iterator[np.ndarray]:
    reader = subprocess.Popen([spec["ffmpeg"], "-nostdin", "-v", "error", "-i", path, "-frames:v", str(most),
                               "-vf", f"scale={width}:{height}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                              stdout=subprocess.PIPE)
    size = width * height * 3
    try:
        while True:
            chunk = reader.stdout.read(size)
            if len(chunk) < size:
                break
            yield np.frombuffer(chunk, np.uint8).reshape(height, width, 3)
    finally:
        reader.stdout.close()
        reader.wait()


def run(spec: Mapping[str, Any]) -> dict[str, Any]:
    """Fit one picture or clip (module docstring); ``spec`` is ``{params, ffmpeg, ffprobe, models}``."""
    import mediapipe as mp  # noqa: PLC0415

    p = spec["params"]
    model = Path(str(spec["models"])) / FACE_MODEL
    if not model.is_file():
        raise FitAbsent(f"this image does not carry the model {model.name}")
    source = str(p.get("image") or p.get("video"))
    width0, height0, rate = _probe(spec, source)
    scale = min(1.0, MAX_SIDE / max(width0, height0))
    width, height = max(2, int(width0 * scale) // 2 * 2), max(2, int(height0 * scale) // 2 * 2)
    most = 1 if p.get("image") else max(1, int(float(p.get("max_seconds") or 10) * rate))
    vision = mp.tasks.vision
    finder = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(model)), running_mode=vision.RunningMode.VIDEO,
        num_faces=1, output_face_blendshapes=True, output_facial_transformation_matrixes=True))
    found, poses, mesh = [], [], None
    for i, picture in enumerate(_frames(spec, source, width, height, most)):
        got = finder.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(picture)),
                                      round(i * 1000 / rate))
        hit = bool(got.face_landmarks)
        found.append(hit)
        poses.append(np.round(np.asarray(got.facial_transformation_matrixes[0]), 5).tolist()
                     if hit and got.facial_transformation_matrixes else None)
        if hit and mesh is None:
            mesh = {"frame": i, "points": np.array([[m.x, m.y, m.z] for m in got.face_landmarks[0]]),
                    "blendshapes": {c.category_name: round(float(c.score), 4)
                                    for c in (got.face_blendshapes[0] if got.face_blendshapes else [])
                                    if c.category_name != "_neutral"}}
    if not found:
        raise FitFailure(f"{source} gave no picture")
    doc: dict[str, Any] = {"schema": SCHEMA, "op": "face.head_fit", "size": [width, height], "fps": round(rate, 4),
                           "frames": len(found), "frames_with_face": int(sum(found)), "found": found,
                           "pose_matrix": poses, "pose_note": "4x4, row-major: MediaPipe's canonical face model "
                           "(centimetres) placed in the camera's space", "outputs": ["fit.json"],
                           "model": {"name": FACE_MODEL, "licence": "Apache-2.0 (MediaPipe's model card)"},
                           "limits": ["the face surface is fitted, not the back of the head or the hair",
                                      "one face, the largest MediaPipe finds"]}
    OUT.mkdir(exist_ok=True)
    if mesh is not None:
        faces = canonical_faces(Path(mp.__file__).parent)
        source_of_faces = "canonical_face_model.obj"
        if faces is None:
            edges = vision.FaceLandmarksConnections.FACE_LANDMARKS_TESSELATION
            faces = triangles_from_edges((c.start, c.end) for c in edges)
            source_of_faces = "the tessellation's edges"
        (OUT / "head.obj").write_text(mesh_obj(mesh["points"], faces, width, height))
        doc.update({"mesh_frame": mesh["frame"], "vertices": len(mesh["points"]), "triangles": len(faces),
                    "triangles_from": source_of_faces, "landmarks": np.round(mesh["points"], 5).tolist(),
                    "blendshapes": mesh["blendshapes"]})
        doc["outputs"].insert(0, "head.obj")
    else:
        doc["no_face"] = "no face was found in any picture"
    (OUT / "fit.json").write_text(json.dumps(doc, separators=(",", ":")) + "\n")
    return doc
