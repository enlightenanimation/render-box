"""``puppet.render``: a 2D cut-out puppet (rigged picture layers) driven by the same files as the 3D figures.

A rig (``render.puppet_rig.v1``) is a tree of parts, each an image with a pivot, placed in its parent's picture, drawn in
``z`` order:

    {"schema": "render.puppet_rig.v1", "size": [w, h], "fps": 24, "background": "#rrggbb" or "bg.png",
     "px_per_m": 400, "ground_y": 680,
     "parts": [{"id", "image", "pivot": [x, y], "at": [x, y], "parent"?, "z"?, "rot"?, "scale"?,
                "sprites"?: {name: image}, "joint"?, "toward"?, "aim"?: [x, y], "contact"?: [x, y],
                "limits"?: [low, high], "bend"?: {"to", "from": [x, y], "until": [x, y], "cells"?: 12}}],
     "mouth"?: {"part", "channel"?: "jawOpen", "sprites": [[name, from_value], ...]},
     "blink"?: {"part", "sprite", "channels"?: ["eyeBlinkLeft", "eyeBlinkRight"], "above"?: 0.5},
     "follow"?: "Hips"}

``pivot`` is in the part's own picture, ``at`` where that pivot sits in the parent's picture (on the canvas for a root
part), ``rot`` degrees clockwise on screen, ``sprites`` other pictures the part can swap to (the same size, so the
pivot holds). ``bend`` skins a part across a joint, as a mesh deform: its picture is cut into a strip of ``cells``
quads (2 to 64, default 12) from ``from`` to ``until`` (points in its own picture), and each vertex follows the part
named ``to`` (a child of this one) by its share of the way from ``from`` to ``until`` (smoothed; before ``from`` the
part alone, past ``until`` the child alone), from the rest pose: an elbow or a tail then bends instead of hinging.
Draw the child's picture inside the bent part's tip, or give it no picture of its own, and a whole sleeve or a whole
tail bends as one picture. A view swap (front, three-quarter, side) is a ``sprite`` key per part. Three drivers move it, each optional, all on the rig's frame clock:

- ``curves``: ``.curves.jsonl`` rows ``{part, ch, f, v}`` with ``ch`` one of ``rot`` (degrees, added to the rest),
  ``x``, ``y`` (pixels added to ``at``), ``scale`` (multiplying) or ``sprite`` (a sprite name, held until the next key);
  numbers are linear between keys and held past the ends.
- ``motion``: a ``render.motion.v1`` file (``video.pose_track``'s, ``motion.match``'s or ``motion.retarget``'s
  ``motion.json``) or a BVH clip, seen from the front (``view: front``, the figure's left on screen right) or the side
  (``view: side``). A part naming ``joint`` and ``toward`` turns so its own line (pivot to ``aim``) lies along the
  line between those joints on screen, as a 3D bone retargets by direction; with ``follow``, the root part travels as
  that joint does, ``px_per_m`` pixels a metre. The motion is read at the rig's frame times.
- ``face``: a ``render.face_curves.v1`` file (``face.from_audio``'s from a voice, or ``video.pose_track``'s from a
  filmed face): the mouth part shows the last sprite whose ``from_value`` the channel (``jawOpen``) reaches, the blink
  part its sprite while the eyes' channels are above ``above``. ``face_start`` is the rig frame the face's frame 0 is on.

Every frame is drawn with Pillow (bicubic, premultiplied over the background) and piped to FFmpeg; the call's
``audio`` is muxed in. ``out/motion.json`` (``render.motion.v1``, metres from ``px_per_m``, height above ``ground_y``)
holds every part's pivot each frame, each ``contact`` point as ``<part>.contact`` (the feet ``measure.motion`` reads),
and each part's screen angle as a curve with its ``limits``. ``out/report.json`` says what drove each part, the mouth's
sprite each frame and a SHA-256 of the first, middle and last frames' pixels (the same rig and drivers always draw the
same pixels).
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import subprocess
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = Path("out")
LOCAL = ("-protocol_whitelist", "file,pipe")
RIG_SCHEMA = "render.puppet_rig.v1"
FACE_SCHEMA = "render.face_curves.v1"
MOTION_SCHEMA = "render.motion.v1"
PARAMS = {"rig", "curves", "motion", "face", "audio", "frames", "view", "face_start", "name"}
CHANNELS = ("rot", "x", "y", "scale", "sprite")
MOST_PARTS, MOST_SIDE, MOST_FRAMES, MOST_ROWS = 64, 3840, 7200, 2_000_000
PART_KEYS = {"id", "image", "pivot", "at", "parent", "z", "rot", "scale", "sprites", "joint", "toward", "aim",
             "contact", "limits", "bend"}
RIG_KEYS = {"schema", "size", "fps", "background", "px_per_m", "ground_y", "parts", "mouth", "blink", "follow"}
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")


class PuppetFailure(Exception):
    """The call cannot be drawn as asked."""


def _core():
    """``motion_core.py`` beside this file, loaded by path (tool_run runs Python with ``-I``)."""
    if "motion_core" not in sys.modules:
        import importlib.util  # noqa: PLC0415

        spec = importlib.util.spec_from_file_location("motion_core", HERE / "motion_core.py")
        module = importlib.util.module_from_spec(spec)
        sys.modules["motion_core"] = module
        spec.loader.exec_module(module)
    return sys.modules["motion_core"]


# -- the rig ---------------------------------------------------------------------------------------------------------------

def _pair(value: Any, what: str) -> tuple[float, float]:
    if (not isinstance(value, (list, tuple)) or len(value) != 2
            or not all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) for v in value)):
        raise PuppetFailure(f"{what} is [x, y] in pixels")
    return float(value[0]), float(value[1])


def check_rig(rig: Any, files: set[str]) -> dict[str, Any]:
    """The rig, checked: every key known, every picture one of the call's files, parents before children."""
    if not isinstance(rig, dict) or rig.get("schema") != RIG_SCHEMA:
        raise PuppetFailure(f"rig is a {RIG_SCHEMA} JSON object")
    if unknown := sorted(set(rig) - RIG_KEYS):
        raise PuppetFailure(f"the rig has no key {unknown[0]}")
    w, h = _pair(rig.get("size"), "size")
    if not (16 <= w <= MOST_SIDE and 16 <= h <= MOST_SIDE) or w % 2 or h % 2:
        raise PuppetFailure(f"size is two even whole numbers from 16 to {MOST_SIDE}")
    fps = rig.get("fps", 24)
    if not isinstance(fps, (int, float)) or isinstance(fps, bool) or not 1 <= fps <= 60:
        raise PuppetFailure("fps is 1 to 60")
    bg = rig.get("background", "#ffffff")
    if not (isinstance(bg, str) and (HEX.match(bg) or bg in files)):
        raise PuppetFailure("background is #rrggbb or one of the call's pictures")
    parts = rig.get("parts")
    if not isinstance(parts, list) or not 1 <= len(parts) <= MOST_PARTS:
        raise PuppetFailure(f"parts lists 1 to {MOST_PARTS} parts")
    seen: dict[str, dict[str, Any]] = {}
    for part in parts:
        if not isinstance(part, dict) or not isinstance(part.get("id"), str) or not part["id"]:
            raise PuppetFailure("every part is an object with an id")
        pid = part["id"]
        if unknown := sorted(set(part) - PART_KEYS):
            raise PuppetFailure(f"part {pid} has no key {unknown[0]}")
        if pid in seen:
            raise PuppetFailure(f"two parts are called {pid}")
        if part.get("parent") is not None and part["parent"] not in seen:
            raise PuppetFailure(f"part {pid}'s parent comes before it in parts")
        sprites = part.get("sprites") or {}
        if not isinstance(sprites, dict) or not all(isinstance(k, str) for k in sprites):
            raise PuppetFailure(f"part {pid}'s sprites are {{name: picture}}")
        for picture in [part.get("image"), *sprites.values()]:
            if picture not in files:
                raise PuppetFailure(f"part {pid}'s picture {str(picture)[:80]} is not one of the call's inputs")
        _pair(part.get("pivot"), f"part {pid}'s pivot")
        _pair(part.get("at"), f"part {pid}'s at")
        for key in ("aim", "contact"):
            if key in part:
                _pair(part[key], f"part {pid}'s {key}")
        if ("joint" in part) != ("toward" in part) or ("joint" in part and "aim" not in part):
            raise PuppetFailure(f"part {pid} names joint, toward and aim together")
        if "limits" in part:
            low, high = _pair(part["limits"], f"part {pid}'s limits")
            if low >= high:
                raise PuppetFailure(f"part {pid}'s limits are [low, high] degrees")
        if "bend" in part:
            bend = part["bend"]
            if not isinstance(bend, dict) or sorted(set(bend) - {"to", "from", "until", "cells"}) \
                    or not isinstance(bend.get("to"), str):
                raise PuppetFailure(f"part {pid}'s bend is {{to, from, until, cells?}}")
            a, b = _pair(bend.get("from"), f"part {pid}'s bend from"), _pair(bend.get("until"), f"part {pid}'s bend until")
            if a == b:
                raise PuppetFailure(f"part {pid}'s bend runs from one point to another")
            cells = bend.get("cells", 12)
            if not isinstance(cells, int) or isinstance(cells, bool) or not 2 <= cells <= 64:
                raise PuppetFailure(f"part {pid}'s bend cells is a whole number from 2 to 64")
        seen[pid] = part
    for pid, part in seen.items():
        if "bend" in part and (seen.get(part["bend"]["to"]) or {}).get("parent") != pid:
            raise PuppetFailure(f"part {pid} bends toward one of its own child parts, and {part['bend']['to'][:64]} is not one")
    for key in ("mouth", "blink"):
        if key in rig:
            drive = rig[key]
            if not isinstance(drive, dict) or drive.get("part") not in seen:
                raise PuppetFailure(f"{key} names one of the parts")
            names = set(seen[drive["part"]].get("sprites") or {})
            wanted = [s[0] for s in drive.get("sprites", [])] if key == "mouth" else [drive.get("sprite")]
            if key == "mouth" and (not isinstance(drive.get("sprites"), list) or not drive["sprites"]
                                   or not all(isinstance(s, list) and len(s) == 2 for s in drive["sprites"])):
                raise PuppetFailure("mouth.sprites is [[sprite, from_value], ...]")
            if missing := [s for s in wanted if s not in names and s != "image"]:
                raise PuppetFailure(f"{key} shows sprite {missing[0]}, which part {drive['part']} does not have")
    return {**rig, "size": [int(w), int(h)], "fps": float(fps), "background": bg}


