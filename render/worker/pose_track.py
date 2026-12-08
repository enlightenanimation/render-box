"""``video.pose_track``: a filmed body and face read into the files the motion and face ops take.

MediaPipe's Pose Landmarker (full or lite) and Face Landmarker (Apache-2.0 models, already in the image's models
folder; no SMPL, SMPL-X or InsightFace model, all of which are non-commercial) read each frame on the CPU. Each frame's 33
body landmarks in metres become a skeleton with the CMU names ``motion.retarget``'s ``cmu`` map reads (Hips, LowerBack,
Spine, Spine1, Neck, Head, the shoulders, arms, forearms, hands, legs, feet and toes), written as a BVH clip:

- Landmarks are turned Z up with the figure facing -Y (the camera looks along +Y), gaps where nobody was found are
  filled linearly (held at the ends), and every landmark is low-passed (``smooth_hz``, zero phase).
- Each joint's frame is an aim (towards its child) and a side reference (the hip line, the shoulder line, the ears, the
  hand's index-to-pinky line, the foot's heel-to-toe line, or the limb's bend), blended into the body's forward line
  wherever the reference lies along the aim, so a straight arm or leg keeps a steady twist. A joint's world rotation is
  that frame times the same frame read at rest (a T pose built from the clip's median bone lengths): the rotation from
  rest that ``motion.retarget`` reads, whatever the figure's own rest pose.
- The root stands on its lowest foot every frame (jumps are not lifted). With ``travel: image`` it also moves across
  and into the picture: depth from the body's projected size against its size in metres (the camera's horizontal field of
  view ``hfov_deg``), across from the hips' place in the picture at that depth, both low-passed at 1.5 Hz.
- Face Landmarker's 52 ARKit blendshape scores each frame become ``face.json`` in ``face.from_audio``'s schema
  (``render.face_curves.v1``, the ``skin`` curves only), which ``face-derive`` and previs read the same way.

``run`` writes ``out/<name>.bvh``, ``out/motion.json`` (``render.motion.v1`` for ``measure.motion``),
``out/landmarks.json`` (``render.pose_track.v1``: every frame's landmarks as read), ``out/face.json`` and
``out/report.json``. A clip where nobody is found writes only ``out/report.json``, which says so. The arithmetic
(``body_motion``, ``face_doc``) is plain numpy, so the contract tests run it anywhere.
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from collections.abc import Iterator, Mapping
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = Path("out")
LOCAL = ("-protocol_whitelist", "file,pipe")
MAX_SIDE = 960
POSE_MODELS = {"full": "pose_landmarker_full.task", "lite": "pose_landmarker_lite.task"}
FACE_MODEL = "face_landmarker.task"
FACE_SCHEMA = "render.face_curves.v1"
TRACK_SCHEMA = "render.pose_track.v1"
PARAMS = {"video", "track", "model", "name", "fps", "max_seconds", "smooth_hz", "travel", "hfov_deg"}
TRAVEL_HZ = 1.5
#: MediaPipe's world landmarks (x to the picture's right, y down, z away from the camera, the hips' middle at 0) turned Z
#: up, the figure facing the camera along -Y with its left at +X, as Blender's figures face.
MP_TO_Z_UP = np.array([[1.0, 0.0, 0.0], [0.0, 0.0, 1.0], [0.0, -1.0, 0.0]])

NOSE, L_EAR, R_EAR = 0, 7, 8
L_SH, R_SH, L_EL, R_EL, L_WR, R_WR = 11, 12, 13, 14, 15, 16
L_PINKY, R_PINKY, L_INDEX, R_INDEX = 17, 18, 19, 20
L_HIP, R_HIP, L_KNEE, R_KNEE, L_ANK, R_ANK, L_HEEL, R_HEEL, L_TOE, R_TOE = 23, 24, 25, 26, 27, 28, 29, 30, 31, 32
#: The segments whose size in the picture gives the body's distance (``travel: image``).
SIZE_SEGMENTS = ((L_SH, R_SH), (L_HIP, R_HIP), (L_SH, L_HIP), (R_SH, R_HIP), (L_HIP, L_KNEE), (R_HIP, R_KNEE),
                 (L_KNEE, L_ANK), (R_KNEE, R_ANK))

#: The skeleton: name, parent, the joint or end it aims at, its side reference and that reference's fallback.
BONES = (("Hips", None, "LowerBack", "left_hip", "fwd"),
         ("LowerBack", "Hips", "Spine", "left_sh", "fwd"),
         ("Spine", "LowerBack", "Spine1", "left_sh", "fwd"),
         ("Spine1", "Spine", "Neck", "left_sh", "fwd"),
         ("Neck", "Spine1", "Head", "left_sh", "fwd"),
         ("Head", "Neck", "head_end", "head_left", "left_sh"),
         *(bone for s, k in (("Left", "l"), ("Right", "r")) for bone in (
             (f"{s}Shoulder", "Spine1", f"{s}Arm", "up", "fwd"),
             (f"{s}Arm", f"{s}Shoulder", f"{s}ForeArm", f"bend_{k}", "fwd"),
             (f"{s}ForeArm", f"{s}Arm", f"{s}Hand", f"palm_{k}", "fwd"),
             (f"{s}Hand", f"{s}ForeArm", f"hand_end_{k}", f"palm_{k}", "fwd"))),
         *(bone for s, k in (("Left", "l"), ("Right", "r")) for bone in (
             (f"{s}UpLeg", "Hips", f"{s}Leg", f"foot_{k}", "fwd"),
             (f"{s}Leg", f"{s}UpLeg", f"{s}Foot", f"foot_{k}", "fwd"),
             (f"{s}Foot", f"{s}Leg", f"{s}ToeBase", "left_hip", "up"),
             (f"{s}ToeBase", f"{s}Foot", f"toe_end_{k}", "left_hip", "up"))))
ENDS = {"Head": "head_end", "LeftHand": "hand_end_l", "RightHand": "hand_end_r", "LeftToeBase": "toe_end_l",
        "RightToeBase": "toe_end_r"}
FEET = ("LeftToeBase", "RightToeBase")


class TrackFailure(Exception):
    """The call cannot be tracked as asked (a bad input or param)."""


class TrackAbsent(Exception):
    """This image lacks a model the call needs."""


def _core():
    """``motion_core.py`` beside this file, loaded by path (tool_run runs Python with ``-I``)."""
    if "motion_core" not in sys.modules:
        import importlib.util  # noqa: PLC0415

        spec = importlib.util.spec_from_file_location("motion_core", HERE / "motion_core.py")
        module = importlib.util.module_from_spec(spec)
        sys.modules["motion_core"] = module
        spec.loader.exec_module(module)
    return sys.modules["motion_core"]


mc = _core()


# -- the arithmetic -------------------------------------------------------------------------------------------------------

def fill_gaps(x: np.ndarray, found: np.ndarray) -> np.ndarray:
    """``x`` (F x ...) with each frame not ``found`` filled linearly from the found frames around it, held at the ends."""
    idx = np.flatnonzero(found)
    if idx.size == 0:
        raise TrackFailure("nothing was found in any frame")
    flat = np.asarray(x, float).reshape(len(found), -1)
    t = np.arange(len(found))
    out = np.stack([np.interp(t, idx, flat[idx, c]) for c in range(flat.shape[1])], axis=1)
    return out.reshape(np.shape(x))


def _unit(v: np.ndarray) -> np.ndarray:
    n = np.linalg.norm(v, axis=-1, keepdims=True)
    return v / np.where(n > 1e-9, n, 1.0)


def _lerp(a: np.ndarray, b: np.ndarray, t: float) -> np.ndarray:
    return a + t * (b - a)


def points_of(p: np.ndarray) -> tuple[dict[str, np.ndarray], dict[str, np.ndarray]]:
    """The skeleton's joints and ends (F x 3 each) and the side references, from Z-up landmarks (F x 33 x 3)."""
    hips, sh, ear = (p[:, L_HIP] + p[:, R_HIP]) / 2, (p[:, L_SH] + p[:, R_SH]) / 2, (p[:, L_EAR] + p[:, R_EAR]) / 2
    up, left_sh = sh - hips, p[:, L_SH] - p[:, R_SH]
    head_fwd, head_left = p[:, NOSE] - ear, p[:, L_EAR] - p[:, R_EAR]
    head_up = _unit(np.cross(head_fwd, head_left))
    neck_len = np.linalg.norm(ear - sh, axis=-1, keepdims=True)
    head = _lerp(sh, ear, 0.5)
    pts = {"Hips": hips, "LowerBack": _lerp(hips, sh, 0.1), "Spine": _lerp(hips, sh, 0.4),
           "Spine1": _lerp(hips, sh, 0.7), "Neck": sh, "Head": head, "head_end": head + head_up * neck_len}
    refs = {"up": up, "left_sh": left_sh, "left_hip": p[:, L_HIP] - p[:, R_HIP], "fwd": np.cross(left_sh, up),
            "head_left": head_left}
    for s, k, (shoulder, elbow, wrist, index, pinky, hip, knee, ankle, heel, toe) in (
            ("Left", "l", (L_SH, L_EL, L_WR, L_INDEX, L_PINKY, L_HIP, L_KNEE, L_ANK, L_HEEL, L_TOE)),
            ("Right", "r", (R_SH, R_EL, R_WR, R_INDEX, R_PINKY, R_HIP, R_KNEE, R_ANK, R_HEEL, R_TOE))):
        pts.update({f"{s}Shoulder": _lerp(sh, p[:, shoulder], 0.15), f"{s}Arm": p[:, shoulder],
                    f"{s}ForeArm": p[:, elbow], f"{s}Hand": p[:, wrist],
                    f"hand_end_{k}": (p[:, index] + p[:, pinky]) / 2, f"{s}UpLeg": p[:, hip], f"{s}Leg": p[:, knee],
                    f"{s}Foot": p[:, ankle], f"{s}ToeBase": _lerp(p[:, heel], p[:, toe], 0.7),
                    f"toe_end_{k}": p[:, toe]})
        refs.update({f"bend_{k}": p[:, wrist] - p[:, elbow], f"palm_{k}": p[:, index] - p[:, pinky],
                     f"foot_{k}": p[:, toe] - p[:, heel]})
    return pts, refs


