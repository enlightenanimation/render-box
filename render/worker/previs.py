"""Lit previs and matte paintings: the scene text a model writes, the camera arithmetic, and the checks.

``previs.render`` and ``matte.render`` (``ops.py``) build a scene in the image's Blender (``worker/previs_build.py``,
which imports this module for the scene rules and the camera of every frame), render it, and dump what Blender holds
(``render.previs_dump.v1``). The checks then read the dump, never the scene text alone, so a builder that drifts from
the text is caught, and score it into ``out/metrics.json`` (a ``studio.report.v1`` envelope, ``render/run_record.py``).
Standard library only: Blender's own Python imports it, ``tool_run.py`` runs the checks, and the tests run it here.

**The scene** (``render.previs_scene.v1``), metres, Z up, an integer frame clock at ``fps``::

    {"schema": "render.previs_scene.v1", "fps": 24, "resolution": [960, 540], "floor_z": 0,
     "set": [{"id": "floor", "kind": "plane", "location": [0, 0, 0], "size": [12, 12, 0], "color": [0.4, 0.4, 0.4]},
             {"id": "crate", "kind": "box", "location": [1, 2, 0.25], "size": [0.5, 0.5, 0.5], "rotation_deg": [0, 0, 20]}],
     "figures": [{"id": "mara", "figure": "mara.blend", "height_m": 1.62,
                  "keys": [{"f": 0, "location": [0, 0, 0], "facing_deg": 90}],
                  "body": ["mara_walk.curves.jsonl"]}],
     "physics": {"trace": "rows.npz", "row": 0, "bodies": [{"id": "crate", "qpos": 0}]},
     "lights": [{"id": "key", "kind": "area", "location": [3, -2, 3], "aim": [0, 0, 1.2], "energy": 400,
                 "color_k": 5600, "size_m": 1.5}],
     "world": {"color": [0.05, 0.06, 0.08], "strength": 0.4},
     "scenes": {"SC1": {"line_of_action": [[0, 0], [2, 1]]}},
     "shots": [{"id": "S01", "scene": "SC1", "frame_in": 0, "frame_out": 47, "size": "MS", "axis_side": "A",
                "subjects": ["mara"], "looks": [{"who": "mara", "at": "ben"}],
                "camera": {"focal_mm": 35, "sensor_mm": 36, "f_stop": 2.8, "focus_on": "mara", "shutter_deg": 180,
                           "ease": "smooth", "keys": [{"f": 0, "location": [3, -3, 1.5], "look_at": [0, 0, 1.4]},
                                                      {"f": 47, "location": [2.4, -2.2, 1.5], "look_at": [0, 0, 1.4]}],
                           "lens_keys": [{"f": 0, "focal_mm": 35}], "focus_keys": [{"f": 30, "focus_m": 2.0}],
                           "shake": {"amplitude_deg": 0.3, "hz": 1.2, "seed": 7}}}]}

A set piece may name a ``role`` (``ROLES``), which gives it its fixed colour, and a ``shape`` (``SHAPES``) it is drawn as
inside its ``size``, with ``color_2`` for its second part (what is in a bowl, cup, pan, basket or open box, which have
no top). ``shots[].hidden`` leaves pieces out of a shot; ``shots[].places``
moves them for one shot (``location``, ``rotation_deg``, or a thin piece ``from`` one point ``to`` another).
``shots[].people`` says in few words what each figure does in a shot (``POSTURES``, ``HAND_DOES``, ``HAND_PLACES``,
where it looks, what a hand holds), ``figures[].hair`` is one of ``HAIR``, and
``figures[].top`` and ``bottom`` are the linear colours of their clothes. They are for the quick clay drawing without
Blender and for tier ``built``, which pose people by the same ``worker/set_pose.py``; the other tiers read only the
colour a ``role`` gives.

For tier ``built`` a set piece may bring its own ``model`` (a .glb fitted into the piece's box) and its own ``surface``
({"color": a picture, "roughness"? or "arm"?, "normal"?, "size_m": how wide one picture is on the thing, "turn_deg"?:
which way its grain runs}) and a ``surface_2`` for its second part (a counter's top, an island's side); the engine's
library holds such pictures. The ``world`` an
``hdri`` (.hdr or .exr) with ``turn_deg``, and a shot its approved ``picture``, which the run's report compares with the
built frame (``worker/set_match.py``).

Lens language: ``focal_mm`` and ``sensor_mm`` (horizontal fit; 36 is full frame, 24.89 Super 35), ``f_stop``, the
focus as ``focus_m`` or ``focus_on`` a figure (its eyes) or a set piece, ``shutter_deg`` (0 is no motion blur, 180
the usual), the move as position keys looking at points, or ``aim_on`` a figure: each frame the camera turns to put
that figure's eyes, as its rig holds them, at ``aim_at`` ([u, v] of the frame, y down, default the centre; an MCU
wants about [0.5, 0.36]), so a pose or a step the plan did not foresee stays framed (the keys' ``look_at`` is then
only where a proxy-less dump looks), ``roll_deg`` on a key, ``lens_keys`` for a zoom and
``focus_keys`` for a pull, and a seeded ``shake`` in degrees. The camera's height is its location's z. A figure is
``human.build``'s ``.blend`` (a 1.7 m proxy of capsule and head without one); ``body`` lists curve layers
(``{bone, ch, f, v, interp?}`` rows, worldtypes ``curves``: ``loc.x|y|z`` and ``scale.x|y|z`` in the bone's pose
space, ``rot.w|x|y|z`` its pose quaternion, ``obj.loc.*`` and ``obj.rot_z_deg`` on bone ``""`` for the armature
object, frames local to the clip), keyed in order with ``"offset"``: ``{"src", "offset"}`` placing a clip later.
``face`` names face-layers' ``out/face_track.json`` (``perf.face_track.v1``: each ARKit channel's value per frame from
``first_frame``, at the scene's ``fps``), or ``{"src", "offset"}``; every channel is keyed onto the figure's shape key
of that name on every mesh that has it, so the figure needs ``human.build``'s ``.blend`` (``FACE_KEYS_MISSING`` names
a channel no mesh carries, ``FACE_TRACK_INVALID`` a track at another frame rate).
``physics`` names a ``physics.run`` or ``physics.batch`` ``rows.npz``: each body's free joint (its ``qpos`` index
of x, y, z, qw, qx, qy, qz) drives a set piece, its time mapped to frames at ``fps``.

**The matte** (``render.matte.v1``)::

    {"schema": "render.matte.v1", "resolution": [1920, 1080], "ground_z": 0,
     "camera": {"location": [0, -20, 1.6], "look_at": [0, 0, 1.6], "focal_mm": 35, "sensor_mm": 36},
     "layers": [{"id": "sky", "image": "sky.png", "depth_m": 900},
                {"id": "city", "image": "city.png", "depth_m": 300, "horizon_y": 540, "seams": ["left"],
                 "vanishing_points": [{"px": [1700, 540], "direction": [1, 0.2, 0]}], "key_azimuth_deg": 220}],
     "figures": [{"id": "walker", "figure": "walker.blend", "height_m": 1.75, "location": [1, 4, 0],
                  "facing_deg": 180, "stands_on": "city", "pose": {"posture": "walk", "look": [30, 90, 5]},
                  "top": [0.6, 0.1, 0.1], "bottom": [0.05, 0.05, 0.08]}],
     "key": {"azimuth_deg": 225, "elevation_deg": 30, "energy": 3},
     "atmosphere": {"color": [0.7, 0.75, 0.8], "density": 0.002}}

Each layer is a card filling the projection camera's view at ``depth_m`` (its picture projected from that camera, so
a pan or tilt about the lens shows no seam); ``horizon_y`` (pixels at this resolution, one number or ``[left,
right]``) and ``vanishing_points`` are what the painting itself shows, ``seams`` the card edges that must blend
into the layer behind, ``key_azimuth_deg`` the sun the painting was lit by. Figures stand on the ground plane, whose
shadow alone darkens the painting. A figure's ``pose`` is a previs scene's ``people`` row without ``who``, ``location``
and ``facing_deg``, worked out by the same ``worker/set_pose.py`` (its hands hold nothing, for a matte has no set
pieces); ``top`` and ``bottom`` then recolour its clothes. Without a ``pose`` it stands as its file poses it.

**The dump** (``render.previs_dump.v1``, written by ``previs_build.py``)::

    {"schema", "mode": "previs" | "matte", "tier", "engine", "blender", "resolution": [w, h],
     "shots": [{"id", "motion_blur": {"enabled", "shutter"}, "renders": {"<f>": "frames/S01_0012.png"},
                "frames": [{"f", "focal_mm", "sensor_mm", "shift": [x, y], "f_stop", "focus_m", "matrix_world": [16],
                            "camera_inside": bool,
                            "subjects": {"<id>": {"head_box": [x0, y0, x1, y1], "body_box": [...], "eye": [u, v],
                                                  "head_world": [x, y, z], "facing_world": [x, y, z],
                                                  "velocity_world": [x, y, z], "lowest_z": z, "distance_m": d,
                                                  "speed_px": s}}}]}],
     "layers": {"<id>": {"quad": [[u, v] * 4]}}, "figures": {"<id>": {"feet": [u, v], "head": [u, v],
     "height_m", "lowest_z"}}, "render": "matte.png"     (matte only: one shot of one frame, the projection camera)}

Boxes and points are 0..1 of the frame, y down, unclipped; ``speed_px`` is the subject's eye travel on screen in
pixels over the frame before. Renders are PNGs whose pixels the check reads (``pixel_stats``, Pillow) into luminance.

**The checks.** Previs: P00 frames dumped, P01 lens, P02 subject in frame, P03 headroom, P04 rule of thirds
(warning), P05 180-degree line within a shot and across cuts, P06 eyeline, P07 exposure range, P08 motion blur
against shutter, P09 ground, P10 camera clear, P11 focus blur (warning), P12 camera jerk (warning), P13 blur streak
(warning), P14 screen direction across cuts. Matte: X01 horizon, X02 vanishing points, X03 figure scale against
camera height, X04 feet on the ground, X05 seams (edge delta E), X06 key light (warning). Thresholds are design
figures (part 6 of the Render Box map), not yet calibrated on rendered fixtures.

Public API: ``SCENE_SCHEMA``, ``MATTE_SCHEMA``, ``DUMP_SCHEMA``, ``TIERS``, ``SceneError``, ``validate_scene``,
``validate_matte``, ``scene_files``, ``look_at``, ``camera_at``, ``project``, ``horizon_line``, ``axis_side``,
``screen_dir``, ``blur_px``, ``previs_checks``, ``matte_checks``, ``pixel_stats``, ``delta_e``, ``THRESHOLDS``.
"""
from __future__ import annotations

import math
import random
import re
from typing import Any, Callable, Mapping, Sequence

SCENE_SCHEMA = "render.previs_scene.v1"
MATTE_SCHEMA = "render.matte.v1"
DUMP_SCHEMA = "render.previs_dump.v1"
#: Render tiers: grey clay in Cycles at 8 samples, EEVEE for the fast lit pass, Cycles with denoise for the lit one, and
#: ``built``: the lit one with every set piece built out by its role (``worker/blender_set.py``).
TIERS = ("clay", "fast", "lit", "built")
TOOL = "render-box previs v1"
ID_RE = re.compile(r"[A-Za-z0-9_-]{1,64}")
SET_KINDS = ("plane", "box", "cylinder", "sphere", "card")
LIGHT_KINDS = ("sun", "area", "point", "spot")
SIZES = ("EWS", "WS", "MWS", "MS", "MCU", "CU", "ECU")
EASES = ("linear", "smooth")
#: What a set piece may be, its fixed colour (sRGB) and its glow: the picture model learns one colour a thing.
ROLES: dict[str, tuple[str, float]] = {
    "floor": ("A79C8E", 0), "ground": ("8C8A86", 0), "road": ("5E6064", 0), "wall": ("CFC8BC", 0),
    "ceiling": ("E2DED6", 0), "window": ("DDEBFA", 2.0), "door": ("8A6B52", 0), "table": ("B5835A", 0),
    "counter": ("93A3AD", 0), "cabinet": ("6F8796", 0), "seat": ("7A6A9B", 0), "appliance": ("B9C0C4", 0),
    "product": ("D8402F", 0), "prop": ("3E8E8A", 0), "prop_2": ("D9A441", 0), "screen": ("2B3038", 0),
    "phone": ("1F2226", 0), "plant": ("5F8F4E", 0), "lamp": ("FFE2B0", 2.0), "vehicle": ("4F6FA8", 0),
    "building": ("A88F7E", 0), "sign": ("E0C34C", 0), "bed": ("9FA8C9", 0), "textile": ("C58B95", 0)}
#: What a piece looks like inside its ``size``, and the colour of its second part (food, lid, pot, screen). Its front is -Y.
SHAPES: dict[str, str] = {
    "bowl": "8A5A34", "plate": "EDE7DC", "pan": "2F3133", "cup": "3B2518", "jar": "C9A15A", "bottle": "E9E4D8",
    "spoon": "", "plant": "B0683F", "tree": "6B4C35", "table": "", "chair": "", "laptop": "9FC3E8", "lamp": "4A4A4A",
    "car": "22252A", "open_box": "", "basket": "", "sink": "4A4F52"}
HAIR = ("short", "bob", "long", "bun", "none")
POSTURES = ("stand", "walk", "sit", "lean", "crouch")
MOUTHS = ("closed", "open", "smile")
HAND_DOES = ("rest", "open", "point", "hold", "fist")
HAND_PLACES = ("side", "hip", "lap", "belly", "chest", "chin", "cheek", "mouth", "head", "front", "up", "camera")
#: The joints a ``people`` row may place itself, in the world; the words place every other one.
PLACED_JOINTS = ("hips", "head", "elbow_l", "elbow_r", "hand_l", "hand_r", "knee_l", "knee_r", "ankle_l", "ankle_r")
#: Bounds on one call: shots, frames across all shots, figures, set pieces, lights, layers.
MAX_SHOTS, MAX_FRAMES, MAX_FIGURES, MAX_SET, MAX_LIGHTS, MAX_LAYERS = 16, 2400, 8, 256, 16, 16
#: A proxy figure's height when the scene names none.
PROXY_HEIGHT_M = 1.7

