"""People performance in plain numpy: a second motion on part of a body, gestures, a gesture check and face expressions.

``layer`` (``motion.layer``) puts a second motion on a bone set of a first one: a wave on a walk. Both are read as each
joint's change from its own rest in its parent's frame; ``override`` blends the layer's change in by weight, ``additive``
adds the layer's change since its own first frame on top of the base's. The weight fades in and out over ``fade``
frames, so the base's feet, hips and travel stay as they were outside the mask.

``gesture`` (``motion.gesture``) places gestures of the built-in set (``GESTURES``: written here, CC0, no captured
data) on a base motion: at the times a cue list names, or on the stressed words of a transcript (the longest words,
the stroke, the hand's lowest point, on the word's start, the preparation rising into it). A gesture is an aim of the upper and
lower arm in the body's own frame (front, out to its side, up), found every frame from the chest's turn, so it follows
the walk it rides on; an oscillation swings the forearm (a wave) or turns the head (a nod).

``measure`` (``measure.gesture``) reads a motion back: where each wrist is against its shoulder, the spans it is raised,
the swings inside them, and the root's speed inside and outside every planned gesture; a plan's gestures are judged.

``expression`` (``face.expression``) writes ``render.face_curves.v1`` with ARKit channel names from named expressions at
times, blinks and gaze, and lays a mouth file (``face.visemes`` or ``face.from_audio``) on top of it.
"""
from __future__ import annotations

import json
import math
import random
import sys
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

HERE = Path(__file__).resolve().parent
LAYER_SCHEMA = "render.motion_layer_report.v1"
GESTURE_SCHEMA = "render.gesture_plan.v1"
MEASURE_SCHEMA = "render.gesture_measure.v1"
FACE_SCHEMA = "render.face_curves.v1"
MOST_LAYERS = 64
MOST_SECONDS = 600.0


class Absent(Exception):
    """The image lacks what the call needs (the motion library for strips)."""


class Refusal(ValueError):
    """The call cannot be run as asked."""


class Failure(ValueError):
    """The inputs gave no answer worth using."""


def _module(name: str) -> Any:
    """A module beside this file, loaded by path once (tool_run runs Python with ``-I``)."""
    if name not in sys.modules:
        import importlib.util  # noqa: PLC0415

        spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
    return sys.modules[name]


mc = _module("motion_core")

# -- bones -------------------------------------------------------------------------------------------------------------

#: The bone sets a layer may take, in the library's (game_engine) names; a motion named another way is read through the
#: first of ``motion_core.MAPS`` whose names it carries.
MASKS: dict[str, tuple[str, ...]] = {
    "upper_body": ("spine_02", "spine_03", "neck_01", "head", "clavicle_l", "upperarm_l", "lowerarm_l", "hand_l",
                   "clavicle_r", "upperarm_r", "lowerarm_r", "hand_r"),
    "arms": ("clavicle_l", "upperarm_l", "lowerarm_l", "hand_l", "clavicle_r", "upperarm_r", "lowerarm_r", "hand_r"),
    "left_arm": ("clavicle_l", "upperarm_l", "lowerarm_l", "hand_l"),
    "right_arm": ("clavicle_r", "upperarm_r", "lowerarm_r", "hand_r"),
    "head": ("neck_01", "head"),
}


def names_map(names: Sequence[str]) -> dict[str, str]:
    """game_engine name to the motion's own, from the first map whose bones the motion carries."""
    have = set(names)
    for table in mc.MAPS.values():
        if set(table.values()) <= have:
            return dict(table)
    missing = sorted(set(mc.GAME_ENGINE_CORE) - have)
    raise Refusal("the motion's bones follow no known naming (game_engine, cmu, mixamo, rigify, vroid, vrm); "
                  f"missing for game_engine: {', '.join(missing[:6])}")


# -- reading and writing motions -----------------------------------------------------------------------------------------

def read_motion(path: str, tools: Mapping[str, str], fps: float | None = None) -> Any:
    """A ``.bvh`` file, or ``motion.match``'s strips (``.json``) joined on the image's motion library."""
    p = Path(path)
    try:
        if p.suffix.lower() == ".bvh":
            m = mc.bvh_motion(p.read_text(encoding="ascii", errors="replace"))
        elif p.suffix.lower() == ".json":
            folder = tools.get("motion")
            if not folder or not (Path(folder) / "library.npz").is_file():
                raise Absent("this engine has no motion library, which strips name (the Docker image carries it)")
            ml = _module("motion_library")
            try:
                doc = json.loads(p.read_text())
                m = ml.assemble(ml.Library(folder), doc)
            except (ValueError, ml.LibraryError) as error:
                raise Refusal(f"{p.name}: {error}") from None
        else:
            raise Refusal(f"{p.name}: a motion is a .bvh file or motion.match's strips.json")
    except mc.MotionError as error:
        raise Refusal(f"{p.name}: {error}") from None
    if m.frames / m.fps > MOST_SECONDS:
        raise Refusal(f"{p.name} runs over {MOST_SECONDS:.0f} s")
    return mc.resample(m, fps) if fps and abs(fps - m.fps) > 1e-6 else m


def _parent_rot(m: Any, rot: np.ndarray, k: int) -> np.ndarray:
    p = m.parents[k]
    return rot[:, p] if p >= 0 else np.broadcast_to(np.eye(3), rot[:, k].shape)


def rest_local(m: Any) -> np.ndarray:
    """Each joint's rest rotation in its parent's rest frame (J x 3 x 3)."""
    out = np.empty_like(m.rest_rot)
    for k, p in enumerate(m.parents):
        out[k] = m.rest_rot[k] if p < 0 else m.rest_rot[p].T @ m.rest_rot[k]
    return out


def changes(m: Any) -> np.ndarray:
    """Each joint's change from rest in its own rest frame, every frame (F x J x 3 x 3)."""
    rl = rest_local(m)
    out = np.empty_like(m.rot)
    for k in range(len(m.names)):
        local = np.swapaxes(_parent_rot(m, m.rot, k), -1, -2) @ m.rot[:, k]
        out[:, k] = rl[k].T[None] @ local
    return out


def rebuild(m: Any, q: np.ndarray) -> Any:
    """A motion from its changes (``changes``), the root's path kept."""
    rl = rest_local(m)
    rot = np.empty_like(q)
    for k, p in enumerate(m.parents):
        local = rl[k][None] @ q[:, k]
        rot[:, k] = local if p < 0 else rot[:, p] @ local
    pos = mc.place(m.names, m.parents, m.rest_pos, m.rest_rot, rot, m.pos[:, 0])
    return mc.Motion(names=m.names, parents=m.parents, fps=m.fps, rest_pos=m.rest_pos, rest_rot=m.rest_rot, rot=rot,
                     pos=pos, ends=m.ends)


def slerp(a: np.ndarray, b: np.ndarray, t: np.ndarray) -> np.ndarray:
    """Rotation matrices from ``a`` toward ``b`` by ``t`` (each 0 to 1), along the shorter arc."""
    qa, qb = mc.mat_to_quat(a), mc.mat_to_quat(b)
    qb = np.where(np.sum(qa * qb, -1, keepdims=True) < 0, -qb, qb)
    dot = np.clip(np.sum(qa * qb, -1, keepdims=True), -1.0, 1.0)
    angle = np.arccos(dot)
    small = angle < 1e-5
    s = np.where(small, 1.0, np.sin(angle))
    t = np.asarray(t, float)[..., None]
    wa = np.where(small, 1 - t, np.sin((1 - t) * angle) / s)
    wb = np.where(small, t, np.sin(t * angle) / s)
    return mc.quat_to_mat(wa * qa + wb * qb)