def side(u: np.ndarray, v: np.ndarray, fallback: np.ndarray) -> np.ndarray:
    """The side reference ``v`` square to the aim ``u``, eased into ``fallback`` as ``v`` comes to lie along ``u``."""
    a = _unit(u)
    vp = v - np.sum(v * a, -1, keepdims=True) * a
    fp = fallback - np.sum(fallback * a, -1, keepdims=True) * a
    sin = np.linalg.norm(vp, axis=-1, keepdims=True) / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
    w = np.clip((sin - 0.15) / 0.25, 0.0, 1.0)
    mix = w * _unit(vp) + (1 - w) * _unit(fp)
    weak = np.linalg.norm(mix, axis=-1, keepdims=True) < 0.3
    return np.where(weak, _unit(fp), mix)


def frames_of(pts: Mapping[str, np.ndarray], refs: Mapping[str, np.ndarray]) -> np.ndarray:
    """Each bone's frame (F x J x 3 x 3, columns aim, aim x side, and the third): ``BONES``' aims and references."""
    out = []
    for name, _, aim, ref, fallback in BONES:
        u = pts[aim] - pts[name]
        a = _unit(u)
        c = _unit(np.cross(a, side(u, refs[ref], refs[fallback])))
        out.append(np.stack([a, c, np.cross(c, a)], axis=-1))
    return np.stack(out, axis=1)


