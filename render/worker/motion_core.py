"""Body motion as arrays: reading BVH, retargeting onto a figure's skeleton, the cleanup passes and their scores.

Plain numpy, no ``bpy``: ``worker/motion_build.py`` runs it inside Blender (whose Python carries numpy) for
``motion.retarget``, ``worker/motion_library.py`` reads the library with it, and the contract tests run it anywhere.

Everything here is Z up, in metres, at the clip's own frame rate. A source is a ``Motion``: each joint's world rotation
every frame (``rot``, F x J x 3 x 3), its rest rotation and position, and the root's world position every frame. A BVH
file is Y up in its own units; ``bvh_motion`` turns it Z up (as Blender's BVH import does) and keeps its units, since a
retarget scales the root's travel by the two figures' hip heights, never by a unit guess.

**Retargeting** is by bone direction (``retarget``). For each target bone that the bone map names, the rest alignment
``A`` turns the target bone's rest direction (towards its first mapped child, or its tail) onto the source joint's rest
direction (towards the same mapped child, or its own end). Every frame the target bone's world rotation is the source
joint's change from rest times ``A`` times the target's rest rotation, so it points where the source bone points and
twists as it twists, whatever either figure's rest pose (T or A). An unmapped bone keeps its rest pose under its parent.
The root bone's world position is the source root's travel scaled by hip height. The result is each bone's world
matrix every frame and its Blender pose basis (``matrix_basis``), which ``motion_build.py`` keys as it is.

**Cleanup** (``cleanup``), in this order, each optional and each scored before and after (``motion_scores``, the same
formulas as ``measure.motion``):

- ``jitter_hz``: a zero-phase second-order Butterworth low-pass over every bone's rotation and the root's position;
- ``drift``: ``keep``, ``in_place`` (no horizontal root travel) or ``detrend`` (the straight-line horizontal creep of a
  clip that should stand still is removed);
- ``ground``: the clip is moved up or down so its feet's contacts sit on the ground;
- ``foot_lock``: while a foot is planted (within ``contact_height`` of the ground and slower than ``contact_speed``),
  its contact joint is held where the contact began (the mean of the plant), the leg reaching it by two-bone IK with the
  knee kept in its own plane, eased over ``lock_blend`` frames at each end;
- ``limits``: each named bone's pose basis, as Blender's XYZ Euler angles in degrees, is clamped to ``[low, high]``.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from typing import Any, Mapping, Sequence

import numpy as np

MOTION_SCHEMA = "render.motion.v1"
#: Blender's BVH import: Y up and -Z forward in the file become Z up and Y forward.
Y_UP_TO_Z_UP = np.array([[1.0, 0.0, 0.0], [0.0, 0.0, -1.0], [0.0, 1.0, 0.0]])
MOST_FRAMES = 36000
MOST_JOINTS = 256


class MotionError(ValueError):
    """A motion, a skeleton or a map that cannot be used, named."""


# -- rotations -----------------------------------------------------------------------------------------------------------

def axis_rot(axis: str, degrees: np.ndarray) -> np.ndarray:
    """Rotation matrices about X, Y or Z, one per angle (... x 3 x 3)."""
    a = np.radians(np.asarray(degrees, dtype=float))
    c, s = np.cos(a), np.sin(a)
    m = np.zeros(a.shape + (3, 3))
    i = "XYZ".index(axis)
    j, k = (i + 1) % 3, (i + 2) % 3
    m[..., i, i] = 1.0
    m[..., j, j], m[..., j, k], m[..., k, j], m[..., k, k] = c, -s, s, c
    return m


def rot_between(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """The smallest rotation taking direction ``a`` onto direction ``b``."""
    a = np.asarray(a, float) / (np.linalg.norm(a) or 1.0)
    b = np.asarray(b, float) / (np.linalg.norm(b) or 1.0)
    v, c = np.cross(a, b), float(np.dot(a, b))
    if c < -1 + 1e-9:                       # opposite: half a turn about any axis square to a
        axis = np.cross(a, [1.0, 0.0, 0.0])
        if np.linalg.norm(axis) < 1e-6:
            axis = np.cross(a, [0.0, 1.0, 0.0])
        axis /= np.linalg.norm(axis)
        return 2 * np.outer(axis, axis) - np.eye(3)
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + k + k @ k / (1 + c)


def mat_to_quat(m: np.ndarray) -> np.ndarray:
    """Unit quaternions (w, x, y, z) of rotation matrices (... x 3 x 3)."""
    m = np.asarray(m, float)
    w = np.sqrt(np.maximum(0.0, 1 + m[..., 0, 0] + m[..., 1, 1] + m[..., 2, 2])) / 2
    x = np.sqrt(np.maximum(0.0, 1 + m[..., 0, 0] - m[..., 1, 1] - m[..., 2, 2])) / 2
    y = np.sqrt(np.maximum(0.0, 1 - m[..., 0, 0] + m[..., 1, 1] - m[..., 2, 2])) / 2
    z = np.sqrt(np.maximum(0.0, 1 - m[..., 0, 0] - m[..., 1, 1] + m[..., 2, 2])) / 2
    x = np.copysign(x, m[..., 2, 1] - m[..., 1, 2])
    y = np.copysign(y, m[..., 0, 2] - m[..., 2, 0])
    z = np.copysign(z, m[..., 1, 0] - m[..., 0, 1])
    q = np.stack([w, x, y, z], axis=-1)
    return q / np.linalg.norm(q, axis=-1, keepdims=True)


def quat_to_mat(q: np.ndarray) -> np.ndarray:
    q = np.asarray(q, float)
    q = q / np.linalg.norm(q, axis=-1, keepdims=True)
    w, x, y, z = q[..., 0], q[..., 1], q[..., 2], q[..., 3]
    m = np.empty(q.shape[:-1] + (3, 3))
    m[..., 0, 0], m[..., 0, 1], m[..., 0, 2] = 1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)
    m[..., 1, 0], m[..., 1, 1], m[..., 1, 2] = 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)
    m[..., 2, 0], m[..., 2, 1], m[..., 2, 2] = 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)
    return m


def continuous(q: np.ndarray, axis: int = 0) -> np.ndarray:
    """Quaternions along ``axis`` with each one's sign chosen nearest the one before, so they can be filtered."""
    q = np.array(q, float)
    moved = np.moveaxis(q, axis, 0)
    for i in range(1, moved.shape[0]):
        flip = np.sum(moved[i] * moved[i - 1], axis=-1) < 0
        moved[i][flip] *= -1
    return np.moveaxis(moved, 0, axis)


def mat_to_euler_xyz(m: np.ndarray) -> np.ndarray:
    """Blender's XYZ Euler angles in degrees (the matrix is Rz @ Ry @ Rx)."""
    m = np.asarray(m, float)
    y = np.arcsin(np.clip(-m[..., 2, 0], -1, 1))
    x = np.arctan2(m[..., 2, 1], m[..., 2, 2])
    z = np.arctan2(m[..., 1, 0], m[..., 0, 0])
    return np.degrees(np.stack([x, y, z], axis=-1))


def euler_xyz_to_mat(e: np.ndarray) -> np.ndarray:
    e = np.asarray(e, float)
    return axis_rot("Z", e[..., 2]) @ axis_rot("Y", e[..., 1]) @ axis_rot("X", e[..., 0])


def yaw(degrees: float) -> np.ndarray:
    return axis_rot("Z", np.asarray(degrees))


# -- a source: BVH ----------------------------------------------------------------------------------------------------

@dataclass
class Motion:
    """A source motion: Z up, its own units. ``rot`` and ``pos`` are world rotations and positions per frame."""

    names: list[str]
    parents: list[int]
    fps: float
    rest_pos: np.ndarray            # J x 3
    rest_rot: np.ndarray            # J x 3 x 3
    rot: np.ndarray                 # F x J x 3 x 3
    pos: np.ndarray                 # F x J x 3
    ends: dict[int, np.ndarray] = field(default_factory=dict)   # rest position of a joint's end, where it has no child

    @property
    def frames(self) -> int:
        return int(self.rot.shape[0])

    def index(self, name: str) -> int:
        return self.names.index(name)

    def children(self, j: int) -> list[int]:
        return [k for k, p in enumerate(self.parents) if p == j]

    def hips(self) -> int:
        """The hips: the first joint down from the root where the skeleton branches (a glTF ``root`` bone on the floor
        above ``pelvis`` is passed over)."""
        k = 0
        while len(self.children(k)) == 1:
            k = self.children(k)[0]
        return k

    def hip_height(self) -> float:
        """The hips' rest height above the lowest rest point (joints and ends): the unit a retarget scales by."""
        low = min(float(self.rest_pos[:, 2].min()), *(float(e[2]) for e in self.ends.values())) if self.ends else \
            float(self.rest_pos[:, 2].min())
        h = float(self.rest_pos[self.hips(), 2]) - low
        if h <= 0:
            raise MotionError("the source's hips are not above its lowest point at rest")
        return h


_CHANNEL = re.compile(r"^([XYZ])(position|rotation)$", re.I)