# -- the drivers -----------------------------------------------------------------------------------------------------------

def read_curves(rows: Sequence[Mapping[str, Any]], parts: set[str]) -> dict[tuple[str, str], list[tuple[int, Any]]]:
    """Curves rows by part and channel, keys sorted by frame."""
    keys: dict[tuple[str, str], dict[int, Any]] = {}
    for row in rows:
        if not isinstance(row, dict) or row.get("part") not in parts or row.get("ch") not in CHANNELS:
            raise PuppetFailure(f"a curves row is {{part, ch, f, v}} with ch one of {', '.join(CHANNELS)} and a "
                                "part of the rig")
        f, v = row.get("f"), row.get("v")
        if not isinstance(f, int) or isinstance(f, bool) or not 0 <= f <= MOST_FRAMES:
            raise PuppetFailure(f"a curves row's f is a frame from 0 to {MOST_FRAMES}")
        if (row["ch"] == "sprite") != isinstance(v, str) or (isinstance(v, (int, float)) and not math.isfinite(v)):
            raise PuppetFailure("a sprite row's v is a sprite name and every other row's a number")
        keys.setdefault((row["part"], row["ch"]), {})[f] = v
    return {k: sorted(v.items()) for k, v in keys.items()}


def sample(keys: Sequence[tuple[int, Any]], f: int) -> Any:
    """A channel at frame ``f``: linear between numeric keys, a sprite held from its key; held past both ends."""
    if f <= keys[0][0]:
        return keys[0][1]
    for (f0, v0), (f1, v1) in zip(keys, keys[1:]):
        if f0 <= f < f1:
            if isinstance(v0, str):
                return v0
            return v0 + (v1 - v0) * (f - f0) / (f1 - f0)
    return keys[-1][1]