def _median_len(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.median(np.linalg.norm(a - b, axis=-1)))


def rest_points(pts: Mapping[str, np.ndarray]) -> tuple[dict[str, np.ndarray], dict[str, np.ndarray],
                                                         dict[str, float]]:
    """A T pose from the clip's median lengths (left and right averaged), standing on the ground at 0, and its
    references, in the shape ``points_of`` gives (one frame)."""
    def both(a: str, b: str) -> float:
        return (_median_len(pts[f"Left{a}"], pts[f"Left{b}"]) + _median_len(pts[f"Right{a}"], pts[f"Right{b}"])) / 2

    torso = _median_len(pts["Neck"], pts["Hips"])
    neck = 2 * _median_len(pts["Head"], pts["Neck"])
    half = (_median_len(pts["LeftArm"], pts["Neck"]) + _median_len(pts["RightArm"], pts["Neck"])) / 2
    hip_half = (_median_len(pts["LeftUpLeg"], pts["Hips"]) + _median_len(pts["RightUpLeg"], pts["Hips"])) / 2
    arm, fore, thigh, calf = both("Arm", "ForeArm"), both("ForeArm", "Hand"), both("UpLeg", "Leg"), both("Leg", "Foot")
    hand = (_median_len(pts["hand_end_l"], pts["LeftHand"]) + _median_len(pts["hand_end_r"], pts["RightHand"])) / 2
    foot = (_median_len(pts["toe_end_l"], pts["LeftFoot"]) + _median_len(pts["toe_end_r"], pts["RightFoot"])) / 2
    ankle = float(np.clip(0.4 * foot, 0.04, 0.12))
    reach = math.sqrt(max(foot * foot - ankle * ankle, (0.5 * foot) ** 2))
    hip_h = ankle + calf + thigh
    lengths = {"torso": torso, "neck": neck, "shoulder_half_width": half, "hip_half_width": hip_half,
               "upper_arm": arm, "forearm": fore, "hand": hand, "thigh": thigh, "calf": calf, "foot": foot,
               "ankle_height": ankle, "hip_height": hip_h}
    top = hip_h + torso
    pts0 = {"Hips": (0, 0, hip_h), "LowerBack": (0, 0, hip_h + 0.1 * torso), "Spine": (0, 0, hip_h + 0.4 * torso),
            "Spine1": (0, 0, hip_h + 0.7 * torso), "Neck": (0, 0, top), "Head": (0, 0, top + 0.5 * neck),
            "head_end": (0, 0, top + 1.5 * neck)}
    for s, k, x in (("Left", "l", 1.0), ("Right", "r", -1.0)):
        pts0.update({f"{s}Shoulder": (0.15 * half * x, 0, top), f"{s}Arm": (half * x, 0, top),
                     f"{s}ForeArm": ((half + arm) * x, 0, top), f"{s}Hand": ((half + arm + fore) * x, 0, top),
                     f"hand_end_{k}": ((half + arm + fore + hand) * x, 0, top), f"{s}UpLeg": (hip_half * x, 0, hip_h),
                     f"{s}Leg": (hip_half * x, 0, hip_h - thigh), f"{s}Foot": (hip_half * x, 0, ankle),
                     f"{s}ToeBase": (hip_half * x, -0.7 * reach, 0.0), f"toe_end_{k}": (hip_half * x, -reach, 0.0)})
    refs0 = {"up": (0, 0, 1), "left_sh": (1, 0, 0), "left_hip": (1, 0, 0), "fwd": (0, -1, 0), "head_left": (1, 0, 0)}
    for k, x in (("l", 1.0), ("r", -1.0)):
        refs0.update({f"bend_{k}": (x, 0, 0), f"palm_{k}": (0, -1, 0), f"foot_{k}": (0, -1, 0)})
    as_rows = lambda d: {n: np.array([v], float) for n, v in d.items()}   # noqa: E731
    return as_rows(pts0), as_rows(refs0), {k: round(v, 4) for k, v in lengths.items()}