def parse_bvh(text: str) -> dict[str, Any]:
    """A BVH file's hierarchy and motion: names, parents, offsets, channels per joint, end offsets, frame time, data."""
    tokens = text.split()
    i, names, parents, offsets, channels, ends, stack = 0, [], [], [], [], {}, []
    if not tokens or tokens[0].upper() != "HIERARCHY":
        raise MotionError("a BVH file begins with HIERARCHY")
    i = 1
    while i < len(tokens) and tokens[i].upper() != "MOTION":
        word = tokens[i].upper()
        if word in ("ROOT", "JOINT"):
            names.append(tokens[i + 1])
            parents.append(stack[-1] if stack else -1)
            if word == "ROOT" and stack:
                raise MotionError("a BVH file has one ROOT")
            i += 2
        elif word == "END":
            i += 2                                  # "End Site"
            if tokens[i] != "{" or tokens[i + 1].upper() != "OFFSET":
                raise MotionError("an End Site holds one OFFSET")
            ends[stack[-1]] = np.array([float(t) for t in tokens[i + 2:i + 5]])
            i += 6                                  # { OFFSET x y z }
            continue
        elif word == "{":
            stack.append(len(names) - 1)
            i += 1
        elif word == "}":
            stack.pop()
            i += 1
        elif word == "OFFSET":
            offsets.append([float(t) for t in tokens[i + 1:i + 4]])
            i += 4
        elif word == "CHANNELS":
            n = int(tokens[i + 1])
            names_ = tokens[i + 2:i + 2 + n]
            if not all(_CHANNEL.match(c) for c in names_):
                raise MotionError(f"joint {names[-1]} has a channel BVH does not define")
            channels.append(names_)
            i += 2 + n
        else:
            raise MotionError(f"unexpected {tokens[i]!r} in the BVH hierarchy")
        if len(names) > MOST_JOINTS:
            raise MotionError(f"a BVH file has at most {MOST_JOINTS} joints")
    if not names or len(offsets) != len(names) or len(channels) != len(names):
        raise MotionError("every BVH joint has an OFFSET and CHANNELS")
    if i + 5 > len(tokens) or tokens[i + 1].rstrip(":").upper() != "FRAMES" or tokens[i + 3].upper() != "FRAME":
        raise MotionError("the MOTION section starts with Frames: and Frame Time:")
    frames, frame_time = int(tokens[i + 2]), float(tokens[i + 5])
    width = sum(len(c) for c in channels)
    data = np.array(tokens[i + 6:i + 6 + frames * width], dtype=float)
    if frames < 1 or frames > MOST_FRAMES or data.size != frames * width or frame_time <= 0:
        raise MotionError(f"the MOTION section holds {frames} frames of {width} channels at a positive frame time")
    return {"names": names, "parents": parents, "offsets": np.array(offsets), "channels": channels, "ends": ends,
            "fps": 1.0 / frame_time, "data": data.reshape(frames, width)}


def bvh_motion(text: str) -> Motion:
    """A BVH file as a ``Motion``: forward kinematics of its channels, turned Z up."""
    b = parse_bvh(text)
    names, parents, offsets, data = b["names"], b["parents"], b["offsets"], b["data"]
    f, j = data.shape[0], len(names)
    rot, pos = np.zeros((f, j, 3, 3)), np.zeros((f, j, 3))
    col = 0
    for k in range(j):
        local = np.broadcast_to(np.eye(3), (f, 3, 3)).copy()
        shift = np.zeros((f, 3))
        for name in b["channels"][k]:
            axis, kind = _CHANNEL.match(name).groups()
            values = data[:, col]
            col += 1
            if kind.lower() == "rotation":
                local = local @ axis_rot(axis.upper(), values)
            else:
                shift[:, "XYZ".index(axis.upper())] = values
        p = parents[k]
        if p < 0:
            rot[:, k], pos[:, k] = local, offsets[k] + shift
        else:
            rot[:, k] = rot[:, p] @ local
            pos[:, k] = pos[:, p] + np.einsum("fij,fj->fi", rot[:, p], offsets[k] + shift)
    rest_pos = np.zeros((j, 3))
    for k in range(j):
        rest_pos[k] = offsets[k] if parents[k] < 0 else rest_pos[parents[k]] + offsets[k]
    c = Y_UP_TO_Z_UP
    ends = {k: c @ (rest_pos[k] + e) for k, e in b["ends"].items()}
    return Motion(names=names, parents=parents, fps=b["fps"], rest_pos=rest_pos @ c.T,
                  rest_rot=np.broadcast_to(np.eye(3), (j, 3, 3)).copy(), rot=c @ rot @ c.T, pos=pos @ c.T, ends=ends)


def from_world(names: Sequence[str], parents: Sequence[int], fps: float, rest: np.ndarray, world: np.ndarray,
               tails: np.ndarray | None = None) -> Motion:
    """A ``Motion`` from rest and per-frame world matrices (J x 4 x 4, F x J x 4 x 4): an FBX or GLB armature as
    Blender samples it. ``tails`` (J x 3) gives each childless bone its end."""
    ends = {k: tails[k] for k in range(len(names)) if tails is not None and not any(p == k for p in parents)}
    return Motion(names=list(names), parents=list(parents), fps=float(fps), rest_pos=rest[:, :3, 3].copy(),
                  rest_rot=rest[:, :3, :3].copy(), rot=world[:, :, :3, :3].copy(), pos=world[:, :, :3, 3].copy(),
                  ends=ends)


# -- a target: the figure's skeleton --------------------------------------------------------------------------------

@dataclass
class Skeleton:
    """A figure's armature at rest: names, parents (-1 for none), each bone's rest matrix in world space (Blender's
    ``matrix_world @ bone.matrix_local``: columns are the bone's axes, the last its head) and tail."""

    names: list[str]
    parents: list[int]
    rest: np.ndarray                # J x 4 x 4
    tails: np.ndarray               # J x 3

    def __post_init__(self) -> None:
        if len(self.names) != len(self.parents) or self.rest.shape != (len(self.names), 4, 4):
            raise MotionError("a skeleton has a name, a parent and a rest matrix for every bone")
        seen, order = set(), []
        while len(order) < len(self.names):
            grew = False
            for k, p in enumerate(self.parents):
                if k not in seen and (p < 0 or p in seen):
                    seen.add(k)
                    order.append(k)
                    grew = True
            if not grew:
                raise MotionError("the skeleton's parents form a loop")
        self.order = order

    def index(self, name: str) -> int:
        return self.names.index(name)

    def children(self, j: int) -> list[int]:
        return [k for k, p in enumerate(self.parents) if p == j]

    def heads(self) -> np.ndarray:
        return self.rest[:, :3, 3]

    def hip_height(self, root: int) -> float:
        low = min(float(self.heads()[:, 2].min()), float(self.tails[:, 2].min()))
        h = float(self.heads()[root, 2]) - low
        if h <= 0:
            raise MotionError("the figure's root bone is not above its lowest point at rest")
        return h


def fk(skel: Skeleton, basis: np.ndarray) -> np.ndarray:
    """World matrices (F x J x 4 x 4) from pose bases: Blender's ``parent_world @ (parent_rest^-1 @ rest) @ basis``."""
    world = np.empty_like(basis)
    inv = np.linalg.inv(skel.rest)
    for b in skel.order:
        p = skel.parents[b]
        if p < 0:
            world[:, b] = skel.rest[b] @ basis[:, b]
        else:
            world[:, b] = world[:, p] @ (inv[p] @ skel.rest[b]) @ basis[:, b]
    return world


def basis_from_world(skel: Skeleton, world: np.ndarray) -> np.ndarray:
    basis = np.empty_like(world)
    inv = np.linalg.inv(skel.rest)
    for b in skel.order:
        p = skel.parents[b]
        rel = inv[b] if p < 0 else np.linalg.inv(inv[p] @ skel.rest[b]) @ np.linalg.inv(world[:, p])
        basis[:, b] = rel @ world[:, b]
    return basis


# -- bone maps --------------------------------------------------------------------------------------------------------

#: The figure's bones (MPFB2's game_engine skeleton, the same names as the Unreal-style rigs) from each source naming.
GAME_ENGINE_CORE = ("pelvis", "spine_01", "spine_02", "spine_03", "neck_01", "head", "clavicle_l", "upperarm_l",
                    "lowerarm_l", "hand_l", "clavicle_r", "upperarm_r", "lowerarm_r", "hand_r", "thigh_l", "calf_l",
                    "foot_l", "ball_l", "thigh_r", "calf_r", "foot_r", "ball_r")