#: Starting values from the map's part 6 and the previs skill's bands. Headroom is the gap above the head as a share of
#: frame height; size is the subject's body-box height over frame height.
THRESHOLDS: dict[str, Any] = {
    "lens_tolerance": 0.01, "frustum_share": 0.95, "ground_m": 0.02, "axis_on_m": 0.05, "thirds_tolerance": 0.08,
    "exposure_clip_hi": 0.02, "exposure_clip_lo": 0.05, "exposure_median": [0.08, 0.85],
    "shutter_tolerance": 0.01, "focus_blur_px": 1.0, "camera_jerk": 200.0, "streak_share": 0.04,
    "screen_speed_min_px": 1.0,
    "headroom": {"EWS": [0.0, 0.6], "WS": [0.03, 0.30], "MWS": [0.04, 0.20], "MS": [0.05, 0.15],
                 "MCU": [0.05, 0.10], "CU": [0.0, 0.06], "ECU": None},
    "horizon_px": 2.0, "vp_share": 0.01, "figure_scale": 0.03, "feet_share": 0.03, "seam_delta_e": 6.0,
    "painting_delta_e": 10.0, "painting_off_share": 0.01,
    "key_deg": 15.0, "projection_grazing": 0.25, "projection_in_view": 0.9,
}

#: How much of a painted ground's light a figure's full shadow takes: the open sky still lights it (a design figure).
SHADOW_DEPTH = 0.65

#: The cells, across and down, on which a matte's picture is compared with its painting (``X08_painting_kept``).
GRID = (160, 90)

#: The files a matte layer's ``geometry`` may be: the painting is projected from the camera onto these meshes.
GEOMETRY_SUFFIXES = (".glb", ".gltf", ".obj", ".blend")


class SceneError(ValueError):
    """A scene or matte that cannot be built, naming the field."""


# -- small vector arithmetic ---------------------------------------------------------------------------------------

def _sub(a, b):
    return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]


def _cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def _norm(a):
    n = math.sqrt(sum(x * x for x in a))
    return [x / n for x in a] if n > 1e-12 else [0.0, 0.0, 0.0]


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _lerp(a, b, t):
    return [x + (y - x) * t for x, y in zip(a, b)]


# -- validation ------------------------------------------------------------------------------------------------------

def _num(v: Any) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def _int(v: Any) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def _vec(v: Any, n: int = 3) -> bool:
    return isinstance(v, list) and len(v) == n and all(_num(x) for x in v)


def _need(ok: bool, field: str, rule: str) -> None:
    if not ok:
        raise SceneError(f"{field} {rule}")


def _id(v: Any, field: str) -> str:
    _need(isinstance(v, str) and bool(ID_RE.fullmatch(v)), field, "is an id of [A-Za-z0-9_-], 1 to 64 characters")
    return v


def _file(v: Any, field: str) -> str:
    _need(isinstance(v, str) and 0 < len(v) <= 255 and not v.startswith(("/", "-")) and ".." not in v.split("/"),
          field, "names one of the call's inputs")
    return v


def _unique(rows: Sequence[Mapping[str, Any]], field: str) -> None:
    ids = [r["id"] for r in rows]
    _need(len(ids) == len(set(ids)), field, "names each id once")


def _resolution(v: Any) -> list[int]:
    _need(isinstance(v, list) and len(v) == 2 and all(_int(x) and 16 <= x <= 4096 for x in v), "resolution",
          "is [width, height], 16 to 4096 pixels each")
    return list(v)


def _keys(rows: Any, field: str, check: Callable[[Mapping[str, Any], str], None]) -> list[dict[str, Any]]:
    _need(isinstance(rows, list) and 1 <= len(rows) <= 512, field, "is a list of 1 to 512 keys")
    out = []
    for i, row in enumerate(rows):
        _need(isinstance(row, dict) and _int(row.get("f")) and row["f"] >= 0, f"{field}[{i}].f", "is a frame number")
        check(row, f"{field}[{i}]")
        out.append(dict(row))
    frames = [r["f"] for r in out]
    _need(frames == sorted(set(frames)), field, "lists frames in order, each once")
    return out


def _camera(cam: Any, field: str, ids: set[str]) -> dict[str, Any]:
    _need(isinstance(cam, dict), field, "is an object")
    known = {"focal_mm", "sensor_mm", "f_stop", "focus_m", "focus_on", "shutter_deg", "ease", "keys", "lens_keys",
             "focus_keys", "shake", "aim_on", "aim_at"}
    _need(not set(cam) - known, field, f"has no field {sorted(set(cam) - known)[:1]}")
    out = {"focal_mm": cam.get("focal_mm", 35), "sensor_mm": cam.get("sensor_mm", 36.0), "f_stop": cam.get("f_stop"),
           "focus_m": cam.get("focus_m"), "focus_on": cam.get("focus_on"), "shutter_deg": cam.get("shutter_deg", 180),
           "ease": cam.get("ease", "smooth"), "aim_on": cam.get("aim_on"), "aim_at": cam.get("aim_at", [0.5, 0.5])}
    _need(_num(out["focal_mm"]) and 4 <= out["focal_mm"] <= 1200, f"{field}.focal_mm", "is 4 to 1200 mm")
    _need(_num(out["sensor_mm"]) and 4 <= out["sensor_mm"] <= 80, f"{field}.sensor_mm", "is 4 to 80 mm")
    _need(out["f_stop"] is None or (_num(out["f_stop"]) and 0.7 <= out["f_stop"] <= 64), f"{field}.f_stop",
          "is 0.7 to 64, or absent for no depth of field")
    _need(out["focus_m"] is None or (_num(out["focus_m"]) and 0.05 <= out["focus_m"] <= 10000), f"{field}.focus_m",
          "is 0.05 to 10000 m")
    _need(out["focus_on"] is None or out["focus_on"] in ids, f"{field}.focus_on", "names a figure or set piece")
    _need(out["aim_on"] is None or out["aim_on"] in ids, f"{field}.aim_on", "names a figure or set piece")
    _need(_vec(out["aim_at"], 2) and all(0.05 <= v <= 0.95 for v in out["aim_at"]), f"{field}.aim_at",
          "is [u, v], each 0.05 to 0.95 of the frame")
    _need(_num(out["shutter_deg"]) and 0 <= out["shutter_deg"] <= 360, f"{field}.shutter_deg", "is 0 to 360")
    _need(out["ease"] in EASES, f"{field}.ease", f"is one of {', '.join(EASES)}")

    def key(row, where):
        _need(_vec(row.get("location")) and _vec(row.get("look_at")), where, "has location and look_at, [x, y, z]")
        _need(_num(row.get("roll_deg", 0)), f"{where}.roll_deg", "is a number")
        _need(_dist(row["location"], row["look_at"]) > 1e-3, where, "looks at a point away from the camera")
    out["keys"] = _keys(cam.get("keys"), f"{field}.keys", key)
    out["lens_keys"] = _keys(cam["lens_keys"], f"{field}.lens_keys", lambda r, w: _need(
        _num(r.get("focal_mm")) and 4 <= r["focal_mm"] <= 1200, f"{w}.focal_mm", "is 4 to 1200 mm")) \
        if cam.get("lens_keys") else []
    out["focus_keys"] = _keys(cam["focus_keys"], f"{field}.focus_keys", lambda r, w: _need(
        _num(r.get("focus_m")) and 0.05 <= r["focus_m"] <= 10000, f"{w}.focus_m", "is 0.05 to 10000 m")) \
        if cam.get("focus_keys") else []
    shake = cam.get("shake")
    if shake is not None:
        _need(isinstance(shake, dict) and _num(shake.get("amplitude_deg")) and 0 <= shake["amplitude_deg"] <= 10
              and _num(shake.get("hz", 1.0)) and 0 < shake.get("hz", 1.0) <= 24 and _int(shake.get("seed", 0)),
              f"{field}.shake", "is {amplitude_deg: 0 to 10, hz: up to 24, seed: an integer}")
        shake = {"amplitude_deg": shake["amplitude_deg"], "hz": shake.get("hz", 1.0), "seed": shake.get("seed", 0)}
    out["shake"] = shake
    return out