def picture_travel(world_mp: np.ndarray, image_px: np.ndarray, width: int, hfov_deg: float) -> np.ndarray:
    """The hips' travel (F x 2: across, away) in metres from the picture: the body's distance is its projected size in
    metres over its size in pixels times the focal length, its place across is the hips' pixel offset at that distance."""
    focal = (width / 2) / math.tan(math.radians(hfov_deg) / 2)
    metres = sum(np.linalg.norm(world_mp[:, a, :2] - world_mp[:, b, :2], axis=-1) for a, b in SIZE_SEGMENTS)
    pixels = sum(np.linalg.norm(image_px[:, a] - image_px[:, b], axis=-1) for a, b in SIZE_SEGMENTS)
    depth = focal * metres / np.maximum(pixels, 1.0)
    across = ((image_px[:, L_HIP, 0] + image_px[:, R_HIP, 0]) / 2 - width / 2) * depth / focal
    out = np.stack([across - across[0], depth - depth[0]], axis=1)
    return out


def _low(x: np.ndarray, hz: float, fps: float) -> np.ndarray:
    if hz <= 0 or hz >= fps / 2 or x.shape[0] < 4:
        return x
    b, a = mc.butter_lowpass(hz, fps)
    return mc.filtfilt(b, a, x)


def body_motion(world_mp: np.ndarray, image_px: np.ndarray, found: np.ndarray, fps: float, width: int,
                smooth_hz: float = 6.0, travel: str = "image", hfov_deg: float = 60.0) -> tuple[Any, dict[str, Any]]:
    """The tracked body as a ``Motion`` (Z up, metres, CMU names, a T pose at rest) and its facts. ``world_mp`` is
    MediaPipe's world landmarks (F x 33 x 3), ``image_px`` its picture landmarks in pixels (F x 33 x 2), ``found`` which
    frames have a body."""
    found = np.asarray(found, bool)
    world_mp = fill_gaps(world_mp, found)
    image_px = fill_gaps(image_px, found)
    p = _low(world_mp @ MP_TO_Z_UP.T, smooth_hz, fps)
    pts, refs = points_of(p)
    pts0, refs0, lengths = rest_points(pts)
    names = [b[0] for b in BONES]
    parents = [-1 if b[1] is None else names.index(b[1]) for b in BONES]
    rest_pos = np.array([pts0[n][0] for n in names])
    now, rest = frames_of(pts, refs), frames_of(pts0, refs0)[0]
    rot = now @ np.swapaxes(rest, -1, -2)[None]
    eye = np.broadcast_to(np.eye(3), (len(names), 3, 3)).copy()
    frames = p.shape[0]
    flat = mc.place(names, parents, rest_pos, eye, rot, np.zeros((frames, 3)))
    low = np.minimum(flat[:, [names.index(f) for f in FEET], 2].min(axis=1),
                     flat[:, [names.index("LeftFoot"), names.index("RightFoot")], 2].min(axis=1)
                     - lengths["ankle_height"])
    root = np.zeros((frames, 3))
    root[:, 2] = _low(-low, smooth_hz, fps)
    moved = None
    if travel == "image":
        moved = _low(picture_travel(world_mp, image_px, width, hfov_deg), min(TRAVEL_HZ, smooth_hz or TRAVEL_HZ), fps)
        root[:, :2] = moved
    pos = mc.place(names, parents, rest_pos, eye, rot, root)
    ends = {names.index(n): pts0[e][0] for n, e in ENDS.items()}
    motion = mc.Motion(names=names, parents=parents, fps=float(fps), rest_pos=rest_pos, rest_rot=eye, rot=rot,
                       pos=pos, ends=ends)
    facts = {"bone_lengths_m": lengths, "frames": frames, "frames_with_body": int(found.sum()),
             "travel": {"mode": travel, **({} if moved is None else {
                 "across_m": [round(float(moved[:, 0].min()), 3), round(float(moved[:, 0].max()), 3)],
                 "away_m": [round(float(moved[:, 1].min()), 3), round(float(moved[:, 1].max()), 3)],
                 "hfov_deg": hfov_deg})},
             "scores": mc.scores_of(pos, fps, [names.index(f) for f in FEET], 0.0)}
    return motion, facts