MAPS: dict[str, dict[str, str]] = {
    "cmu": {"pelvis": "Hips", "spine_01": "LowerBack", "spine_02": "Spine", "spine_03": "Spine1", "neck_01": "Neck",
            "head": "Head", "clavicle_l": "LeftShoulder", "upperarm_l": "LeftArm", "lowerarm_l": "LeftForeArm",
            "hand_l": "LeftHand", "clavicle_r": "RightShoulder", "upperarm_r": "RightArm", "lowerarm_r": "RightForeArm",
            "hand_r": "RightHand", "thigh_l": "LeftUpLeg", "calf_l": "LeftLeg", "foot_l": "LeftFoot",
            "ball_l": "LeftToeBase", "thigh_r": "RightUpLeg", "calf_r": "RightLeg", "foot_r": "RightFoot",
            "ball_r": "RightToeBase"},
    "mixamo_names": {"pelvis": "Hips", "spine_01": "Spine", "spine_02": "Spine1", "spine_03": "Spine2",
                     "neck_01": "Neck", "head": "Head", "clavicle_l": "LeftShoulder", "upperarm_l": "LeftArm",
                     "lowerarm_l": "LeftForeArm", "hand_l": "LeftHand", "clavicle_r": "RightShoulder",
                     "upperarm_r": "RightArm", "lowerarm_r": "RightForeArm", "hand_r": "RightHand",
                     "thigh_l": "LeftUpLeg", "calf_l": "LeftLeg", "foot_l": "LeftFoot", "ball_l": "LeftToeBase",
                     "thigh_r": "RightUpLeg", "calf_r": "RightLeg", "foot_r": "RightFoot", "ball_r": "RightToeBase"},
    "game_engine": {name: name for name in GAME_ENGINE_CORE},
    # Rigify's deform bones, as Quaternius's Universal Animation Library 1 names them.
    #: VRoid Studio's bone names, which most VRM avatars carry.
    "vroid": {"pelvis": "J_Bip_C_Hips", "spine_01": "J_Bip_C_Spine", "spine_02": "J_Bip_C_Chest", "spine_03": "J_Bip_C_UpperChest", "neck_01": "J_Bip_C_Neck", "head": "J_Bip_C_Head", "clavicle_l": "J_Bip_L_Shoulder", "upperarm_l": "J_Bip_L_UpperArm", "lowerarm_l": "J_Bip_L_LowerArm", "hand_l": "J_Bip_L_Hand", "thigh_l": "J_Bip_L_UpperLeg", "calf_l": "J_Bip_L_LowerLeg", "foot_l": "J_Bip_L_Foot", "ball_l": "J_Bip_L_ToeBase", "clavicle_r": "J_Bip_R_Shoulder", "upperarm_r": "J_Bip_R_UpperArm", "lowerarm_r": "J_Bip_R_LowerArm", "hand_r": "J_Bip_R_Hand", "thigh_r": "J_Bip_R_UpperLeg", "calf_r": "J_Bip_R_LowerLeg", "foot_r": "J_Bip_R_Foot", "ball_r": "J_Bip_R_ToeBase"},
    #: The VRM humanoid names (VRM 1.0 spec), for avatars whose bones are named by their humanoid role.
    "vrm_humanoid": {"pelvis": "hips", "spine_01": "spine", "spine_02": "chest", "spine_03": "upperChest", "neck_01": "neck", "head": "head", "clavicle_l": "leftShoulder", "upperarm_l": "leftUpperArm", "lowerarm_l": "leftLowerArm", "hand_l": "leftHand", "thigh_l": "leftUpperLeg", "calf_l": "leftLowerLeg", "foot_l": "leftFoot", "ball_l": "leftToes", "clavicle_r": "rightShoulder", "upperarm_r": "rightUpperArm", "lowerarm_r": "rightLowerArm", "hand_r": "rightHand", "thigh_r": "rightUpperLeg", "calf_r": "rightLowerLeg", "foot_r": "rightFoot", "ball_r": "rightToes"},
    "rigify": {"pelvis": "DEF-hips", "spine_01": "DEF-spine.001", "spine_02": "DEF-spine.002",
               "spine_03": "DEF-spine.003", "neck_01": "DEF-neck", "head": "DEF-head", "clavicle_l": "DEF-shoulder.L",
               "upperarm_l": "DEF-upper_arm.L", "lowerarm_l": "DEF-forearm.L", "hand_l": "DEF-hand.L",
               "clavicle_r": "DEF-shoulder.R", "upperarm_r": "DEF-upper_arm.R", "lowerarm_r": "DEF-forearm.R",
               "hand_r": "DEF-hand.R", "thigh_l": "DEF-thigh.L", "calf_l": "DEF-shin.L", "foot_l": "DEF-foot.L",
               "ball_l": "DEF-toe.L", "thigh_r": "DEF-thigh.R", "calf_r": "DEF-shin.R", "foot_r": "DEF-foot.R",
               "ball_r": "DEF-toe.R"},
}


def _plain(name: str) -> str:
    """A bone name without an armature prefix (``mixamorig:Hips``, ``Armature|Hips``), in lower case."""
    return re.split(r"[:|]", name)[-1].lower()


#: The presets that may name the figure's bones instead of the source's (VRM avatars).
FIGURE_MAPS = ("vroid", "vrm_humanoid")


def resolve_map(target: Sequence[str], source: Sequence[str], wanted: str | Mapping[str, str] = "auto") -> dict[str, str]:
    """``{target bone: source joint}``: a named preset, ``auto`` (the preset naming the most source joints) or an
    explicit map. Names are matched without armature prefixes or case. At least the root, both thighs and both upper arms."""
    plain = {_plain(s): s for s in source}
    if isinstance(wanted, Mapping):
        table = dict(wanted)
    elif wanted == "auto":
        table = max(MAPS.values(), key=lambda m: sum(1 for s in m.values() if _plain(s) in plain))
    elif wanted in MAPS:
        table = MAPS[wanted]
    else:
        raise MotionError(f"bone_map is auto, one of {', '.join(MAPS)}, or an object of target: source names")
    own = {_plain(t): t for t in target}
    if not isinstance(wanted, Mapping):
        # A VRM avatar's figure carries VRoid or VRM humanoid names: turn the source map onto them.
        figure = max(FIGURE_MAPS, key=lambda n: sum(1 for b in MAPS[n].values() if _plain(b) in own))
        if sum(1 for b in MAPS[figure].values() if _plain(b) in own) > sum(1 for b in GAME_ENGINE_CORE if b in own):
            table = {MAPS[figure][k]: s for k, s in table.items() if k in MAPS[figure]}
    out = {own[_plain(t)]: plain[_plain(s)] for t, s in table.items() if _plain(t) in own and _plain(s) in plain}
    unknown = [t for t in (table if isinstance(wanted, Mapping) else ()) if _plain(t) not in own]
    if unknown:
        raise MotionError(f"bone_map names {unknown[0]}, which the figure does not have")
    for need in ("pelvis", "thigh_l", "thigh_r", "upperarm_l", "upperarm_r"):
        if need in table and own.get(need) not in out:
            raise MotionError(f"the source has no joint for {need} ({table[need]})")
    if len(out) < 5:
        raise MotionError("the bone map matches fewer than five joints of the source")
    return out


# -- retargeting --------------------------------------------------------------------------------------------------------

@dataclass
class Posed:
    skel: Skeleton
    fps: float
    world: np.ndarray               # F x J x 4 x 4
    basis: np.ndarray               # F x J x 4 x 4
    root: int
    mapped: dict[str, str]
    scale: float

    @property
    def frames(self) -> int:
        return int(self.world.shape[0])


def _first_mapped_child(children, j: int, mapped: set[int]) -> int | None:
    queue = list(children(j))
    while queue:
        k = queue.pop(0)
        if k in mapped:
            return k
        queue += children(k)
    return None


