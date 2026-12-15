"""``track.ground``: filmed people (``video.people_track``'s ``people.json``) placed on the ground plane in metres, as
``render.tracks.v1`` tracks a crowd, a fit or a scene can use.

    python track_ground.py place <spec json>

``ground`` is a .json of at least four marks seen on the floor: ``{"image_points": [[u, v], ...], "ground_points":
[[x, y], ...]}`` (pixels of ``people.json``'s ``size``; metres on the floor, z up). The floor homography is solved by
the normalised direct linear transform (Hartley and Zisserman), and its reprojection error over the marks is
reported. A person stands where their feet are: the mean of the six foot points scoring at least ``point_min`` (0.3),
else the middle of the box's bottom edge. A frame without the person carries the last place, and a gap longer than
``max_gap_s`` (1 s) ends the track; tracks shorter than ``min_frames`` (5) are dropped. ``smooth`` frames (default
3) average each position.

Outputs: ``out/cache/tracks.json`` (``render.tracks.v1``: ``pos`` [x, y, 0] and ``yaw`` from the walking direction,
one track a person id, all at ``people.json``'s fps), ``out/metrics.json`` (``reprojection_rms_m``, ``tracks``, per
track ``frames``, ``speed_mean`` and ``distance_m``, ``filled_share``) and ``out/report.json``. Use it only on footage
you have the right to use, with the documented consent of the people shown.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Mapping

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import physics as P  # noqa: E402
import sim_cache as SC  # noqa: E402

FEET = (17, 23)


def _normalise(p: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    c = p.mean(axis=0)
    s = np.sqrt(2) / max(float(np.mean(np.linalg.norm(p - c, axis=1))), 1e-12)
    t = np.array([[s, 0, -s * c[0]], [0, s, -s * c[1]], [0, 0, 1]])
    return (np.c_[p, np.ones(len(p))] @ t.T)[:, :2], t


def homography(src: np.ndarray, dst: np.ndarray) -> np.ndarray:
    """The 3x3 ``H`` with ``dst ~ H src`` (normalised DLT)."""
    a, ta = _normalise(src)
    b, tb = _normalise(dst)
    rows = []
    for (x, y), (u, v) in zip(a, b):
        rows.append([-x, -y, -1, 0, 0, 0, u * x, u * y, u])
        rows.append([0, 0, 0, -x, -y, -1, v * x, v * y, v])
    h = np.linalg.svd(np.asarray(rows))[2][-1].reshape(3, 3)
    h = np.linalg.inv(tb) @ h @ ta
    return h / h[2, 2]


def apply(h: np.ndarray, p: np.ndarray) -> np.ndarray:
    q = np.c_[p, np.ones(len(p))] @ h.T
    return q[:, :2] / q[:, 2:3]


def foot(person: Mapping[str, Any], point_min: float) -> list[float]:
    pts = [k for k in person.get("keypoints", [])[FEET[0]:FEET[1]] if len(k) == 3 and k[2] >= point_min]
    if pts:
        return [float(np.mean([k[0] for k in pts])), float(np.mean([k[1] for k in pts]))]
    x0, y0, x1, y1 = person["box"]
    return [(x0 + x1) / 2, max(y0, y1)]


def place(spec: Mapping[str, Any]) -> dict[str, Any]:
    started = time.perf_counter()
    params = spec["params"]
    try:
        people = json.loads(Path(params["people"]).read_text())
        ground = json.loads(Path(params["ground"]).read_text())
    except (OSError, ValueError) as e:
        P.fail(f"people or ground is not JSON: {str(e)[:200]}")
    if not isinstance(people, dict) or not isinstance(people.get("frames"), list) or not people.get("fps"):
        P.fail("people is video.people_track's people.json (render.people_track.v1)")
    img, gnd = ground.get("image_points"), ground.get("ground_points")
    try:
        img_a, gnd_a = np.asarray(img, dtype=np.float64), np.asarray(gnd, dtype=np.float64)
    except (TypeError, ValueError):
        img_a = gnd_a = np.zeros((0, 2))
    if img_a.ndim != 2 or img_a.shape[1:] != (2,) or img_a.shape != gnd_a.shape or len(img_a) < 4:
        P.fail("ground lists at least four image_points [u, v] and as many ground_points [x, y]")
    h = homography(img_a, gnd_a)
    rms = float(np.sqrt(np.mean(np.sum((apply(h, img_a) - gnd_a) ** 2, axis=1))))
    fps = float(people["fps"])
    point_min = float(params.get("point_min", people.get("point_min", 0.3)))
    max_gap = int(round(float(params.get("max_gap_s", 1.0)) * fps))
    min_frames = int(params.get("min_frames", 5))
    smooth = int(params.get("smooth", 3))
    nframe = len(people["frames"])
    seen: dict[Any, dict[int, list[float]]] = {}
    for f, frame in enumerate(people["frames"]):
        for person in frame.get("people", []):
            seen.setdefault(person["id"], {})[f] = foot(person, point_min)
    tracks, info = {}, {}
    for pid, by_frame in sorted(seen.items(), key=lambda kv: str(kv[0])):
        frames = sorted(by_frame)
        pieces, cur = [], [frames[0]]
        for f in frames[1:]:
            if f - cur[-1] > max_gap:
                pieces.append(cur)
                cur = [f]
            else:
                cur.append(f)
        pieces.append(cur)
        for k, piece in enumerate(pieces):
            if piece[-1] - piece[0] + 1 < min_frames:
                continue
            span = range(piece[0], piece[-1] + 1)
            uv, last, filled = [], None, 0
            for f in span:
                if f in by_frame:
                    last = by_frame[f]
                else:
                    filled += 1
                uv.append(last)
            xy = apply(h, np.asarray(uv))
            if smooth > 1:
                kernel = np.ones(smooth) / smooth
                pad = np.pad(xy, ((smooth // 2, smooth - 1 - smooth // 2), (0, 0)), mode="edge")
                xy = np.c_[np.convolve(pad[:, 0], kernel, "valid"), np.convolve(pad[:, 1], kernel, "valid")]
            full = np.full((nframe, 2), np.nan)
            full[piece[0]:piece[-1] + 1] = xy
            full[:piece[0]] = xy[0]
            full[piece[-1] + 1:] = xy[-1]
            step = np.diff(full, axis=0, prepend=full[:1])
            yaw = np.unwrap(np.arctan2(step[:, 1], step[:, 0]))
            name = f"person{pid}" if len(pieces) == 1 else f"person{pid}_{k}"
            tracks[name] = {"pos": np.c_[full, np.zeros(nframe)], "yaw": yaw, "group": "people"}
            dist = float(np.sum(np.linalg.norm(np.diff(xy, axis=0), axis=1)))
            info[name] = {"frames": len(span), "first_frame": piece[0], "distance_m": P._f(dist),
                          "speed_mean": P._f(dist / max((len(span) - 1) / fps, 1e-9)),
                          "filled_share": P._f(filled / len(span))}
    if not tracks:
        P.fail(f"no person stays in view for {min_frames} frames: lower params.min_frames or film longer")
    folder = P.OUT / "cache"
    folder.mkdir(parents=True, exist_ok=True)
    SC.write_tracks(folder / "tracks.json", SC.tracks_doc(fps, tracks))
    metrics = {"reprojection_rms_m": P._f(rms), "tracks": len(tracks), "per_track": info, "frames": nframe}
    (P.OUT / "metrics.json").write_text(json.dumps(metrics, sort_keys=True, indent=1))
    report = {"op": "track.ground", "engine": "numpy normalised DLT homography", "tracks": len(tracks),
              "reprojection_rms_m": metrics["reprojection_rms_m"], "s_call": round(time.perf_counter() - started, 4)}
    (P.OUT / "report.json").write_text(json.dumps(report, sort_keys=True, indent=1))
    return report


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] != "place":
        print("usage: track_ground.py place <spec json>", file=sys.stderr)
        return 2
    spec = json.loads(argv[1])
    return P.run_verb(lambda: place(spec))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