def read_motion(text: str, kind: str) -> tuple[list[str], np.ndarray, float]:
    """Joint names, positions (F x J x 3, Z up, metres) and frame rate from a ``render.motion.v1`` file or a BVH."""
    mc = _core()
    if kind == ".bvh":
        try:
            m = mc.bvh_motion(text)
        except mc.MotionError as error:
            raise PuppetFailure(f"motion: {error}") from None
        return list(m.names), m.pos, m.fps
    doc = json.loads(text)
    if not isinstance(doc, dict) or doc.get("schema", MOTION_SCHEMA) != MOTION_SCHEMA or not doc.get("joints"):
        raise PuppetFailure(f"motion is a {MOTION_SCHEMA} file with joints, or a .bvh")
    names = list(doc["joints"])
    pos = np.asarray([doc["joints"][n] for n in names], float).transpose(1, 0, 2)
    if doc.get("up", "z") == "y":
        pos = pos @ mc.Y_UP_TO_Z_UP.T
    fps = float(doc.get("fps") or 0)
    if fps <= 0 or pos.ndim != 3 or pos.shape[2] != 3:
        raise PuppetFailure("motion has an fps and [x, y, z] per joint per frame")
    return names, pos, fps


def screen(points: np.ndarray, view: str) -> np.ndarray:
    """Z-up points (.. x 3) on screen (.. x 2: right, down), metres: the front sees the figure's left (+X) on the right,
    the side sees its front (-Y) on the right."""
    across = points[..., 0] if view == "front" else -points[..., 1]
    return np.stack([across, -points[..., 2]], axis=-1)