def face_doc(shapes: Mapping[str, list], found: np.ndarray, fps: float) -> dict[str, Any]:
    """Face Landmarker's blendshape scores (``{name: [score or None per frame]}``) as ``render.face_curves.v1``: gaps
    filled linearly, held at the ends."""
    found = np.asarray(found, bool)
    skin = {}
    for name in sorted(shapes):
        values = np.array([0.0 if v is None else float(v) for v in shapes[name]])
        skin[name] = [round(float(v), 4) for v in fill_gaps(values, found)]
    frames = len(found)
    return {"schema": FACE_SCHEMA, "model": f"mediapipe {FACE_MODEL} float16/1", "fps": fps, "frames": frames,
            "seconds": round(frames / fps, 4), "frame_time": "frame i is at i / fps seconds of the clip",
            "source": "video.pose_track", "skin": skin}


# -- reading the clip ------------------------------------------------------------------------------------------------------

def _probe(spec: Mapping[str, Any], path: str) -> tuple[int, int, float]:
    done = subprocess.run([spec["ffprobe"], "-v", "error", *LOCAL, "-select_streams", "v:0", "-show_entries",
                           "stream=width,height,avg_frame_rate,r_frame_rate", "-of", "json", path],
                          capture_output=True, text=True)
    streams = json.loads(done.stdout or "{}").get("streams") or []
    if not streams or not streams[0].get("width"):
        raise TrackFailure(f"{path} has no video stream")
    s = streams[0]
    for key in ("avg_frame_rate", "r_frame_rate"):
        top, _, bottom = str(s.get(key, "0/0")).partition("/")
        if bottom and float(bottom) and 0 < float(top) / float(bottom) <= 240:
            return int(s["width"]), int(s["height"]), float(top) / float(bottom)
    raise TrackFailure(f"{path} has no video with a frame rate")