def linear_rgb(srgb_hex: str) -> list[float]:
    """An sRGB hex colour as linear [r, g, b], the form's ``color``."""
    parts = [int(srgb_hex[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [round(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4, 5) for c in parts]


def _model(name: Any, field: str) -> str | None:
    """A set piece's own model, a .glb, or none."""
    if name is None:
        return None
    _need(_file(name, field).lower().endswith(".glb"), field, "is a .glb")
    return name


#: A surface's pictures: ``arm`` is shadow, roughness and metal in one, as Poly Haven and glTF pack them.
SURFACE_PICTURES = ("color", "roughness", "arm", "normal")


def _surface(row: Any, field: str) -> dict[str, Any] | None:
    """The pictures a set piece's surface is made of, or none."""
    if row is None:
        return None
    _need(isinstance(row, dict) and not set(row) - {*SURFACE_PICTURES, "size_m", "turn_deg"} and row.get("color"),
          field, "is {color: a picture, roughness? or arm?, normal?, size_m?, turn_deg?}")
    _need(not (row.get("arm") and row.get("roughness")), field, "has arm or roughness: arm holds the roughness too")
    _need(_num(row.get("turn_deg", 0)), f"{field}.turn_deg", "is degrees")
    _need(_num(row.get("size_m", 1.0)) and 0.01 <= row.get("size_m", 1.0) <= 50, f"{field}.size_m", "is 0.01 to 50 m")
    return {**{k: _file(row[k], f"{field}.{k}") for k in SURFACE_PICTURES if row.get(k) is not None},
            "size_m": row.get("size_m", 1.0), "turn_deg": row.get("turn_deg", 0)}


def _people(rows: Any, field: str, figures: set[str], pieces: set[str]) -> list[dict[str, Any]]:
    """What the figures do in one shot, with only the fields the row gives."""
    _need(isinstance(rows, list), field, "is a list")
    known = {"who", "location", "facing_deg", "posture", "seat_m", "lean_deg", "turn_deg", "look", "face", "mouth",
             "left", "right", "joints", "head_tilt_deg"}
    out = []
    for i, row in enumerate(rows):
        where = f"{field}[{i}]"
        _need(isinstance(row, dict), where, "is an object")
        _need(not set(row) - known, where, f"has no field {sorted(set(row) - known)[:1]}")
        row = {k: v for k, v in row.items() if v is not None}
        who = row.get("who")
        _need(isinstance(who, str) and who in figures, f"{where}.who", "names a figure")
        _need(who not in {r["who"] for r in out}, f"{where}.who", "has one row a shot")
        _need(_vec(row.get("location", [0, 0, 0])), f"{where}.location", "is [x, y, z]")
        _need(row.get("posture", "stand") in POSTURES, f"{where}.posture", f"is one of {', '.join(POSTURES)}")
        mouth = row.get("mouth", "closed")
        _need(mouth in MOUTHS if isinstance(mouth, str) else _num(mouth) and 0 <= mouth <= 1, f"{where}.mouth",
              f"is one of {', '.join(MOUTHS)}, or how far it is open, 0 to 1")
        for name, lo, hi in (("facing_deg", -3600, 3600), ("seat_m", 0.1, 1.5), ("lean_deg", -30, 60),
                             ("turn_deg", -60, 60), ("head_tilt_deg", -45, 45)):
            _need(_num(row.get(name, lo)) and lo <= row.get(name, lo) <= hi, f"{where}.{name}", f"is {lo} to {hi}")

        def target(v, w, words):
            _need(_vec(v) or (isinstance(v, str) and v != who and (v in words or v in figures or v in pieces)), w,
                  f"is {', '.join(words)}, the id of a set piece or another figure, or [x, y, z]")
        for name in ("look", "face"):
            if name in row:
                target(row[name], f"{where}.{name}", ("camera",))
        for name in ("left", "right"):
            if name not in row:
                continue
            hand, w = row[name], f"{where}.{name}"
            _need(isinstance(hand, dict) and not set(hand) - {"do", "to", "item"}, w, "is {do, to, item}")
            hand = {k: v for k, v in hand.items() if v is not None}
            item = hand.get("item")
            _need(item is None or (isinstance(item, str) and item in pieces), f"{w}.item", "names a set piece")
            hand.setdefault("do", "hold" if item else "rest")
            _need(hand["do"] in HAND_DOES, f"{w}.do", f"is one of {', '.join(HAND_DOES)}")
            _need(item is None or hand["do"] == "hold", f"{w}.do", "is hold when the hand has an item")
            if "to" in hand:
                target(hand["to"], f"{w}.to", HAND_PLACES)
                _need(item is None or hand["to"] != item, f"{w}.to", "is a place, not the item the hand holds")
            row[name] = hand
        joints = row.get("joints", {})
        _need(isinstance(joints, dict) and all(k in PLACED_JOINTS and _vec(v) for k, v in joints.items()),
              f"{where}.joints", f"places some of {', '.join(PLACED_JOINTS)} at [x, y, z]")
        out.append(row)
    held: dict[str, str] = {}
    for i, row in enumerate(out):
        for name in ("left", "right"):
            item = row.get(name, {}).get("item")
            if item:
                _need(held.setdefault(item, row["who"]) == row["who"], f"{field}[{i}].{name}.item",
                      "is held by one person a shot")
    return out


def _staging(row: Mapping[str, Any], people: Sequence[Mapping[str, Any]], where: str, pieces: set[str],
             ids: set[str]) -> tuple[list[str], dict[str, Any]]:
    """A shot's ``hidden`` pieces, and its ``places``: where pieces stand in this shot only."""
    hidden, places = row.get("hidden") or [], row.get("places") or {}
    held = {hand["item"] for person in people for hand in (person.get("left"), person.get("right")) if hand and "item" in hand}
    _need(isinstance(hidden, list) and all(isinstance(h, str) and h in pieces for h in hidden), f"{where}.hidden", "names set pieces")
    _need(not held & set(hidden), f"{where}.hidden", f"has {sorted(held & set(hidden))[:1]}, which a hand holds")
    _need(isinstance(places, dict), f"{where}.places", "is an object of set piece ids")
    out = {}
    for name, place in places.items():
        w = f"{where}.places.{name}"
        _need(name in pieces, w, "names a set piece")
        _need(isinstance(place, dict) and bool(place) and not set(place) - {"location", "rotation_deg", "from", "to"}, w,
              "is {location, rotation_deg}, or {from, to} for a thin piece")
        _need(all(_vec(place[k]) for k in ("location", "rotation_deg") if k in place), w, "has location and rotation_deg as [x, y, z]")
        for end in ("from", "to"):
            _need(end not in place or _vec(place[end]) or (isinstance(place[end], str) and place[end] in ids - {name}),
                  f"{w}.{end}", "is [x, y, z] or the id of another piece or a figure")
        _need("from" not in place or "to" in place, w, "has a to when it has a from")
        _need("to" not in place or "from" in place or name in held, w, "has a from, unless a hand holds the piece")
        out[name] = dict(place)
    return list(hidden), out


def _dist(a, b) -> float:
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


def validate_scene(doc: Any) -> dict[str, Any]:
    """The scene with its defaults, or ``SceneError`` naming the first field that cannot be built."""
    _need(isinstance(doc, dict) and doc.get("schema") == SCENE_SCHEMA, "schema", f"is {SCENE_SCHEMA}")
    known = {"schema", "fps", "resolution", "floor_z", "set", "figures", "physics", "lights", "world", "scenes", "shots"}
    _need(not set(doc) - known, "scene", f"has no field {sorted(set(doc) - known)[:1]}")
    out: dict[str, Any] = {"schema": SCENE_SCHEMA, "fps": doc.get("fps", 24),
                           "resolution": _resolution(doc.get("resolution", [960, 540])), "floor_z": doc.get("floor_z", 0.0)}
    _need(_int(out["fps"]) and 1 <= out["fps"] <= 120, "fps", "is 1 to 120")
    _need(_num(out["floor_z"]), "floor_z", "is a number")
    pieces = []
    for i, row in enumerate(doc.get("set") or []):
        where = f"set[{i}]"
        _need(isinstance(row, dict), where, "is an object")
        _id(row.get("id"), f"{where}.id")
        _need(row.get("kind") in SET_KINDS, f"{where}.kind", f"is one of {', '.join(SET_KINDS)}")
        _need(_vec(row.get("location")) and _vec(row.get("size", [1, 1, 1])) and _vec(row.get("rotation_deg", [0, 0, 0])),
              where, "has location, size and rotation_deg as [x, y, z]")
        _need(all(s >= 0 for s in row.get("size", [1, 1, 1])), f"{where}.size", "is not negative")
        role = row.get("role")
        _need(role is None or (isinstance(role, str) and role in ROLES), f"{where}.role", f"is one of {', '.join(ROLES)}")
        shape = row.get("shape")
        _need(shape is None or (isinstance(shape, str) and shape in SHAPES), f"{where}.shape", f"is one of {', '.join(SHAPES)}")
        second = row.get("color_2", linear_rgb(SHAPES[shape]) if shape and SHAPES[shape] else None)
        _need(second is None or (_vec(second) and all(0 <= c <= 1 for c in second)), f"{where}.color_2", "is linear [r, g, b], 0 to 1")
        color = row.get("color", linear_rgb(ROLES[role][0]) if role else [0.4, 0.4, 0.4])
        glow = row.get("emission", ROLES[role][1] if role else 0)
        _need(_vec(color) and all(0 <= c <= 1 for c in color), f"{where}.color", "is linear [r, g, b], 0 to 1")
        _need(_num(row.get("roughness", 0.6)) and 0 <= row.get("roughness", 0.6) <= 1, f"{where}.roughness", "is 0 to 1")
        _need(_num(glow) and 0 <= glow <= 1000, f"{where}.emission", "is 0 to 1000")
        image = _file(row["image"], f"{where}.image") if row.get("image") is not None else None
        _need(image is None or row["kind"] == "card", f"{where}.image", "goes on a card")
        pieces.append({"id": row["id"], "kind": row["kind"], "location": row["location"], "size": row.get("size", [1, 1, 1]),
                       "rotation_deg": row.get("rotation_deg", [0, 0, 0]), "color": color,
                       "roughness": row.get("roughness", 0.6), "emission": glow, "image": image, "role": role,
                       "shape": shape, "color_2": second, "model": _model(row.get("model"), f"{where}.model"),
                       "surface": _surface(row.get("surface"), f"{where}.surface"),
                       "surface_2": _surface(row.get("surface_2"), f"{where}.surface_2")})
    _need(len(pieces) <= MAX_SET, "set", f"has at most {MAX_SET} pieces")
    _unique(pieces, "set")
    out["set"] = pieces
    figures = []
    for i, row in enumerate(doc.get("figures") or []):
        where = f"figures[{i}]"
        _need(isinstance(row, dict), where, "is an object")
        _id(row.get("id"), f"{where}.id")
        _need(_num(row.get("height_m", PROXY_HEIGHT_M)) and 0.3 <= row.get("height_m", PROXY_HEIGHT_M) <= 3,
              f"{where}.height_m", "is 0.3 to 3 m")

        def fkey(r, w):
            _need(_vec(r.get("location")) and _num(r.get("facing_deg", 0)), w, "has location [x, y, z] and facing_deg")
        body = []
        for k, layer in enumerate(row.get("body") or []):
            layer = {"src": layer} if isinstance(layer, str) else layer
            _need(isinstance(layer, dict) and _int(layer.get("offset", 0)), f"{where}.body[{k}]",
                  "is a curves file or {src, offset}")
            _need(str(layer.get("src", "")).endswith(".curves.jsonl"), f"{where}.body[{k}]", "is a .curves.jsonl file")
            body.append({"src": _file(layer["src"], f"{where}.body[{k}].src"), "offset": layer.get("offset", 0)})
        face = row.get("face")
        if face is not None:
            face = {"src": face} if isinstance(face, str) else face
            _need(isinstance(face, dict) and _int(face.get("offset", 0)) and str(face.get("src", "")).endswith(".json"),
                  f"{where}.face", "is face-layers' face_track.json or {src, offset}")
            _need(bool(row.get("figure")), f"{where}.face", "needs the figure's human.build .blend (a proxy has no face)")
            face = {"src": _file(face["src"], f"{where}.face.src"), "offset": face.get("offset", 0)}
        _need(row.get("hair", "short") in HAIR, f"{where}.hair", f"is one of {', '.join(HAIR)}")
        for part in ("top", "bottom"):
            worn = row.get(part)
            _need(worn is None or (_vec(worn) and all(0 <= c <= 1 for c in worn)), f"{where}.{part}", "is linear [r, g, b], 0 to 1")
        figures.append({"id": row["id"], "hair": row.get("hair", "short"), "top": row.get("top"), "bottom": row.get("bottom"),
                        "figure": _file(row["figure"], f"{where}.figure") if row.get("figure") else None,
                        "height_m": row.get("height_m", PROXY_HEIGHT_M), "keys": _keys(row.get("keys"), f"{where}.keys", fkey),
                        "body": body, "face": face})
        _need(figures[-1]["figure"] is None or figures[-1]["figure"].endswith(".blend"), f"{where}.figure",
              "is human.build's .blend")
    _need(len(figures) <= MAX_FIGURES, "figures", f"has at most {MAX_FIGURES}")
    _unique(figures, "figures")
    out["figures"] = figures
    ids = {p["id"] for p in pieces} | {f["id"] for f in figures}
    _need(len(ids) == len(pieces) + len(figures), "figures", "share no id with the set")
    physics = doc.get("physics")
    if physics is not None:
        _need(isinstance(physics, dict) and str(physics.get("trace", "")).endswith(".npz")
              and _int(physics.get("row", 0)) and physics.get("row", 0) >= 0, "physics",
              "is {trace: rows.npz, row, bodies}")
        bodies = physics.get("bodies")
        _need(isinstance(bodies, list) and 1 <= len(bodies) <= 64, "physics.bodies", "lists 1 to 64 bodies")
        for k, b in enumerate(bodies):
            _need(isinstance(b, dict) and b.get("id") in {p["id"] for p in pieces} and _int(b.get("qpos"))
                  and b["qpos"] >= 0, f"physics.bodies[{k}]", "is {id: a set piece, qpos: its free joint's index}")
        physics = {"trace": _file(physics["trace"], "physics.trace"), "row": physics.get("row", 0),
                   "bodies": [{"id": b["id"], "qpos": b["qpos"]} for b in bodies]}
    out["physics"] = physics
    lights = []
    for i, row in enumerate(doc.get("lights") or []):
        where = f"lights[{i}]"
        _need(isinstance(row, dict), where, "is an object")
        _id(row.get("id"), f"{where}.id")
        _need(row.get("kind") in LIGHT_KINDS, f"{where}.kind", f"is one of {', '.join(LIGHT_KINDS)}")
        _need(_vec(row.get("location")) and _vec(row.get("aim", [0, 0, 0])), where, "has location and aim, [x, y, z]")
        _need(_num(row.get("energy")) and 0 < row["energy"] <= 1e6, f"{where}.energy", "is watts (sun: irradiance)")
        _need(_num(row.get("color_k", 5600)) and 1000 <= row.get("color_k", 5600) <= 20000, f"{where}.color_k",
              "is 1000 to 20000 kelvin")
        _need(_num(row.get("size_m", 0.25)) and 0 <= row.get("size_m", 0.25) <= 50, f"{where}.size_m", "is 0 to 50 m")
        _need(_num(row.get("spot_deg", 45)) and 1 <= row.get("spot_deg", 45) <= 180, f"{where}.spot_deg", "is 1 to 180")
        lights.append({"id": row["id"], "kind": row["kind"], "location": row["location"], "aim": row.get("aim", [0, 0, 0]),
                       "energy": row["energy"], "color_k": row.get("color_k", 5600), "size_m": row.get("size_m", 0.25),
                       "spot_deg": row.get("spot_deg", 45)})
    _need(len(lights) <= MAX_LIGHTS, "lights", f"has at most {MAX_LIGHTS}")
    _unique(lights, "lights")
    out["lights"] = lights
    world = doc.get("world") or {}
    _need(isinstance(world, dict) and _vec(world.get("color", [0.05, 0.05, 0.05]))
          and _num(world.get("strength", 0.3)) and 0 <= world.get("strength", 0.3) <= 100, "world",
          "is {color: [r, g, b], strength}")
    hdri = _file(world["hdri"], "world.hdri") if world.get("hdri") is not None else None
    _need(hdri is None or hdri.lower().endswith((".hdr", ".exr")), "world.hdri", "is a .hdr or .exr")
    _need(_num(world.get("turn_deg", 0)), "world.turn_deg", "is a number")
    out["world"] = {"color": world.get("color", [0.05, 0.05, 0.05]), "strength": world.get("strength", 0.3),
                    "hdri": hdri, "turn_deg": world.get("turn_deg", 0)}
    scenes = doc.get("scenes") or {}
    _need(isinstance(scenes, dict), "scenes", "is an object of scene ids")
    out["scenes"] = {}
    for sid, sc in scenes.items():
        _id(sid, "scenes key")
        line = (sc or {}).get("line_of_action")
        _need(line is None or (isinstance(line, list) and len(line) == 2 and all(_vec(p, 2) for p in line)
                               and _dist(line[0], line[1]) > 1e-3), f"scenes.{sid}.line_of_action",
              "is two distinct floor points [[x, y], [x, y]]")
        out["scenes"][sid] = {"line_of_action": line}
    shots = []
    rows = doc.get("shots")
    _need(isinstance(rows, list) and 1 <= len(rows) <= MAX_SHOTS, "shots", f"lists 1 to {MAX_SHOTS} shots")
    total = 0
    for i, row in enumerate(rows):
        where = f"shots[{i}]"
        _need(isinstance(row, dict), where, "is an object")
        _id(row.get("id"), f"{where}.id")
        _need(_int(row.get("frame_in")) and _int(row.get("frame_out")) and 0 <= row["frame_in"] <= row["frame_out"],
              where, "has frame_in <= frame_out")
        total += row["frame_out"] - row["frame_in"] + 1
        _need(row.get("scene") is None or row["scene"] in out["scenes"], f"{where}.scene", "names a scenes key")
        _need(row.get("size", "MS") in SIZES, f"{where}.size", f"is one of {', '.join(SIZES)}")
        _need(row.get("axis_side") in (None, "A", "B", "on"), f"{where}.axis_side", "is A, B or on")
        subjects = row.get("subjects") or []
        _need(isinstance(subjects, list) and all(s in ids for s in subjects), f"{where}.subjects",
              "names figures or set pieces")
        looks = row.get("looks") or []
        _need(isinstance(looks, list) and all(isinstance(lk, dict) and lk.get("who") in {f["id"] for f in figures}
                                              and lk.get("at") in ids and lk["at"] != lk["who"] for lk in looks),
              f"{where}.looks", "is [{who: a figure, at: another figure or a set piece}]")
        people = _people(row.get("people") or [], f"{where}.people", {f["id"] for f in figures}, {p["id"] for p in pieces})
        hidden, places = _staging(row, people, where, {p["id"] for p in pieces}, ids)
        picture = _file(row["picture"], f"{where}.picture") if row.get("picture") is not None else None
        _need(picture is None or picture.lower().endswith((".png", ".jpg", ".jpeg", ".webp")), f"{where}.picture",
              "is a .png, .jpg or .webp")
        cam = _camera(row.get("camera"), f"{where}.camera", ids)
        _need(all(row["frame_in"] <= k["f"] <= row["frame_out"] for k in
                  (*cam["keys"], *cam["lens_keys"], *cam["focus_keys"])), f"{where}.camera", "keys its own frames")
        shots.append({"id": row["id"], "scene": row.get("scene"), "frame_in": row["frame_in"],
                      "frame_out": row["frame_out"], "size": row.get("size", "MS"), "axis_side": row.get("axis_side"),
                      "crosses_axis": bool(row.get("crosses_axis", False)), "centered": bool(row.get("centered", False)),
                      "subjects": list(subjects), "looks": [{"who": lk["who"], "at": lk["at"]} for lk in looks],
                      "people": people, "hidden": hidden, "places": places, "picture": picture, "camera": cam})
    _need(total <= MAX_FRAMES, "shots", f"cover at most {MAX_FRAMES} frames in all")
    _unique(shots, "shots")
    out["shots"] = shots
    return out


def validate_matte(doc: Any) -> dict[str, Any]:
    """The matte with its defaults, or ``SceneError`` naming the field."""
    _need(isinstance(doc, dict) and doc.get("schema") == MATTE_SCHEMA, "schema", f"is {MATTE_SCHEMA}")
    known = {"schema", "resolution", "ground_z", "camera", "layers", "figures", "key", "atmosphere"}
    _need(not set(doc) - known, "matte", f"has no field {sorted(set(doc) - known)[:1]}")
    res = _resolution(doc.get("resolution", [1920, 1080]))
    out: dict[str, Any] = {"schema": MATTE_SCHEMA, "resolution": res, "ground_z": doc.get("ground_z", 0.0)}
    _need(_num(out["ground_z"]), "ground_z", "is a number")
    cam = doc.get("camera")
    _need(isinstance(cam, dict) and _vec(cam.get("location")) and _vec(cam.get("look_at"))
          and _dist(cam["location"], cam["look_at"]) > 1e-3, "camera", "has location and look_at, [x, y, z]")
    _need(_num(cam.get("focal_mm", 35)) and 4 <= cam.get("focal_mm", 35) <= 1200, "camera.focal_mm", "is 4 to 1200 mm")
    _need(_num(cam.get("sensor_mm", 36)) and 4 <= cam.get("sensor_mm", 36) <= 80, "camera.sensor_mm", "is 4 to 80 mm")
    _need(_num(cam.get("roll_deg", 0)), "camera.roll_deg", "is a number")
    out["camera"] = {"location": cam["location"], "look_at": cam["look_at"], "focal_mm": cam.get("focal_mm", 35),
                     "sensor_mm": cam.get("sensor_mm", 36.0), "roll_deg": cam.get("roll_deg", 0)}
    layers = []
    rows = doc.get("layers")
    _need(isinstance(rows, list) and 1 <= len(rows) <= MAX_LAYERS, "layers", f"lists 1 to {MAX_LAYERS} layers")
    for i, row in enumerate(rows):
        where = f"layers[{i}]"
        _need(isinstance(row, dict), where, "is an object")
        _id(row.get("id"), f"{where}.id")
        _need(_num(row.get("depth_m")) and 0.1 <= row["depth_m"] <= 1e6, f"{where}.depth_m", "is 0.1 m to 1000 km")
        horizon = row.get("horizon_y")
        if horizon is not None:
            horizon = [horizon, horizon] if _num(horizon) else horizon
            _need(isinstance(horizon, list) and len(horizon) == 2 and all(_num(h) for h in horizon), f"{where}.horizon_y",
                  "is a pixel row, or [left, right]")
        vps = []
        for k, vp in enumerate(row.get("vanishing_points") or []):
            _need(isinstance(vp, dict) and _vec(vp.get("px"), 2) and (vp.get("direction") is None or _vec(vp["direction"])),
                  f"{where}.vanishing_points[{k}]", "is {px: [x, y], direction?: [x, y, z]}")
            vps.append({"px": vp["px"], "direction": vp.get("direction")})
        seams = row.get("seams") or []
        _need(isinstance(seams, list) and set(seams) <= {"left", "right", "top", "bottom"}, f"{where}.seams",
              "lists left, right, top or bottom")
        _need(row.get("key_azimuth_deg") is None or _num(row["key_azimuth_deg"]), f"{where}.key_azimuth_deg", "is degrees")
        geometry = row.get("geometry")
        if geometry is not None:
            _need(isinstance(geometry, str) and geometry.lower().endswith(GEOMETRY_SUFFIXES), f"{where}.geometry",
                  f"is a {', '.join(GEOMETRY_SUFFIXES)} file of the call's inputs")
            _file(geometry, f"{where}.geometry")
            _need(not seams, f"{where}.seams", "belong to a card; a layer projected on geometry has none")
        objects = row.get("objects")
        _need(objects is None or (geometry is not None and isinstance(objects, list) and 1 <= len(objects) <= 64
                                  and all(isinstance(o, str) and 0 < len(o) <= 63 for o in objects)),
              f"{where}.objects", "names 1 to 64 meshes of the layer's geometry (only with geometry)")
        layers.append({"id": row["id"], "image": _file(row.get("image"), f"{where}.image"), "depth_m": row["depth_m"],
                       "horizon_y": horizon, "vanishing_points": vps, "seams": list(seams),
                       "key_azimuth_deg": row.get("key_azimuth_deg"), "geometry": geometry,
                       "objects": list(objects) if objects else None})
    _unique(layers, "layers")
    out["layers"] = layers
    figures = []
    for i, row in enumerate(doc.get("figures") or []):
        where = f"figures[{i}]"
        _need(isinstance(row, dict) and _vec(row.get("location")), where, "is {id, location, height_m, ...}")
        _id(row.get("id"), f"{where}.id")
        _need(_num(row.get("height_m", PROXY_HEIGHT_M)) and 0.3 <= row.get("height_m", PROXY_HEIGHT_M) <= 3,
              f"{where}.height_m", "is 0.3 to 3 m")
        _need(row.get("stands_on") is None or row["stands_on"] in {la["id"] for la in layers}, f"{where}.stands_on",
              "names a layer")
        figure = _file(row["figure"], f"{where}.figure") if row.get("figure") else None
        _need(figure is None or figure.endswith(".blend"), f"{where}.figure", "is human.build's .blend")
        figures.append({"id": row["id"], "figure": figure, "height_m": row.get("height_m", PROXY_HEIGHT_M),
                        "location": row["location"], "facing_deg": row.get("facing_deg", 0),
                        "stands_on": row.get("stands_on"), "pose": row.get("pose")})
        for part in ("top", "bottom"):
            _need(row.get(part) is None or _vec(row[part]) and all(0 <= c <= 1 for c in row[part]), f"{where}.{part}",
                  "is a linear colour, [r, g, b] of 0 to 1")
            _need(row.get(part) is None or row.get("pose") is not None, f"{where}.{part}", "goes with a pose")
            figures[-1][part] = row.get(part)
    _need(len(figures) <= MAX_FIGURES, "figures", f"has at most {MAX_FIGURES}")
    _unique(figures, "figures")
    for i, fig in enumerate(figures):
        if fig["pose"] is not None:
            where = f"figures[{i}].pose"
            _need(isinstance(fig["pose"], dict) and not set(fig["pose"]) & {"who", "location", "facing_deg"}, where,
                  "says what a previs scene's people row does, without who, location and facing_deg: the figure has them")
            fig["pose"] = _people([{**fig["pose"], "who": fig["id"]}], where, {f["id"] for f in figures}, set())[0]
    out["figures"] = figures
    key = doc.get("key") or {}
    _need(isinstance(key, dict) and _num(key.get("azimuth_deg", 225)) and _num(key.get("elevation_deg", 35))
          and _num(key.get("energy", 3)), "key", "is {azimuth_deg, elevation_deg, energy}")
    out["key"] = {"azimuth_deg": key.get("azimuth_deg", 225), "elevation_deg": key.get("elevation_deg", 35),
                  "energy": key.get("energy", 3)}
    atmos = doc.get("atmosphere")
    _need(atmos is None or (isinstance(atmos, dict) and _vec(atmos.get("color", [0.7, 0.75, 0.8]))
                            and _num(atmos.get("density", 0)) and 0 <= atmos.get("density", 0) <= 1), "atmosphere",
          "is {color, density: 0 to 1}")
    out["atmosphere"] = atmos and {"color": atmos.get("color", [0.7, 0.75, 0.8]), "density": atmos.get("density", 0)}
    return out


def matte_staging(matte: Mapping[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    """``(scene, shot)`` of a validated matte as ``set_pose.stage`` reads them: its people by the words of their poses, in
    one shot of one frame before the painting's camera, in a set without pieces."""
    cam = matte["camera"]
    key = {"f": 1, "location": cam["location"], "look_at": cam["look_at"], "roll_deg": cam["roll_deg"]}
    scene = {"fps": 24, "floor_z": matte["ground_z"], "set": [], "figures": [
        {**f, "hair": "short", "keys": [{"f": 1, "location": f["location"], "facing_deg": f["facing_deg"]}]}
        for f in matte["figures"]]}
    shot = {"id": "matte", "frame_in": 1, "frame_out": 1, "places": {}, "hidden": [], "looks": [],
            "people": [f["pose"] for f in matte["figures"] if f["pose"]],
            "camera": {"focal_mm": cam["focal_mm"], "sensor_mm": cam["sensor_mm"], "f_stop": None, "focus_m": None, "ease": "linear",
                       "keys": [key], "lens_keys": [], "focus_keys": [], "aim_on": None}}
    return scene, shot


def scene_files(doc: Mapping[str, Any]) -> list[str]:
    """Every file a validated scene or matte names: each must be one of the call's inputs."""
    names: list[str] = []
    if doc.get("schema") == MATTE_SCHEMA:
        names += [la["image"] for la in doc["layers"]]
        names += [la["geometry"] for la in doc["layers"] if la.get("geometry")]
    else:
        names += [p[k] for p in doc["set"] for k in ("image", "model") if p.get(k)]
        names += [v for p in doc["set"] for k, v in (*(p.get("surface") or {}).items(), *(p.get("surface_2") or {}).items())
                  if k in SURFACE_PICTURES]
        names += [s["picture"] for s in doc["shots"] if s.get("picture")]
        names += [doc["world"]["hdri"]] if doc["world"].get("hdri") else []
        names += [b["src"] for f in doc["figures"] for b in f["body"]]
        names += [f["face"]["src"] for f in doc["figures"] if f.get("face")]
        if doc.get("physics"):
            names.append(doc["physics"]["trace"])
    names += [f["figure"] for f in doc["figures"] if f.get("figure")]
    return sorted(set(names))


# -- the camera of every frame ---------------------------------------------------------------------------------------

def look_at(location: Sequence[float], target: Sequence[float], roll_deg: float = 0.0) -> list[float]:
    """Blender's camera ``matrix_world`` (row-major 4x4) at ``location`` looking at ``target``: the camera looks down
    its local -Z with +Y up, the world's +Z kept up (a camera looking straight down keeps +Y up)."""
    forward = _norm(_sub(list(target), list(location)))
    up = [0.0, 0.0, 1.0] if abs(forward[2]) < 0.999 else [0.0, 1.0, 0.0]
    right = _norm(_cross(forward, up))
    cup = _cross(right, forward)
    if roll_deg:
        r = math.radians(roll_deg)
        c, s = math.cos(r), math.sin(r)
        right, cup = [c * a + s * b for a, b in zip(right, cup)], [-s * a + c * b for a, b in zip(right, cup)]
    back = [-x for x in forward]
    return [right[0], cup[0], back[0], location[0],
            right[1], cup[1], back[1], location[1],
            right[2], cup[2], back[2], location[2],
            0.0, 0.0, 0.0, 1.0]


def _ease(t: float, ease: str) -> float:
    return t * t * (3 - 2 * t) if ease == "smooth" else t


def _span(keys: Sequence[Mapping[str, Any]], f: int, ease: str) -> tuple[Mapping[str, Any], Mapping[str, Any], float]:
    if f <= keys[0]["f"]:
        return keys[0], keys[0], 0.0
    for a, b in zip(keys, keys[1:]):
        if a["f"] <= f <= b["f"]:
            return a, b, _ease((f - a["f"]) / max(1, b["f"] - a["f"]), ease)
    return keys[-1], keys[-1], 0.0


def _shake(shake: Mapping[str, Any] | None, f: int, fps: int) -> tuple[float, float]:
    """Seeded pan and tilt offsets in degrees: three sines a axis, at hz, 2.1 hz and 4.3 hz with falling weight."""
    if not shake or not shake["amplitude_deg"]:
        return 0.0, 0.0
    rng = random.Random(shake["seed"])
    phases = [rng.uniform(0, 2 * math.pi) for _ in range(6)]
    t = f / fps
    out = []
    for axis in range(2):
        v = sum(w * math.sin(2 * math.pi * shake["hz"] * m * t + phases[axis * 3 + k])
                for k, (m, w) in enumerate(((1.0, 0.6), (2.1, 0.3), (4.3, 0.1))))
        out.append(shake["amplitude_deg"] * v)
    return out[0], out[1]


def camera_at(cam: Mapping[str, Any], f: int, fps: int, focus_point: Sequence[float] | None = None,
              aim_point: Sequence[float] | None = None, aspect: float = 16 / 9) -> dict[str, Any]:
    """The camera at frame ``f``: ``{matrix_world, focal_mm, sensor_mm, f_stop, focus_m, location}``. Keys
    interpolate by ``ease``; the shake turns the aim about the camera; ``focus_point`` is where ``focus_on`` is and
    ``aim_point`` where ``aim_on`` is this frame (the figure's eyes), which then replaces the keys' ``look_at``."""
    a, b, t = _span(cam["keys"], f, cam["ease"])
    location = _lerp(a["location"], b["location"], t)
    target = _lerp(a["look_at"], b["look_at"], t)
    roll = a.get("roll_deg", 0) + (b.get("roll_deg", 0) - a.get("roll_deg", 0)) * t
    focal = cam["focal_mm"]
    if cam["lens_keys"]:
        la, lb, lt = _span(cam["lens_keys"], f, cam["ease"])
        focal = la["focal_mm"] + (lb["focal_mm"] - la["focal_mm"]) * lt
    if aim_point is not None and _dist(location, aim_point) > 1e-3:
        target = aim_target(location, aim_point, cam.get("aim_at") or [0.5, 0.5], focal, cam["sensor_mm"], aspect)
    pan, tilt = _shake(cam.get("shake"), f, fps)
    if pan or tilt:
        d = _sub(target, location)
        dist = math.sqrt(_dot(d, d))
        yaw = math.atan2(d[1], d[0]) + math.radians(pan)
        pitch = math.asin(max(-1.0, min(1.0, d[2] / dist))) + math.radians(tilt)
        target = [location[0] + dist * math.cos(pitch) * math.cos(yaw), location[1] + dist * math.cos(pitch) * math.sin(yaw),
                  location[2] + dist * math.sin(pitch)]
    if cam["focus_keys"]:
        fa, fb, ft = _span(cam["focus_keys"], f, cam["ease"])
        focus = fa["focus_m"] + (fb["focus_m"] - fa["focus_m"]) * ft
    elif focus_point is not None:
        focus = max(0.05, _dist(location, focus_point))
    else:
        focus = cam["focus_m"] if cam["focus_m"] is not None else _dist(location, target)
    return {"matrix_world": look_at(location, target, roll), "focal_mm": focal, "sensor_mm": cam["sensor_mm"],
            "f_stop": cam["f_stop"], "focus_m": focus, "location": location}


def aim_target(location: Sequence[float], point: Sequence[float], at: Sequence[float], focal_mm: float,
               sensor_mm: float, aspect: float) -> list[float]:
    """The point to look at from ``location`` so that ``point`` lands at ``at`` ([u, v] of the frame, y down):
    ``point`` moved across the view, at its own depth, by the frame offset it should show."""
    d = _sub(point, location)
    depth = math.sqrt(_dot(d, d))
    fwd = [c / depth for c in d]
    right = [fwd[1], -fwd[0], 0.0]
    n = math.hypot(right[0], right[1])
    right = [1.0, 0.0, 0.0] if n < 1e-9 else [c / n for c in right]
    up = [right[1] * fwd[2] - right[2] * fwd[1], right[2] * fwd[0] - right[0] * fwd[2], right[0] * fwd[1] - right[1] * fwd[0]]
    dx = (at[0] - 0.5) * depth * sensor_mm / focal_mm
    dy = (0.5 - at[1]) * depth * sensor_mm / (focal_mm * aspect)
    return [point[k] - dx * right[k] - dy * up[k] for k in range(3)]


def _camera_space(matrix: Sequence[float], point: Sequence[float]) -> list[float]:
    m = matrix
    d = [point[0] - m[3], point[1] - m[7], point[2] - m[11]]
    return [m[0] * d[0] + m[4] * d[1] + m[8] * d[2], m[1] * d[0] + m[5] * d[1] + m[9] * d[2],
            m[2] * d[0] + m[6] * d[1] + m[10] * d[2]]


def project(frame: Mapping[str, Any], point: Sequence[float], aspect: float) -> tuple[float, float, float] | None:
    """``(u, v, depth)``: a world point in 0..1 of the frame (y down) through a dumped frame's camera (horizontal
    sensor fit, ``shift`` in units of the width), depth in metres along the view; None behind the camera."""
    c = _camera_space(frame["matrix_world"], point)
    if c[2] >= -1e-6:
        return None
    k = frame["focal_mm"] / frame["sensor_mm"]
    sx, sy = (frame.get("shift") or [0.0, 0.0])
    return 0.5 + sx + k * c[0] / -c[2], 0.5 - (sy + k * c[1] / -c[2]) * aspect, -c[2]


def project_direction(frame: Mapping[str, Any], direction: Sequence[float], aspect: float) -> tuple[float, float] | None:
    """Where a world direction vanishes on the frame (0..1, y down), or None when it points behind the camera."""
    m = frame["matrix_world"]
    c = [m[0] * direction[0] + m[4] * direction[1] + m[8] * direction[2],
         m[1] * direction[0] + m[5] * direction[1] + m[9] * direction[2],
         m[2] * direction[0] + m[6] * direction[1] + m[10] * direction[2]]
    if c[2] >= -1e-9:
        return None
    k = frame["focal_mm"] / frame["sensor_mm"]
    sx, sy = (frame.get("shift") or [0.0, 0.0])
    return 0.5 + sx + k * c[0] / -c[2], 0.5 - (sy + k * c[1] / -c[2]) * aspect


def horizon_line(frame: Mapping[str, Any], aspect: float) -> tuple[float, float] | None:
    """The horizon as ``(v at u=0, v at u=1)``, 0..1 y down: where level directions vanish. None when the camera
    looks within 5 degrees of straight up or down."""
    m = frame["matrix_world"]
    forward = [-m[2], -m[6], -m[10]]
    flat = math.hypot(forward[0], forward[1])
    if flat < math.sin(math.radians(5)):
        return None
    yaw = math.atan2(forward[1], forward[0])
    points = [project_direction(frame, [math.cos(yaw + d), math.sin(yaw + d), 0.0], aspect) for d in (-0.3, 0.3)]
    if None in points or abs(points[1][0] - points[0][0]) < 1e-9:
        return None
    (u0, v0), (u1, v1) = points
    slope = (v1 - v0) / (u1 - u0)
    return v0 - slope * u0, v0 + slope * (1 - u0)


def axis_side(location: Sequence[float], line: Sequence[Sequence[float]], on_m: float) -> str:
    """``A`` left of the line of action seen from its first point to its second, ``B`` right, ``on`` within on_m."""
    (ax, ay), (bx, by) = line
    dx, dy = bx - ax, by - ay
    distance = (dx * (location[1] - ay) - dy * (location[0] - ax)) / max(math.hypot(dx, dy), 1e-9)
    return "on" if abs(distance) <= on_m else ("A" if distance > 0 else "B")


def screen_dir(frame: Mapping[str, Any], origin: Sequence[float], direction: Sequence[float], aspect: float) -> float:
    """The screen-x sign (+1 right, -1 left, 0 neither) of a world direction from ``origin``: a gaze or a walk."""
    a = project(frame, origin, aspect)
    step = _norm(list(direction))
    b = project(frame, [origin[0] + 0.25 * step[0], origin[1] + 0.25 * step[1], origin[2] + 0.25 * step[2]], aspect)
    if a is None or b is None:
        return 0.0
    du = b[0] - a[0]
    return 0.0 if abs(du) < 1e-4 else math.copysign(1.0, du)


def blur_px(focal_mm: float, f_stop: float | None, focus_m: float, distance_m: float, sensor_mm: float, width: int) -> float:
    """Defocus blur of a point at ``distance_m`` in pixels: the circle of confusion f^2 / (N (s - f)) |d - s| / d on
    the sensor, scaled to the frame's width. No f-stop is a pinhole: 0."""
    if not f_stop or distance_m <= 0:
        return 0.0
    f, s, d = focal_mm, max(focus_m * 1000.0, focal_mm + 1e-3), distance_m * 1000.0
    return f * f / (f_stop * (s - f)) * abs(d - s) / d / sensor_mm * width


def _dims(dump: Mapping[str, Any]) -> tuple[int, int, float]:
    w, h = dump["resolution"]
    return w, h, w / h


# -- the previs checks ------------------------------------------------------------------------------------------------

def run_record_module():
    """``render/run_record.py``: the package's module, or the file beside the worker folder (Blender, ``-I``)."""
    try:
        from .. import run_record  # noqa: PLC0415
        return run_record
    except ImportError:
        import importlib.util  # noqa: PLC0415
        import sys  # noqa: PLC0415
        from pathlib import Path  # noqa: PLC0415
        if "render_run_record" in sys.modules:
            return sys.modules["render_run_record"]
        spec = importlib.util.spec_from_file_location("render_run_record",
                                                      Path(__file__).resolve().parent.parent / "run_record.py")
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        return module


def _where(shot: str, f0: int, f1: int, fps: int, **extra: Any) -> dict[str, Any]:
    return {"t0": round(f0 / fps, 3), "t1": round(f1 / fps, 3), "cue": shot, **extra}


def _median(values: Sequence[float]) -> float:
    s = sorted(values)
    n = len(s)
    return 0.0 if not n else (s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2)


def _percentile(values: Sequence[float], p: float) -> float:
    if not values:
        return 0.0
    s = sorted(values)
    k = (len(s) - 1) * p
    lo, hi = math.floor(k), math.ceil(k)
    return s[lo] + (s[hi] - s[lo]) * (k - lo)


def closed_room(doc: Mapping[str, Any]) -> tuple[list[dict[str, Any]], set[str]]:
    """The set of an indoor scene with its room closed for every shot: walls that reach the corners and the ceiling, the
    walls nobody named, a ceiling and a floor under all of it. A wall that has an eye or a person beyond it is a partition,
    keeps its size and closes nothing. Returns the pieces and the ids of the added ones. A scene without an upright wall, or
    with a street in it, is left as it is."""
    pieces = [dict(p) for p in doc["set"]]

    def square(p):
        return all(abs(a) < 1e-6 for a in p["rotation_deg"][:2]) and abs(p["rotation_deg"][2] % 90) < 1e-6

    def spread(p, i):
        return p["size"][1 - i] if p["rotation_deg"][2] % 180 else p["size"][i]
    walls = [p for p in pieces if p.get("role") == "wall" and p["kind"] == "box" and square(p)]
    if not walls or any(p.get("role") in ("ground", "road", "building", "vehicle") for p in pieces):
        return pieces, set()
    eyes = [k["location"] for s in doc["shots"] for k in s["camera"]["keys"]]
    people = [r["location"] for s in doc["shots"] for r in s["people"] if r.get("location")]
    people += [k["location"] for f in doc["figures"] for k in f["keys"]]
    things = [p for p in pieces if p.get("role") not in ("wall", "floor", "ceiling", "window", "door")]
    middle = [sum(p[i] for p in (people or [p["location"] for p in things] or eyes)) / len(people or things or eyes) for i in range(2)]
    lit = [spec["location"] for spec in doc["lights"] if spec.get("location")]
    bound: dict[tuple[int, int], float] = {}
    owner: dict[tuple[int, int], list[dict[str, Any]]] = {}
    for p in walls:
        i = 0 if spread(p, 0) < spread(p, 1) else 1
        way = 1 if p["location"][i] > middle[i] else -1
        if all(way * v[i] < way * p["location"][i] for v in (*eyes, *people)):
            owner.setdefault((i, way), []).append(p)
    for i in (0, 1):
        for way in (-1, 1):
            if (i, way) in owner:       # the widest wall of a side is the room's; a nearer one is a partition and stays
                bound[i, way] = max(owner[i, way], key=lambda p: p["size"][2] * max(p["size"][:2]))["location"][i]
                continue
            far = [way * v[i] for v in (*eyes, *people, *lit)] + [way * p["location"][i] + spread(p, i) / 2 for p in things]
            bound[i, way] = way * (max(far) + 0.6)
    top = max([2.4, *(p["location"][2] + p["size"][2] / 2 for p in walls), *(e[2] + 0.35 for e in eyes)])
    ground = doc.get("floor_z", 0.0)
    span = [bound[i, 1] - bound[i, -1] for i in (0, 1)]
    centre = [(bound[i, 1] + bound[i, -1]) / 2 for i in (0, 1)]
    added = set()
    model = walls[0]
    for (i, way), at in bound.items():
        thick = 0.1
        if (i, way) in owner:
            wall = max(owner[i, way], key=lambda p: p["size"][2] * max(p["size"][:2]))
            thick = min(wall["size"][:2])
        else:
            wall = {**model, "id": f"room_wall_{'xy'[i]}{'+' if way > 0 else '-'}", "image": None, "surface": model.get("surface"), "surface_2": None}
            pieces.append(wall)
            added.add(wall["id"])
        size = [0.0, 0.0, top - ground]
        size[i], size[1 - i] = thick, span[1 - i] + 0.2
        place = [0.0, 0.0, (top + ground) / 2]
        place[i], place[1 - i] = at, centre[1 - i]
        wall.update(kind="box", location=place, size=size, rotation_deg=[0, 0, 0])
    if not any(p.get("role") == "ceiling" for p in pieces):
        pieces.append({**model, "id": "room_ceiling", "role": "ceiling", "kind": "box", "color": [0.80, 0.80, 0.78], "image": None,
                       "surface": None, "surface_2": None, "rotation_deg": [0, 0, 0], "location": [*centre, top + 0.05], "size": [span[0] + 0.2, span[1] + 0.2, 0.1]})
        added.add("room_ceiling")
    for p in pieces:
        if p.get("role") == "floor" and square(p):
            p.update(location=[*centre, p["location"][2]], size=[span[0] + 0.2, span[1] + 0.2, p["size"][2]], rotation_deg=[0, 0, 0])
    return pieces, added


class Checks:
    def __init__(self, fps: int) -> None:
        self.rr = run_record_module()
        self.rows: list[dict[str, Any]] = []
        self.quality: dict[str, float] = {}
        self.events: list[dict[str, Any]] = []
        self.fps = fps

    def add(self, cid: str, kind: str, ok: bool | None, value: Any, limit: Any, where: Sequence[Mapping] = (),
            reason: str | None = None, quality: float | None = None) -> None:
        status = "not_applicable" if ok is None else ("pass" if ok else "fail")
        self.rows.append(self.rr.check(cid, kind, status, value, limit, tool=TOOL, where=list(where)[:20],
                                       reason=reason))
        if quality is not None and ok:
            self.quality[cid] = max(0.0, min(1.0, quality))


def _views(scene: Mapping[str, Any], dump: Mapping[str, Any]) -> list[tuple[dict, dict]]:
    """``(shot, dumped shot)`` in story order (by frame_in)."""
    dumped = {s["id"]: s for s in dump.get("shots") or []}
    return [(s, dumped.get(s["id"])) for s in sorted(scene["shots"], key=lambda s: s["frame_in"])]


def _ends(shot: Mapping[str, Any], dumped: Mapping[str, Any]) -> tuple[dict, dict]:
    frames = sorted(dumped["frames"], key=lambda r: r["f"])
    return frames[0], frames[-1]


def continuity(pairs: Sequence[tuple[Mapping[str, Any], Mapping[str, Any], Mapping[str, Any], Mapping[str, Any]]],
               scenes: Mapping[str, Any], aspect: float, on_m: float, speed_min: float, fps: int):
    """The cut rules between consecutive views of one scene. ``pairs`` are ``(shot_a, frame_a, shot_b, frame_b)``: the
    outgoing shot's last frame and the incoming shot's first. Returns ``(axis, eyeline, direction)`` lists of
    failures, each ``{a, b, ...}``, and counts of what was compared."""
    axis_fail, eye_fail, dir_fail = [], [], []
    counts = {"axis": 0, "eyeline": 0, "direction": 0}
    for sa, fa, sb, fb in pairs:
        if not sa.get("scene") or sa.get("scene") != sb.get("scene"):
            continue
        line = (scenes.get(sa["scene"]) or {}).get("line_of_action")
        if line:
            side_a = axis_side(_location(fa), line, on_m)
            side_b = axis_side(_location(fb), line, on_m)
            if "on" not in (side_a, side_b):
                counts["axis"] += 1
                if side_a != side_b and not sb.get("crosses_axis"):
                    axis_fail.append({"a": sa["id"], "b": sb["id"], "sides": [side_a, side_b]})
        for la in sa.get("looks") or []:
            for lb in sb.get("looks") or []:
                da, db = _gaze(fa, la, aspect), _gaze(fb, lb, aspect)
                if not da or not db:
                    continue
                if (la["who"], la["at"]) == (lb["at"], lb["who"]):
                    counts["eyeline"] += 1      # a shot and its reverse: the two looks run opposite ways on screen
                    if da == db:
                        eye_fail.append({"a": sa["id"], "b": sb["id"], "looks": [la, lb], "screen": [da, db]})
                elif (la["who"], la["at"]) == (lb["who"], lb["at"]):
                    counts["eyeline"] += 1      # the same look across a cut keeps its side
                    if da != db:
                        eye_fail.append({"a": sa["id"], "b": sb["id"], "looks": [la, lb], "screen": [da, db]})
        for who in set(sa.get("subjects") or []) & set(sb.get("subjects") or []):
            ma, mb = _motion(fa, who, aspect, speed_min), _motion(fb, who, aspect, speed_min)
            if ma and mb:
                counts["direction"] += 1
                if ma != mb and not sb.get("crosses_axis"):
                    dir_fail.append({"a": sa["id"], "b": sb["id"], "subject": who, "screen": [ma, mb]})
    return axis_fail, eye_fail, dir_fail, counts


def _location(frame: Mapping[str, Any]) -> list[float]:
    m = frame["matrix_world"]
    return [m[3], m[7], m[11]]


def _gaze(frame: Mapping[str, Any], look: Mapping[str, Any], aspect: float) -> float:
    subjects = frame.get("subjects") or {}
    who, at = subjects.get(look["who"]), subjects.get(look["at"])
    if not who or not at or not who.get("head_world") or not at.get("head_world"):
        return 0.0
    return screen_dir(frame, who["head_world"], _sub(at["head_world"], who["head_world"]), aspect)


def _motion(frame: Mapping[str, Any], who: str, aspect: float, speed_min: float) -> float:
    """The screen-x sign of a subject's travel at this frame (its dumped ``velocity_world``), 0 below ``speed_min``
    pixels a frame."""
    s = (frame.get("subjects") or {}).get(who) or {}
    if not s.get("velocity_world") or not s.get("head_world") or (s.get("speed_px") or 0) < speed_min:
        return 0.0
    v = list(s["velocity_world"])
    return screen_dir(frame, s["head_world"], [v[0], v[1], 0.0], aspect) if math.hypot(v[0], v[1]) > 1e-6 else 0.0


def hair_check(out: Checks, dump: Mapping[str, Any]) -> None:
    """The hair a figure's file brings against the word the scene gives it: Blender cannot change a file's hair, and a
    person whose hair is another in the drawing is another person."""
    rows = {who: hair for shot in dump["shots"] for who, hair in (shot.get("hair") or {}).items()}
    if rows:
        bad = [{"who": who, **hair} for who, hair in rows.items() if hair["given"] != hair["asked"]]
        out.add("M06_hair", "warning", not bad, len(bad), 0, bad)


def picture_checks(out: Checks, scene: Mapping[str, Any], match: Mapping[str, Any] | None) -> None:
    """The built frames against the storyboard's approved pictures (``worker/set_match.py``'s ``match.json``): warnings,
    because the limits are design figures."""
    if not any(s.get("picture") for s in scene["shots"]):
        return
    limits = (match or {}).get("limits") or {}
    rows = [{"shot": s["id"], "frame": s.get("frame"), **row} for s in (match or {}).get("shots") or [] for row in s["people"]]
    counts = [{"shot": s["id"], "in_picture": s["in_picture"], "in_scene": s["in_scene"]}
              for s in (match or {}).get("shots") or [] if s["in_picture"] != s["in_scene"]]
    out.add("M01_people", "warning", None if match is None else not counts, len(counts) if match else None, 0, counts,
            reason=None if match else "the pictures were not read")
    for cid, key in (("M02_place", "place"), ("M03_size", "size"), ("M04_gaze", "gaze"), ("M05_light", "light")):
        read = [r for r in rows if r.get(key) is not None]
        bad = [{"shot": r["shot"], "frame": r["frame"], "who": r["who"], key: r[key]} for r in read if key in r["off"]]
        out.add(cid, "warning", None if not read else not bad, len(bad) if read else None, limits.get(key), bad,
                reason=None if read else "no person could be read for this in both")


def previs_checks(scene: Mapping[str, Any], dump: Mapping[str, Any], stats: Mapping[str, Mapping[str, float]],
                  thresholds: Mapping[str, Any] | None = None, match: Mapping[str, Any] | None = None):
    """``(checks, quality, thresholds, extra, events)`` for a validated scene against its dump; ``stats`` maps each
    rendered frame's path to ``pixel_stats``."""
    th = {**THRESHOLDS, **(thresholds or {})}
    fps = scene["fps"]
    w, h, aspect = _dims(dump)
    out = Checks(fps)
    views = _views(scene, dump)
    figures = {f["id"] for f in scene["figures"]}

    missing = []
    for shot, dumped in views:
        want = set(range(shot["frame_in"], shot["frame_out"] + 1))
        got = {r["f"] for r in (dumped or {}).get("frames") or []}
        if want != got:
            missing.append({**_where(shot["id"], shot["frame_in"], shot["frame_out"], fps),
                            "missing": len(want - got), "extra": len(got - want)})
    out.add("P00_frames_dumped", "blocker", not missing, len(missing), 0, missing,
            reason=None if not missing else "the dump does not cover every shot's frames exactly")
    if missing:
        return out.rows, out.quality, th, {"previs": {"shots": len(views)}}, out.events
    lens_bad, frustum_bad, head_bad, thirds, ground_bad, inside, focus_bad, jerk_bad, streak_bad, axis_bad = \
        [], [], [], [], [], [], [], [], [], []
    shutter_bad, frustum_q, head_q = [], [], []
    for shot, dumped in views:
        frames = sorted(dumped["frames"], key=lambda r: r["f"])
        cam = shot["camera"]
        where = _where(shot["id"], shot["frame_in"], shot["frame_out"], fps)
        worst = 0.0
        for r in frames:
            want = camera_at(cam, r["f"], fps)["focal_mm"]
            worst = max(worst, abs(r["focal_mm"] - want) / want)
        if worst > th["lens_tolerance"]:
            lens_bad.append({**where, "worst": round(worst, 5)})
        line = (scene["scenes"].get(shot["scene"] or "") or {}).get("line_of_action")
        if line and shot["axis_side"]:
            off = [r["f"] for r in frames if axis_side(_location(r), line, th["axis_on_m"]) != shot["axis_side"]]
            if off:
                axis_bad.append({**where, "frames_off_side": len(off), "first": off[0]})
        if any(r.get("camera_inside") for r in frames):
            inside.append({**where, "frames": sum(1 for r in frames if r.get("camera_inside"))})
        positions = [_location(r) for r in frames]
        if len(positions) >= 4:
            jerks = [math.sqrt(sum((positions[i + 3][k] - 3 * positions[i + 2][k] + 3 * positions[i + 1][k]
                                    - positions[i][k]) ** 2 for k in range(3))) * fps ** 3 for i in range(len(positions) - 3)]
            p99 = _percentile(jerks, 0.99)
            if p99 > th["camera_jerk"]:
                jerk_bad.append({**where, "p99": round(p99, 2)})
        mb = dumped.get("motion_blur") or {}
        want_shutter = cam["shutter_deg"] / 360.0
        got_shutter = mb.get("shutter", 0.0) if mb.get("enabled") else 0.0
        if abs(got_shutter - want_shutter) > th["shutter_tolerance"] * max(want_shutter, 1e-9) and \
                abs(got_shutter - want_shutter) > 1e-6:
            shutter_bad.append({**where, "shutter_deg": cam["shutter_deg"], "rendered": round(got_shutter * 360, 3)})
        for sid in shot["subjects"]:
            rows = [(r["f"], (r.get("subjects") or {}).get(sid)) for r in frames]
            inframe = [f for f, s in rows if s and s.get("head_box") and _inside(s["head_box"])]
            share = len(inframe) / len(rows)
            frustum_q.append(share)
            if share < th["frustum_share"]:
                frustum_bad.append({**where, "subject": sid, "share": round(share, 3)})
            band = th["headroom"].get(shot["size"])
            heads = [s["head_box"][1] for _, s in rows if s and s.get("head_box")]
            if band and heads:
                gap = _median(heads)
                if not band[0] <= gap <= band[1]:
                    head_bad.append({**where, "subject": sid, "headroom": round(gap, 4), "band": band})
                else:
                    head_q.append(1.0 - abs(gap - (band[0] + band[1]) / 2) / max((band[1] - band[0]) / 2, 1e-9) * 0.5)
            eyes = [s["eye"] for _, s in rows if s and s.get("eye")]
            if eyes and sid == shot["subjects"][0]:
                ex, ey = _median([e[0] for e in eyes]), _median([e[1] for e in eyes])
                dx = 0.0 if shot["centered"] else min(abs(ex - 1 / 3), abs(ex - 2 / 3))
                dy = abs(ey - 1 / 3) if shot["size"] in ("MCU", "CU") else 0.0
                thirds.append({**where, "subject": sid, "eye": [round(ex, 4), round(ey, 4)],
                               "off": round(max(dx, dy), 4)})
            if sid in figures:
                low = [s["lowest_z"] for _, s in rows if s and s.get("lowest_z") is not None]
                if low and max(abs(z - scene["floor_z"]) for z in low) > th["ground_m"]:
                    ground_bad.append({**where, "subject": sid,
                                       "worst_m": round(max(abs(z - scene["floor_z"]) for z in low), 4)})
            dist = [(f, s["distance_m"]) for f, s in rows if s and s.get("distance_m")]
            target = cam["focus_on"] or (shot["subjects"][0] if shot["subjects"] else None)
            if cam["f_stop"] and sid == target and dist:
                by_f = {r["f"]: r for r in frames}
                blur = max(blur_px(by_f[f]["focal_mm"], by_f[f].get("f_stop") or cam["f_stop"], by_f[f]["focus_m"], d,
                                   by_f[f]["sensor_mm"], w) for f, d in dist)
                if blur > th["focus_blur_px"]:
                    focus_bad.append({**where, "subject": sid, "blur_px": round(blur, 2)})
            speed = [s.get("speed_px") or 0.0 for _, s in rows if s]
            if speed and want_shutter:
                streak = max(speed) * want_shutter
                if streak > th["streak_share"] * w:
                    streak_bad.append({**where, "subject": sid, "streak_px": round(streak, 1)})
    out.add("P01_lens", "blocker", not lens_bad, len(lens_bad), th["lens_tolerance"], lens_bad)
    subjects = any(s["subjects"] for s, _ in views)
    na = None if subjects else "no shot names subjects"
    out.add("P02_subject_in_frame", "blocker", None if na else not frustum_bad, len(frustum_bad) if not na else None,
            th["frustum_share"], frustum_bad, reason=na, quality=min(frustum_q) if frustum_q else None)
    out.add("P03_headroom", "blocker", None if na else not head_bad, len(head_bad) if not na else None,
            "the size's band", head_bad, reason=na, quality=min(head_q) if head_q else None)
    off = [t for t in thirds if t["off"] > th["thirds_tolerance"]]
    out.add("P04_thirds", "warning", None if not thirds else not off, len(off) if thirds else None,
            th["thirds_tolerance"], off or thirds, reason=None if thirds else "no subject's eyes were dumped")
    lined = any((scene["scenes"].get(s["scene"] or "") or {}).get("line_of_action") and s["axis_side"] for s, _ in views)
    pairs = []
    for (sa, da), (sb, db) in zip(views, views[1:]):
        pairs.append((sa, _ends(sa, da)[1], sb, _ends(sb, db)[0]))
    axis_cut, eye_cut, dir_cut, counts = continuity(pairs, scene["scenes"], aspect, th["axis_on_m"],
                                                    th["screen_speed_min_px"], fps)
    axis_all = axis_bad + [{"cut": True, **x} for x in axis_cut]
    any_axis = lined or counts["axis"]
    out.add("P05_axis_180", "blocker", None if not any_axis else not axis_all, len(axis_all) if any_axis else None,
            "same side", axis_all, reason=None if any_axis else "no scene declares a line of action")
    eye_in = []
    looked = 0
    for shot, dumped in views:
        for look in shot["looks"]:
            for r in dumped["frames"][:: max(1, len(dumped["frames"]) // 8)]:
                s = (r.get("subjects") or {}).get(look["who"]) or {}
                if not s.get("facing_world") or not s.get("head_world"):
                    continue
                gaze, face = _gaze(r, look, aspect), screen_dir(r, s["head_world"], s["facing_world"], aspect)
                if gaze and face:
                    looked += 1
                    if gaze != face:
                        eye_in.append({**_where(shot["id"], r["f"], r["f"], fps), "look": look})
                        break
    eye_all = eye_in + [{"cut": True, **x} for x in eye_cut]
    any_eye = looked or counts["eyeline"]
    out.add("P06_eyeline", "blocker", None if not any_eye else not eye_all, len(eye_all) if any_eye else None,
            "toward the target", eye_all, reason=None if any_eye else "no shot declares looks that were dumped")
    exposure = []
    measured = 0
    for shot, dumped in views:
        for f, path in sorted((dumped.get("renders") or {}).items(), key=lambda kv: int(kv[0])):
            st = stats.get(path)
            if not st:
                exposure.append({**_where(shot["id"], int(f), int(f), fps), "frame": path, "problem": "not read"})
                continue
            measured += 1
            lo, hi = th["exposure_median"]
            problems = [p for p, bad in (("clipped highlights", st["clip_hi"] > th["exposure_clip_hi"]),
                                         ("crushed shadows", st["clip_lo"] > th["exposure_clip_lo"]),
                                         ("median out of range", not lo <= st["p50"] <= hi)) if bad]
            if problems:
                exposure.append({**_where(shot["id"], int(f), int(f), fps), "frame": path, "problem": problems,
                                 "stats": {k: round(v, 4) for k, v in st.items()}})
    rendered = measured or exposure
    out.add("P07_exposure", "blocker", None if not rendered else not exposure, len(exposure) if rendered else None,
            {"clip_hi": th["exposure_clip_hi"], "clip_lo": th["exposure_clip_lo"], "median": th["exposure_median"]},
            exposure, reason=None if rendered else "no frame was rendered")
    out.add("P08_motion_blur", "blocker", not shutter_bad, len(shutter_bad), "shutter_deg / 360", shutter_bad)
    out.add("P09_ground", "blocker", None if not figures else not ground_bad, len(ground_bad) if figures else None,
            th["ground_m"], ground_bad, reason=None if figures else "no figures")
    out.add("P10_camera_clear", "blocker", not inside, len(inside), 0, inside)
    focused = any(s["camera"]["f_stop"] for s, _ in views)
    out.add("P11_focus_blur", "warning", None if not focused else not focus_bad, len(focus_bad) if focused else None,
            th["focus_blur_px"], focus_bad, reason=None if focused else "no shot sets an f-stop")
    out.add("P12_camera_jerk", "warning", not jerk_bad, len(jerk_bad), th["camera_jerk"], jerk_bad)
    out.add("P13_blur_streak", "warning", not streak_bad, len(streak_bad), th["streak_share"], streak_bad)
    out.add("P14_screen_direction", "blocker", None if not counts["direction"] else not dir_cut,
            len(dir_cut) if counts["direction"] else None, "same side", dir_cut,
            reason=None if counts["direction"] else "no subject moves across a cut of one scene")
    picture_checks(out, scene, match)
    hair_check(out, dump)
    for shot, dumped in views:
        out.events.append(out.rr.event(shot["frame_in"] / fps, "shot.measured", shot["id"],
                                       {"frames": len(dumped["frames"]), "renders": len(dumped.get("renders") or {})},
                                       frame=shot["frame_in"]))
    extra = {"previs": {"shots": len(views), "frames": sum(len(d["frames"]) for _, d in views),
                        "tier": dump.get("tier"), "engine": dump.get("engine")}}
    return out.rows, out.quality, th, extra, out.events


def _inside(box: Sequence[float]) -> bool:
    return box[0] >= 0 and box[1] >= 0 and box[2] <= 1 and box[3] <= 1


# -- the matte checks -------------------------------------------------------------------------------------------------

def _horizon_at(line: tuple[float, float], u: float) -> float:
    return line[0] + (line[1] - line[0]) * u


def matte_checks(matte: Mapping[str, Any], dump: Mapping[str, Any], sample: Callable[[float, float], Sequence[float]] | None,
                 thresholds: Mapping[str, Any] | None = None, cells: Sequence[Mapping[str, Any]] | None = None):
    """``(checks, quality, thresholds, extra, events)`` for a validated matte against its dump; ``sample(u, v)`` reads
    the rendered picture's sRGB colour (0..1) at a point of the frame (None when nothing was rendered); ``cells`` are
    the picture and its painting side by side (``painting_cells``)."""
    th = {**THRESHOLDS, **(thresholds or {})}
    w, h, aspect = _dims(dump)
    out = Checks(24)
    frame = (dump.get("shots") or [{}])[0].get("frames", [{}])[0]
    if not frame.get("matrix_world"):
        out.add("X00_camera_dumped", "blocker", False, None, "a camera", reason="the dump holds no camera")
        return out.rows, out.quality, th, {}, out.events
    line = horizon_line(frame, aspect)
    if line is None:
        out.add("X01_horizon", "blocker", None, None, th["horizon_px"], reason="the camera looks straight up or down")
    else:
        bad, seen, worst = [], 0, 0.0
        for layer in matte["layers"]:
            if layer["horizon_y"] is None:
                continue
            seen += 1
            off = max(abs(layer["horizon_y"][0] - line[0] * h), abs(layer["horizon_y"][1] - line[1] * h))
            worst = max(worst, off)
            if off > th["horizon_px"]:
                bad.append({"layer": layer["id"], "painted": layer["horizon_y"],
                            "camera": [round(line[0] * h, 2), round(line[1] * h, 2)], "off_px": round(off, 2)})
        # The value is the reading in the limit's units (the worst gap in pixels), never a count of layers: a judge's
        # hint reads value against limit for its direction (farm loop cell, 14 Dec: "reads 1 against 2, drive it up").
        out.add("X01_horizon", "blocker", None if not seen else not bad, round(worst, 2) if seen else None, th["horizon_px"],
                bad, reason=None if seen else "no layer gives its painted horizon")
    bad, seen = [], 0
    for layer in matte["layers"]:
        for vp in layer["vanishing_points"]:
            seen += 1
            x, y = vp["px"]
            if vp["direction"] is not None:
                want = project_direction(frame, vp["direction"], aspect)
                off = None if want is None else math.hypot(x - want[0] * w, y - want[1] * h)
                what = "the camera's vanishing point of its direction"
            else:
                off = None if line is None else abs(y - _horizon_at(line, x / w) * h)
                what = "the camera's horizon"
            if off is None or off > th["vp_share"] * w:
                bad.append({"layer": layer["id"], "px": vp["px"], "against": what,
                            "off_px": None if off is None else round(off, 2)})
    out.add("X02_vanishing_points", "blocker", None if not seen else not bad, len(bad) if seen else None,
            th["vp_share"], bad, reason=None if seen else "no layer gives its vanishing points")
    figures = (dump.get("figures") or {})
    cam_z = _location(frame)[2] - matte["ground_z"]
    scale_bad, feet_bad, measured, scale_worst = [], [], 0, 0.0
    layers = {la["id"]: la for la in matte["layers"]}
    for fig in matte["figures"]:
        d = figures.get(fig["id"])
        if not d or not d.get("feet") or not d.get("head"):
            scale_bad.append({"figure": fig["id"], "problem": "not dumped"})
            continue
        measured += 1
        if abs((d.get("lowest_z", matte["ground_z"]) - matte["ground_z"])) > th["feet_share"] * fig["height_m"]:
            feet_bad.append({"figure": fig["id"], "lowest_z": d.get("lowest_z")})
        painted = layers.get(fig["stands_on"] or "", {}).get("horizon_y")
        hv = None
        if painted is not None:
            hv = (painted[0] + (painted[1] - painted[0]) * d["feet"][0]) / h
        elif line is not None:
            hv = _horizon_at(line, d["feet"][0])
        tall = d["feet"][1] - d["head"][1]
        if hv is None or tall <= 0 or cam_z <= 0:
            scale_bad.append({"figure": fig["id"], "problem": "no horizon or the figure is not upright on screen"})
            continue
        ratio = (d["feet"][1] - hv) / tall
        want = cam_z / d.get("height_m", fig["height_m"])
        scale_worst = max(scale_worst, abs(ratio - want) / want)
        if abs(ratio - want) > th["figure_scale"] * want:
            scale_bad.append({"figure": fig["id"], "horizon_crosses_at": round(ratio, 4), "camera_height_over_figure":
                              round(want, 4), "against": "painted horizon" if painted is not None else "camera horizon"})
    has = bool(matte["figures"])
    unmeasured = any("problem" in b for b in scale_bad)   # a figure with no reading has no gap to give
    out.add("X03_figure_scale", "blocker", None if not has else not scale_bad,
            (len(scale_bad) if unmeasured else round(scale_worst, 4)) if has else None,
            th["figure_scale"], scale_bad, reason=None if has else "no figures")
    out.add("X04_feet_on_ground", "blocker", None if not measured else not feet_bad, len(feet_bad) if measured else None,
            th["feet_share"], feet_bad, reason=None if measured else "no figure was dumped")
    seams, measured_edges = [], 0
    for layer in matte["layers"]:
        quad = ((dump.get("layers") or {}).get(layer["id"]) or {}).get("quad")
        for side in layer["seams"]:
            if quad is None or sample is None:
                seams.append({"layer": layer["id"], "side": side, "problem": "not rendered"})
                continue
            de = _edge_delta_e(quad, side, sample, w, h)
            if de is None:
                continue
            measured_edges += 1
            if de > th["seam_delta_e"]:
                seams.append({"layer": layer["id"], "side": side, "delta_e": round(de, 2)})
    declared = any(la["seams"] for la in matte["layers"])
    out.add("X05_seams", "blocker", None if not declared else not seams, len(seams) if declared else None,
            th["seam_delta_e"], seams, reason=None if declared else "no layer declares a seam")
    keyed = [la for la in matte["layers"] if la["key_azimuth_deg"] is not None]
    gap = lambda la: abs((la["key_azimuth_deg"] - matte["key"]["azimuth_deg"] + 180) % 360 - 180)  # noqa: E731
    off = [{"layer": la["id"], "painted": la["key_azimuth_deg"], "key": matte["key"]["azimuth_deg"]}
           for la in keyed if gap(la) > th["key_deg"]]
    out.add("X06_key_light", "warning", None if not keyed else not off, round(max(map(gap, keyed)), 2) if keyed else None,
            th["key_deg"], off,
            reason=None if keyed else "no layer gives the sun it was painted under")
    projected, stretched = [la for la in matte["layers"] if la.get("geometry")], []
    for layer in projected:
        facts = ((dump.get("layers") or {}).get(layer["id"]) or {}).get("projected")
        if not isinstance(facts, Mapping):
            stretched.append({"layer": layer["id"], "problem": "not dumped"})
        elif facts.get("grazing", 0) > th["projection_grazing"] or facts.get("in_view", 1) < th["projection_in_view"]:
            stretched.append({"layer": layer["id"], "grazing": facts.get("grazing"), "in_view": facts.get("in_view")})
    out.add("X07_projection", "warning", None if not projected else not stretched, len(stretched) if projected else None,
            th["projection_grazing"], stretched, reason=None if projected else "no layer is projected on geometry")
    off, compared = painting_lost(cells or [], dump, th["painting_delta_e"])
    share = len(off) / compared if compared else None
    out.add("X08_painting_kept", "blocker", None if share is None else share <= th["painting_off_share"],
            None if share is None else round(share, 4), th["painting_off_share"],
            [] if share is None or share <= th["painting_off_share"] else
            [{"off_px": [round(min(c[0] for c in off) / GRID[0] * w), round(min(c[1] for c in off) / GRID[1] * h),
                         round((max(c[0] for c in off) + 1) / GRID[0] * w), round((max(c[1] for c in off) + 1) / GRID[1] * h)],
              "cells": len(off), "of": compared}],
            reason=None if compared else "no picture was compared with the painting")
    for row in out.rows:        # one still: whatever a check names is there at second 0
        row["where"] = [{"t0": 0.0, "t1": 0.0, **spot} for spot in row["where"]]
    stood = [f["id"] for f in matte["figures"] if _shadow_seen(frame, matte, f, aspect)]
    lit = cells is not None and stood and matte["key"]["energy"] > 0 and matte["key"]["elevation_deg"] > 0
    out.add("X09_shadow", "warning", bool(dump.get("shade")) if lit else None, len(dump.get("shade") or []) if lit else None, 1,
            [] if not lit or dump.get("shade") else [{"figures": stood}],
            reason=None if lit else "no figure stands on ground in view under a sun")
    extra = {"matte": {"painting_compared": compared, "layers": len(matte["layers"]), "figures": len(matte["figures"]), "seams_measured": measured_edges,
                       "horizon": None if line is None else [round(line[0] * h, 2), round(line[1] * h, 2)]}}
    return out.rows, out.quality, th, extra, out.events


def _shadow_seen(frame: Mapping[str, Any], matte: Mapping[str, Any], fig: Mapping[str, Any], aspect: float) -> bool:
    """Whether the ground just behind a figure, away from the sun, is in view: there its shadow must be."""
    az, el = (math.radians(matte["key"][k]) for k in ("azimuth_deg", "elevation_deg"))
    far = 0.4 * fig["height_m"] / max(0.05, math.tan(max(0.01, el)))
    spot = project(frame, [fig["location"][0] - math.cos(az) * far, fig["location"][1] - math.sin(az) * far, matte["ground_z"]], aspect)
    return spot is not None and 0.02 < spot[0] < 0.98 and 0.02 < spot[1] < 0.98


def painting_lost(cells: Sequence[Mapping[str, Any]], dump: Mapping[str, Any], limit: float):
    """``(cells that are not the painting, how many were compared)``. A cell inside a figure's box on screen is left out.
    Where a figure's shadow lies the painting may be darker, down to what a full shadow leaves, in its own colour."""
    across, down = GRID
    boxes = [f["box"] for f in (dump.get("figures") or {}).values() if f.get("box")]
    shade = {(x, y) for y, first, last in dump.get("shade") or [] for x in range(first - 1, last + 2)}
    shade |= {(x, y + step) for x, y in shade for step in (-1, 1)}
    off, compared = [], 0
    for cell in cells:
        x, y = cell["at"]
        if any(b[0] * across - 2 <= x <= b[2] * across + 1 and b[1] * down - 2 <= y <= b[3] * down + 1 for b in boxes):
            continue
        compared += 1
        floor = 1 - SHADOW_DEPTH if (x, y) in shade else 1.0
        for painted, low, high in cell["painted"]:
            full = sum(_light(painted))
            left = min(1.0, max(floor, sum(_light(cell["got"])) / full)) if full > 1e-6 else 1.0
            if delta_e(cell["got"], _screen([c * left for c in _light(painted)])) <= limit:
                break
            if all(a * floor - 0.02 <= g <= b + 0.02 for a, g, b in zip(low, cell["got"], high)):   # an edge in the painting
                break
        else:
            off.append((x, y))
    return off, compared


def _edge_delta_e(quad: Sequence[Sequence[float]], side: str, sample: Callable, w: int, h: int) -> float | None:
    """The median delta E (CIE76) across one card edge: points along the side where it lies inside the frame, each
    compared 3 pixels inside the card with 3 pixels outside. None when the side is out of frame. ``quad`` is the card's
    corners on screen: bottom-left, bottom-right, top-right, top-left."""
    corners = {"bottom": (0, 1), "right": (1, 2), "top": (2, 3), "left": (3, 0)}[side]
    a, b = quad[corners[0]], quad[corners[1]]
    cx, cy = sum(p[0] for p in quad) / 4, sum(p[1] for p in quad) / 4
    values = []
    for i in range(1, 32):
        t = i / 32
        u, v = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        nx, ny = cx - u, cy - v
        n = math.hypot(nx * w, ny * h)
        if n < 1e-9:
            continue
        ix, iy = u + nx / n * 3, v + ny / n * 3
        ox, oy = u - nx / n * 3, v - ny / n * 3
        if not all(0 <= x <= 1 for x in (ix, iy, ox, oy)):
            continue
        values.append(delta_e(sample(ix, iy), sample(ox, oy)))
    return _median(values) if values else None


def _light(rgb: Sequence[float]) -> list[float]:
    """An sRGB colour as amounts of light, 0..1."""
    return [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in (max(0.0, min(1.0, c)) for c in rgb[:3])]


def _screen(light: Sequence[float]) -> list[float]:
    """Amounts of light as the sRGB colour a screen shows."""
    return [12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055 for c in light]


def _lab(rgb: Sequence[float]) -> tuple[float, float, float]:
    r, g, b = _light(rgb)
    x, y, z = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047, 0.2126 * r + 0.7152 * g + 0.0722 * b, \
        (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883

    def f(t):
        return t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    fx, fy, fz = f(x), f(y), f(z)
    return 116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)


def delta_e(a: Sequence[float], b: Sequence[float]) -> float:
    """CIE76 delta E between two sRGB colours in 0..1."""
    la, lb = _lab(a), _lab(b)
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(la, lb)))


def pixel_stats(pixels: Sequence[Sequence[float]]) -> dict[str, float]:
    """Luminance of sRGB pixels in 0..1 (Rec. 709 weights on the encoded values): p01, p50, p99 and the shares
    clipped high (at least 0.98) and low (at most 0.02)."""
    lum = sorted(0.2126 * p[0] + 0.7152 * p[1] + 0.0722 * p[2] for p in pixels)
    n = max(1, len(lum))
    return {"p01": _percentile(lum, 0.01), "p50": _percentile(lum, 0.5), "p99": _percentile(lum, 0.99),
            "clip_hi": sum(1 for v in lum if v >= 0.98) / n, "clip_lo": sum(1 for v in lum if v <= 0.02) / n}


# -- the op's two halves around Blender (``tool_run.py previs_render`` and ``matte_render``) -------------------------

OPS = ("previs.render", "matte.render")
RENDERS = ("keys", "all", "none")
#: The most frames one previs.render call renders (every frame is still dumped and checked).
MAX_RENDERS = 64
#: The most frames of guiding video one call renders over all its shots; frames in which nothing moves are drawn once.
MAX_GUIDE_FRAMES = 480


class PrevisFailure(Exception):
    """A call that cannot run: its message starts with the error code."""


def prepare(op: str, params: Mapping[str, Any], inputs: Sequence[str]) -> dict[str, Any]:
    """The validated scene or matte of a call, every file it names among the call's ``inputs``, or
    ``PrevisFailure``. ``params``: ``scene`` (the .json input), ``tier``, ``render``, ``samples``, ``frames`` (more
    frames to render, a storyboard panel's say)."""
    import json  # noqa: PLC0415
    from pathlib import Path  # noqa: PLC0415
    try:
        raw = json.loads(Path(params["scene"]).read_text(encoding="utf-8"))
    except (OSError, ValueError, KeyError) as error:
        raise PrevisFailure(f"SCENE_INVALID the scene is not readable JSON: {error}") from None
    try:
        doc = validate_matte(raw) if op == "matte.render" else validate_scene(raw)
    except SceneError as error:
        raise PrevisFailure(f"SCENE_INVALID {error}") from None
    missing = [name for name in scene_files(doc) if name not in set(inputs)]
    if missing:
        raise PrevisFailure(f"SCENE_INVALID {missing[0]} is named by the scene and is not one of the call's inputs")
    tier = params.get("tier") or ("lit" if op == "matte.render" else "clay")
    render = params.get("render") or "keys"
    if tier not in TIERS or render not in RENDERS:
        raise PrevisFailure(f"SCENE_INVALID tier is one of {', '.join(TIERS)} and render one of {', '.join(RENDERS)}")
    extra = sorted({int(f) for f in params.get("frames") or []})
    if op == "matte.render" and extra:
        raise PrevisFailure("SCENE_INVALID a matte renders its one frame: params.frames is for previs.render")
    inside = {f for s in doc.get("shots") or [] for f in range(s["frame_in"], s["frame_out"] + 1)}
    if any(f not in inside for f in extra):
        raise PrevisFailure("SCENE_INVALID params.frames lists frames inside the scene's shots")
    planned = 0 if op == "matte.render" else sum(
        len(({*range(s["frame_in"], s["frame_out"] + 1)} if render == "all" else
             {s["frame_in"], (s["frame_in"] + s["frame_out"]) // 2, s["frame_out"]} if render == "keys" else set())
            | {f for f in extra if s["frame_in"] <= f <= s["frame_out"]}) for s in doc["shots"])
    guides = bool(params.get("guides"))
    if guides and op == "matte.render":
        raise PrevisFailure("SCENE_INVALID a matte has no shots: params.guides is for previs.render")
    covered = sum(s["frame_out"] - s["frame_in"] + 1 for s in doc.get("shots") or [])
    if guides and covered > MAX_GUIDE_FRAMES:
        raise PrevisFailure(f"RENDER_LIMIT the shots cover {covered} frames, past the {MAX_GUIDE_FRAMES} of guiding video "
                            "a call renders: split the shots across calls")
    if planned > MAX_RENDERS:
        raise PrevisFailure(f"RENDER_LIMIT the call would render {planned} frames, past {MAX_RENDERS}: render keys "
                            "and name the frames you need, or split the shots across calls")
    return {"doc": doc, "tier": tier, "render": render, "samples": int(params.get("samples") or 0), "frames": extra,
            "guides": guides}


def _pixels(path: str, size: tuple[int, int] = (160, 90)) -> list[tuple[float, float, float]]:
    from PIL import Image  # noqa: PLC0415 - the gfx interpreter's Pillow
    with Image.open(path) as image:
        small = image.convert("RGB").resize(size)
        return [(r / 255, g / 255, b / 255) for r, g, b in small.getdata()]


def painting_cells(matte: Mapping[str, Any], picture: str) -> list[dict[str, Any]]:
    """The rendered matte beside its painting on ``GRID``, the painting laid together here from the layers' own files:
    ``{"at": [x, y], "got": sRGB, "painted": [[colour, darkest and lightest channel values of the cells around it], ...]}``.
    A layer projected on geometry covers only what its geometry covers, so a cell may show the painting with it or
    without it. Cells on a layer's soft edge are left out."""
    from PIL import Image  # noqa: PLC0415
    haze, (across, down) = matte.get("atmosphere"), GRID
    layers = sorted(matte["layers"], key=lambda la: -la["depth_m"])
    ways = [layers] + ([[la for la in layers if not la.get("geometry")]] if any(la.get("geometry") for la in layers) else [])
    small = {}
    for layer in layers:
        with Image.open(layer["image"]) as image:
            rows = image.convert("RGBA").resize(GRID, Image.Resampling.BOX).getdata()
        k = 1 - math.exp(-haze["density"] * layer["depth_m"]) if haze else 0.0
        small[layer["id"]] = [(a, _screen([c + (t - c) * k for c, t in zip(_light([r / 255, g / 255, b / 255]), haze["color"])])
                               if k else [r / 255, g / 255, b / 255]) for r, g, b, a in rows]
    paintings = []
    for way in ways:
        laid: list[Any] = [None] * (across * down)
        for layer in way:
            for i, (alpha, colour) in enumerate(small[layer["id"]]):
                if alpha > 5:
                    laid[i] = colour if alpha >= 250 else None
        paintings.append(laid)
    with Image.open(picture) as image:
        got = list(image.convert("RGB").resize(GRID, Image.Resampling.BOX).getdata())
    cells = []
    for i, rgb in enumerate(got):
        x, y = i % across, i // across
        painted = []
        for laid in paintings:
            if laid[i] is not None:
                near = [c for v in range(max(0, y - 1), min(down, y + 2)) for u in range(max(0, x - 1), min(across, x + 2))
                        if (c := laid[v * across + u]) is not None]
                painted.append([laid[i], [min(c) for c in zip(*near)], [max(c) for c in zip(*near)]])
        if painted:
            cells.append({"at": [x, y], "got": [c / 255 for c in rgb], "painted": painted})
    return cells


def _sampler(path: str) -> Callable[[float, float], tuple[float, float, float]]:
    from PIL import Image  # noqa: PLC0415
    image = Image.open(path).convert("RGB")
    w, h = image.size

    def sample(u: float, v: float) -> tuple[float, float, float]:
        r, g, b = image.getpixel((min(w - 1, max(0, int(u * w))), min(h - 1, max(0, int(v * h)))))
        return r / 255, g / 255, b / 255
    return sample


def score(op: str, prepared: Mapping[str, Any], out: str, scene_input: str, op_folder: str | None) -> dict[str, Any]:
    """Reads ``<out>/dump.json`` and the frames Blender wrote, runs the op's checks and writes ``<out>/metrics.json``
    (and its copy and events in ``op_folder``); returns the metrics."""
    import hashlib  # noqa: PLC0415
    import json  # noqa: PLC0415
    from pathlib import Path  # noqa: PLC0415
    rr = run_record_module()
    try:
        dump = json.loads((Path(out) / "dump.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise PrevisFailure(f"RENDER_FAILED Blender wrote no readable dump.json: {error}") from None
    if dump.get("schema") != DUMP_SCHEMA:
        raise PrevisFailure(f"RENDER_FAILED dump.json is not {DUMP_SCHEMA}")
    doc = prepared["doc"]
    if op == "matte.render":
        picture = Path(out) / "matte.png"
        checks, quality, th, extra, events = matte_checks(doc, dump, _sampler(str(picture)) if picture.is_file() else None,
                                                           cells=painting_cells(doc, str(picture)) if picture.is_file() else None)
    else:
        stats = {}
        for shot in dump["shots"]:
            for name in (shot.get("renders") or {}).values():
                if (Path(out) / name).is_file():
                    stats[name] = pixel_stats(_pixels(str(Path(out) / name)))
        compared = Path(out) / "match.json"
        match = json.loads(compared.read_text(encoding="utf-8")) if compared.is_file() else None
        checks, quality, th, extra, events = previs_checks(doc, dump, stats, match=match)
    inputs = {scene_input: hashlib.sha256(Path(scene_input).read_bytes()).hexdigest()}
    for name in scene_files(doc):
        inputs[name] = hashlib.sha256(Path(name).read_bytes()).hexdigest()
    code = hashlib.sha256()
    for path in (Path(__file__), Path(__file__).with_name("previs_build.py"), Path(rr.__file__)):
        if path.is_file():
            code.update(path.read_bytes())
    metrics = rr.metrics_doc(op, inputs=inputs, thresholds=th, checks=checks, code_digest=code.hexdigest(),
                             quality=quality, extra={**extra, "tier": prepared["tier"], "engine": dump.get("engine"),
                                                     "blender": dump.get("blender")})
    problems = rr.metrics_problems(metrics)
    if problems:
        raise PrevisFailure(f"CHECKS_BROKEN the report breaks its rules: {problems[0]}")
    text = json.dumps(metrics, sort_keys=True, indent=1) + "\n"
    (Path(out) / "metrics.json").write_text(text)
    if op_folder and Path(op_folder).is_dir():
        (Path(op_folder) / "metrics.json").write_text(text)
        rows = [*events, rr.event(0, "previs.scored", op, {"score": metrics["score"], "verdict": metrics["verdict"]})]
        (Path(op_folder) / "events.jsonl").write_text(rr.events_text(rows[: rr.EVENTS_MAX]))
    return metrics