def at_times(values: np.ndarray, fps: float, frames: int, rig_fps: float) -> np.ndarray:
    """``values`` (F x ...) at the rig's frame times, linear between samples and held past the end."""
    t = np.arange(frames) / rig_fps * fps
    i = np.clip(np.floor(t).astype(int), 0, len(values) - 1)
    j = np.clip(i + 1, 0, len(values) - 1)
    w = np.clip(t - i, 0, 1).reshape((-1,) + (1,) * (values.ndim - 1))
    return values[i] * (1 - w) + values[j] * w


# -- drawing -----------------------------------------------------------------------------------------------------------------

def affine(tx: float, ty: float, deg: float, s: float) -> np.ndarray:
    a, c = math.radians(deg), s
    return np.array([[c * math.cos(a), -c * math.sin(a), tx], [c * math.sin(a), c * math.cos(a), ty], [0, 0, 1]])


def pose_frames(rig: Mapping[str, Any], frames: int, curves: Mapping[tuple[str, str], list], motion: Any,
                view: str) -> tuple[list[dict[str, np.ndarray]], dict[str, list[str]], dict[str, list[float]]]:
    """Each frame's world matrix per part (pixels: the part's own picture to the canvas), the sprite each part shows,
    and each part's screen angle in degrees."""
    parts = rig["parts"]
    ppm = float(rig.get("px_per_m", 400))
    names, pos = (None, None) if motion is None else motion
    flat = None if motion is None else screen(pos, view)          # F x J x 2 metres
    follow = rig.get("follow")
    if follow is not None and (names is None or follow not in names):
        raise PuppetFailure(f"follow names a joint of the motion, and {str(follow)[:64]} is not one")
    worlds, sprites, angles = [], {p["id"]: [] for p in parts}, {p["id"]: [] for p in parts}
    for f in range(frames):
        world: dict[str, np.ndarray] = {}
        turn: dict[str, float] = {}
        for p in parts:
            pid = p["id"]
            get = lambda ch, default: sample(curves[(pid, ch)], f) if (pid, ch) in curves else default  # noqa: E731
            ax, ay = _pair(p["at"], "at")
            ax, ay = ax + get("x", 0.0), ay + get("y", 0.0)
            if p.get("parent") is None and follow is not None:
                k = names.index(follow)
                ax += (flat[f, k, 0] - flat[0, k, 0]) * ppm
                ay += (flat[f, k, 1] - flat[0, k, 1]) * ppm
            deg = float(p.get("rot", 0.0)) + get("rot", 0.0)
            parent_turn = turn.get(p.get("parent"), 0.0)
            if "joint" in p and names is not None:
                if p["joint"] not in names or p["toward"] not in names:
                    raise PuppetFailure(f"part {pid}'s joint and toward are joints of the motion")
                line = flat[f, names.index(p["toward"])] - flat[f, names.index(p["joint"])]
                px, py = _pair(p["pivot"], "pivot")
                qx, qy = _pair(p["aim"], "aim")
                want = math.degrees(math.atan2(line[1], line[0]))
                own = math.degrees(math.atan2(qy - py, qx - px))
                deg = want - own - parent_turn + get("rot", 0.0)
            turn[pid] = parent_turn + deg
            scale = float(p.get("scale", 1.0)) * get("scale", 1.0)
            px, py = _pair(p["pivot"], "pivot")
            local = affine(ax, ay, deg, scale) @ affine(-px, -py, 0.0, 1.0)
            world[pid] = local if p.get("parent") is None else world[p["parent"]] @ local
            sprites[pid].append(get("sprite", "image"))
            angles[pid].append(round(turn[pid], 4))
        worlds.append(world)
    return worlds, sprites, angles