def _triad(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """An orthonormal frame (columns) from a primary direction and a secondary one."""
    a = u / np.linalg.norm(u)
    c = np.cross(a, v)
    c /= np.linalg.norm(c) or 1.0
    return np.column_stack([a, c, np.cross(c, a)])


def _aims(src: Motion, skel: Skeleton, t_idx: Mapping[int, int], b: int, s: int):
    """A mapped bone's rest aim on each skeleton: towards its first mapped child, else along its tail and the source
    joint's child or end, else (a glTF head with neither) along the line from each one's parent."""
    heads = skel.heads()
    along = skel.tails[b] - heads[b]
    level = list(skel.children(b))
    while level:                    # the nearest mapped bones below that sit apart from it on both skeletons
        found = []
        for c in level:
            if c in t_idx:
                aim_t, aim_s = heads[c] - heads[b], src.rest_pos[t_idx[c]] - src.rest_pos[s]
                if np.linalg.norm(aim_t) > 1e-6 and np.linalg.norm(aim_s) > 1e-6:
                    found.append((aim_t, aim_s))
        if found:
            # Of several (a chest's neck and clavicles, the hips' spine and thighs), the one the bone points at: the
            # chain it continues. Aiming a chest at a clavicle tipped the neck 38 degrees forward on a standing idle.
            return max(found, key=lambda pair: float(np.dot(pair[0], along)) / float(np.linalg.norm(pair[0])))
        level = [k for c in level for k in skel.children(c)]
    kids = src.children(s)
    end = src.rest_pos[kids[0]] if kids else src.ends.get(s)
    aim_t = skel.tails[b] - heads[b]
    aim_s = None if end is None else end - src.rest_pos[s]
    if aim_s is None or np.linalg.norm(aim_s) < 1e-9:
        ps, pt = src.parents[s], skel.parents[b]
        if ps >= 0 and pt >= 0:
            return heads[b] - heads[pt], src.rest_pos[s] - src.rest_pos[ps]
        return None, None
    return aim_t, aim_s


def retarget(src: Motion, skel: Skeleton, bone_map: Mapping[str, str]) -> Posed:
    """The source's motion on the figure's skeleton (module docstring)."""
    t_idx = {skel.index(t): src.index(s) for t, s in bone_map.items()}
    roots = [b for b in skel.order if b in t_idx]
    root = roots[0]
    heads = skel.heads()
    align: dict[int, np.ndarray] = {}
    for b in skel.order:
        if b not in t_idx:
            continue
        s = t_idx[b]
        aim_t, aim_s = _aims(src, skel, t_idx, b, s)
        up = b
        while skel.parents[up] >= 0 and skel.parents[up] not in align:
            up = skel.parents[up]
        base = align.get(skel.parents[up]) if skel.parents[up] >= 0 else None
        if base is None:
            # The first mapped bone (the hips): its aim and its left-to-right line together fix its whole turn.
            base = np.eye(3)
            side = [skel.names.index(n) for n in ("thigh_l", "thigh_r") if n in skel.names]
            if len(side) == 2 and all(k in t_idx for k in side) and aim_t is not None:
                across_t = heads[side[0]] - heads[side[1]]
                across_s = src.rest_pos[t_idx[side[0]]] - src.rest_pos[t_idx[side[1]]]
                align[b] = _triad(aim_s, across_s) @ _triad(aim_t, across_t).T
                continue
        ok = aim_s is not None and aim_t is not None and np.linalg.norm(aim_s) > 1e-9 and np.linalg.norm(aim_t) > 1e-9
        # Each bone first takes its parent's alignment (so a turn of the whole body carries down), then the least
        # rotation that lays its own aim on the source's.
        align[b] = rot_between(base @ aim_t, aim_s) @ base if ok else base
    scale = skel.hip_height(root) / src.hip_height()
    f = src.frames
    world = np.zeros((f, len(skel.names), 4, 4))
    world[:, :, 3, 3] = 1.0
    inv = np.linalg.inv(skel.rest)
    s_root = t_idx[root]
    for b in skel.order:
        p = skel.parents[b]
        if b in t_idx:
            s = t_idx[b]
            delta = src.rot[:, s] @ src.rest_rot[s].T
            world[:, b, :3, :3] = delta @ align[b] @ skel.rest[b, :3, :3]
        elif p < 0:
            world[:, b, :3, :3] = skel.rest[b, :3, :3]
        else:
            world[:, b, :3, :3] = world[:, p, :3, :3] @ (inv[p] @ skel.rest[b])[:3, :3]
        if b == root:
            world[:, b, :3, 3] = heads[b] + scale * (src.pos[:, s_root] - src.rest_pos[s_root])
        elif p < 0:
            world[:, b, :3, 3] = heads[b]
        else:
            offset = (inv[p] @ skel.rest[b])[:3, 3]
            world[:, b, :3, 3] = world[:, p, :3, 3] + np.einsum("fij,j->fi", world[:, p, :3, :3], offset)
    basis = basis_from_world(skel, world)
    return Posed(skel=skel, fps=src.fps, world=fk(skel, basis), basis=basis, root=root,
                 mapped={skel.names[b]: src.names[s] for b, s in t_idx.items()}, scale=scale)


#: The limbs scored by ``effector_error``: (from, to) on the figure's skeleton.
LIMBS = (("upperarm_l", "hand_l"), ("upperarm_r", "hand_r"), ("thigh_l", "foot_l"), ("thigh_r", "foot_r"),
         ("neck_01", "head"), ("spine_01", "neck_01"))


def effector_error(src: Motion, posed: Posed) -> dict[str, Any]:
    """How faithfully each limb's pose carried over, whatever the two bodies' proportions: the limb's end seen from its
    start, over the limb's rest length, source against figure (``limb length`` units: 0.1 is a tenth of the limb),
    and the largest angle between a mapped bone's direction and its source's, in degrees."""
    skel, rows = posed.skel, {}
    heads = skel.heads()
    for a, b in LIMBS:
        if a not in posed.mapped or b not in posed.mapped:
            continue
        sa, sb = src.index(posed.mapped[a]), src.index(posed.mapped[b])
        ta, tb = skel.index(a), skel.index(b)
        ls = float(np.linalg.norm(src.rest_pos[sb] - src.rest_pos[sa])) or 1.0
        lt = float(np.linalg.norm(heads[tb] - heads[ta])) or 1.0
        e = np.linalg.norm((src.pos[:, sb] - src.pos[:, sa]) / ls
                           - (posed.world[:, tb, :3, 3] - posed.world[:, ta, :3, 3]) / lt, axis=-1)
        rows[f"{a}>{b}"] = {"mean": round(float(e.mean()), 4), "max": round(float(e.max()), 4)}
    angles = []
    t_idx = {skel.index(t): src.index(s) for t, s in posed.mapped.items()}
    for b, s in t_idx.items():
        aim_t, aim_s = _aims(src, skel, t_idx, b, s)
        if aim_t is None or aim_s is None:
            continue
        rt = posed.world[:, b, :3, :3] @ skel.rest[b, :3, :3].T @ aim_t
        rs = src.rot[:, s] @ src.rest_rot[s].T @ aim_s
        cos = np.sum(rt * rs, -1) / (np.linalg.norm(rt, axis=-1) * np.linalg.norm(rs, axis=-1))
        angles.append(float(np.degrees(np.arccos(np.clip(cos, -1, 1))).max()))
    worst = max((r["max"] for r in rows.values()), default=None)
    return {"unit": "limb length", "limbs": rows, "max": worst,
            "mean": round(float(np.mean([r["mean"] for r in rows.values()])), 4) if rows else None,
            "bone_angle_max_deg": round(max(angles), 3) if angles else None}


# -- scores (measure.motion's formulas) --------------------------------------------------------------------------------

def contact_joints(skel: Skeleton) -> list[str]:
    return [n for n in ("ball_l", "ball_r") if n in skel.names] or [n for n in ("foot_l", "foot_r") if n in skel.names]


def motion_scores(posed: Posed, ground: float = 0.0, contact_height: float = 0.05, contact_speed: float = 0.1) -> dict[str, Any]:
    """Jerk (99th percentile, m/s^3), foot skate (mean planted speed, m/s) and penetration (m), as ``measure.motion``."""
    names = contact_joints(posed.skel)
    return scores_of(posed.world[:, :, :3, 3], posed.fps, [posed.skel.index(n) for n in names], ground,
                     contact_height, contact_speed)


def scores_of(pts: np.ndarray, fps: float, contacts: Sequence[int], ground: float = 0.0, contact_height: float = 0.05,
              contact_speed: float = 0.1) -> dict[str, Any]:
    """``motion_scores`` of joint positions (F x J x 3) and the contact joints' indices."""
    dt = 1.0 / fps
    jerk = None
    if pts.shape[0] >= 4:
        j = (pts[3:] - 3 * pts[2:-1] + 3 * pts[1:-2] - pts[:-3]) / dt ** 3
        jerk = round(float(np.percentile(np.linalg.norm(j, axis=-1), 99)), 3)
    speeds = []
    for k in contacts:
        t = pts[:, k]
        low = (t[1:, 2] - ground <= contact_height) & (t[:-1, 2] - ground <= contact_height)
        slow = np.abs(t[1:, 2] - t[:-1, 2]) / dt <= contact_speed
        v = np.linalg.norm(t[1:, :2] - t[:-1, :2], axis=-1) / dt
        speeds += list(v[low & slow])
    return {"jerk_p99": jerk, "skate_mean": round(float(np.mean(speeds)), 4) if speeds else None,
            "planted_samples": len(speeds), "penetration": round(max(0.0, float(ground - pts[..., 2].min())), 4)}


# -- cleanup ----------------------------------------------------------------------------------------------------------

def butter_lowpass(cutoff_hz: float, fps: float) -> tuple[np.ndarray, np.ndarray]:
    """A second-order Butterworth low-pass (bilinear transform), ``(b, a)``."""
    k = math.tan(math.pi * cutoff_hz / fps)
    q = math.sqrt(2.0)
    norm = 1 / (1 + q * k + k * k)
    b = np.array([k * k, 2 * k * k, k * k]) * norm
    a = np.array([1.0, 2 * (k * k - 1) * norm, (1 - q * k + k * k) * norm])
    return b, a


def _lfilter(b: np.ndarray, a: np.ndarray, x: np.ndarray) -> np.ndarray:
    y = np.zeros_like(x)
    for n in range(x.shape[0]):
        acc = b[0] * x[n]
        if n >= 1:
            acc = acc + b[1] * x[n - 1] - a[1] * y[n - 1]
        if n >= 2:
            acc = acc + b[2] * x[n - 2] - a[2] * y[n - 2]
        y[n] = acc
    return y


def filtfilt(b: np.ndarray, a: np.ndarray, x: np.ndarray) -> np.ndarray:
    """Zero-phase filtering along the first axis, with the ends padded by odd reflection (as scipy's default)."""
    n = x.shape[0]
    pad = min(n - 1, 9)
    if pad < 1:
        return x.copy()
    head = 2 * x[0] - x[pad:0:-1]
    tail = 2 * x[-1] - x[-2:-pad - 2:-1]
    ext = np.concatenate([head, x, tail])
    base = ext[0].copy()
    y = _lfilter(b, a, ext - base)              # from rest at the first sample, so the filter starts settled
    tail_base = y[-1].copy()
    y = _lfilter(b, a, (y - tail_base)[::-1])[::-1] + tail_base
    return y[pad:pad + n] + base


def smooth(posed: Posed, cutoff_hz: float) -> None:
    """Every bone's basis rotation (quaternions) and translation, low-passed in place."""
    if cutoff_hz <= 0 or cutoff_hz >= posed.fps / 2 or posed.frames < 4:
        return
    b, a = butter_lowpass(cutoff_hz, posed.fps)
    q = continuous(mat_to_quat(posed.basis[:, :, :3, :3]))
    q = filtfilt(b, a, q)
    posed.basis[:, :, :3, :3] = quat_to_mat(q)
    posed.basis[:, :, :3, 3] = filtfilt(b, a, posed.basis[:, :, :3, 3])
    posed.world = fk(posed.skel, posed.basis)


def move_root(posed: Posed, delta: np.ndarray) -> None:
    """Moves the root bone's world position by ``delta`` (F x 3 or 3) and everything under it with it."""
    world = posed.world.copy()
    world[:, posed.root, :3, 3] += delta
    rb = basis_from_world(posed.skel, world)
    posed.basis[:, posed.root] = rb[:, posed.root]
    posed.world = fk(posed.skel, posed.basis)


def drift(posed: Posed, mode: str) -> None:
    if mode == "keep":
        return
    p = posed.world[:, posed.root, :3, 3]
    delta = np.zeros_like(p)
    if mode == "in_place":
        delta[:, :2] = p[0, :2] - p[:, :2]
    elif mode == "detrend":
        t = np.arange(len(p), dtype=float)
        for k in range(2):
            slope, icpt = np.polyfit(t, p[:, k], 1) if len(p) > 1 else (0.0, p[0, k])
            delta[:, k] = -(slope * t + icpt) + p[0, k]
    else:
        raise MotionError("drift is keep, in_place or detrend")
    move_root(posed, delta)


def to_ground(posed: Posed, ground: float = 0.0) -> float:
    """Shifts the clip up or down so the lowest joint under the hips, over the whole clip, touches the ground; the
    shift. (A bone above the hips, such as a rig's floor-level ``Root``, does not move with the body.)"""
    body, queue = [], [posed.root]
    while queue:
        k = queue.pop()
        body.append(k)
        queue += posed.skel.children(k)
    shift = float(ground - posed.world[:, body, 2, 3].min())
    move_root(posed, np.array([0.0, 0.0, shift]))
    return shift


def plants(z: np.ndarray, xy: np.ndarray, fps: float, ground: float, height: float, speed: float) -> list[tuple[int, int]]:
    """The frames ``[a, b)`` where a joint is planted: within ``height`` of the ground and moving slower than
    ``speed`` (m/s, in any direction) for at least two frames. A swinging foot moves several metres a second."""
    v = np.zeros(len(z))
    if len(z) > 1:
        step = np.linalg.norm(np.diff(np.column_stack([xy, z]), axis=0), axis=-1) * fps
        v[1:], v[0] = step, step[0]
    on = (z - ground <= height) & (v <= speed)
    runs, start = [], None
    for i, flag in enumerate(list(on) + [False]):
        if flag and start is None:
            start = i
        elif not flag and start is not None:
            if i - start >= 2:
                runs.append((start, i))
            start = None
    return runs


def two_bone(hip: np.ndarray, knee: np.ndarray, ankle: np.ndarray, target: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Rotations (world, applied on the left) for the thigh and the calf so the ankle reaches ``target``, the knee
    staying in the plane of hip, knee and ankle."""
    l1, l2 = np.linalg.norm(knee - hip), np.linalg.norm(ankle - knee)
    to = target - hip
    d = float(np.clip(np.linalg.norm(to), abs(l1 - l2) + 1e-6, l1 + l2 - 1e-6))
    normal = np.cross(knee - hip, ankle - knee)
    if np.linalg.norm(normal) < 1e-9:
        normal = np.cross(knee - hip, [0.0, 0.0, 1.0]) if abs((knee - hip)[2]) < 0.99 * l1 else np.array([1.0, 0, 0])
    normal /= np.linalg.norm(normal)
    aim = to / (np.linalg.norm(to) or 1.0)
    cos_a = (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)
    side = np.cross(normal, aim)
    side /= np.linalg.norm(side) or 1.0
    new_knee = hip + l1 * (cos_a * aim + math.sqrt(max(0.0, 1 - cos_a * cos_a)) * -side)
    if np.dot(new_knee - hip, np.cross(normal, ankle - hip)) * np.dot(knee - hip, np.cross(normal, ankle - hip)) < 0:
        new_knee = hip + l1 * (cos_a * aim + math.sqrt(max(0.0, 1 - cos_a * cos_a)) * side)
    r1 = rot_between(knee - hip, new_knee - hip)
    moved = r1 @ (ankle - knee)
    r2 = rot_between(moved, hip + aim * d - new_knee)
    return r1, r2


def foot_lock(posed: Posed, ground: float, height: float, speed: float, ease: int) -> dict[str, int]:
    """``height`` (m) and ``speed`` (m/s) find the plants (``plants``); ``ease`` frames blend each lock in and out."""
    """Holds each planted contact joint where its plant is, by two-bone IK on the leg (module docstring)."""
    skel, done = posed.skel, {}
    for side in ("l", "r"):
        names = [f"thigh_{side}", f"calf_{side}", f"foot_{side}"]
        if not all(n in skel.names for n in names):
            continue
        contact = f"ball_{side}" if f"ball_{side}" in skel.names else f"foot_{side}"
        th, ca, fo, co = (skel.index(n) for n in (*names, contact))
        w = posed.world
        runs = plants(w[:, co, 2, 3], w[:, co, :2, 3], posed.fps, ground, height, speed)
        weight, lock = np.zeros(posed.frames), np.zeros((posed.frames, 3))
        for a, b in runs:
            target = w[a:b, co, :3, 3].mean(axis=0)
            for i in range(max(0, a - ease), min(posed.frames, b + ease)):
                k = 1.0 if a <= i < b else (1 - (a - i) / (ease + 1) if i < a else 1 - (i - b + 1) / (ease + 1))
                if k > weight[i]:
                    weight[i], lock[i] = k, target
        world = w.copy()
        for i in np.nonzero(weight > 0)[0]:
            delta = (lock[i] - w[i, co, :3, 3]) * weight[i]
            hip, knee, ankle = w[i, th, :3, 3], w[i, ca, :3, 3], w[i, fo, :3, 3]
            r1, r2 = two_bone(hip, knee, ankle, ankle + delta)
            world[i, th, :3, :3] = r1 @ w[i, th, :3, :3]
            world[i, ca, :3, :3] = r2 @ r1 @ w[i, ca, :3, :3]
            world[i, ca, :3, 3] = hip + r1 @ (knee - hip)
            world[i, fo, :3, 3] = world[i, ca, :3, 3] + r2 @ r1 @ (ankle - knee)
        basis = basis_from_world(skel, world)
        for b in (th, ca, fo):
            posed.basis[:, b] = basis[:, b]
        posed.world = fk(skel, posed.basis)
        done[side] = len(runs)
    return done


def clamp_limits(posed: Posed, limits: Mapping[str, Any]) -> int:
    """Clamps the named bones' basis XYZ Euler angles (degrees) to their limits; how many samples moved."""
    moved = 0
    for name, axes in limits.items():
        b = posed.skel.index(name)
        e = mat_to_euler_xyz(posed.basis[:, b, :3, :3])
        before = e.copy()
        for k, axis in enumerate("xyz"):
            if axis in axes:
                lo, hi = axes[axis]
                e[:, k] = np.clip(e[:, k], lo, hi)
        moved += int(np.count_nonzero(np.any(np.abs(e - before) > 1e-6, axis=-1)))
        posed.basis[:, b, :3, :3] = euler_xyz_to_mat(e)
    posed.world = fk(posed.skel, posed.basis)
    return moved


def check_limits(skel_names: Sequence[str], limits: Any) -> dict[str, dict[str, tuple[float, float]]]:
    if not isinstance(limits, Mapping):
        raise MotionError("limits is an object of bone: {x|y|z: [low, high]} in degrees")
    out = {}
    for name, axes in limits.items():
        if name not in skel_names:
            raise MotionError(f"limits names {name}, which the figure does not have")
        if not isinstance(axes, Mapping) or not axes or set(axes) - {"x", "y", "z"}:
            raise MotionError(f"limits.{name} is an object of x, y or z: [low, high]")
        out[name] = {}
        for axis, pair in axes.items():
            if (not isinstance(pair, (list, tuple)) or len(pair) != 2
                    or not all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in pair)
                    or not -180 <= pair[0] <= pair[1] <= 180):
                raise MotionError(f"limits.{name}.{axis} is [low, high] in degrees, -180 to 180")
            out[name][axis] = (float(pair[0]), float(pair[1]))
    return out


CLEANUP_DEFAULTS = {"jitter_hz": 0.0, "drift": "keep", "ground": True, "foot_lock": True, "contact_height": 0.05,
                    "contact_speed": 0.1, "plant_height": 0.08, "plant_speed": 0.6, "lock_blend": 3, "limits": {},
                    "exaggerate": 1.0, "hold_every": 1}
#: Each option's kind and range: ``contact_*`` are measure.motion's planted test (scores), ``plant_*`` the lock's.
CLEANUP_RANGES = {"jitter_hz": (0.0, 30.0), "contact_height": (0.0, 0.5), "contact_speed": (0.0, 5.0),
                  "plant_height": (0.0, 0.5), "plant_speed": (0.0, 5.0), "lock_blend": (0, 30),
                  "exaggerate": (0.25, 3.0), "hold_every": (1, 12)}


def check_cleanup(opts: Any) -> dict[str, Any]:
    """The cleanup options with their defaults, or a ``MotionError`` naming the first wrong one."""
    if not isinstance(opts, Mapping):
        raise MotionError("cleanup is an object of " + ", ".join(CLEANUP_DEFAULTS))
    unknown = sorted(set(opts) - set(CLEANUP_DEFAULTS))
    if unknown:
        raise MotionError(f"cleanup has no option {unknown[0]} (it has {', '.join(CLEANUP_DEFAULTS)})")
    o = {**CLEANUP_DEFAULTS, **opts}
    for key, (lo, hi) in CLEANUP_RANGES.items():
        v = o[key]
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not lo <= v <= hi \
                or (key in ("lock_blend", "hold_every") and v != int(v)):
            raise MotionError(f"cleanup.{key} is a number from {lo} to {hi}")
    for key in ("ground", "foot_lock"):
        if not isinstance(o[key], bool):
            raise MotionError(f"cleanup.{key} is true or false")
    if o["drift"] not in ("keep", "in_place", "detrend"):
        raise MotionError("cleanup.drift is keep, in_place or detrend")
    return o


def exaggerate_basis(basis: np.ndarray, factor: float, skip: Sequence[int] = ()) -> np.ndarray:
    """Every bone's rotation pushed away from (factor above 1) or toward (below 1) its own mean pose over the clip:
    the turn from the mean is scaled by ``factor`` about its own axis. Bones in ``skip`` and all translations are
    kept. Animators' exaggeration: the same timing, bigger or calmer poses."""
    out = basis.copy()
    w = int(np.argmax(np.abs(mat_to_quat(np.eye(3)))))
    for j in range(basis.shape[1]):
        if j in skip:
            continue
        q = continuous(mat_to_quat(basis[:, j, :3, :3]))
        mean = q.mean(axis=0)
        rmean = quat_to_mat(mean / np.linalg.norm(mean))
        d = mat_to_quat(np.einsum("ji,fjk->fik", rmean, basis[:, j, :3, :3]))
        d = np.where((d[:, w] < 0)[:, None], -d, d)
        vec = np.delete(d, w, axis=1)
        half = np.arctan2(np.linalg.norm(vec, axis=1), d[:, w])
        axis = vec / np.maximum(np.linalg.norm(vec, axis=1), 1e-12)[:, None]
        scaled = np.insert(axis * np.sin(half * factor)[:, None], w, np.cos(half * factor), axis=1)
        out[:, j, :3, :3] = np.einsum("ij,fjk->fik", rmean, quat_to_mat(scaled))
    return out


def hold_basis(basis: np.ndarray, every: int) -> np.ndarray:
    """Each pose held for ``every`` frames (on twos, threes ...), the stepped timing of stop motion and limited
    animation; frame f shows frame f - f mod every."""
    if every <= 1:
        return basis.copy()
    return basis[(np.arange(basis.shape[0]) // every) * every].copy()


def cleanup(posed: Posed, opts: Mapping[str, Any], ground: float = 0.0) -> dict[str, Any]:
    """The cleanup passes in order, each scored before and after; the report rows."""
    o = check_cleanup(opts)
    limits = check_limits(posed.skel.names, o["limits"])
    rows = []

    def step(name: str, run) -> None:
        before = motion_scores(posed, ground, o["contact_height"], o["contact_speed"])
        detail = run()
        rows.append({"pass": name, "before": before, "after": motion_scores(posed, ground, o["contact_height"],
                                                                         o["contact_speed"]), "detail": detail})

    if o["jitter_hz"]:
        step("jitter", lambda: smooth(posed, float(o["jitter_hz"])))
    if o["exaggerate"] != 1:
        def push() -> dict[str, Any]:
            posed.basis = exaggerate_basis(posed.basis, float(o["exaggerate"]), skip=(posed.root,))
            posed.world = fk(posed.skel, posed.basis)
            return {"factor": float(o["exaggerate"])}
        step("exaggerate", push)
    if o["drift"] != "keep":
        step("drift", lambda: drift(posed, o["drift"]))
    if o["ground"]:
        step("ground", lambda: {"shift_m": round(to_ground(posed, ground), 4)})
    if o["foot_lock"]:
        step("foot_lock", lambda: {"plants": foot_lock(posed, ground, o["plant_height"], o["plant_speed"],
                                                       int(o["lock_blend"]))})
    if limits:
        step("limits", lambda: {"samples_clamped": clamp_limits(posed, limits)})
    if o["hold_every"] > 1:
        def hold() -> dict[str, Any]:
            posed.basis = hold_basis(posed.basis, int(o["hold_every"]))
            posed.world = fk(posed.skel, posed.basis)
            return {"every": int(o["hold_every"])}
        step("hold", hold)
    return {"options": {k: (v if k != "limits" else sorted(v)) for k, v in o.items()}, "passes": rows}


# -- the measure file ---------------------------------------------------------------------------------------------------

def motion_doc(posed: Posed, limits: Mapping[str, Any] | None = None, ground: float = 0.0) -> dict[str, Any]:
    """The ``render.motion.v1`` file ``measure.motion`` scores: every bone's head each frame, the contact joints as
    feet, and each limited bone's basis Euler angles as curves with their limits."""
    joints = {n: np.round(posed.world[:, k, :3, 3], 5).tolist() for k, n in enumerate(posed.skel.names)}
    curves, lims = {}, {}
    for name, axes in (limits or {}).items():
        e = mat_to_euler_xyz(posed.basis[:, posed.skel.index(name), :3, :3])
        for k, axis in enumerate("xyz"):
            if axis in axes:
                key = f"{name}.{axis}"
                curves[key] = np.round(e[:, k], 4).tolist()
                lims[key] = [float(axes[axis][0]), float(axes[axis][1])]
    return {"schema": MOTION_SCHEMA, "fps": posed.fps, "up": "z", "ground": ground, "joints": joints,
            "feet": contact_joints(posed.skel), "curves": curves, "limits": lims}


def curve_rows(posed: Posed) -> list[dict[str, Any]]:
    """The motion as ``previs.render``'s body layer (worldtypes ``curves`` rows ``{bone, ch, f, v}``, a
    ``.curves.jsonl``): each mapped bone's pose quaternion as ``rot.w|x|y|z`` and the root bone's pose location as
    ``loc.x|y|z``, every frame from 0, in the order the figure's armature keys them."""
    names = posed.skel.names
    keep = sorted({names.index(n) for n in posed.mapped} | {posed.root})
    q = continuous(mat_to_quat(posed.basis[:, keep, :3, :3]))
    rows = []
    for f in range(posed.frames):
        for i, k in enumerate(keep):
            rows += [{"bone": names[k], "ch": f"rot.{c}", "f": f, "v": round(float(q[f, i, n]), 6)}
                     for n, c in enumerate("wxyz")]
            if k == posed.root:
                rows += [{"bone": names[k], "ch": f"loc.{c}", "f": f, "v": round(float(posed.basis[f, k, n, 3]), 5)}
                         for n, c in enumerate("xyz")]
    return rows


# -- a source: glTF ------------------------------------------------------------------------------------------------------

_GLTF_TYPES = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
_GLTF_WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def _glb(data: bytes) -> tuple[dict[str, Any], bytes]:
    import json  # noqa: PLC0415
    import struct  # noqa: PLC0415

    if len(data) < 20 or data[:4] != b"glTF":
        raise MotionError("a .glb file begins with glTF")
    length = struct.unpack("<I", data[12:16])[0]
    doc = json.loads(data[20:20 + length])
    rest = data[20 + length:]
    blob = rest[8:8 + struct.unpack("<I", rest[:4])[0]] if len(rest) >= 8 else b""
    return doc, blob


def _accessor(doc: Mapping[str, Any], blob: bytes, k: int) -> np.ndarray:
    a = doc["accessors"][k]
    if "sparse" in a or "bufferView" not in a:
        raise MotionError("a glTF animation accessor is sparse or has no buffer view")
    view = doc["bufferViews"][a["bufferView"]]
    if view.get("buffer", 0) != 0:
        raise MotionError("a .glb file keeps its animation in its own binary chunk")
    kind, width = np.dtype(_GLTF_TYPES[a["componentType"]]), _GLTF_WIDTH[a["type"]]
    stride = view.get("byteStride") or kind.itemsize * width
    start = view.get("byteOffset", 0) + a.get("byteOffset", 0)
    rows = np.ndarray((a["count"], width), dtype=kind, buffer=blob, offset=start, strides=(stride, kind.itemsize))
    out = rows.astype(float)
    if a.get("normalized"):
        out = np.maximum(out / float(np.iinfo(kind).max), -1.0)
    return out


def _trs(node: Mapping[str, Any]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    if "matrix" in node:
        m = np.array(node["matrix"], float).reshape(4, 4).T
        s = np.linalg.norm(m[:3, :3], axis=0)
        return m[:3, 3].copy(), mat_to_quat(m[:3, :3] / s), s
    q = node.get("rotation", [0, 0, 0, 1])
    return (np.array(node.get("translation", [0, 0, 0]), float), np.array([q[3], q[0], q[1], q[2]], float),
            np.array(node.get("scale", [1, 1, 1]), float))


def _sample(times: np.ndarray, values: np.ndarray, at: np.ndarray, kind: str, quat: bool) -> np.ndarray:
    if kind == "CUBICSPLINE":
        values = values.reshape(len(times), 3, -1)[:, 1]   # the key values between their tangents
    i = np.clip(np.searchsorted(times, at, side="right") - 1, 0, len(times) - 1)
    j = np.minimum(i + 1, len(times) - 1)
    span = np.where(j > i, times[j] - times[i], 1.0)
    w = np.clip((at - times[i]) / span, 0, 1)[:, None] if kind != "STEP" else np.zeros((len(at), 1))
    a, b = values[i], values[j]
    if quat:
        b = np.where(np.sum(a * b, -1, keepdims=True) < 0, -b, b)
        out = a * (1 - w) + b * w
        return out / np.linalg.norm(out, axis=-1, keepdims=True)
    return a * (1 - w) + b * w


def gltf_animations(data: bytes) -> list[str]:
    doc, _ = _glb(data)
    return [a.get("name") or f"animation_{k}" for k, a in enumerate(doc.get("animations", []))]


def glb_motion(data: bytes, animation: str | int = 0, fps: float = 30.0) -> Motion:
    """One animation of a .glb file's first skin, sampled at ``fps``, as a ``Motion`` turned Z up (Blender's glTF
    import axes). The rest is each node's own transform; nodes above the skin's joints move it as a whole."""
    doc, blob = _glb(data)
    if set(doc.get("extensionsRequired", ())) & {"EXT_meshopt_compression", "KHR_draco_mesh_compression"}:
        raise MotionError("the .glb is compressed (" + ", ".join(doc["extensionsRequired"]) + "): import it as FBX "
                          "or an uncompressed .glb")
    skins, nodes = doc.get("skins") or [], doc.get("nodes") or []
    if not skins:
        raise MotionError("the .glb has no skin, so no skeleton")
    names = gltf_animations(data)
    k = animation if isinstance(animation, int) else (names.index(animation) if animation in names else -1)
    if not 0 <= k < len(names):
        raise MotionError(f"the .glb has no animation {animation!r} (it has {', '.join(names[:20]) or 'none'})")
    anim = doc["animations"][k]
    parent = {c: i for i, n in enumerate(nodes) for c in n.get("children", ())}
    joints = list(skins[0]["joints"])
    chain = set()
    for j in joints:
        n = j
        while n in parent:
            n = parent[n]
            chain.add(n)
    order = [n for n in range(len(nodes)) if n in chain or n in joints]
    order.sort(key=lambda n: _depth(parent, n))
    span = max([float(doc["accessors"][s["input"]]["max"][0]) for s in anim["samplers"]] + [0.0])
    count = max(1, int(round(span * fps)) + 1)
    if count > MOST_FRAMES:
        raise MotionError(f"the animation is longer than {MOST_FRAMES} frames at {fps} fps")
    at = np.arange(count) / fps
    tracks: dict[tuple[int, str], np.ndarray] = {}
    for ch in anim["channels"]:
        node, path = ch["target"].get("node"), ch["target"]["path"]
        if node is None or path not in ("translation", "rotation", "scale"):
            continue
        s = anim["samplers"][ch["sampler"]]
        times, values = _accessor(doc, blob, s["input"])[:, 0], _accessor(doc, blob, s["output"])
        if path == "rotation":
            values = values[:, [3, 0, 1, 2]]       # glTF keeps x, y, z, w
        tracks[(node, path)] = _sample(times, values, at, s.get("interpolation", "LINEAR"), path == "rotation")
    world, rest_world = {}, {}
    for n in order:
        t, q, sc = _trs(nodes[n])
        for frame_set, posed in ((rest_world, False), (world, True)):
            tt = tracks.get((n, "translation"), np.broadcast_to(t, (count, 3))) if posed else t[None]
            qq = tracks.get((n, "rotation"), np.broadcast_to(q, (count, 4))) if posed else q[None]
            ss = tracks.get((n, "scale"), np.broadcast_to(sc, (count, 3))) if posed else sc[None]
            local = np.zeros((len(tt), 4, 4))
            local[:, :3, :3] = quat_to_mat(qq) * ss[:, None, :]
            local[:, :3, 3], local[:, 3, 3] = tt, 1.0
            p = parent.get(n)
            frame_set[n] = local if p is None or p not in frame_set else frame_set[p] @ local
    c = np.eye(4)
    c[:3, :3] = Y_UP_TO_Z_UP
    w = np.stack([c @ world[j] for j in joints], axis=1)
    r = np.stack([(c @ rest_world[j])[0] for j in joints])
    rot = _orthonormal(w[..., :3, :3])
    rest_rot = _orthonormal(r[:, :3, :3])
    idx = {j: i for i, j in enumerate(joints)}
    parents = []
    for j in joints:
        n = parent.get(j)
        while n is not None and n not in idx:
            n = parent.get(n)
        parents.append(idx[n] if n is not None else -1)
    if parents.count(-1) != 1:
        raise MotionError("the skin's joints do not hang from one root")
    m = Motion(names=[nodes[j].get("name") or f"joint_{j}" for j in joints], parents=parents, fps=float(fps),
               rest_pos=r[:, :3, 3].copy(), rest_rot=rest_rot, rot=rot, pos=w[..., :3, 3].copy())
    return _reroot(m)


def _depth(parent: Mapping[int, int], n: int) -> int:
    d = 0
    while n in parent:
        n, d = parent[n], d + 1
    return d


def _orthonormal(m: np.ndarray) -> np.ndarray:
    u, _, vt = np.linalg.svd(m)
    r = u @ vt
    flip = np.linalg.det(r) < 0
    if np.any(flip):
        u[flip, :, -1] *= -1
        r = u @ vt
    return r


def _reroot(m: Motion) -> Motion:
    """The motion with its joints in parent-before-child order and index 0 the root (glTF lists them in any order)."""
    order, seen = [], set()
    while len(order) < len(m.names):
        for k, p in enumerate(m.parents):
            if k not in seen and (p < 0 or p in seen):
                seen.add(k)
                order.append(k)
    if order == list(range(len(m.names))):
        return m
    where = {old: new for new, old in enumerate(order)}
    return Motion(names=[m.names[k] for k in order], parents=[where[m.parents[k]] if m.parents[k] >= 0 else -1
                                                              for k in order], fps=m.fps,
                  rest_pos=m.rest_pos[order], rest_rot=m.rest_rot[order], rot=m.rot[:, order], pos=m.pos[:, order],
                  ends={where[k]: e for k, e in m.ends.items()})


# -- one skeleton's clips: rotations, travel, joining ---------------------------------------------------------------------

def place(names: Sequence[str], parents: Sequence[int], rest_pos: np.ndarray, rest_rot: np.ndarray, rot: np.ndarray,
          root_pos: np.ndarray) -> np.ndarray:
    """Every joint's world position (F x J x 3) from world rotations and the root's position: each joint sits at its
    rest offset from its parent, carried by the parent's change from rest."""
    pos = np.zeros(rot.shape[:2] + (3,))
    for k, p in enumerate(parents):
        if p < 0:
            pos[:, k] = root_pos
        else:
            local = rest_rot[p].T @ (rest_pos[k] - rest_pos[p])
            pos[:, k] = pos[:, p] + np.einsum("fij,j->fi", rot[:, p], local)
    return pos


def facing(m: Motion, frame: int) -> float:
    """The figure's heading at a frame (``heading_of``), square to its hips' left-to-right line."""
    own = {_plain(n): k for k, n in enumerate(m.names)}
    pair = next(((own[_plain(t["thigh_l"])], own[_plain(t["thigh_r"])]) for t in MAPS.values()
                 if _plain(t["thigh_l"]) in own and _plain(t["thigh_r"]) in own), None)
    if pair is None:
        return heading_of(m.rot[frame, 0] @ m.rest_rot[0].T @ np.array([0.0, -1.0, 0.0]))
    left, right = pair

    fwd = np.cross(m.pos[frame, left] - m.pos[frame, right], [0.0, 0.0, 1.0])
    return heading_of(fwd)


def heading_of(direction: Sequence[float]) -> float:
    """A horizontal direction as a heading in degrees: 0 is +Y, 90 is -X (counter-clockwise from above), 180 is -Y,
    the way a Blender figure faces at rest."""
    return math.degrees(math.atan2(-float(direction[0]), float(direction[1])))


def window(m: Motion, start: int, stop: int) -> Motion:
    if not 0 <= start < stop <= m.frames:
        raise MotionError(f"a strip's frames [{start}, {stop}) lie inside its clip's {m.frames}")
    return Motion(names=m.names, parents=m.parents, fps=m.fps, rest_pos=m.rest_pos, rest_rot=m.rest_rot,
                  rot=m.rot[start:stop], pos=m.pos[start:stop], ends=m.ends)


def resample(m: Motion, fps: float) -> Motion:
    """The motion at another frame rate: rotations by normalised quaternion interpolation, the root linearly."""
    if abs(m.fps - fps) < 1e-6:
        return m
    n = max(1, int(round((m.frames - 1) * fps / m.fps)) + 1)
    t = np.linspace(0, m.frames - 1, n)
    i0 = np.floor(t).astype(int)
    i1 = np.minimum(i0 + 1, m.frames - 1)
    w = (t - i0)[:, None, None]
    q = continuous(mat_to_quat(m.rot))
    qa, qb = q[i0], q[i1]
    qb = np.where(np.sum(qa * qb, -1, keepdims=True) < 0, -qb, qb)
    rot = quat_to_mat(qa * (1 - w) + qb * w)
    root = m.pos[i0, 0] * (1 - w[:, 0]) + m.pos[i1, 0] * w[:, 0]
    return Motion(names=m.names, parents=m.parents, fps=fps, rest_pos=m.rest_pos, rest_rot=m.rest_rot, rot=rot,
                  pos=place(m.names, m.parents, m.rest_pos, m.rest_rot, rot, root), ends=m.ends)


def join(parts: Sequence[tuple[Motion, float | None]], blend: Sequence[int],
         origin: Sequence[float] | None = None) -> tuple[Motion, list[int]]:
    """Clips of one skeleton joined into one motion, and the frame each part starts at in it.

    Each part ``(motion, heading)`` is turned about Z so its facing at its first frame is ``heading`` (or kept when
    None) and moved so its root starts where the joined motion's root is at the start of the crossfade into it (the
    first part starts at ``origin`` on the ground, or where it is, its height kept). ``blend[k - 1]`` frames before part k are crossfaded with part k's
    first frames: rotations by normalised quaternion interpolation, the root linearly, a smoothstep weight; the
    joints are then placed from those (``place``), so no bone changes length in a crossfade."""
    if not parts:
        raise MotionError("a join has at least one part")
    ref = parts[0][0]
    rot = root = None
    starts = []
    for k, (m, heading) in enumerate(parts):
        if m.names != ref.names:
            raise MotionError("joined clips share one skeleton")
        y = yaw(0.0 if heading is None else heading - facing(m, 0))
        r = y @ m.rot
        p = np.einsum("ij,fj->fi", y, m.pos[:, 0] - m.pos[0, 0] * np.array([1.0, 1.0, 0.0]))
        if rot is None:
            p[:, :2] += m.pos[0, 0, :2] if origin is None else np.asarray(origin, float)
            rot, root = r, p
            starts.append(0)
            continue
        n = int(min(blend[k - 1] if k - 1 < len(blend) else 0, len(rot) - 1, len(r) - 1))
        at = len(rot) - n
        p[:, :2] += root[at, :2]
        starts.append(at)
        if n:
            t = (np.arange(n) + 1) / (n + 1)
            w = t * t * (3 - 2 * t)
            qa = continuous(mat_to_quat(rot[at:]), axis=0)
            qb = mat_to_quat(r[:n])
            qb = np.where(np.sum(qa * qb, -1, keepdims=True) < 0, -qb, qb)
            mixed = quat_to_mat(qa * (1 - w[:, None, None]) + qb * w[:, None, None])
            mixed_root = root[at:] * (1 - w[:, None]) + p[:n] * w[:, None]
            rot = np.concatenate([rot[:at], mixed, r[n:]])
            root = np.concatenate([root[:at], mixed_root, p[n:]])
        else:
            rot = np.concatenate([rot, r])
            root = np.concatenate([root, p])
    return Motion(names=ref.names, parents=ref.parents, fps=ref.fps, rest_pos=ref.rest_pos, rest_rot=ref.rest_rot,
                  rot=rot, pos=place(ref.names, ref.parents, ref.rest_pos, ref.rest_rot, rot, root),
                  ends=ref.ends), starts


def source_doc(m: Motion, feet: Sequence[str] = ("ball_l", "ball_r"), ground: float = 0.0) -> dict[str, Any]:
    """A source motion (already in metres) as ``render.motion.v1`` for ``measure.motion``."""
    return {"schema": MOTION_SCHEMA, "fps": m.fps, "up": "z", "ground": ground,
            "joints": {n: np.round(m.pos[:, k], 5).tolist() for k, n in enumerate(m.names)},
            "feet": [f for f in feet if f in m.names], "curves": {}, "limits": {}}


def skeleton_of(m: Motion) -> Skeleton:
    """A source's rest as a ``Skeleton`` (each joint's rest rotation its axes, its first child or end its tail), so a
    motion can be retargeted onto another motion's skeleton: the library's canonical one."""
    rest = np.tile(np.eye(4), (len(m.names), 1, 1))
    rest[:, :3, :3], rest[:, :3, 3] = m.rest_rot, m.rest_pos
    tails = np.empty_like(m.rest_pos)
    for k in range(len(m.names)):
        kids = m.children(k)
        if kids:
            tails[k] = m.rest_pos[kids[0]]
        elif k in m.ends:
            tails[k] = m.ends[k]
        else:
            p = m.parents[k]
            step = m.rest_pos[k] - m.rest_pos[p] if p >= 0 else np.array([0.0, 0.0, 0.1])
            tails[k] = m.rest_pos[k] + 0.5 * step
    return Skeleton(names=list(m.names), parents=list(m.parents), rest=rest, tails=tails)


def posed_motion(posed: Posed) -> Motion:
    """A retargeted motion as a ``Motion`` on its skeleton (world rotations and positions every frame)."""
    skel = posed.skel
    return Motion(names=list(skel.names), parents=list(skel.parents), fps=posed.fps, rest_pos=skel.heads().copy(),
                  rest_rot=skel.rest[:, :3, :3].copy(), rot=posed.world[:, :, :3, :3].copy(),
                  pos=posed.world[:, :, :3, 3].copy())


# -- writing BVH ----------------------------------------------------------------------------------------------------------

def write_bvh(m: Motion) -> str:
    """A ``Motion`` as BVH text that ``bvh_motion`` reads back as the same motion: Y up as BVH files are, in the motion's
    own units, every joint's change from rest as ``Zrotation Yrotation Xrotation`` (Blender's XYZ Euler order), the root
    with its position too. A joint's offset is its rest offset from its parent; a childless joint's end is its own end,
    or a tenth of its parent's offset past it."""
    c = Y_UP_TO_Z_UP.T                              # Z up to Y up
    change = m.rot @ np.swapaxes(m.rest_rot, -1, -2)[None]
    kids = {k: m.children(k) for k in range(len(m.names))}
    if [k for k, p in enumerate(m.parents) if p < 0] != [0] or any(p >= k for k, p in enumerate(m.parents) if p >= 0):
        raise MotionError("a BVH file has one root, first, and every joint after its parent")
    fmt = "{:.6f}".format

    def offset(k: int) -> np.ndarray:
        p = m.parents[k]
        return c @ (m.rest_pos[k] - (m.rest_pos[p] if p >= 0 else 0.0))

    lines, order = ["HIERARCHY"], []

    def joint(k: int, depth: int) -> None:
        pad = "  " * depth
        order.append(k)
        lines.append(f"{pad}{'ROOT' if depth == 0 else 'JOINT'} {m.names[k]}")
        lines.append(pad + "{")
        lines.append(f"{pad}  OFFSET {' '.join(fmt(v) for v in offset(k))}")
        lines.append(f"{pad}  CHANNELS {'6 Xposition Yposition Zposition' if depth == 0 else '3'} "
                     "Zrotation Yrotation Xrotation")
        for kid in kids[k]:
            joint(kid, depth + 1)
        if not kids[k]:
            p = m.parents[k]
            end = c @ (m.ends[k] - m.rest_pos[k]) if k in m.ends else \
                0.1 * (offset(k) if p >= 0 else np.array([0.0, 1.0, 0.0]))
            lines.extend([f"{pad}  End Site", pad + "  {", f"{pad}    OFFSET {' '.join(fmt(v) for v in end)}",
                          pad + "  }"])
        lines.append(pad + "}")

    joint(0, 0)
    local = np.empty_like(change)
    for k, p in enumerate(m.parents):
        local[:, k] = change[:, k] if p < 0 else np.swapaxes(change[:, p], -1, -2) @ change[:, k]
    euler = mat_to_euler_xyz(c @ local @ c.T)       # F x J x (x, y, z)
    shift = m.pos[:, 0] @ c.T - offset(0)
    lines += ["MOTION", f"Frames: {m.frames}", f"Frame Time: {1.0 / m.fps:.8f}"]
    for f in range(m.frames):
        row = [*shift[f]]
        for k in order:
            row += [euler[f, k, 2], euler[f, k, 1], euler[f, k, 0]]
        lines.append(" ".join(fmt(v) for v in row))
    return "\n".join(lines) + "\n"
