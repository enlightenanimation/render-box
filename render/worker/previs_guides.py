"""The guiding videos of a previs shot: its picture, its depth and its people's joints, as a video generator takes them.

``previs_build.py`` calls this inside Blender with the frames it rendered; it needs numpy, which Blender ships, and the
image's FFmpeg. One scale of depth holds over a whole shot (near is bright, far dark, by inverse distance), so that a
thing's brightness does not flicker as the camera moves. The joints are drawn the way OpenPose colours them: a limb an
ellipse in its own hue on black, the face's dots for eyes, ears and nose, and each hand's fingers in a fan of hues.
"""
from __future__ import annotations

import colorsys
import math
import subprocess
from typing import Any, Mapping, Sequence

import numpy as np

#: A pixel at or past this distance holds no surface (Cycles writes 1e10).
NOTHING_M = 1e9
#: The limbs in OpenPose's order; limb and joint k take hue k of eighteen.
JOINTS = ("nose", "neck", "shoulder_r", "elbow_r", "wrist_r", "shoulder_l", "elbow_l", "wrist_l", "hip_r", "knee_r",
          "ankle_r", "hip_l", "knee_l", "ankle_l", "eye_r", "eye_l", "ear_r", "ear_l")
LIMBS = (("neck", "shoulder_r"), ("neck", "shoulder_l"), ("shoulder_r", "elbow_r"), ("elbow_r", "wrist_r"),
         ("shoulder_l", "elbow_l"), ("elbow_l", "wrist_l"), ("neck", "hip_r"), ("hip_r", "knee_r"), ("knee_r", "ankle_r"),
         ("neck", "hip_l"), ("hip_l", "knee_l"), ("knee_l", "ankle_l"), ("neck", "nose"), ("nose", "eye_r"),
         ("eye_r", "ear_r"), ("nose", "eye_l"), ("eye_l", "ear_l"))
COLORS = ((255, 0, 0), (255, 85, 0), (255, 170, 0), (255, 255, 0), (170, 255, 0), (85, 255, 0), (0, 255, 0), (0, 255, 85),
          (0, 255, 170), (0, 255, 255), (0, 170, 255), (0, 85, 255), (0, 0, 255), (85, 0, 255), (170, 0, 255), (255, 0, 255),
          (255, 0, 170), (255, 0, 85))
FINGERS = ("thumb", "index", "middle", "ring", "pinky")


class Video:
    """One H.264 file being written frame by frame."""

    def __init__(self, ffmpeg: str, path: str, size: Sequence[int], fps: int) -> None:
        self.path = path
        self.coder = subprocess.Popen(
            [ffmpeg, "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{size[0]}x{size[1]}",
             "-r", str(fps), "-i", "pipe:0", "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2:out_color_matrix=bt709:out_range=tv,format=yuv420p",
             "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset",
             "veryfast", "-crf", "14", "-movflags", "+faststart", path], stdin=subprocess.PIPE, stderr=subprocess.PIPE)

    def add(self, rgb: Any) -> None:
        self.coder.stdin.write(np.ascontiguousarray(rgb, np.uint8).tobytes())

    def close(self) -> None:
        self.coder.stdin.close()
        said = self.coder.stderr.read().decode(errors="replace")
        if self.coder.wait():
            raise RuntimeError(f"FFmpeg could not write {self.path}: {said[-240:]}")


def depth_range(frames: Sequence[Any]) -> tuple[float, float]:
    """The nearest and the farthest distance a shot's scale runs over: all but the last hundredths of what is seen."""
    near, far = [], []
    for z in frames:
        seen = z[z < NOTHING_M]
        if seen.size:
            a, b = np.percentile(seen[:: max(1, seen.size // 100_000)], (0.3, 99.5))
            near.append(float(a))
            far.append(float(b))
    if not near:
        return 1.0, 2.0
    return max(1e-3, min(near)), max(max(far), min(near) * 1.05)


def depth_picture(z: Any, near: float, far: float) -> Any:
    """A frame's distances as grey, bright near and black where nothing is."""
    grey = (1 / np.clip(z, near, far) - 1 / far) / (1 / near - 1 / far)
    grey = np.where(z >= NOTHING_M, 0, 0.04 + 0.96 * grey)
    return np.repeat((grey * 255 + 0.5).astype(np.uint8)[..., None], 3, 2)


def _bar(image: Any, a, b, half: float, color, strength: float = 1.0) -> None:
    """An ellipse from ``a`` to ``b`` (pixels), ``half`` wide at its middle."""
    h, w = image.shape[:2]
    cx, cy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    long_ = max(half, math.hypot(b[0] - a[0], b[1] - a[1]) / 2)
    x0, x1 = max(0, int(cx - long_ - 1)), min(w, int(cx + long_ + 2))
    y0, y1 = max(0, int(cy - long_ - 1)), min(h, int(cy + long_ + 2))
    if x0 >= x1 or y0 >= y1 or long_ > 8 * max(w, h):
        return
    turn = math.atan2(b[1] - a[1], b[0] - a[0])
    y, x = np.mgrid[y0:y1, x0:x1]
    u, v = (x - cx) * math.cos(turn) + (y - cy) * math.sin(turn), (y - cy) * math.cos(turn) - (x - cx) * math.sin(turn)
    r = np.sqrt((u / long_) ** 2 + (v / half) ** 2)
    a_ = np.clip((1 - r) * half + 0.5, 0, 1)[..., None] * strength
    image[y0:y1, x0:x1] = image[y0:y1, x0:x1] * (1 - a_) + np.asarray(color, np.float32) * a_


def joints_picture(people: Sequence[Mapping[str, Sequence[float]]], size: Sequence[int]) -> Any:
    """Each person's joints, ``name: [u, v, metres]`` of the frame (y down, metres over 0 is before the camera)."""
    w, h = size
    image = np.zeros((h, w, 3), np.float32)
    thick = max(2.0, min(w, h) / 512 * 4)
    for joints in sorted(people, key=lambda j: -max((p[2] for p in j.values()), default=0)):
        at = {n: (p[0] * w, p[1] * h) for n, p in joints.items() if p[2] > 0.05}
        for k, (a, b) in enumerate(LIMBS):
            if a in at and b in at:
                _bar(image, at[a], at[b], thick, COLORS[k], 0.6)
        for k, name in enumerate(JOINTS):
            if name in at:
                _bar(image, at[name], at[name], thick, COLORS[k])
        for side in ("l", "r"):
            for i, finger in enumerate(FINGERS):
                chain = [f"wrist_{side}", *(f"{finger}_{j}_{side}" for j in (1, 2, 3, 4))]
                for j, (a, b) in enumerate(zip(chain, chain[1:])):
                    if a in at and b in at:
                        hue = colorsys.hsv_to_rgb((i * 4 + j) / 20, 1, 1)
                        _bar(image, at[a], at[b], max(1.0, thick * 0.3), [255 * c for c in hue])
                        _bar(image, at[b], at[b], max(1.2, thick * 0.45), (0, 0, 255))
    return (image + 0.5).astype(np.uint8)