def face_sprites(rig: Mapping[str, Any], face: Mapping[str, Any] | None, frames: int, start: int,
                 sprites: dict[str, list[str]]) -> None:
    """The mouth and blink sprites from the face's curves, in place over ``sprites`` (the face wins where it covers)."""
    if face is None:
        return
    if not isinstance(face, dict) or face.get("schema") != FACE_SCHEMA or not isinstance(face.get("skin"), dict):
        raise PuppetFailure(f"face is a {FACE_SCHEMA} file (face.from_audio's or video.pose_track's face.json)")
    rate, skin = float(face.get("fps") or 0), face["skin"]
    if rate <= 0:
        raise PuppetFailure("face has no fps")

    def channel(name: str) -> np.ndarray | None:
        values = skin.get(name)
        return None if not values else np.asarray(values, float)

    def at(values: np.ndarray, f: int) -> float | None:
        t = (f - start) / rig_fps * rate
        if t < 0 or t > len(values) - 1:
            return None
        i = min(int(t), len(values) - 1)
        w = t - i
        return float(values[i] * (1 - w) + (values[min(i + 1, len(values) - 1)] * w))

    rig_fps = rig["fps"]
    mouth, blink = rig.get("mouth"), rig.get("blink")
    if mouth:
        values = channel(mouth.get("channel", "jawOpen"))
        if values is None:
            raise PuppetFailure(f"face has no channel {mouth.get('channel', 'jawOpen')}")
        steps = sorted(((float(v), s) for s, v in mouth["sprites"]), key=lambda x: x[0])
        for f in range(frames):
            v = at(values, f)
            if v is not None:
                shown = [s for low, s in steps if v >= low]
                sprites[mouth["part"]][f] = shown[-1] if shown else steps[0][1]
    if blink:
        chans = [channel(c) for c in blink.get("channels", ["eyeBlinkLeft", "eyeBlinkRight"])]
        chans = [c for c in chans if c is not None]
        for f in range(frames):
            got = [v for c in chans if (v := at(c, f)) is not None]
            if got and max(got) > float(blink.get("above", 0.5)):
                sprites[blink["part"]][f] = blink["sprite"]


def bend_strip(part: Mapping[str, Any], width: int, height: int) -> tuple[np.ndarray, np.ndarray, list[tuple[int, int, int]]]:
    """A bent part's mesh in its own picture: vertices (N x 2), each vertex's share of the child (0 to 1) and the
    triangles. The strip runs along ``from`` to ``until``, its ends at the picture's edges, its sides at the picture's
    far corners from that line, so the whole picture is covered."""
    bend = part["bend"]
    a, b = np.array(bend["from"], float), np.array(bend["until"], float)
    axis = (b - a) / np.linalg.norm(b - a)
    side = np.array([-axis[1], axis[0]])
    corners = np.array([[0, 0], [width, 0], [width, height], [0, height]], float) - a
    along, across = corners @ axis, corners @ side
    cells = int(bend.get("cells", 12))
    length = float(np.linalg.norm(b - a))
    stops = np.unique(np.concatenate([[along.min() - 1], np.linspace(0, length, cells + 1), [along.max() + 1]]))
    lo, hi = across.min() - 1, across.max() + 1
    verts, share, tris = [], [], []
    for t in stops:
        for c in (lo, hi):
            verts.append(a + axis * t + side * c)
        u = min(max(t / length, 0.0), 1.0)
        share += [u * u * (3 - 2 * u)] * 2
    for i in range(len(stops) - 1):
        k = 2 * i
        tris += [(k, k + 1, k + 3), (k, k + 3, k + 2)]
    return np.array(verts), np.array(share), tris