def fade_used(fade: int, length: int) -> int:
    """A fade no longer than half its span: a longer one would start down before the weight was ever full."""
    return min(fade, max(1, length // 2)) if fade > 0 else 0


def envelope(frames: int, start: int, length: int, fade: int, weight: float, fall: int | None = None) -> np.ndarray:
    """A weight per frame: 0 outside ``start`` to ``start + length``, easing up over ``fade`` frames and down over ``fall``
    (``fade`` when not given)."""
    w, fade, fall = np.zeros(frames), fade_used(fade, length), fade_used(fade if fall is None else fall, length)
    for i in range(max(0, start), min(frames, start + length)):
        j = i - start
        w[i] = weight * min(1.0 if n <= 0 else _reach(edge / float(n)) for edge, n in ((j + 1, fade), (length - j, fall)))
    return w


#: A raised arm goes up elbow first and comes down shoulder first, the hand last: how much longer each joint's span is than
#: its layer's, in seconds, at the start and at the end. The upper arm has mostly fallen before the elbow opens; together
#: they passed through a straight arm swung out to the side. ``FALL_S`` is the least time a joint takes to come down; at a
#: layer's own third of a second the arm dropped like a cut string.
LEAD_S = {"clavicle": (-0.1, -0.16), "upperarm": (-0.1, -0.2), "lowerarm": (0.06, 0.12), "hand": (0.12, 0.2)}
FALL_S = 0.6
#: How people move their hands, read on 22 Dec 2026 from the three waves of the CMU Graphics Lab Motion Capture Database
#: (mocap.cs.cmu.edu, free for any use) that are in the motion library, one performer each, hand against shoulder. Calm, standing
#: (113_27): 0.55 s up, 0.5 s down, 2.5 m/s at most. Hand already up (111_37): 2.1 m/s at most, as it falls. Brisk (141_16):
#: 95 % of frames under 3.6 m/s, 5.4 once. The hand swings 2.3 to 4.5 times a second, the forearm 5 to 15 degrees to each side,
#: and the elbow stays below the shoulder. Meanwhile the chest turns 6 to 7 degrees, the waving shoulder 6 to 7, the other hand 9 to 17
#: with 4 to 5 cm of travel. A built gesture's hand stays under HAND_MPS; ``measure.gesture`` fails one past HAND_MOST_MPS.
HAND_MPS, HAND_MOST_MPS = 2.5, 3.6
#: A grown person's arm from shoulder to wrist (m).
ARM_M = 0.55
#: What a raised arm asks of the rest (degrees at full height): the chest leans away, the other shoulder drops, its own rises, and
#: the other arm swings off the body, ANSWER_S later than the hand.
LEAN_DEG, DROP_DEG, LIFT_DEG, SWING_DEG, ANSWER_S = 4.0, 3.0, 6.0, 6.0, 0.1


def arm_envelopes(m: Any, bones: Sequence[int], gmap: Mapping[str, str], start: int, length: int, fade: int,
                  weight: float) -> list[np.ndarray]:
    """One weight a bone: ``envelope``, with an arm's joints leading and trailing each other by ``LEAD_S``. A fade of
    0 is a cut and stays one, and so does a layer that starts or ends with the motion: there the joints have no room."""
    own = {gmap[b]: b for b in gmap}
    out = []
    for k in bones:
        part = own.get(m.names[k], "").rsplit("_", 1)[0]
        early, late = (int(round(s * m.fps)) if fade > 0 else 0 for s in LEAD_S.get(part, (0.0, 0.0)))
        a = start - early if start > 0 else start
        b = start + length + (late if start + length < m.frames else 0)
        if b - a < 2 * fade_used(fade, length):         # a short gesture keeps its full weight
            a, b = start, start + length
        fall = max(fade, int(round(FALL_S * m.fps))) if part in LEAD_S and fade > 0 and b < m.frames else fade
        out.append(envelope(m.frames, a, b - a, fade, weight, fall))
    return out


def arm_turns(m: Any, bones: Sequence[int], gmap: Mapping[str, str]) -> dict[int, np.ndarray]:
    """Each upper arm among ``bones`` (by its place there) and its own length as an axis in its frame: ``blend`` lets go
    of the turn about it first, so a falling forearm passes in front of the body and not out to the side."""
    out = {}
    for s in "rl":
        k, low = (m.names.index(gmap[f"{b}_{s}"]) for b in ("upperarm", "lowerarm"))
        if k in bones:
            along = m.rest_rot[k].T @ (m.rest_pos[low] - m.rest_pos[k])
            out[list(bones).index(k)] = along / np.linalg.norm(along)
    return out


def answer(m: Any, q: np.ndarray, gmap: Mapping[str, str], before: np.ndarray) -> None:
    """The body answers one arm that a layer raised: its own shoulder rises, the chest leans a little away from it, the other
    shoulder drops and the other arm swings off the body, by how much higher than ``before`` (the hands' heights, F x 2, right then left) it now is."""
    now = rebuild(m, q)
    hands = np.stack([now.pos[:, m.names.index(gmap[f"hand_{s}"]), 2] for s in "rl"], axis=1)
    reach = float(np.linalg.norm(m.rest_pos[m.names.index(gmap["hand_r"])] - m.rest_pos[m.names.index(gmap["upperarm_r"])]))
    up = np.array([[_smooth(v / (0.9 * reach)) for v in row] for row in hands - before])
    axes = body_axes(m, gmap)
    lean = up[:, 0] - up[:, 1]                              # to the left for a raised right arm
    after = int(round(ANSWER_S * m.fps))
    late = np.concatenate([np.full(after, lean[0]), lean])[:len(lean)]
    right, left = np.maximum(lean, 0), np.minimum(lean, 0)
    tops = np.stack([now.pos[:, m.names.index(gmap[f"upperarm_{s}"]), 2] for s in "rl"], axis=1)
    hang = np.clip((tops - hands) / (0.9 * reach), 0.0, 1.0)             # only an arm that hangs swings
    for bone, deg, w in (("spine_02", LEAN_DEG, late), ("clavicle_l", DROP_DEG, right), ("clavicle_r", DROP_DEG, left),
                         ("clavicle_r", LIFT_DEG, right), ("clavicle_l", LIFT_DEG, left),
                         ("upperarm_l", -SWING_DEG, np.maximum(late, 0) * hang[:, 1]), ("upperarm_r", -SWING_DEG, np.minimum(late, 0) * hang[:, 0])):
        k = m.names.index(gmap[bone])
        axis = m.rest_rot[k].T @ axes["front"]
        # about the body's front, a positive turn tips the left side down
        sign = 1.0 if float(np.cross(axes["front"], axes["left"]) @ axes["up"]) < 0 else -1.0
        for f in np.nonzero(np.abs(w) > 1e-4)[0]:
            q[f, k] = q[f, k] @ _axis_angle(axis, sign * math.radians(deg) * float(w[f]))


def _hand_heights(m: Any, q: np.ndarray, gmap: Mapping[str, str]) -> np.ndarray:
    return rebuild(m, q).pos[:, [m.names.index(gmap["hand_r"]), m.names.index(gmap["hand_l"])], 2]


def blend(base: Any, q: np.ndarray, layer_q: np.ndarray, bones: Sequence[int], w: Sequence[np.ndarray], mode: str,
          ref: np.ndarray | None = None, turns: Mapping[int, np.ndarray] | None = None) -> None:
    """``layer_q`` (F x len(bones)) into ``q`` in place by each bone's weight ``w[n]``: override toward it, or its change
    since ``ref`` added on. A bone in ``turns`` takes its turn about that axis by the weight's cube, the rest by the weight."""
    for n, k in enumerate(bones):
        target = layer_q[:, n]
        if mode == "additive":
            start = ref[n] if ref is not None else target[0]
            delta = start.T[None] @ target
            target = q[:, k] @ delta
        if turns and n in turns:
            still = np.broadcast_to(np.eye(3), target.shape)
            change = np.swapaxes(q[:, k], -1, -2) @ target
            quat = mc.mat_to_quat(change)
            about = (quat[:, 1:] @ turns[n])[:, None] * turns[n]
            turn = np.concatenate([quat[:, :1], about], axis=1)
            size = np.linalg.norm(turn, axis=1, keepdims=True)
            turn = mc.quat_to_mat(np.where(size > 1e-6, turn / np.maximum(size, 1e-6), [1.0, 0.0, 0.0, 0.0]))
            swing = change @ np.swapaxes(turn, -1, -2)
            q[:, k] = q[:, k] @ slerp(still, swing, w[n]) @ slerp(still, turn, np.asarray(w[n]) ** 3)
        else:
            q[:, k] = slerp(q[:, k], target, w[n])


# -- motion.layer -----------------------------------------------------------------------------------------------------

def _num(params: Mapping[str, Any], key: str, default: float, lo: float, hi: float) -> float:
    v = params.get(key, default)
    if v is None:
        return default
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not lo <= v <= hi:
        raise Refusal(f"{key} is a number from {lo:g} to {hi:g}")
    return float(v)


def _mask(params: Mapping[str, Any], default: str) -> str:
    mask = params.get("mask") or default
    if mask not in MASKS:
        raise Refusal(f"mask is one of {', '.join(MASKS)}")
    return mask


def _out(out: str | Path) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    return out


def _write_motion(m: Any, out: Path, name: str) -> None:
    (out / f"{name}.bvh").write_text(mc.write_bvh(m))
    feet = names_map(m.names)
    (out / "motion.json").write_text(json.dumps(mc.source_doc(m, (feet["ball_l"], feet["ball_r"]))))


def layer(params: Mapping[str, Any], tools: Mapping[str, str], out: str | Path = "out") -> dict[str, Any]:
    """``motion.layer``: ``out/layered.bvh``, ``out/motion.json`` and ``out/report.json``."""
    out = _out(out)
    base = read_motion(params["base"], tools)
    if bool(params.get("layer")) == bool(params.get("gesture")):
        raise Refusal("name one of layer (a .bvh or strips.json) and gesture (one of the built-in set)")
    at = _num(params, "at_s", 0.0, 0.0, MOST_SECONDS)
    start = int(round(at * base.fps))
    if start >= base.frames:
        raise Refusal(f"at_s {at:g} is past the base's end ({base.frames / base.fps:.2f} s)")
    weight = _num(params, "weight", 1.0, 0.0, 1.0)
    fade = int(_num(params, "fade", 8, 0, 60))
    gmap = names_map(base.names)
    q = changes(base)
    if params.get("gesture"):
        plan = [{"gesture": params["gesture"], "at_s": at, "weight": weight}]
        placed, _ = apply_gestures(base, q, plan, gmap, fade)
        mode, mask = "gesture", GESTURES[params["gesture"]]["mask"]
        report = {"layers": placed}
    else:
        mode = params.get("mode") or "override"
        if mode not in ("override", "additive"):
            raise Refusal("mode is override or additive")
        mask = _mask(params, "upper_body")
        top = read_motion(params["layer"], tools, base.fps)
        tmap = names_map(top.names)
        speed = _num(params, "speed", 1.0, 0.25, 4.0)
        if abs(speed - 1.0) > 1e-6:
            top.fps = top.fps * speed
            top = mc.resample(top, base.fps)
        tq = changes(top)
        loop = bool(params.get("loop"))
        length = base.frames - start if loop else min(top.frames, base.frames - start)
        idx = (np.arange(length) % top.frames) if loop else np.arange(length)
        bones = [base.names.index(gmap[b]) for b in MASKS[mask]]
        tbones = [top.names.index(tmap[b]) for b in MASKS[mask]]
        # outside the layer's own frames a trailing joint holds the layer's first or last pose
        at_frame = np.arange(base.frames) - start
        lq = tq[(at_frame % top.frames) if loop else np.clip(at_frame, 0, length - 1)][:, tbones]
        w = envelope(base.frames, start, length, fade, weight)
        high = _hand_heights(base, q, gmap)
        blend(base, q, lq, bones, arm_envelopes(base, bones, gmap, start, length, fade, weight), mode, tq[0][tbones],
              arm_turns(base, bones, gmap) if fade > 0 else None)
        if mode == "override" and mask in ("right_arm", "left_arm"):
            answer(base, q, gmap, high)
        palm = bool(params.get("palm"))
        if palm:
            if mask not in ("right_arm", "left_arm"):
                raise Refusal("palm turns the waving hand: send it with mask right_arm or left_arm")
            wrist, elbow = (top.pos[idx, top.names.index(tmap[f"{b}_{mask[0]}"])] for b in ("hand", "lowerarm"))
            up = np.zeros(base.frames)      # only while the hand is above the elbow: a hanging hand keeps its own turn
            up[start:start + length] = [_smooth(z / RAISED_M) for z in (wrist - elbow)[:, 2]]
            show_palm(base, q, "right" if mask == "right_arm" else "left", gmap, w * up)
        report = {"layers": [{"source": Path(params["layer"]).name, "at_s": round(at, 3),
                              "end_s": round((start + length) / base.fps, 3), "mask": mask, "mode": mode,
                              "weight": weight, "loop": loop, "palm": palm,
                              "fade": fade_used(fade, length)}]}
    done = rebuild(base, q)
    _write_motion(done, out, "layered")
    report.update(_report_common(base, done, mask, gmap))
    report = {"schema": LAYER_SCHEMA, "mode": mode, **report}
    (out / "report.json").write_text(json.dumps(report, indent=1))
    return {"frames": done.frames, "root_kept": report["root_kept"]}


def _report_common(base: Any, done: Any, mask: str, gmap: Mapping[str, str]) -> dict[str, Any]:
    """What a layer kept: the root path unchanged and the feet's largest move (they are outside every mask)."""
    feet = [done.names.index(gmap[b]) for b in ("ball_l", "ball_r")]
    foot_move = float(np.abs(done.pos[:, feet] - base.pos[:, feet]).max()) if done.frames else 0.0
    return {"frames": done.frames, "fps": done.fps, "seconds": round(done.frames / done.fps, 3), "mask": mask,
            "root_kept": bool(np.allclose(done.pos[:, 0], base.pos[:, 0])),
            "feet_moved_max": round(foot_move, 5),
            "scores": mc.scores_of(done.pos, done.fps, feet)}


# -- the gesture set ------------------------------------------------------------------------------------------------------

def _g(side: str, upper: Sequence[float] | None, lower: Sequence[float] | None, seconds: float, words: str,
       osc: Mapping[str, Any] | None = None, kind: str = "pose") -> dict[str, Any]:
    return {"side": side, "upper": upper, "lower": lower, "seconds": seconds, "words": words, "osc": osc, "kind": kind,
            "mask": {"right": "right_arm", "left": "left_arm", "both": "arms", "head": "head"}[side]}


#: The built-in gestures (CC0, written here). Directions are (front, out to the arm's side, up) in the body's own frame;
#: ``osc`` swings the forearm along an axis (``amp`` of a unit direction, ``hz``) or turns the head (``deg``).
GESTURES: dict[str, dict[str, Any]] = {}
for _side in ("right", "left"):
    GESTURES.update({
        f"wave_{_side}": _g(_side, (0.5, 0.7, -0.35), (0.25, 0.05, 0.95), 2.4, "wave hello goodbye hi",
                            {"part": "lower", "axis": "out", "amp": 0.24, "hz": 2.6, "wrist_deg": 14.0}, "wave"),
        f"raise_hand_{_side}": _g(_side, (0.1, 0.3, 0.95), (0.05, 0.05, 1.0), 1.5, "raise hand question me", kind="raise"),
        f"point_{_side}": _g(_side, (1.0, 0.15, 0.1), (1.0, 0.1, 0.1), 1.2, "point there that look", kind="point"),
        f"beat_{_side}": _g(_side, (0.3, 0.3, -0.9), (1.0, 0.2, 0.1), 0.6, "beat stress emphasis",
                            {"part": "lower", "axis": "up", "amp": 0.3, "hz": 1.0 / 0.6, "once": True}, "beat"),
        f"hand_to_chest_{_side}": _g(_side, (0.25, 0.2, -0.95), (0.3, -0.9, 0.3), 1.6, "me myself sincere chest"),
        f"stop_palm_{_side}": _g(_side, (1.0, 0.1, 0.2), (0.9, 0.05, 0.45), 1.2, "stop wait halt", kind="point"),
        f"think_{_side}": _g(_side, (0.4, 0.2, -0.8), (0.3, -0.5, 0.8), 2.0, "think hmm wonder chin"),
    })
GESTURES.update({
    "beat_both": _g("both", (0.3, 0.3, -0.9), (1.0, 0.2, 0.1), 0.6, "beat stress emphasis both hands",
                    {"part": "lower", "axis": "up", "amp": 0.3, "hz": 1.0 / 0.6, "once": True}, "beat"),
    "open_palms": _g("both", (0.35, 0.35, -0.85), (0.8, 0.55, 0.15), 1.4, "open offer explain welcome"),
    "shrug": _g("both", (0.1, 0.25, -0.95), (0.5, 0.6, 0.1), 1.0, "shrug dunno unsure whatever"),
    "clap": _g("both", (0.4, 0.2, -0.85), (0.9, -0.35, 0.25), 1.5, "clap applause cheer",
               {"part": "lower", "axis": "out", "amp": 0.2, "hz": 3.0}),
    "nod": _g("head", None, None, 1.0, "nod yes agree", {"part": "head", "axis": "side", "deg": 12.0, "hz": 2.0}, "nod"),
    "shake": _g("head", None, None, 1.2, "shake no disagree", {"part": "head", "axis": "up", "deg": 20.0, "hz": 2.5}, "shake"),
})
#: The gesture a stressed word gets by default, by the hand that makes it.
BEATS = {"right": "beat_right", "left": "beat_left", "both": "beat_both"}
PREP_S = 0.2
#: The shortest and longest a cue may ask a gesture to last (s).
CUE_SECONDS = (0.2, 60.0)


def body_axes(m: Any, gmap: Mapping[str, str]) -> dict[str, np.ndarray]:
    """The body's front, left and up at rest, from the shoulders and the feet."""
    ix = {b: m.names.index(gmap[b]) for b in ("upperarm_l", "upperarm_r", "foot_l", "ball_l")}
    up = np.array([0.0, 0.0, 1.0])
    left = m.rest_pos[ix["upperarm_l"]] - m.rest_pos[ix["upperarm_r"]]
    left[2] = 0.0
    if np.linalg.norm(left) < 1e-6:
        raise Failure("the shoulders sit on one point at rest; the body's sides cannot be read")
    left /= np.linalg.norm(left)
    front = np.cross(left, up)
    toe = m.rest_pos[ix["ball_l"]] - m.rest_pos[ix["foot_l"]]
    if float(np.dot(front, toe)) < 0:
        front = -front
    return {"front": front, "left": left, "up": up}


def _direction(v: Sequence[float], axes: Mapping[str, np.ndarray], side: str) -> np.ndarray:
    out = axes["left"] if side == "left" else -axes["left"]
    d = v[0] * axes["front"] + v[1] * out + v[2] * axes["up"]
    return d / np.linalg.norm(d)


def _aim(m: Any, rot: np.ndarray, k: int, child: int, want: np.ndarray, turn: np.ndarray) -> np.ndarray:
    """World rotations of joint ``k`` that point its rest bone (to ``child``) along ``turn @ want``, every frame, from
    its rest turned with the chest (``turn``): swing only, no twist."""
    rest_dir = m.rest_pos[child] - m.rest_pos[k]
    rest_dir = rest_dir / np.linalg.norm(rest_dir)
    out = np.empty_like(rot[:, k])
    for f in range(rot.shape[0]):
        a = turn[f] @ rest_dir
        b = turn[f] @ want[f]
        out[f] = mc.rot_between(a, b) @ turn[f] @ m.rest_rot[k]
    return out


def gesture_target(m: Any, q: np.ndarray, name: str, gmap: Mapping[str, str], start: int, length: int,
                   lead: int = 0) -> tuple[list[int], np.ndarray]:
    """The bones a gesture moves and their changes (frames ``start`` to ``start + length``) on motion ``m``; ``lead``
    frames of it already lie before the motion's first."""
    g = GESTURES[name]
    axes = body_axes(m, gmap)
    frames = np.arange(start, start + length)
    t = (frames - start + lead) / m.fps
    cur = rebuild(m, q)
    rl = rest_local(m)
    chest = m.names.index(gmap["spine_03"])
    turn = cur.rot[frames, chest] @ m.rest_rot[chest].T
    bones, target = [], []
    if g["side"] == "head":
        k = m.names.index(gmap["head"])
        osc = g["osc"]
        axis_world = axes["left"] if osc["axis"] == "side" else axes["up"]
        axis_local = m.rest_rot[k].T @ axis_world
        angle = np.radians(osc["deg"]) * np.sin(2 * math.pi * osc["hz"] * t)
        turns = np.stack([_axis_angle(axis_local, a) for a in angle])
        return [k], (q[frames, k] @ turns)[:, None]
    sides = ("right", "left") if g["side"] == "both" else (g["side"],)
    for side in sides:
        s = side[0]
        chain = [m.names.index(gmap[b]) for b in (f"upperarm_{s}", f"lowerarm_{s}", f"hand_{s}")]
        up_dir = np.tile(_direction(g["upper"], axes, side), (length, 1))
        low = np.tile(np.asarray(g["lower"], float), (length, 1))
        osc = g["osc"]
        if osc and osc["part"] == "lower":
            col = {"front": 0, "out": 1, "up": 2}[osc["axis"]]
            phase = 2 * math.pi * osc["hz"] * t
            low[:, col] += osc["amp"] * (np.sin(phase) if not osc.get("once") else -np.sin(phase / 2.0))
        low_dir = np.stack([_direction(v, axes, side) for v in low])
        world = cur.rot[frames].copy()
        world[:, chain[0]] = _aim(m, world, chain[0], chain[1], up_dir, turn)
        world[:, chain[1]] = _aim(m, world, chain[1], chain[2], low_dir, turn)
        for k in chain[:2]:
            parent = world[:, m.parents[k]]
            local = np.swapaxes(parent, -1, -2) @ world[:, k]
            bones.append(k)
            target.append(rl[k].T[None] @ local)
    return bones, np.stack(target, axis=1)


#: Gestures whose palm shows (the hand a viewer reads): the palm turns to the body's front, the wrist cocked back.
PALM_KINDS = ("wave_", "raise_hand_", "stop_palm_")
#: How far a shown hand lifts from the forearm's line towards straight up (a forearm that leans at the viewer would else
#: show its fingertips), and the share of the turn the forearm takes from the wrist.
WRIST_LIFT, FOREARM_SHARE = 0.65, 0.5
#: A waving hand follows its forearm by this long (s).
WRIST_LATE_S = 0.05
#: ``motion.layer``'s palm turns in as the wrist rises this far above the elbow (m).
RAISED_M = 0.15


def show_palm(m: Any, q: np.ndarray, side: str, gmap: Mapping[str, str], w: np.ndarray, offered: bool = False,
              sway: np.ndarray | None = None) -> None:
    """``sway`` tips the hand out to its side at the wrist (degrees a frame), a little behind the forearm's own swing. Turns one hand's palm to the body's front in ``q`` in place, by the weight ``w`` (one a frame), or, ``offered``,
    up and a little inward, as a hand that gives (left alone it hangs palm down and reads as a shooing). Palms face down
    at rest. The forearm takes part of the twist, as a real one does, so the wrist's skin does not wring."""
    s = side[0]
    fore, hand, chest = (m.names.index(gmap[b]) for b in (f"lowerarm_{s}", f"hand_{s}", "spine_03"))
    cur, rl = rebuild(m, q), rest_local(m)
    along0 = m.rest_pos[hand] - m.rest_pos[fore]
    down = np.array([0.0, 0.0, -1.0])
    axes = body_axes(m, gmap)
    front = axes["front"]
    if offered:             # short of straight up on the thumb's side, so the forearm turns the way a real one can
        front = 0.8 * axes["up"] + 0.5 * axes["left"] * (1.0 if side == "right" else -1.0) + 0.3 * front

    def frame(a: np.ndarray, b: np.ndarray) -> np.ndarray:
        a = a / np.linalg.norm(a)
        b = b - a * float(a @ b)
        b = b / max(float(np.linalg.norm(b)), 1e-9)
        return np.column_stack([a, b, np.cross(a, b)])

    rest = frame(along0, down)
    fq, hq = q[:, fore].copy(), q[:, hand].copy()
    for f in np.nonzero(w > 0)[0]:
        df = cur.rot[f, fore] @ m.rest_rot[fore].T
        arm = df @ along0
        arm = arm / np.linalg.norm(arm)
        want = cur.rot[f, chest] @ m.rest_rot[chest].T @ front
        lifted = arm if offered or arm[2] <= 0 else (1 - WRIST_LIFT) * arm - WRIST_LIFT * down
        now, goal = frame(arm, df @ down), frame(arm, want)
        angle = math.atan2(float(goal[:, 1] @ now[:, 2]), float(goal[:, 1] @ now[:, 1]))
        fore_rot = _axis_angle(arm, FOREARM_SHARE * angle) @ cur.rot[f, fore]
        hand_rot = frame(lifted, want) @ rest.T @ m.rest_rot[hand]
        if sway is not None and sway[f]:
            hand_rot = _axis_angle(want, math.radians(float(sway[f])) * (1.0 if side == "right" else -1.0)) @ hand_rot
        parent = cur.rot[f, m.parents[fore]]
        fq[f] = rl[fore].T @ parent.T @ fore_rot
        # the wrist hangs from the forearm as blended, so the hand reaches its goal at full weight
        hq[f] = rl[hand].T @ fore_rot.T @ hand_rot
    q[:, fore], q[:, hand] = slerp(q[:, fore], fq, w), slerp(q[:, hand], hq, w)


def _axis_angle(axis: np.ndarray, angle: float) -> np.ndarray:
    a = axis / np.linalg.norm(axis)
    x, y, z = a
    c, s, v = math.cos(angle), math.sin(angle), 1 - math.cos(angle)
    return np.array([[c + x * x * v, x * y * v - z * s, x * z * v + y * s],
                     [y * x * v + z * s, c + y * y * v, y * z * v - x * s],
                     [z * x * v - y * s, z * y * v + x * s, c + z * z * v]])


def metres(arm: float) -> float:
    """What one unit of a motion is in metres, by how long its arm is in it: 1 for a person's arm in metres; a file in
    centimetres or inches (a .bvh names no unit) is read as an arm of ARM_M."""
    return 1.0 if 0.2 < arm < 1.2 else ARM_M / max(arm, 1e-9)


def hand_pace(m: Any, q: np.ndarray, side: str, gmap: Mapping[str, str]) -> np.ndarray:
    """How fast a hand moves against its shoulder, a frame (m/s; F-1), the faster hand of two."""
    now = rebuild(m, q)
    both = []
    for s in "rl" if side == "both" else side[0]:
        hand, top = (m.names.index(gmap[f"{part}_{s}"]) for part in ("hand", "upperarm"))
        elbow = m.names.index(gmap[f"lowerarm_{s}"])
        unit = metres(float(np.linalg.norm(m.rest_pos[elbow] - m.rest_pos[top]) + np.linalg.norm(m.rest_pos[hand] - m.rest_pos[elbow])))
        both.append(np.linalg.norm(np.diff(now.pos[:, hand] - now.pos[:, top], axis=0), axis=1) * m.fps * unit)
    return np.max(both, axis=0)


def apply_gestures(m: Any, q: np.ndarray, plan: Sequence[Mapping[str, Any]], gmap: Mapping[str, str],
                   fade: int) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Each planned gesture into ``q`` in place, in time order; what was placed, and what lies outside the motion. A
    gesture that begins before the motion's first frame, or runs past its last, plays the part that exists. A hand stays under
    HAND_MPS, up and down; a gesture cued too short for that (and, for a wave, than two swings between)
    ends later, and its row says ``asked_s``."""
    placed, left_out = [], []
    for item in sorted(plan, key=lambda c: c["at_s"]):
        name = item["gesture"]
        if name not in GESTURES:
            raise Refusal(f"gesture {name!r} is not in the set: {', '.join(sorted(GESTURES))}")
        g = GESTURES[name]
        seconds = float(item.get("seconds") or g["seconds"])
        start = int(round(item["at_s"] * m.fps))
        lead = max(0, -start)
        end, start = min(m.frames, start + int(round(seconds * m.fps))), max(0, start)
        length = end - start
        if length < 2 or not 0.0 <= float(item.get("stroke_s", 0.0)) < m.frames / m.fps:
            left_out.append({"gesture": name, "at_s": round(float(item["at_s"]), 3), "why": "outside the motion"})
            continue
        weight, asked, move, free = float(item.get("weight", 1.0)), length, 0, q.copy()
        paced = g["side"] != "head" and g["kind"] != "beat" and fade > 0       # a beat is as quick as its word
        swing = int(round(2.0 / g["osc"]["hz"] * m.fps)) if g["kind"] == "wave" else 0
        for _try in range(4):
            q[:] = free
            bones, target = gesture_target(m, q, name, gmap, start, length, lead)
            full = target[np.clip(np.arange(m.frames) - start, 0, length - 1)]
            ease = max(fade, move, int(round(PREP_S * m.fps)))
            w = envelope(m.frames, start, length, ease, weight)
            high = _hand_heights(m, q, gmap)
            blend(m, q, full, bones, arm_envelopes(m, bones, gmap, start, length, ease, weight), "override",
                  turns=arm_turns(m, bones, gmap) if ease > 0 else None)
            quick = hand_pace(m, q, g["side"], gmap)[max(0, start - 3):start + length + 3].max(initial=0) if paced else 0.0
            if quick <= HAND_MPS:
                break
            # the arm takes longer to go up and down, and the gesture ends later when it must
            move = int(math.ceil(1.03 * ease * quick / HAND_MPS))
            if not lead and "stroke_s" not in item:
                length = min(max(length, 2 * move + swing), m.frames - start)
        if g["side"] in ("right", "left"):
            answer(m, q, gmap, high)
        if name.startswith(PALM_KINDS):
            deg, hz = (g["osc"] or {}).get("wrist_deg", 0.0), (g["osc"] or {}).get("hz", 0.0)
            late = (np.arange(m.frames) - start + lead) / m.fps - WRIST_LATE_S
            show_palm(m, q, g["side"], gmap, w, sway=deg * np.sin(2 * math.pi * hz * late))
        elif name == "open_palms":
            for side in ("right", "left"):
                show_palm(m, q, side, gmap, w, offered=True)
        placed.append({"gesture": name, "kind": g["kind"], "side": g["side"], "at_s": round(start / m.fps, 3),
                       "end_s": round((start + length) / m.fps, 3), "fade": fade_used(ease, length), **({"asked_s": round(asked / m.fps, 3)} if length != asked else {}), **({"word": item["word"]} if "word" in item else {}),
                       **({"stroke_s": item["stroke_s"]} if "stroke_s" in item else {})})
    return placed, left_out


# -- motion.gesture -----------------------------------------------------------------------------------------------------

def stressed(words: Sequence[Mapping[str, Any]], rate: float, seconds: float) -> list[dict[str, Any]]:
    """The words that carry a beat: the longest of each phrase (a pause over 0.3 s ends one), at most ``rate`` a 10 s,
    at least 1.2 s apart."""
    good = [w for w in words if isinstance(w, Mapping) and isinstance(w.get("start"), (int, float))
            and isinstance(w.get("end"), (int, float)) and w["end"] > w["start"] and str(w.get("word") or w.get("text") or "").strip()]
    if not good:
        raise Failure("GESTURE_NO_WORDS: the transcript has no timed words (audio.transcribe writes them)")
    phrases, cur = [], [good[0]]
    for a, b in zip(good, good[1:]):
        if b["start"] - a["end"] > 0.3:
            phrases.append(cur)
            cur = []
        cur.append(b)
    phrases.append(cur)
    picks = sorted((max(p, key=lambda w: len(str(w.get("word") or w.get("text"))) + (w["end"] - w["start"]))
                    for p in phrases), key=lambda w: w["start"])
    most = max(1, int(round(rate * seconds / 10.0)))
    out, last = [], -9.0
    for w in picks:
        if w["start"] - last >= 1.2 and len(out) < most:
            out.append(w)
            last = w["start"]
    return out


def gesture(params: Mapping[str, Any], tools: Mapping[str, str], out: str | Path = "out") -> dict[str, Any]:
    """``motion.gesture``: ``out/gestured.bvh``, ``out/motion.json``, ``out/plan.json`` and ``out/report.json``."""
    out = _out(out)
    base = read_motion(params["base"], tools)
    hand = params.get("hand") or "right"
    if hand not in BEATS:
        raise Refusal("hand is right, left or both")
    rate = _num(params, "rate", 3.0, 0.5, 8.0)
    offset = _num(params, "offset_s", 0.0, -2.0, 2.0)
    fade = int(_num(params, "fade", 6, 0, 30))
    plan: list[dict[str, Any]] = []
    if params.get("cues"):
        try:
            doc = json.loads(Path(params["cues"]).read_text())
        except ValueError as error:
            raise Refusal(f"cues is not JSON: {error}") from None
        cues = doc.get("cues") if isinstance(doc, Mapping) else None
        if not isinstance(cues, list) or not 1 <= len(cues) <= MOST_LAYERS:
            raise Refusal(f"cues is {{cues: [{{at_s, gesture, seconds?, weight?}}]}}, 1 to {MOST_LAYERS} of them")
        for k, c in enumerate(cues):
            if not isinstance(c, Mapping) or c.get("at_s") is None or c.get("gesture") not in GESTURES:
                raise Refusal(f"cues[{k}] is {{at_s, gesture}} with a gesture of the set: {', '.join(sorted(GESTURES))}")
            try:
                plan.append({"gesture": c["gesture"], "at_s": _num(c, "at_s", 0.0, 0.0, MOST_SECONDS) + offset,
                             "seconds": _num(c, "seconds", GESTURES[c["gesture"]]["seconds"], *CUE_SECONDS),
                             "weight": _num(c, "weight", 1.0, 0.0, 1.0)})
            except Refusal as error:
                raise Refusal(f"cues[{k}].{error}") from None
    if params.get("transcript"):
        try:
            words = json.loads(Path(params["transcript"]).read_text()).get("words")
        except (ValueError, AttributeError):
            raise Refusal("the transcript is not a JSON object with words (audio.transcribe's transcript.json)") from None
        if not isinstance(words, list):
            raise Failure("GESTURE_NO_WORDS: the transcript has no words list")
        taken = [(c["at_s"], c["at_s"] + c["seconds"]) for c in plan]
        for w in stressed(words, rate, base.frames / base.fps):
            stroke = float(w["start"]) + offset
            span = GESTURES[BEATS[hand]]["seconds"]
            at = max(0.0, stroke - span / 2.0)
            if any(at < b and at + span > a for a, b in taken):
                continue
            plan.append({"gesture": BEATS[hand], "at_s": at, "word": str(w.get("word") or w.get("text")).strip(),
                         "stroke_s": round(stroke, 3)})
    if not plan:
        raise Refusal("name cues, a transcript, or both")
    gmap = names_map(base.names)
    q = changes(base)
    placed, left_out = apply_gestures(base, q, plan, gmap, fade)
    done = rebuild(base, q)
    _write_motion(done, out, "gestured")
    (out / "plan.json").write_text(json.dumps({"schema": GESTURE_SCHEMA, "fps": base.fps, "gestures": placed}, indent=1))
    report = {"schema": LAYER_SCHEMA, "mode": "gesture", "gestures": len(placed), "layers": placed, "left_out": left_out,
              **_report_common(base, done, "upper_body", gmap)}
    (out / "report.json").write_text(json.dumps(report, indent=1))
    return {"gestures": len(placed), "root_kept": report["root_kept"]}


# -- measure.gesture ------------------------------------------------------------------------------------------------------

def _joints(params: Mapping[str, Any], tools: Mapping[str, str]) -> tuple[dict[str, np.ndarray], float]:
    p = Path(params["motion"])
    if p.suffix.lower() == ".bvh":
        m = read_motion(str(p), tools)
        return {n: m.pos[:, k] for k, n in enumerate(m.names)}, float(m.fps)
    try:
        doc = json.loads(p.read_text())
    except ValueError as error:
        raise Refusal(f"{p.name} is not JSON: {error}") from None
    if not isinstance(doc, Mapping) or doc.get("schema") != mc.MOTION_SCHEMA or not isinstance(doc.get("joints"), Mapping):
        raise Refusal(f"{p.name}: a motion is render.motion.v1 (measure.motion's input) or a .bvh file")
    joints = {n: np.asarray(v, float) for n, v in doc["joints"].items()}
    if doc.get("up", "z") != "z":
        joints = {n: v[:, [0, 2, 1]] * np.array([1.0, -1.0, 1.0]) for n, v in joints.items()}
    return joints, float(doc.get("fps") or 30.0)


def _spans(mask: np.ndarray, fps: float, least_s: float = 0.15) -> list[tuple[int, int]]:
    out, start = [], None
    for i, v in enumerate(list(mask) + [False]):
        if v and start is None:
            start = i
        elif not v and start is not None:
            if i - start >= least_s * fps:
                out.append((start, i))
            start = None
    return out


def measure(params: Mapping[str, Any], tools: Mapping[str, str], out: str | Path = "out") -> dict[str, Any]:
    """``measure.gesture``: ``out/metrics.json``."""
    out = _out(out)
    joints, fps = _joints(params, tools)
    gmap = names_map(list(joints))
    get = {b: joints[gmap[b]] for b in ("pelvis", "upperarm_l", "upperarm_r", "lowerarm_l", "lowerarm_r", "hand_l", "hand_r")}
    frames = len(get["pelvis"])
    if frames < 3:
        raise Failure("the motion has fewer than 3 frames")
    root_v = np.linalg.norm(np.diff(get["pelvis"][:, :2], axis=0), axis=1) * fps
    left = get["upperarm_l"] - get["upperarm_r"]
    left[:, 2] = 0.0
    left /= np.maximum(np.linalg.norm(left, axis=1, keepdims=True), 1e-9)
    front = np.cross(left, [0.0, 0.0, 1.0])
    # the arm at full stretch, by its two bones: the longest reach seen would call an arm that never straightens straight
    arms = {s: float(np.median(np.linalg.norm(get[f"lowerarm_{s}"] - get[f"upperarm_{s}"], axis=1)
                               + np.linalg.norm(get[f"hand_{s}"] - get[f"lowerarm_{s}"], axis=1))) for s in "rl"}
    hands = {}
    for s, side in (("r", "right"), ("l", "left")):
        rise = get[f"hand_{s}"][:, 2] - get[f"upperarm_{s}"][:, 2]
        arm = arms[s]
        lateral = np.einsum("fi,fi->f", get[f"hand_{s}"] - get[f"upperarm_{s}"], left)
        raised = []
        for a, b in _spans(rise > 0.05 * arm, fps):
            flips = _turns(lateral[a:b], SWING_SHARE * arm)
            secs = (b - a) / fps
            raised.append({"start_s": round(a / fps, 3), "end_s": round(b / fps, 3),
                           "wrist_over_shoulder_max": round(float(rise[a:b].max()), 4),
                           "swings": flips // 2, "swing_hz": round(flips / 2.0 / secs, 2) if secs > 0 else 0.0})
        pace = np.linalg.norm(np.diff(get[f"hand_{s}"] - get[f"upperarm_{s}"], axis=0), axis=1) * fps * metres(arm)
        hands[side] = {"raised": raised, "wrist_over_shoulder_max": round(float(rise.max()), 4),
                       "speed_mps_most": round(float(pace.max()), 3)}
    metrics: dict[str, Any] = {"schema": MEASURE_SCHEMA, "fps": fps, "frames": frames, "seconds": round(frames / fps, 3),
                               "root_speed_mps": round(float(root_v.mean()), 4), "hands": hands, "checks": []}
    if params.get("plan"):
        try:
            plan = json.loads(Path(params["plan"]).read_text()).get("gestures") or []
        except (ValueError, AttributeError):
            raise Refusal("plan is motion.gesture's plan.json or motion.layer's report.json") from None
        if not plan:
            try:
                plan = json.loads(Path(params["plan"]).read_text()).get("layers") or []
            except ValueError:
                plan = []
        for g in plan:
            metrics["checks"].append(_check(g, hands, root_v, fps, get, arms, front))
    failed = [c for c in metrics["checks"] if c["pass"] is False]
    metrics["not_judged"] = [{"gesture": c["gesture"], "at_s": c["at_s"], "why": c["why"]} for c in metrics["checks"]
                             if c["pass"] is None] or ([] if metrics["checks"] else [{"why": "no plan names a gesture"}])
    metrics["passed"] = False if failed else None if metrics["not_judged"] else True
    (out / "metrics.json").write_text(json.dumps(metrics, indent=1))
    return {"checks": len(metrics["checks"]), "failed": len(failed), "not_judged": len(metrics["not_judged"])}


#: ``measure.gesture``: a swing is a turn back by this share of the arm (less is tremor); a pointing arm is this straight
#: and this far forward; a beat takes the hand at least this far from where it began; a raised
#: hand is this far over the shoulder, where a pointing one is just above it.
SWING_SHARE, REACH_SHARE, FORWARD_SHARE, BEAT_SHARE, RAISE_SHARE = 0.05, 0.85, 0.7, 0.1, 0.25


def _turns(x: np.ndarray, least: float) -> int:
    """How often a path turns back by at least ``least``."""
    n, way, high, low = 0, 0, x[0], x[0]
    for v in x:
        high, low = max(high, v), min(low, v)
        if way <= 0 and v - low >= least:
            n, way, high = n + (way < 0), 1, v
        elif way >= 0 and high - v >= least:
            n, way, low = n + (way > 0), -1, v
    return n


def _check(g: Mapping[str, Any], hands: Mapping[str, Any], root_v: np.ndarray, fps: float,
           get: Mapping[str, np.ndarray], arms: Mapping[str, float], front: np.ndarray) -> dict[str, Any]:
    """One planned gesture judged: a wave is 2 or more swings with the wrist over the shoulder (by a twentieth of the
    arm), a raised hand is a quarter of the arm over the shoulder, a point is a nearly straight arm held forward, a beat's hand is
    farthest from where it began within 0.2 s of its word, and the root keeps within 10 % of its speed in the seconds beside the gesture. A gesture
    with no check of its own (a captured layer, a pose, a nod) is not judged: ``pass`` is null, or false when the walk
    changed speed under it."""
    a, b = int(g.get("at_s", 0) * fps), int(g.get("end_s", 0) * fps)
    kind, side = g.get("kind") or "pose", g.get("side") or "right"
    sides = ("right", "left") if side == "both" else (side,) if side in ("right", "left") else ()
    out: dict[str, Any] = {"gesture": g.get("gesture") or g.get("source"), "at_s": g.get("at_s"), "kind": kind}
    ok: bool | None = None
    if kind in ("wave", "raise"):
        spans = [s for sd in sides for s in hands[sd]["raised"] if s["start_s"] < b / fps and s["end_s"] > a / fps]
        out["raised"] = bool(spans)
        ok = bool(spans)
        if kind == "raise":
            ok = any(s["wrist_over_shoulder_max"] >= RAISE_SHARE * arms[sd[0]] for sd in sides
                     for s in hands[sd]["raised"] if s in spans)
        if kind == "wave":
            out["swings"] = max((s["swings"] for s in spans), default=0)
            ok = ok and out["swings"] >= 2
    if kind == "point" and sides:
        s = sides[0][0]
        way = get[f"hand_{s}"][a:b] - get[f"upperarm_{s}"][a:b]
        ahead = np.einsum("fi,fi->f", way, front[a:b])
        k = int(np.argmax(ahead)) if len(way) else 0
        out["reach_share"] = round(float(np.linalg.norm(way[k])) / max(arms[s], 1e-9), 3) if len(way) else 0.0
        out["forward_share"] = round(float(ahead[k]) / max(arms[s], 1e-9), 3) if len(way) else 0.0
        ok = out["reach_share"] >= REACH_SHARE and out["forward_share"] >= FORWARD_SHARE
    if kind == "beat" and g.get("stroke_s") is not None and sides and b > a:
        s = sides[0][0]
        # from the shoulder, so the walk does not count; not the lowest point, which on a hanging arm is the arm at rest
        way = get[f"hand_{s}"][a:b] - get[f"upperarm_{s}"][a:b]
        far = np.linalg.norm(way - way[:1], axis=1)
        out["stroke_error_s"] = round(abs((a + int(np.argmax(far))) / fps - float(g["stroke_s"])), 3)
        out["travel_share"] = round(float(far.max()) / max(arms[s], 1e-9), 3)
        ok = out["stroke_error_s"] <= 0.2 and out["travel_share"] >= BEAT_SHARE
    if sides and kind != "layer" and b - a > 2 and g.get("gesture"):
        a0, b0 = max(0, a - 2), min(len(root_v) + 1, b + int(0.3 * fps))
        out["hand_mps_most"] = round(max(float((np.linalg.norm(np.diff(get[f"hand_{sd[0]}"][a0:b0] - get[f"upperarm_{sd[0]}"][a0:b0],
                                                                    axis=0), axis=1) * fps * metres(arms[sd[0]])).max()) for sd in sides), 2)
        if out["hand_mps_most"] > HAND_MOST_MPS and kind != "beat":              # a beat is as quick as its word
            ok, out["why"] = False, f"the hand moves faster than {HAND_MOST_MPS} m/s: start it earlier or give it more seconds"
    inside = root_v[max(0, a):max(0, min(b, len(root_v)))]
    second = int(round(fps))                                # the second before and after: a figure that stops to wave is not slowed by it
    lead, trail = root_v[max(0, a - second):max(0, a)], root_v[b:b + second]
    outside = np.concatenate([lead, trail])
    # one who stops and then waves was not slowed by the wave: it is judged where the figure travels on both sides of it
    if len(inside) and len(outside) and all(part.mean() > 0.2 for part in (lead, trail) if len(part)):
        out["speed_kept"] = round(float(inside.mean() / outside.mean()), 3)
        if abs(out["speed_kept"] - 1.0) > 0.1:
            ok = False
    out["pass"] = ok
    if ok is None:
        out["why"] = f"no check reads a {kind} from joint positions: look at the frames"
    return out


# -- face.expression ------------------------------------------------------------------------------------------------------

#: Each named expression's ARKit shapes at full strength (FACS reading, hand-set; ``face.expression`` scales them).
EXPRESSIONS: dict[str, dict[str, float]] = {
    "neutral": {},
    # A smile with the lips shut and the brows still read as a smirk on a human.build face (21 Dec 2026), and one with narrowed
    # lids as a sly grin (23 Dec): both rows of teeth show, the brows lift, their inner ends most, and the lids stay open.
    "joy": {"mouthSmileLeft": 0.85, "mouthSmileRight": 0.85, "mouthDimpleLeft": 0.3, "mouthDimpleRight": 0.3,
            "cheekSquintLeft": 0.7, "cheekSquintRight": 0.7, "mouthUpperUpLeft": 0.6, "mouthUpperUpRight": 0.6,
            "mouthLowerDownLeft": 0.6, "mouthLowerDownRight": 0.6, "jawOpen": 0.28, "browInnerUp": 0.7,
            "browOuterUpLeft": 0.3, "browOuterUpRight": 0.3},
    "smile": {"mouthSmileLeft": 0.7, "mouthSmileRight": 0.7, "cheekSquintLeft": 0.2, "cheekSquintRight": 0.2,
              "browInnerUp": 0.3, "browOuterUpLeft": 0.05, "browOuterUpRight": 0.05},
    "sadness": {"browInnerUp": 0.7, "mouthFrownLeft": 0.6, "mouthFrownRight": 0.6, "mouthLowerDownLeft": 0.2,
                "mouthLowerDownRight": 0.2, "eyeLookDownLeft": 0.2, "eyeLookDownRight": 0.2},
    "anger": {"browDownLeft": 0.8, "browDownRight": 0.8, "eyeSquintLeft": 0.4, "eyeSquintRight": 0.4,
              "mouthPressLeft": 0.5, "mouthPressRight": 0.5, "noseSneerLeft": 0.3, "noseSneerRight": 0.3},
    "surprise": {"browInnerUp": 0.9, "browOuterUpLeft": 0.92, "browOuterUpRight": 0.92, "eyeWideLeft": 1.0,
                 "eyeWideRight": 1.0, "jawOpen": 0.5, "mouthFunnel": 0.35},
    "fear": {"browInnerUp": 0.8, "eyeWideLeft": 0.6, "eyeWideRight": 0.6, "mouthStretchLeft": 0.5,
             "mouthStretchRight": 0.5},
    # Worry: the inner brows go up alone (with browDown they came down again and the face read as stern), the eyes stay open, the
    # corners go out and down over a mouth not quite shut. Pressed lips and tight lids, as before 23 Dec 2026, read as nothing.
    "worry": {"browInnerUp": 1.0, "eyeWideLeft": 0.32, "eyeWideRight": 0.32, "mouthFrownLeft": 0.7, "mouthFrownRight": 0.7,
              "mouthStretchLeft": 0.7, "mouthStretchRight": 0.7, "mouthLowerDownLeft": 0.4, "mouthLowerDownRight": 0.4,
              "jawOpen": 0.05},
    # One brow up, the other eye narrowed under its brow, the mouth drawn to one side: a face the same on both sides never doubts.
    "doubt": {"browOuterUpLeft": 1.0, "browDownRight": 0.9, "eyeSquintRight": 0.8, "eyeWideLeft": 0.16, "mouthLeft": 0.8,
              "mouthPressLeft": 0.4, "mouthPressRight": 0.4, "mouthFrownLeft": 0.6, "mouthFrownRight": 0.6, "mouthShrugLower": 0.5},
    "disgust": {"noseSneerLeft": 0.7, "noseSneerRight": 0.7, "mouthUpperUpLeft": 0.5, "mouthUpperUpRight": 0.5,
                "browDownLeft": 0.3, "browDownRight": 0.3},
    "contempt": {"mouthSmileRight": 0.4, "mouthDimpleRight": 0.4, "eyeSquintRight": 0.2},
    "thinking": {"browDownLeft": 0.3, "browInnerUp": 0.2, "mouthPressLeft": 0.3, "mouthPressRight": 0.3,
                 "eyeLookUpLeft": 0.3, "eyeLookUpRight": 0.3},
}
#: The 52 ARKit shape names.
ARKIT = frozenset("""browDownLeft browDownRight browInnerUp browOuterUpLeft browOuterUpRight cheekPuff cheekSquintLeft
cheekSquintRight eyeBlinkLeft eyeBlinkRight eyeLookDownLeft eyeLookDownRight eyeLookInLeft eyeLookInRight eyeLookOutLeft
eyeLookOutRight eyeLookUpLeft eyeLookUpRight eyeSquintLeft eyeSquintRight eyeWideLeft eyeWideRight jawForward jawLeft jawOpen
jawRight mouthClose mouthDimpleLeft mouthDimpleRight mouthFrownLeft mouthFrownRight mouthFunnel mouthLeft mouthLowerDownLeft
mouthLowerDownRight mouthPressLeft mouthPressRight mouthPucker mouthRight mouthRollLower mouthRollUpper mouthShrugLower
mouthShrugUpper mouthSmileLeft mouthSmileRight mouthStretchLeft mouthStretchRight mouthUpperUpLeft mouthUpperUpRight
noseSneerLeft noseSneerRight tongueOut""".split())
#: Channels a mouth file owns: its values replace the expression's there; smile and frown corners add on top.
MOUTH = ("jawOpen", "mouthClose", "mouthFunnel", "mouthPucker", "mouthRollLower", "mouthRollUpper", "mouthLowerDownLeft",
         "mouthLowerDownRight", "mouthUpperUpLeft", "mouthUpperUpRight", "mouthStretchLeft", "mouthStretchRight")
GAZE = {"yaw": (("eyeLookOutLeft", "eyeLookInRight"), ("eyeLookInLeft", "eyeLookOutRight")),
        "pitch": (("eyeLookUpLeft", "eyeLookUpRight"), ("eyeLookDownLeft", "eyeLookDownRight"))}
GAZE_FULL_DEG = 30.0
#: How long the eyes take to jump to a new gaze (s): a saccade, quick but never one frame's cut.
SACCADE_S = 0.1
#: A ``look``: the eyes jump to it at once, as far as EYE_MOST_DEG; the head starts HEAD_LATE_S later, takes HEAD_S and
#: HEAD_SHARE of the turn, and the eyes give back what the head takes.
HEAD_LATE_S, HEAD_S, HEAD_SHARE, EYE_MOST_DEG = 0.09, 0.42, 0.7, 28.0
#: Between looks a held eye still moves: small jumps of about DART_DEG, this many seconds apart.
DART_DEG, DART_S = 0.7, (0.35, 1.3)
#: A blink shuts in SHUT_S, stays shut for a frame and opens in OPEN_S.
SHUT_S, OPEN_S = 0.075, 0.16


def _reach(x: float) -> float:
    """0 to 1 as a hand travels: slow out, quickest in the middle, slow in, with no jump in its acceleration (the least-jerk
    curve of Flash and Hogan, 1985)."""
    x = min(1.0, max(0.0, x))
    return x * x * x * (10 - 15 * x + 6 * x * x)


def _smooth(x: float) -> float:
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _rows(doc: Mapping[str, Any], name: str, fields: Mapping[str, tuple[float, float, float]], shape: str) -> list[dict[str, Any]]:
    """The rows of one timed list, each number checked and its default filled in (``fields``: default, lowest, highest),
    in time order."""
    rows = doc.get(name) or []
    if not isinstance(rows, list) or len(rows) > 256 or not all(isinstance(r, Mapping) and r.get("at_s") is not None for r in rows):
        raise Refusal(f"{name} is at most 256 of {shape}")
    out = []
    for k, r in enumerate(rows):
        try:
            out.append({**r, "at_s": _num(r, "at_s", 0.0, 0.0, MOST_SECONDS),
                        **{f: _num(r, f, *limits) for f, limits in fields.items()}})
        except Refusal as error:
            raise Refusal(f"{name}[{k}].{error}") from None
    return sorted(out, key=lambda r: r["at_s"])


def looks(rows: Sequence[Mapping[str, Any]], frames: int, fps: int, seed: int) -> tuple[np.ndarray, np.ndarray]:
    """Where the eyes point in the head and where the head points, from looks in the room (F x 2 each: yaw, pitch)."""
    t = np.arange(frames) / fps
    want, head = np.zeros((frames, 2)), np.zeros((frames, 2))
    last, held = np.zeros(2), np.zeros(2)
    for r in rows:
        to = np.array([r["yaw_deg"], r["pitch_deg"]])
        at = np.array([_smooth((x - r["at_s"] + 1 / fps) / SACCADE_S) for x in t])[:, None]
        want = want + (to - last) * at
        goal = to * r["head_share"]
        way = np.array([_smooth((x - r["at_s"] - HEAD_LATE_S) / HEAD_S) for x in t])[:, None]
        head = head + (goal - held) * way
        last, held = to, goal
    rng = np.random.default_rng(seed + 1)
    at, off = 0.0, np.zeros((frames, 2))
    while at < frames / fps:
        n = int(at * fps)
        off[n:] = rng.normal(0, DART_DEG / 2, 2)
        at += rng.uniform(*DART_S)
    return np.clip(want + off - head, -EYE_MOST_DEG, EYE_MOST_DEG), head


def expression(params: Mapping[str, Any], tools: Mapping[str, str], out: str | Path = "out") -> dict[str, Any]:
    """``face.expression``: ``out/face.json`` (render.face_curves.v1) and ``out/report.json``."""
    out = _out(out)
    try:
        doc = json.loads(Path(params["keys"]).read_text())
    except ValueError as error:
        raise Refusal(f"keys is not JSON: {error}") from None
    if not isinstance(doc, Mapping):
        raise Refusal("keys is {seconds?, keys: [{at_s, expression, strength?, ease_s?}], gaze?: [{at_s, yaw_deg, pitch_deg}]}")
    mouth = None
    if params.get("mouth"):
        try:
            mouth = json.loads(Path(params["mouth"]).read_text())
        except ValueError as error:
            raise Refusal(f"mouth is not JSON: {error}") from None
        if not isinstance(mouth, Mapping) or mouth.get("schema") != FACE_SCHEMA or not isinstance(mouth.get("skin"), Mapping):
            raise Refusal(f"mouth is a {FACE_SCHEMA} file (face.visemes or face.from_audio writes one)")
    fps = int(params.get("fps") or (mouth or {}).get("fps") or 30)
    keys = doc.get("keys") or []
    if not isinstance(keys, list) or len(keys) > 256:
        raise Refusal("keys lists at most 256 expression keys")
    for k, key in enumerate(keys):
        if not isinstance(key, Mapping) or not isinstance(key.get("at_s"), (int, float)) or key.get("expression") not in EXPRESSIONS:
            raise Refusal(f"keys[{k}] is {{at_s, expression}} with an expression of: {', '.join(EXPRESSIONS)}")
    seconds = doc.get("seconds")
    if seconds is None:
        seconds = (mouth or {}).get("frames", 0) / fps if mouth else max([k["at_s"] for k in keys] + [0]) + 1.0
    if not isinstance(seconds, (int, float)) or not 0 < seconds <= MOST_SECONDS:
        raise Refusal(f"seconds is above 0 and at most {MOST_SECONDS:.0f}")
    frames = max(1, int(round(seconds * fps)))
    accents = _rows(doc, "accents", {"rise_s": (0.12, 0.0, 5.0), "hold_s": (0.15, 0.0, 60.0), "fall_s": (0.35, 0.0, 5.0)},
                    "{at_s, shapes: {ARKit name: 0 to 1}, rise_s?, hold_s?, fall_s?}")
    for k, a in enumerate(accents):
        shapes = a.get("shapes")
        if not isinstance(shapes, Mapping) or not shapes or not set(shapes) <= ARKIT:
            raise Refusal(f"accents[{k}].shapes is {{ARKit shape: 0 to 1}}, such as browInnerUp")
        a["shapes"] = {n: _num(shapes, n, 0.0, 0.0, 1.0) for n in shapes}
    look = _rows(doc, "look", {"yaw_deg": (0.0, -80.0, 80.0), "pitch_deg": (0.0, -50.0, 50.0), "head_share": (HEAD_SHARE, 0.0, 1.0)},
                 "{at_s, yaw_deg, pitch_deg, head_share?}")
    if look and doc.get("gaze"):
        raise Refusal("name look (the eyes lead, the head follows) or gaze (the eyes alone), not both")
    asked = [r["at_s"] for r in _rows(doc, "blinks", {}, "{at_s}")]
    skin: dict[str, list[float]] = {}

    def channel(name: str) -> list[float]:
        return skin.setdefault(name, [0.0] * frames)

    ordered = sorted(keys, key=lambda k: k["at_s"])
    for i in range(frames):
        t = i / fps
        prev = [k for k in ordered if k["at_s"] <= t]
        if not prev:
            continue
        cur = prev[-1]
        before = prev[-2] if len(prev) > 1 else {"expression": "neutral", "strength": 0.0}
        ease = float(cur.get("ease_s", 0.3) or 0.0)
        mix = 1.0 if ease <= 0 else _smooth((t - cur["at_s"]) / ease)
        a = {n: v * float(before.get("strength", 1.0)) for n, v in EXPRESSIONS[before["expression"]].items()}
        b = {n: v * float(cur.get("strength", 1.0)) for n, v in EXPRESSIONS[cur["expression"]].items()}
        for n in set(a) | set(b):
            channel(n)[i] = round(a.get(n, 0.0) * (1 - mix) + b.get(n, 0.0) * mix, 4)
    for a in accents:                       # on top of the expression: a brow that arrives with a word
        for i in range(frames):
            t = i / fps - a["at_s"]
            up = 1.0 if a["rise_s"] <= 0 else _smooth(t / a["rise_s"] + 1.0)      # full at at_s
            w = up if t <= a["hold_s"] else 1.0 - (1.0 if a["fall_s"] <= 0 else _smooth((t - a["hold_s"]) / a["fall_s"]))
            if w > 0:
                for n, v in a["shapes"].items():
                    channel(n)[i] = round(min(1.0, channel(n)[i] + v * w), 4)
    head = None
    if look:
        eye, head = looks(look, frames, fps, int(params.get("seed") or 0))
        for axis, k in (("yaw", 0), ("pitch", 1)):
            for i, v in enumerate(eye[:, k] / GAZE_FULL_DEG):
                for n in GAZE[axis][0 if v > 0 else 1]:
                    channel(n)[i] = round(min(1.0, abs(float(v))), 4)
        for s in ("Left", "Right"):          # the lid rides on the ball: it comes down as the eye looks down
            for i, v in enumerate(channel(f"eyeLookDown{s}")):
                channel(f"eyeBlink{s}")[i] = round(0.45 * v, 4)
    gaze = doc.get("gaze") or []
    if gaze:
        if not isinstance(gaze, list) or not all(isinstance(g, Mapping) and isinstance(g.get("at_s"), (int, float)) for g in gaze):
            raise Refusal("gaze is [{at_s, yaw_deg, pitch_deg}]")
        g_sorted = sorted(gaze, key=lambda g: g["at_s"])
        for i in range(frames):
            prev = [g for g in g_sorted if g["at_s"] <= i / fps]
            if not prev:
                continue
            g = prev[-1]
            last = prev[-2] if len(prev) > 1 else g
            mix = _smooth((i / fps - g["at_s"] + 1 / fps) / SACCADE_S)
            for axis, (pos_side, neg_side) in GAZE.items():
                v = (float(last.get(f"{axis}_deg", 0.0)) * (1 - mix) + float(g.get(f"{axis}_deg", 0.0)) * mix) / GAZE_FULL_DEG
                for n in pos_side if v > 0 else neg_side:
                    channel(n)[i] = round(min(1.0, abs(v)), 4)
    blinks = []
    rate = 0.0 if asked else _num(params, "blinks_per_minute", 17.0, 0.0, 40.0)
    for at in asked:                        # at a thought: a change of mind, the end of a phrase, a turn of the eyes
        if at < seconds:
            blinks.append(round(at, 3))
        for i in range(max(0, int(at * fps)), min(frames, int((at + SHUT_S + OPEN_S) * fps) + 3)):
            t = i / fps - at
            v = _smooth(t / SHUT_S) if t <= SHUT_S + 1 / fps else 1.0 - _smooth((t - SHUT_S - 1 / fps) / OPEN_S)
            for n in ("eyeBlinkLeft", "eyeBlinkRight"):
                channel(n)[i] = round(max(channel(n)[i], v), 4)
    if rate > 0:
        rng = random.Random(int(params.get("seed") or 0))
        t = rng.uniform(0.8, 2.5)
        while t < seconds - 0.2:
            length = rng.uniform(0.1, 0.25)
            blinks.append(round(t, 3))
            for i in range(int(t * fps), min(frames, int((t + length) * fps) + 1)):
                x = (i / fps - t) / length
                v = round(math.sin(math.pi * min(1.0, max(0.0, x))), 4)
                for n in ("eyeBlinkLeft", "eyeBlinkRight"):
                    channel(n)[i] = max(channel(n)[i], v)
            t += max(0.4, rng.gauss(60.0 / rate, 0.8))
    if mouth:
        m_skin = mouth["skin"]
        for n, values in m_skin.items():
            if not isinstance(values, list):
                continue
            vals = [float(v) for v in values[:frames]] + [0.0] * max(0, frames - len(values))
            if n in MOUTH:
                skin[n] = [round(v, 4) for v in vals]
            else:
                c = channel(n)
                skin[n] = [round(min(1.0, c[i] + vals[i]), 4) for i in range(frames)]
    face = {"schema": FACE_SCHEMA, "model": "face.expression from named expressions" + (" over a mouth file" if mouth else ""),
            "fps": fps, "frames": frames, "frame_time": "frame i is at i / fps seconds of the line", "skin": skin}
    if head is not None:                    # degrees from the figure's own front: yaw to its left, pitch up
        face["head"] = {n: [round(float(v), 3) for v in head[:, k]] for k, n in enumerate(("yaw_deg", "pitch_deg"))}
    (out / "face.json").write_text(json.dumps(face, sort_keys=True) + "\n")
    report = {"schema": "render.face_expression_report.v1", "fps": fps, "frames": frames, "seconds": round(frames / fps, 3),
              "keys": [{"at_s": k["at_s"], "expression": k["expression"], "strength": k.get("strength", 1.0)} for k in ordered],
              "blinks": blinks, "blinks_per_minute": round(len(blinks) / seconds * 60.0, 1) if seconds else 0.0,
              "channels": sorted(skin), "mouth": bool(mouth)}
    (out / "report.json").write_text(json.dumps(report, indent=1))
    return {"channels": len(skin), "blinks": len(blinks)}