def _pictures(spec: Mapping[str, Any], path: str, width: int, height: int, fps: float | None,
              most: int) -> Iterator[np.ndarray]:
    """The clip's frames as RGB arrays (``width`` x ``height``), at ``fps`` when given, at most ``most``."""
    vf = f"scale={width}:{height}" + (f",fps={fps}" if fps else "")
    proc = subprocess.Popen([spec["ffmpeg"], "-nostdin", "-v", "error", *LOCAL, "-i", path, "-map", "0:v:0", "-vf", vf,
                             "-frames:v", str(most), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    size = width * height * 3
    try:
        while True:
            chunk = proc.stdout.read(size)
            if len(chunk) < size:
                break
            yield np.frombuffer(chunk, np.uint8).reshape(height, width, 3)
    finally:
        proc.stdout.close()
        err = proc.stderr.read().decode("utf-8", "replace")
        if proc.wait() != 0:
            raise TrackFailure(f"FFmpeg could not read the video: {err.strip()[-240:]}")


def _params(p: Mapping[str, Any]) -> dict[str, Any]:
    if unknown := sorted(set(p) - PARAMS):
        raise TrackFailure(f"video.pose_track takes no param {unknown[0]}")
    return {"video": p["video"], "track": p.get("track", "both"), "model": p.get("model", "full"),
            "name": p.get("name", "track"), "fps": p.get("fps"), "max_seconds": float(p.get("max_seconds", 60)),
            "smooth_hz": float(p.get("smooth_hz", 6.0)), "travel": p.get("travel", "image"),
            "hfov_deg": float(p.get("hfov_deg", 60.0))}


def run(spec: Mapping[str, Any]) -> dict[str, Any]:
    """Track one clip (module docstring); ``spec`` is ``{params, ffmpeg, ffprobe, models}``. Returns the report."""
    import mediapipe as mp  # noqa: PLC0415

    p = _params(spec["params"])
    models = Path(str(spec["models"]))
    body, face = p["track"] in ("body", "both"), p["track"] in ("face", "both")
    pose_model, face_model = models / POSE_MODELS[p["model"]], models / FACE_MODEL
    for wanted, path in ((body, pose_model), (face, face_model)):
        if wanted and not path.is_file():
            raise TrackAbsent(f"this image does not carry the model {path.name}")
    width0, height0, rate = _probe(spec, p["video"])
    fps = float(p["fps"]) if p["fps"] else rate
    scale = min(1.0, MAX_SIDE / max(width0, height0))
    width, height = max(2, int(width0 * scale) // 2 * 2), max(2, int(height0 * scale) // 2 * 2)
    most = max(1, int(p["max_seconds"] * fps))
    vision, base = mp.tasks.vision, mp.tasks.BaseOptions
    pose = vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(
        base_options=base(model_asset_path=str(pose_model)), running_mode=vision.RunningMode.VIDEO,
        num_poses=1)) if body else None
    finder = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
        base_options=base(model_asset_path=str(face_model)), running_mode=vision.RunningMode.VIDEO, num_faces=1,
        output_face_blendshapes=True)) if face else None
    world, image, seen, body_found, face_found = [], [], [], [], []
    shapes: dict[str, list] = {}
    for i, picture in enumerate(_pictures(spec, p["video"], width, height, p["fps"], most)):
        frame = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(picture))
        ms = round(i * 1000 / fps)
        if pose is not None:
            got = pose.detect_for_video(frame, ms)
            hit = bool(got.pose_world_landmarks)
            body_found.append(hit)
            world.append([[m.x, m.y, m.z] for m in got.pose_world_landmarks[0]] if hit else [[0.0] * 3] * 33)
            image.append([[m.x * width, m.y * height] for m in got.pose_landmarks[0]] if hit else [[0.0] * 2] * 33)
            seen.append([round(float(m.visibility or 0.0), 3) for m in got.pose_landmarks[0]] if hit else None)
        if finder is not None:
            got = finder.detect_for_video(frame, ms)
            hit = bool(got.face_blendshapes)
            face_found.append(hit)
            for c in (got.face_blendshapes[0] if hit else []):
                if c.category_name != "_neutral":
                    shapes.setdefault(c.category_name, [None] * i).append(float(c.score))
            for values in shapes.values():
                values.extend([None] * (i + 1 - len(values)))
    frames = max(len(body_found), len(face_found))
    if frames == 0:
        raise TrackFailure("the video has no frames")
    report: dict[str, Any] = {"op": "video.pose_track", "fps": round(fps, 4), "size": [width, height],
                              "frames": frames, "track": p["track"], "outputs": [],
                              "models": {"licence": "Apache-2.0 (MediaPipe's model cards)",
                                         **({"pose": POSE_MODELS[p["model"]]} if body else {}),
                                         **({"face": FACE_MODEL} if face else {})},
                              "device": "cpu (MediaPipe's XNNPACK); no GPU path is built"}
    OUT.mkdir(exist_ok=True)
    if body:
        report["frames_with_body"] = int(sum(body_found))
        if any(body_found):
            motion, facts = body_motion(np.array(world), np.array(image), np.array(body_found), fps, width,
                                        p["smooth_hz"], p["travel"], p["hfov_deg"])
            (OUT / f"{p['name']}.bvh").write_text(mc.write_bvh(motion))
            doc = mc.source_doc(motion, feet=FEET, ground=0.0)
            (OUT / "motion.json").write_text(json.dumps(doc, separators=(",", ":")) + "\n")
            (OUT / "landmarks.json").write_text(json.dumps({
                "schema": TRACK_SCHEMA, "fps": fps, "size": [width, height], "found": body_found,
                "world": [np.round(w, 4).tolist() if f else None for w, f in zip(np.array(world), body_found)],
                "image_px": [np.round(m, 1).tolist() if f else None for m, f in zip(np.array(image), body_found)],
                "visibility": seen}, separators=(",", ":")) + "\n")
            report["outputs"] += [f"{p['name']}.bvh", "motion.json", "landmarks.json"]
            report.update({k: v for k, v in facts.items() if k != "frames"})
            report["bone_map"] = "cmu (motion.retarget reads these names with its cmu preset)"
        else:
            report["no_body"] = "no body was found in any frame"
    if face:
        report["frames_with_face"] = int(sum(face_found))
        if any(face_found):
            (OUT / "face.json").write_text(json.dumps(face_doc(shapes, np.array(face_found), fps),
                                                      separators=(",", ":")) + "\n")
            report["outputs"].append("face.json")
        else:
            report["no_face"] = "no face was found in any frame"
    report["notes"] = ["the wrists, index and pinky landmarks turn the hands; fingers are not tracked",
                       "the root stands on its lowest foot every frame, so a jump is not lifted",
                       "travel from the picture assumes a still camera; use travel in_place for a moving one"]
    report["outputs"].append("report.json")
    (OUT / "report.json").write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
    return report