def _triangle(canvas: Any, src: Any, dst: np.ndarray, own: np.ndarray, size: tuple[int, int]) -> None:
    """One textured triangle: ``own`` (3 x 2, the picture) drawn at ``dst`` (3 x 2, the canvas), alpha over."""
    from PIL import Image, ImageDraw  # noqa: PLC0415

    w, h = size
    x0, y0 = max(0, int(math.floor(dst[:, 0].min())) - 1), max(0, int(math.floor(dst[:, 1].min())) - 1)
    x1, y1 = min(w, int(math.ceil(dst[:, 0].max())) + 1), min(h, int(math.ceil(dst[:, 1].max())) + 1)
    if x1 <= x0 or y1 <= y0:
        return
    m = np.vstack([dst.T, np.ones(3)])
    if abs(np.linalg.det(m)) < 1e-9:
        return
    back = np.vstack([own.T, np.ones(3)]) @ np.linalg.inv(m) @ np.array([[1, 0, x0], [0, 1, y0], [0, 0, 1]], float)
    piece = src.transform((x1 - x0, y1 - y0), Image.Transform.AFFINE, tuple(back[:2].ravel()),
                          resample=Image.Resampling.BICUBIC)
    mask = Image.new("L", piece.size, 0)
    ImageDraw.Draw(mask).polygon([(float(x - x0), float(y - y0)) for x, y in dst], fill=255, outline=255)
    alpha = np.minimum(np.asarray(piece.getchannel("A"), np.uint16), np.asarray(mask, np.uint16)).astype(np.uint8)
    piece.putalpha(Image.fromarray(alpha))
    canvas.alpha_composite(piece, (x0, y0))


def draw(rig: Mapping[str, Any], pictures: Mapping[str, Any], world: Mapping[str, np.ndarray],
         shown: Mapping[str, str], background: Any, rest: Mapping[str, np.ndarray] | None = None) -> Any:
    """One frame: the background, then each part in ``z`` order (ties in rig order), bicubic, alpha over. A part with
    ``bend`` is drawn as its skinned strip between its own matrix and its child's, both from ``rest``."""
    from PIL import Image  # noqa: PLC0415

    w, h = rig["size"]
    canvas = background.copy()
    order = sorted(enumerate(rig["parts"]), key=lambda kp: (float(kp[1].get("z", 0)), kp[0]))
    for _, p in order:
        name = shown[p["id"]]
        src = pictures[p["image"] if name == "image" else (p.get("sprites") or {})[name]]
        m = world[p["id"]]
        if "bend" in p and rest is not None:
            verts, share, tris = bend_strip(p, src.width, src.height)
            child = p["bend"]["to"]
            to_child = world[child] @ np.linalg.inv(rest[child]) @ rest[p["id"]]
            home = np.vstack([verts.T, np.ones(len(verts))])
            placed = ((m @ home) * (1 - share) + (to_child @ home) * share)[:2].T
            for tri in tris:
                _triangle(canvas, src, placed[list(tri)], verts[list(tri)], (w, h))
            continue
        corners = m @ np.array([[0, src.width, src.width, 0], [0, 0, src.height, src.height], [1, 1, 1, 1]], float)
        x0, y0 = max(0, int(math.floor(corners[0].min()))), max(0, int(math.floor(corners[1].min())))
        x1, y1 = min(w, int(math.ceil(corners[0].max()))), min(h, int(math.ceil(corners[1].max())))
        if x1 <= x0 or y1 <= y0:
            continue
        shift = np.linalg.inv(m) @ np.array([[1, 0, x0], [0, 1, y0], [0, 0, 1]], float)
        piece = src.transform((x1 - x0, y1 - y0), Image.Transform.AFFINE, tuple(shift[:2].ravel()),
                              resample=Image.Resampling.BICUBIC)
        canvas.alpha_composite(piece, (x0, y0))
    return canvas


