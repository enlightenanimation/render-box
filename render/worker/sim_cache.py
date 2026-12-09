"""The caches a simulation writes for previs and matte to load: point caches, their rest meshes and keyed tracks.

Three forms, each one file, each readable by Blender without an add-on:

- ``.pc2`` (Blender's Mesh Cache modifier, "PC2"): every sampled frame's vertex positions, float32, after the header
  ``POINTCACHE2\\0``, version 1, the vertex count, the start frame, the frame step and the frame count.
- ``.obj``: the rest mesh the cache moves: vertices, then triangles (``f``) or polylines (``l``), one based. Its vertex
  order is the cache's.
- ``tracks.json`` (``render.tracks.v1``): ``{schema, fps, frames, up, tracks: {id: {pos: [[x, y, z]...], quat?:
  [[w, x, y, z]...], yaw?: [...], group?, variant?}}}``, one key a sample for every track. A crowd's agents, a
  simulation's free bodies and a fit's target all use it, so ``measure.trajectory`` reads any of them.

``cloth`` (``physics.run`` and ``physics.batch`` on a flex model), ``hair.batch`` and ``crowd.run`` write these for
the row their ``export_row`` names. NumPy only.
"""
from __future__ import annotations

import json
import struct
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

TRACKS_SCHEMA = "render.tracks.v1"
PC2_MAGIC = b"POINTCACHE2\0"
#: The most tracks one ``tracks.json`` holds and the most samples a track.
TRACKS_MAX = 20_000
SAMPLES_MAX = 20_000


def write_pc2(path: Path, frames: np.ndarray, *, start: float = 0.0, step: float = 1.0) -> int:
    """``frames`` is [frame, vertex, 3]; returns the bytes written."""
    frames = np.ascontiguousarray(frames, dtype="<f4")
    if frames.ndim != 3 or frames.shape[2] != 3:
        raise ValueError(f"a point cache is [frame, vertex, 3], not {frames.shape}")
    head = PC2_MAGIC + struct.pack("<iiffi", 1, frames.shape[1], float(start), float(step), frames.shape[0])
    path.write_bytes(head + frames.tobytes())
    return len(head) + frames.nbytes


def read_pc2(path: Path) -> np.ndarray:
    raw = path.read_bytes()
    if raw[:12] != PC2_MAGIC:
        raise ValueError(f"{path} is not a PC2 point cache")
    _version, points, _start, _step, count = struct.unpack("<iiffi", raw[12:32])
    return np.frombuffer(raw[32:], dtype="<f4").reshape(count, points, 3)


def write_obj(path: Path, verts: np.ndarray, *, faces: Sequence[Sequence[int]] = (), lines: Sequence[Sequence[int]] = (),
              name: str = "sim") -> None:
    """The rest mesh: zero-based ``faces`` (triangles) and ``lines`` (polylines) written one based."""
    out = [f"o {name}"]
    out += [f"v {x:.6f} {y:.6f} {z:.6f}" for x, y, z in np.asarray(verts, dtype=np.float64)]
    out += ["f " + " ".join(str(int(v) + 1) for v in face) for face in faces]
    out += ["l " + " ".join(str(int(v) + 1) for v in line) for line in lines]
    path.write_text("\n".join(out) + "\n")


def _r(values: np.ndarray, places: int = 5) -> list:
    return np.round(np.asarray(values, dtype=np.float64), places).tolist()


def tracks_doc(fps: float, tracks: Mapping[str, Mapping[str, Any]], *, up: str = "z") -> dict[str, Any]:
    """``render.tracks.v1``: each track's arrays rounded to 5 places (10 micrometres), the same sample count for all."""
    if len(tracks) > TRACKS_MAX:
        raise ValueError(f"{len(tracks)} tracks: at most {TRACKS_MAX}")
    frames = None
    rows: dict[str, dict[str, Any]] = {}
    for key, track in tracks.items():
        row: dict[str, Any] = {}
        for field in ("pos", "quat", "yaw"):
            if field in track:
                values = np.asarray(track[field], dtype=np.float64)
                count = values.shape[0]
                if frames is None:
                    frames = count
                if count != frames or count > SAMPLES_MAX:
                    raise ValueError(f"track {key}: {count} samples where the others have {frames}")
                row[field] = _r(values, 6 if field == "quat" else 5)
        row.update({k: track[k] for k in ("group", "variant", "radius") if k in track})
        rows[str(key)] = row
    return {"schema": TRACKS_SCHEMA, "fps": float(fps), "frames": int(frames or 0), "up": up, "tracks": rows}


def write_tracks(path: Path, doc: Mapping[str, Any]) -> None:
    path.write_text(json.dumps(doc, sort_keys=True, separators=(",", ":")))


def read_tracks(path: Path) -> dict[str, Any]:
    """A ``render.tracks.v1`` file, checked: one sample count, each ``pos`` [frames, 3]."""
    doc = json.loads(Path(path).read_text())
    if not isinstance(doc, dict) or doc.get("schema") != TRACKS_SCHEMA or not isinstance(doc.get("tracks"), dict):
        raise ValueError(f"{Path(path).name} is not a {TRACKS_SCHEMA} file")
    fps = doc.get("fps")
    if not isinstance(fps, (int, float)) or isinstance(fps, bool) or not 0 < fps <= 10_000:
        raise ValueError(f"{Path(path).name}: fps is a number above 0")
    frames = None
    for key, track in doc["tracks"].items():
        pos = np.asarray(track.get("pos"), dtype=np.float64) if isinstance(track, dict) else np.zeros(0)
        if pos.ndim != 2 or pos.shape[1] not in (2, 3) or not np.isfinite(pos).all():
            raise ValueError(f"{Path(path).name}: track {key}'s pos is [[x, y, z]...] of finite numbers")
        frames = pos.shape[0] if frames is None else frames
        if pos.shape[0] != frames:
            raise ValueError(f"{Path(path).name}: track {key} has {pos.shape[0]} samples where the others have {frames}")
    return doc


def positions(doc: Mapping[str, Any], ids: Sequence[str]) -> np.ndarray:
    """[sample, track, 3] for ``ids`` (a 2D track gets z 0)."""
    out = []
    for key in ids:
        pos = np.asarray(doc["tracks"][key]["pos"], dtype=np.float64)
        out.append(pos if pos.shape[1] == 3 else np.c_[pos, np.zeros(len(pos))])
    return np.stack(out, axis=1)