def motion_doc(rig: Mapping[str, Any], worlds: Sequence[Mapping[str, np.ndarray]], angles: Mapping[str, list[float]],
               fps: float) -> dict[str, Any]:
    """Every part's pivot (and contact point) each frame as ``render.motion.v1`` in metres: across, 0, height above the
    ground line; the parts' screen angles as curves with their limits."""
    ppm, ground = float(rig.get("px_per_m", 400)), float(rig.get("ground_y", rig["size"][1]))
    joints: dict[str, list] = {}
    for p in rig["parts"]:
        named = [(p["id"], _pair(p["pivot"], "pivot"))]
        if "contact" in p:
            named.append((f"{p['id']}.contact", _pair(p["contact"], "contact")))
        for name, (x, y) in named:
            joints[name] = [[round(float(q[0]) / ppm, 5), 0.0, round((ground - float(q[1])) / ppm, 5)]
                            for q in (wd[p["id"]] @ np.array([x, y, 1.0]) for wd in worlds)]
    limited = {p["id"]: p["limits"] for p in rig["parts"] if "limits" in p}
    return {"schema": MOTION_SCHEMA, "fps": fps, "up": "z", "ground": 0.0, "joints": joints,
            "feet": [f"{p['id']}.contact" for p in rig["parts"] if "contact" in p],
            "curves": {f"{k}.rot": angles[k] for k in limited}, "limits": {f"{k}.rot": list(v) for k, v in limited.items()}}


# -- the call ------------------------------------------------------------------------------------------------------------------

def _load_json(path: str, what: str) -> Any:
    try:
        return json.loads(Path(path).read_text())
    except (OSError, ValueError) as error:
        raise PuppetFailure(f"{what} is not a JSON file: {error}") from None


def run(spec: Mapping[str, Any]) -> dict[str, Any]:
    """Draw one puppet clip (module docstring); ``spec`` is ``{params, ffmpeg, codec, files}``. Returns the report."""
    from PIL import Image  # noqa: PLC0415

    p = spec["params"]
    if unknown := sorted(set(p) - PARAMS):
        raise PuppetFailure(f"puppet.render takes no param {unknown[0]}")
    files = set(spec["files"])
    rig = check_rig(_load_json(p["rig"], "rig"), files)
    ids = {q["id"] for q in rig["parts"]}
    curves: dict[tuple[str, str], list] = {}
    if p.get("curves"):
        rows = []
        for n, line in enumerate(Path(p["curves"]).read_text().splitlines()):
            if line.strip():
                if n >= MOST_ROWS:
                    raise PuppetFailure(f"curves holds at most {MOST_ROWS} rows")
                try:
                    rows.append(json.loads(line))
                except ValueError:
                    raise PuppetFailure(f"curves line {n + 1} is not JSON") from None
        curves = read_curves(rows, ids)
    motion, motion_frames = None, 0
    fps = rig["fps"]
    if p.get("motion"):
        names, pos, rate = read_motion(Path(p["motion"]).read_text(), Path(p["motion"]).suffix.lower())
        motion_frames = int(math.floor((pos.shape[0] - 1) / rate * fps)) + 1
    face = _load_json(p["face"], "face") if p.get("face") else None
    start = int(p.get("face_start", 0))
    face_frames = 0
    if isinstance(face, dict) and face.get("fps") and isinstance(face.get("skin"), dict) and face["skin"]:
        longest = max(len(v) for v in face["skin"].values() if isinstance(v, list))
        face_frames = start + int(math.floor((longest - 1) / float(face["fps"]) * fps)) + 1
    curve_frames = max((k[-1][0] + 1 for k in curves.values()), default=0)
    frames = int(p.get("frames") or max(motion_frames, face_frames, curve_frames, 1))
    if not 1 <= frames <= MOST_FRAMES:
        raise PuppetFailure(f"a puppet clip is 1 to {MOST_FRAMES} frames")
    if p.get("motion"):
        motion = (names, at_times(pos, rate, frames, fps))
    worlds, sprites, angles = pose_frames(rig, frames, curves, motion, p.get("view", "front"))
    face_sprites(rig, face, frames, start, sprites)
    rest = pose_frames({**rig, "follow": None}, 1, {}, None, p.get("view", "front"))[0][0]
    for pid, shown in sprites.items():
        part = next(q for q in rig["parts"] if q["id"] == pid)
        if bad := sorted({s for s in shown if s != "image"} - set(part.get("sprites") or {})):
            raise PuppetFailure(f"part {pid} is asked to show sprite {bad[0]}, which it does not have")
    pictures = {}
    for q in rig["parts"]:
        for name in [q["image"], *(q.get("sprites") or {}).values()]:
            if name not in pictures:
                pictures[name] = Image.open(name).convert("RGBA")
    w, h = rig["size"]
    bg = rig["background"]
    background = (Image.new("RGBA", (w, h), tuple(int(bg[i:i + 2], 16) for i in (1, 3, 5)) + (255,)) if bg.startswith("#")
                  else Image.open(bg).convert("RGBA").resize((w, h), Image.Resampling.BICUBIC))
    h264 = (spec.get("codec") or "h264") == "h264"
    name = p.get("name", "puppet")
    video = OUT / f"{name}.{'mp4' if h264 else 'webm'}"
    OUT.mkdir(exist_ok=True)
    argv = [spec["ffmpeg"], "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
            "-r", f"{fps:g}", "-i", "-"]
    if p.get("audio"):
        argv += [*LOCAL, "-i", p["audio"], "-map", "0:v", "-map", "1:a:0", "-shortest",
                 "-c:a", "aac" if h264 else "libopus", "-b:a", "192k"]
    argv += [*(("-c:v", "libx264", "-crf", "16", "-preset", "medium") if h264 else
               ("-c:v", "libvpx-vp9", "-crf", "20", "-b:v", "0")), "-pix_fmt", "yuv420p", str(video)]
    proc = subprocess.Popen(argv, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    marks, digests = {0, frames // 2, frames - 1}, {}
    try:
        for f in range(frames):
            shown = {pid: sprites[pid][f] for pid in sprites}
            pixels = draw(rig, pictures, worlds[f], shown, background, rest).convert("RGB").tobytes()
            if f in marks:
                digests[str(f)] = hashlib.sha256(pixels).hexdigest()
            proc.stdin.write(pixels)
    except BrokenPipeError:
        pass
    finally:
        proc.stdin.close()
    err = proc.stderr.read().decode("utf-8", "replace")
    if proc.wait() != 0:
        raise PuppetFailure(f"FFmpeg could not encode the frames: {err.strip()[-240:]}")
    (OUT / "motion.json").write_text(json.dumps(motion_doc(rig, worlds, angles, fps), separators=(",", ":")) + "\n")
    drivers = {q["id"]: [d for d, on in (("curves", any(k[0] == q["id"] for k in curves)),
                                         ("motion", "joint" in q and motion is not None),
                                         ("follow", q.get("parent") is None and rig.get("follow") is not None
                                          and motion is not None),
                                         ("face", q["id"] in {(rig.get("mouth") or {}).get("part"),
                                                              (rig.get("blink") or {}).get("part")} and face is not None))
                               if on] for q in rig["parts"]}
    mouth = rig.get("mouth")
    report = {"op": "puppet.render", "frames": frames, "fps": fps, "size": [w, h], "video": video.name,
              "parts": len(rig["parts"]), "drivers": drivers, "view": p.get("view", "front"),
              "frame_sha256": digests, "outputs": [video.name, "motion.json", "report.json"],
              **({"mouth_sprites": sprites[mouth["part"]],
                  "mouth_changes": sum(a != b for a, b in zip(sprites[mouth["part"]], sprites[mouth["part"]][1:]))}
                 if mouth else {})}
    (OUT / "report.json").write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
    return report
