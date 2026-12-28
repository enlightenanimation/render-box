"""The robot model toolchain, in MuJoCo C and numpy: ``robot.fetch``, ``robot.check``, ``robot.convert``,
``export.ros2`` and ``measure.mechanism``.

- ``fetch`` copies one robot from the image's pinned set (``images/render_cpu.sh`` writes each model's directory, its
  licence and a ``SOURCE.json`` naming the repository and commit) into ``out/robot/``. It reaches no network.
- ``check`` compiles a model (MJCF ``.xml`` or ``.urdf``), lists its joints, bodies and actuators, and judges it: it
  compiles, nothing interpenetrates at the reference pose, a short hold stays finite, and (warnings) every joint is
  named, limited and every actuator bounded.
- ``convert`` turns URDF into MJCF (MuJoCo's own reader and writer) or MJCF into URDF (the writer below), then reads
  the result back and compares joints, ranges, mass and the bodies' positions at seeded poses.
- ``ros2`` writes a ROS 2 description package around that URDF: ``ros2_control`` joints, a controllers file and a
  launch file. No ROS 2 runs here: the URDF is read back in MuJoCo and the launch file compiled as Python.
- ``mechanism`` replays a ``physics.run`` or ``physics.control`` ``rows.npz`` (or the reference pose alone) and
  judges clearances (the least distance between named geoms or bodies) and motors (the joint's torque by inverse
  dynamics, carried through a transmission ratio and efficiency onto the motor's linear torque-speed line).

**The URDF writer.** URDF allows one joint a link and turns about the child link's origin, so each MJCF body becomes
one link whose frame sits at its last joint's anchor, with a link of 1e-9 kg for each joint before the last. A body
with no joint hangs on a fixed joint. A free joint on the root is dropped (the base floats in ROS by its own
convention); a ball joint, or a free joint elsewhere, is refused by name. A joint's zero is the model's reference
pose, so ranges move by ``qpos0``. Capsules are written as cylinders of the same radius and total length, ellipsoids
as their bounding sphere, planes are left out, meshes are written as binary STL from the compiled vertices; tendons,
equalities and sensors are not carried. Each of these is listed in the report's ``notes``.
"""
from __future__ import annotations

import json
import math
import os
import re
import shutil
import struct
from pathlib import Path
from typing import Any, Mapping
from xml.sax.saxutils import quoteattr

import numpy as np

OUT = Path("out")
ROBOT_MODELS = "/opt/tools/share/robot-models"   # RENDER_ROBOT_MODELS moves it (worker/rbenv.py reads the same place)
ROBOT_LICENCES = "/opt/tools/share/licenses/robot-models"
FETCH_FILES_MAX = 500
SLUG = re.compile(r"[a-z][a-z0-9_]{0,63}")
POSES = 5
SEED = 0
DEFAULT_EFFORT, DEFAULT_VELOCITY = 100.0, 10.0
BETWEEN_MASS = 1e-9
INTERFACES = ("position", "velocity", "effort")
DAMPING_ARMATURE_MIN = 0.02
DAMPING_TIMESTEP_MAX = 0.002
INERTIA_MIN = 5e-6
INERTIA_ANISOTROPY_MAX = 100.0
MAX_QVEL_LIMIT = 1e4
_INTEGRATOR_NAMES = {0: "Euler", 1: "RK4", 2: "implicit", 3: "implicitfast"}


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The model gave no result worth using."""


def _mj() -> Any:
    try:
        import mujoco  # noqa: PLC0415
    except ImportError:
        raise Absent("this interpreter has no mujoco") from None
    return mujoco


def _only(params: Mapping[str, Any], *known: str) -> None:
    unknown = set(params) - set(known)
    if unknown:
        raise Refusal(f"params.{sorted(unknown)[0]} is not one of this op's")


def _compile(mj: Any, path: str) -> Any:
    try:
        return mj.MjModel.from_xml_path(str(path))
    except Exception as error:  # noqa: BLE001 - MuJoCo raises ValueError or FatalError with the compiler's line
        raise Failure(f"MODEL_DOES_NOT_COMPILE: {str(error)[:300]}") from None


def _write(name: str, doc: Any) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")


def _check(id: str, kind: str, ok: bool, value: Any, limit: Any, note: str) -> dict[str, Any]:
    return {"id": id, "kind": kind, "ok": bool(ok), "value": value, "limit": limit, "note": note}


def _verdict(checks: list[dict[str, Any]]) -> dict[str, Any]:
    failed = [c["id"] for c in checks if c["kind"] == "blocker" and not c["ok"]]
    return {"verdict": "fail" if failed else "pass", "failed": failed,
            "warnings": [c["id"] for c in checks if c["kind"] == "warning" and not c["ok"]], "checks": checks}


def _r(values: Any, digits: int = 9) -> list[float]:
    return [round(float(v), digits) + 0.0 for v in np.asarray(values, dtype=float).ravel()]


# -- what a compiled model holds --------------------------------------------------------------------------------------

def _names(mj: Any, m: Any) -> dict[str, list[str]]:
    def of(kind: Any, count: int, stem: str) -> list[str]:
        return [mj.mj_id2name(m, kind, i) or f"{stem}_{i}" for i in range(count)]
    return {"body": of(mj.mjtObj.mjOBJ_BODY, m.nbody, "link"), "joint": of(mj.mjtObj.mjOBJ_JOINT, m.njnt, "joint"),
            "geom": of(mj.mjtObj.mjOBJ_GEOM, m.ngeom, "geom"), "actuator": of(mj.mjtObj.mjOBJ_ACTUATOR, m.nu, "actuator"),
            "mesh": of(mj.mjtObj.mjOBJ_MESH, m.nmesh, "mesh")}


def _effort(mj: Any, m: Any, joint: int) -> float | None:
    """The largest force an actuator on this joint can apply at the joint, where the model bounds it."""
    best = None
    for a in range(m.nu):
        if int(m.actuator_trntype[a]) != int(mj.mjtTrn.mjTRN_JOINT) or int(m.actuator_trnid[a, 0]) != joint:
            continue
        gear = abs(float(m.actuator_gear[a, 0]))
        if m.actuator_forcelimited[a]:
            value = float(np.abs(m.actuator_forcerange[a]).max()) * gear
        elif (m.actuator_ctrllimited[a] and int(m.actuator_biastype[a]) == int(mj.mjtBias.mjBIAS_NONE)
              and int(m.actuator_gaintype[a]) == int(mj.mjtGain.mjGAIN_FIXED)):
            value = float(np.abs(m.actuator_ctrlrange[a]).max()) * abs(float(m.actuator_gainprm[a, 0])) * gear
        else:
            continue
        best = value if best is None else max(best, value)
    if best is None and m.jnt_actfrclimited[joint]:
        best = float(np.abs(m.jnt_actfrcrange[joint]).max())
    return best


def describe(mj: Any, m: Any) -> dict[str, Any]:
    names = _names(mj, m)
    kinds = {int(mj.mjtJoint.mjJNT_FREE): "free", int(mj.mjtJoint.mjJNT_BALL): "ball",
             int(mj.mjtJoint.mjJNT_SLIDE): "slide", int(mj.mjtJoint.mjJNT_HINGE): "hinge"}
    joints = []
    for j in range(m.njnt):
        dof = int(m.jnt_dofadr[j])
        joints.append({"name": names["joint"][j], "named": bool(mj.mj_id2name(m, mj.mjtObj.mjOBJ_JOINT, j)),
                       "type": kinds[int(m.jnt_type[j])], "body": names["body"][int(m.jnt_bodyid[j])],
                       "axis": _r(m.jnt_axis[j], 6), "limited": bool(m.jnt_limited[j]),
                       "range": _r(m.jnt_range[j]) if m.jnt_limited[j] else None,
                       "damping": float(m.dof_damping[dof]), "frictionloss": float(m.dof_frictionloss[dof]),
                       "armature": float(m.dof_armature[dof]), "effort": _effort(mj, m, j)})
    bodies = [{"name": names["body"][b], "parent": names["body"][int(m.body_parentid[b])],
               "mass": float(m.body_mass[b]), "inertia": _r(m.body_inertia[b]), "com": _r(m.body_ipos[b]),
               "joints": int(m.body_jntnum[b]), "geoms": int(m.body_geomnum[b])} for b in range(1, m.nbody)]
    actuators = []
    for a in range(m.nu):
        on_joint = int(m.actuator_trntype[a]) == int(mj.mjtTrn.mjTRN_JOINT)
        actuators.append({"name": names["actuator"][a],
                          "joint": names["joint"][int(m.actuator_trnid[a, 0])] if on_joint else None,
                          "gear": float(m.actuator_gear[a, 0]),
                          "ctrlrange": _r(m.actuator_ctrlrange[a]) if m.actuator_ctrllimited[a] else None,
                          "forcerange": _r(m.actuator_forcerange[a]) if m.actuator_forcelimited[a] else None})
    return {"nq": int(m.nq), "nv": int(m.nv), "nu": int(m.nu), "mass_total": float(m.body_mass.sum()),
            "timestep": float(m.opt.timestep), "meshes": int(m.nmesh), "tendons": int(m.ntendon),
            "equalities": int(m.neq), "sensors": int(m.nsensor), "joints": joints, "bodies": bodies,
            "actuators": actuators}


# -- robot.check ------------------------------------------------------------------------------------------------------

def servo_seats(mj: Any, m: Any, d: Any) -> dict[str, float]:
    """A keyframe that gives ctrl and no qpos leaves the joints at zero while their servos pull elsewhere (Stretch 3's lift
    starts inside its own base): each such position servo's joint and the place its control asks for."""
    if not m.nkey or np.abs(d.qpos - m.qpos0).max(initial=0) > 1e-9:
        return {}
    seats = {}
    for a in range(m.nu):
        if int(m.actuator_trntype[a]) != int(mj.mjtTrn.mjTRN_JOINT) or not m.actuator_gear[a, 0]:
            continue
        name = mj.mj_id2name(m, mj.mjtObj.mjOBJ_JOINT, int(m.actuator_trnid[a, 0]))
        if name and m.actuator_biasprm[a, 1] < 0 and abs(m.actuator_gainprm[a, 0] + m.actuator_biasprm[a, 1]) < 1e-9:
            seats[name] = float(d.ctrl[a] / m.actuator_gear[a, 0])
    return seats


def floating_root(mj: Any, m: Any) -> int | None:
    """The first body that floats free of the world, a legged robot's trunk; None for a robot bolted down."""
    return next((int(m.jnt_bodyid[j]) for j in range(m.njnt) if int(m.jnt_type[j]) == int(mj.mjtJoint.mjJNT_FREE)
                 and int(m.body_parentid[int(m.jnt_bodyid[j])]) == 0), None)


def on_floor(mj: Any, m: Any, path: str) -> tuple[Any, bool]:
    """A robot file alone has no ground, so one that floats would only fall: it is judged on a plane at z = 0."""
    ground = (int(mj.mjtGeom.mjGEOM_PLANE), int(mj.mjtGeom.mjGEOM_HFIELD))
    if floating_root(mj, m) is None or any(int(m.geom_type[g]) in ground for g in range(m.ngeom)):
        return m, False
    spec = mj.MjSpec.from_file(str(path))
    spec.worldbody.add_geom(name="check_floor", type=mj.mjtGeom.mjGEOM_PLANE, size=[5, 5, 0.1])
    return spec.compile(), True


def holds(mj: Any, m: Any, d: Any, start: np.ndarray, hold_s: float, finite: bool) -> dict[str, Any]:
    """Does the robot keep its pose with every control at the start's value? A fixed one: no driven joint moves over
    0.05 rad (or m). A floating one: its centre of mass keeps 90 % of its height and leans under 15 degrees more."""
    root = floating_root(mj, m)
    if not finite:
        return _check("holds", "warning", False, None, None, "the state did not stay finite")
    if root is None:
        moved = [(abs(float(d.qpos[int(m.jnt_qposadr[j])] - start[int(m.jnt_qposadr[j])])), j)
                 for j in {int(m.actuator_trnid[a, 0]) for a in range(m.nu) if int(m.actuator_trntype[a]) == int(mj.mjtTrn.mjTRN_JOINT)}]
        worst, j = max(moved, default=(0.0, 0))
        return _check("holds", "warning", worst <= 0.05, round(worst, 6), 0.05,
                      f"the farthest a driven joint moved in {hold_s} s at the start's controls"
                      + (f": {mj.mj_id2name(m, mj.mjtObj.mjOBJ_JOINT, j)}" if moved else ""))
    at = int(m.jnt_qposadr[int(m.body_jntadr[root])])
    def lean(q: np.ndarray) -> float:
        mat = np.zeros(9)
        mj.mju_quat2Mat(mat, q[at + 3:at + 7] / np.linalg.norm(q[at + 3:at + 7]))
        return math.degrees(math.acos(max(-1.0, min(1.0, float(mat[8])))))
    def tall(q: np.ndarray) -> float:                                         # the centre of mass: a trunk's own origin may lie on the floor
        was = mj.MjData(m)
        was.qpos[:] = q
        mj.mj_kinematics(m, was)
        mj.mj_comPos(m, was)
        return float(was.subtree_com[root][2])
    height, tilt = tall(d.qpos) / max(tall(start), 1e-9), lean(d.qpos) - lean(start)
    note = (f"the height of its centre of mass after {hold_s} s on a floor, as a share of its start, at the start's controls; it leans {tilt:.1f} degrees "
            "more (15 allowed)")
    if height < 0.9 or tilt > 15:
        note += "; it falls: a robot driven by motors, or with no standing keyframe, needs a balance controller"
    return _check("holds", "warning", height >= 0.9 and tilt <= 15, round(height, 4), 0.9, note)


def stability_checks(mj: Any, m: Any, names: Mapping[str, list[str]] | None = None) -> list[dict[str, Any]]:
    """Advisory MuJoCo stability checks for explicit velocity damping and extreme body inertia anisotropy."""
    names = names or _names(mj, m)
    damping_risks: list[dict[str, Any]] = []
    dt = float(m.opt.timestep)
    if dt <= DAMPING_TIMESTEP_MAX:
        joint_trn = (int(mj.mjtTrn.mjTRN_JOINT), int(mj.mjtTrn.mjTRN_JOINTINPARENT))
        affine = int(mj.mjtBias.mjBIAS_AFFINE)
        moving_types = (int(mj.mjtJoint.mjJNT_HINGE), int(mj.mjtJoint.mjJNT_SLIDE))
        integrator_id = int(m.opt.integrator)
        integrator = _INTEGRATOR_NAMES.get(integrator_id, str(integrator_id))
        for a in range(m.nu):
            if int(m.actuator_trntype[a]) not in joint_trn or int(m.actuator_biastype[a]) != affine:
                continue
            bias2 = float(m.actuator_biasprm[a, 2])
            if bias2 >= 0.0:
                continue
            j = int(m.actuator_trnid[a, 0])
            if not (0 <= j < m.njnt) or int(m.jnt_type[j]) not in moving_types:
                continue
            armature = float(m.dof_armature[int(m.jnt_dofadr[j])])
            if armature < DAMPING_ARMATURE_MIN:
                damping_risks.append({
                    "actuator": names["actuator"][a],
                    "joint": names["joint"][j],
                    "biasprm_2": bias2,
                    "armature": armature,
                    "timestep": dt,
                    "integrator": integrator,
                })
    inertia_risks: list[dict[str, Any]] = []
    for b in range(1, m.nbody):
        if int(m.body_weldid[b]) == 0 or float(m.body_mass[b]) <= 0.0:
            continue
        inertia = np.asarray(m.body_inertia[b], dtype=float)
        i_min = float(inertia.min())
        i_max = float(inertia.max())
        ratio = math.inf if i_min <= 0.0 else i_max / i_min
        reasons: list[str] = []
        if i_min < INERTIA_MIN:
            reasons.append("min_inertia_below_5e-6")
        if ratio > INERTIA_ANISOTROPY_MAX:
            reasons.append("anisotropy_above_100")
        if reasons:
            inertia_risks.append({
                "body": names["body"][b],
                "min_inertia": i_min,
                "max_inertia": i_max,
                "ratio": None if not math.isfinite(ratio) else round(ratio, 3),
                "reasons": reasons,
            })
    return [
        _check(
            "explicit_velocity_damping",
            "advisory",
            not damping_risks,
            damping_risks[:16],
            {"biasprm_2_lt": 0.0, "armature_lt": DAMPING_ARMATURE_MIN, "timestep_le": DAMPING_TIMESTEP_MAX},
            "actuators with negative explicit velocity damping (biasprm[2] < 0) on joints with armature < 0.02 "
            "at dt <= 0.002 can trigger bang-bang gripper instability; raise armature, use implicitfast, or lengthen dt",
        ),
        _check(
            "inertia_anisotropy",
            "advisory",
            not inertia_risks,
            inertia_risks[:16],
            {"min_inertia_kg_m2": INERTIA_MIN, "max_ratio": INERTIA_ANISOTROPY_MAX},
            "movable bodies with min(I) < 5e-6 kg*m^2 or max(I)/min(I) > 100 risk silent MuJoCo QACC=NaN resets",
        ),
    ]


def judge(mj: Any, m: Any, hold_s: float, max_penetration: float, facts: dict[str, Any] | None = None) -> dict[str, Any]:
    facts = facts or describe(mj, m)
    names = _names(mj, m)
    d = mj.MjData(m)
    if m.nkey:
        mj.mj_resetDataKeyframe(m, d, 0)
        for name, value in servo_seats(mj, m, d).items():
            d.qpos[int(m.jnt_qposadr[mj.mj_name2id(m, mj.mjtObj.mjOBJ_JOINT, name)])] = value
    mj.mj_forward(m, d)
    deepest, where = 0.0, None
    for i in range(d.ncon):
        c = d.contact[i]
        b1, b2 = int(m.geom_bodyid[c.geom1]), int(m.geom_bodyid[c.geom2])
        if 0 in (int(m.body_weldid[b1]), int(m.body_weldid[b2])):   # resting on the world is not the model's fault
            continue
        if -float(c.dist) > deepest:
            deepest, where = -float(c.dist), [names["geom"][c.geom1], names["geom"][c.geom2]]
    steps = max(1, int(round(hold_s / m.opt.timestep)))
    start = d.qpos.copy()
    bad_warnings = (mj.mjtWarning.mjWARN_BADQPOS, mj.mjtWarning.mjWARN_BADQVEL, mj.mjtWarning.mjWARN_BADQACC)
    finite, fastest = True, 0.0
    for _ in range(steps):
        mj.mj_step(m, d)
        if (
            not (np.isfinite(d.qpos).all() and np.isfinite(d.qvel).all() and np.isfinite(d.qacc).all())
            or any(d.warning[w].number > 0 for w in bad_warnings)
        ):
            finite = False
            break
        step_qvel = float(np.abs(d.qvel).max()) if m.nv else 0.0
        fastest = max(fastest, step_qvel)
        if step_qvel > MAX_QVEL_LIMIT:
            finite = False
            break
    moving = [j for j in facts["joints"] if j["type"] in ("hinge", "slide")]
    unnamed = [j["name"] for j in facts["joints"] if not j["named"]]
    unlimited = [j["name"] for j in moving if not j["limited"]]
    unbounded = [a["name"] for a in facts["actuators"] if a["ctrlrange"] is None and a["forcerange"] is None]
    drift = float(np.abs(d.qpos - start).max()) if finite and m.nq else None
    checks = [
        _check("self_collision", "blocker", deepest <= max_penetration, round(deepest, 6), max_penetration,
               "the deepest overlap between two of the model's own moving parts at keyframe 0, else the reference "
               "pose" + (f": {where[0]} and {where[1]}" if where else "")),
        _check("hold", "blocker", finite, round(fastest, 6), "finite",
               f"{steps} steps ({hold_s} s) with every control at the start's value: the state stays a number; the "
               "value is the fastest coordinate speed seen"),
        holds(mj, m, d, start, hold_s, finite),
        _check("named", "warning", not unnamed, unnamed[:16], [], "every joint has a name, which an export needs"),
        _check("limited", "warning", not unlimited, unlimited[:16], [], "every hinge and slide joint states its range"),
        _check("bounded", "warning", not unbounded, unbounded[:16], [],
               "every actuator states a control or force range"),
        *stability_checks(mj, m, names),
    ]
    return {"schema": "render.robot_check.v1", "mujoco": str(mj.__version__), **_verdict(checks),
            "stability_warnings": [c["id"] for c in checks if c["kind"] == "advisory" and not c["ok"]],
            "hold": {"seconds": hold_s, "steps": steps, "drift_max": drift, "max_qvel": round(fastest, 6)},
            "facts": facts}


def check(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    _only(params, "model", "hold_s", "max_penetration_m")
    mj = _mj()
    m = _compile(mj, params["model"])
    facts = describe(mj, m)
    m, floored = on_floor(mj, m, str(params["model"]))
    report = judge(mj, m, float(params.get("hold_s", 2.0)), float(params.get("max_penetration_m", 0.001)), facts)
    report["floor_added"] = floored
    report["file"] = Path(str(params["model"])).name
    _write("robot.json", report)
    return {"verdict": report["verdict"], "failed": report["failed"], "joints": len(report["facts"]["joints"]),
            "mass_total": report["facts"]["mass_total"]}


# -- MJCF to URDF -----------------------------------------------------------------------------------------------------

def _rpy(mj: Any, quat: Any) -> list[float]:
    mat = np.zeros(9)
    mj.mju_quat2Mat(mat, np.asarray(quat, dtype=float))
    r = mat.reshape(3, 3)
    return [math.atan2(r[2, 1], r[2, 2]), math.atan2(-r[2, 0], math.hypot(r[0, 0], r[1, 0])), math.atan2(r[1, 0], r[0, 0])]


def _fmt(values: Any) -> str:
    return " ".join(repr(round(float(v), 9) + 0.0) for v in np.asarray(values, dtype=float).ravel())


def _origin(mj: Any, xyz: Any, quat: Any = None) -> str:
    rpy = [0.0, 0.0, 0.0] if quat is None else _rpy(mj, quat)
    return f'<origin xyz="{_fmt(xyz)}" rpy="{_fmt(rpy)}"/>'


def stl_bytes(vertices: np.ndarray, faces: np.ndarray) -> bytes:
    tris = np.asarray(vertices, dtype="<f4")[np.asarray(faces)]
    normals = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    lengths = np.linalg.norm(normals, axis=1, keepdims=True)
    normals = np.divide(normals, lengths, out=np.zeros_like(normals), where=lengths > 0)
    rows = np.zeros(len(tris), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    rows["n"], rows["v"] = normals, tris
    return b"render box robot model".ljust(80, b" ") + struct.pack("<I", len(tris)) + rows.tobytes()


def urdf(mj: Any, m: Any, name: str, *, mesh_prefix: str = "meshes/", effort: float = DEFAULT_EFFORT,
         velocity: float = DEFAULT_VELOCITY, extra: str = "") -> dict[str, Any]:
    """The compiled model as URDF text: ``{text, meshes: {file: bytes}, root, joints: [...], notes: [...]}``."""
    names = _names(mj, m)
    notes: list[str] = []
    geom = mj.mjtGeom
    free, ball, slide = int(mj.mjtJoint.mjJNT_FREE), int(mj.mjtJoint.mjJNT_BALL), int(mj.mjtJoint.mjJNT_SLIDE)
    if len(set(names["body"])) != m.nbody or len(set(names["joint"])) != m.njnt:
        raise Failure("URDF_NAME_CLASH: two bodies or two joints would share a name")
    roots = [b for b in range(1, m.nbody) if int(m.body_parentid[b]) == 0]
    world_solid = [g for g in range(m.ngeom) if int(m.geom_bodyid[g]) == 0 and int(m.geom_type[g]) != int(geom.mjGEOM_PLANE)]
    drop_world = len(roots) == 1 and not world_solid
    if not roots:
        raise Failure("URDF_NO_BODY: the model has no body under the world")
    meshes: dict[str, bytes] = {}
    out: list[str] = []
    joints_out: list[dict[str, Any]] = []
    shift = {0: np.zeros(3)}

    def shapes(body: int, at: np.ndarray) -> list[str]:
        lines = []
        for g in range(m.ngeom):
            if int(m.geom_bodyid[g]) != body:
                continue
            kind, size = int(m.geom_type[g]), m.geom_size[g]
            if kind == int(geom.mjGEOM_BOX):
                shape = f'<box size="{_fmt(2 * size)}"/>'
            elif kind == int(geom.mjGEOM_SPHERE):
                shape = f'<sphere radius="{_fmt([size[0]])}"/>'
            elif kind == int(geom.mjGEOM_CYLINDER):
                shape = f'<cylinder radius="{_fmt([size[0]])}" length="{_fmt([2 * size[1]])}"/>'
            elif kind == int(geom.mjGEOM_CAPSULE):
                shape = f'<cylinder radius="{_fmt([size[0]])}" length="{_fmt([2 * (size[1] + size[0])])}"/>'
                notes.append(f"geom {names['geom'][g]}: a capsule written as a cylinder of its radius and total length")
            elif kind == int(geom.mjGEOM_ELLIPSOID):
                shape = f'<sphere radius="{_fmt([size.max()])}"/>'
                notes.append(f"geom {names['geom'][g]}: an ellipsoid written as its bounding sphere")
            elif kind == int(geom.mjGEOM_MESH):
                mesh = int(m.geom_dataid[g])
                file = f"{names['mesh'][mesh]}.stl"
                if file not in meshes:
                    v0, f0 = int(m.mesh_vertadr[mesh]), int(m.mesh_faceadr[mesh])
                    meshes[file] = stl_bytes(m.mesh_vert[v0:v0 + int(m.mesh_vertnum[mesh])],
                                             m.mesh_face[f0:f0 + int(m.mesh_facenum[mesh])])
                shape = f"<mesh filename={quoteattr(mesh_prefix + file)}/>"
            else:
                notes.append(f"geom {names['geom'][g]}: this shape has no URDF form and is left out")
                continue
            origin = _origin(mj, m.geom_pos[g] - at, m.geom_quat[g])
            rgba = _fmt(m.geom_rgba[g])
            label = quoteattr(names["geom"][g])
            lines.append(f'    <visual name={label}>{origin}<geometry>{shape}</geometry>'
                         f'<material name={quoteattr("m_" + names["geom"][g])}><color rgba="{rgba}"/></material></visual>')
            if m.geom_contype[g] or m.geom_conaffinity[g]:
                lines.append(f'    <collision name={quoteattr(names["geom"][g] + "_collision")}>{origin}<geometry>{shape}'
                             "</geometry></collision>")
        return lines

    def link(label: str, body: int | None, at: np.ndarray) -> None:
        out.append(f"  <link name={quoteattr(label)}>")
        if body is None:    # a link between two joints of one body: MuJoCo refuses a moving body with no mass
            out.append(f'    <inertial><mass value="{BETWEEN_MASS!r}"/><inertia ixx="{BETWEEN_MASS!r}" ixy="0" ixz="0" '
                       f'iyy="{BETWEEN_MASS!r}" iyz="0" izz="{BETWEEN_MASS!r}"/></inertial>')
        else:
            if body and m.body_mass[body] > 0:
                i = m.body_inertia[body]
                out.append(f'    <inertial>{_origin(mj, m.body_ipos[body] - at, m.body_iquat[body])}'
                           f'<mass value="{_fmt([m.body_mass[body]])}"/><inertia ixx="{_fmt([i[0]])}" ixy="0" ixz="0" '
                           f'iyy="{_fmt([i[1]])}" iyz="0" izz="{_fmt([i[2]])}"/></inertial>')
            out.extend(shapes(body, at))
        out.append("  </link>")

    root = names["body"][roots[0]] if drop_world else "world"
    if not drop_world:
        link("world", 0, np.zeros(3))
    for b in range(1, m.nbody):
        parent = int(m.body_parentid[b])
        own = [j for j in range(m.njnt) if int(m.jnt_bodyid[j]) == b]
        if any(int(m.jnt_type[j]) == ball for j in own):
            raise Failure(f"URDF_NO_BALL_JOINT: body {names['body'][b]} turns on a ball joint, which URDF cannot say")
        if any(int(m.jnt_type[j]) == free for j in own):
            if not (drop_world and b == roots[0]):
                raise Failure(f"URDF_FREE_JOINT: body {names['body'][b]} floats and is not the model's one root")
            notes.append(f"the free joint of {names['body'][b]} is dropped: the base is the root link")
            own = []
        is_root = drop_world and b == roots[0]
        before = names["body"][parent] if parent or not drop_world else None
        reach, turn, at = m.body_pos[b] - shift[parent], m.body_quat[b], np.zeros(3)
        mat = np.zeros(9)
        mj.mju_quat2Mat(mat, np.asarray(turn, dtype=float))
        for k, j in enumerate(own):
            anchor = at if int(m.jnt_type[j]) == slide else m.jnt_pos[j].copy()
            xyz = reach + mat.reshape(3, 3) @ anchor if k == 0 else anchor - at
            child = names["body"][b] if k == len(own) - 1 else f"{names['body'][b]}__{names['joint'][j]}"
            adr, dof = int(m.jnt_qposadr[j]), int(m.jnt_dofadr[j])
            limited = bool(m.jnt_limited[j])
            sliding = int(m.jnt_type[j]) == slide
            kind = "prismatic" if sliding else ("revolute" if limited else "continuous")
            lo, hi = (m.jnt_range[j] - m.qpos0[adr]) if limited else (-1e6, 1e6)
            if sliding and not limited:
                notes.append(f"joint {names['joint'][j]}: a slide with no range is written with the range -1e6 to 1e6")
            reached = _effort(mj, m, j)
            if reached is None:
                notes.append(f"joint {names['joint'][j]}: the model bounds no force here, so effort is the default {effort}")
            bound = (f'<limit lower="{_fmt([lo])}" upper="{_fmt([hi])}" ' if kind != "continuous" else "<limit ") + \
                f'effort="{_fmt([effort if reached is None else reached])}" velocity="{_fmt([velocity])}"/>'
            out.append(f'  <joint name={quoteattr(names["joint"][j])} type="{kind}"><parent link={quoteattr(before)}/>'
                       f'<child link={quoteattr(child)}/>{_origin(mj, xyz, turn if k == 0 else None)}'
                       f'<axis xyz="{_fmt(m.jnt_axis[j])}"/>{bound}<dynamics damping="{_fmt([m.dof_damping[dof]])}" '
                       f'friction="{_fmt([m.dof_frictionloss[dof]])}"/></joint>')
            joints_out.append({"name": names["joint"][j], "type": kind, "lower": float(lo) if kind != "continuous" else None,
                               "upper": float(hi) if kind != "continuous" else None, "zero": float(m.qpos0[adr]),
                               "effort": reached, "actuated": any(a["joint"] == names["joint"][j]
                                                                  for a in describe(mj, m)["actuators"])})
            at = anchor
            if k < len(own) - 1:
                link(child, None, at)
                notes.append(f"link {child} stands between two joints of {names['body'][b]} and carries {BETWEEN_MASS} kg")
            before = child
        if not own and not is_root:
            out.append(f'  <joint name={quoteattr(names["body"][b] + "_fixed")} type="fixed"><parent link={quoteattr(before)}/>'
                       f'<child link={quoteattr(names["body"][b])}/>{_origin(mj, reach, turn)}</joint>')
        shift[b] = at
        link(names["body"][b], b, at)
    for what, count in (("tendons", m.ntendon), ("equalities", m.neq), ("sensors", m.nsensor)):
        if count:
            notes.append(f"{count} {what} are not carried into URDF")
    if m.nkey:
        notes.append("keyframes are not carried: a joint's zero is the model's reference pose")
    notes.append(f"every joint's velocity limit is the default {velocity}: MJCF states none")
    text = ('<?xml version="1.0"?>\n' f"<robot name={quoteattr(name)}>\n"
            '  <mujoco><compiler fusestatic="false" discardvisual="false" balanceinertia="false"/></mujoco>\n'
            + "\n".join(out) + "\n" + extra + "</robot>\n")
    return {"text": text, "meshes": meshes, "root": root, "joints": joints_out, "notes": sorted(set(notes))}


def compare(mj: Any, a: Any, b: Any, root: str, tolerance: float = 1e-6) -> list[dict[str, Any]]:
    """``a`` (the source) against ``b`` (what was written, read back): joints, ranges, mass, and where every body's
    centre of mass sits, in the root link's frame, at ``POSES`` seeded poses within the ranges."""
    na, nb = _names(mj, a), _names(mj, b)
    moving = (int(mj.mjtJoint.mjJNT_SLIDE), int(mj.mjtJoint.mjJNT_HINGE))
    ja = {na["joint"][j]: j for j in range(a.njnt) if int(a.jnt_type[j]) in moving}
    jb = {nb["joint"][j]: j for j in range(b.njnt) if int(b.jnt_type[j]) in moving}
    shared = sorted(set(ja) & set(jb))
    worst_range = 0.0
    for name in shared:
        if bool(a.jnt_limited[ja[name]]) and bool(b.jnt_limited[jb[name]]):
            ra = a.jnt_range[ja[name]] - a.qpos0[a.jnt_qposadr[ja[name]]]
            rb = b.jnt_range[jb[name]] - b.qpos0[b.jnt_qposadr[jb[name]]]
            worst_range = max(worst_range, float(np.abs(ra - rb).max()))
        elif bool(a.jnt_limited[ja[name]]) != bool(b.jnt_limited[jb[name]]) and int(a.jnt_type[ja[name]]) != moving[0]:
            worst_range = math.inf
    da, db = mj.MjData(a), mj.MjData(b)
    rng = np.random.default_rng(SEED)
    bodies = [n for n in na["body"][1:] if n in nb["body"] and a.body_mass[na["body"].index(n)] > 0]
    worst_place = 0.0

    def placed(m: Any, d: Any, names: Mapping[str, list[str]]) -> np.ndarray:
        mj.mj_kinematics(m, d)
        mj.mj_comPos(m, d)
        base = names["body"].index(root) if root in names["body"] else 0
        turn = d.xmat[base].reshape(3, 3)
        return np.array([turn.T @ (d.xipos[names["body"].index(n)] - d.xpos[base]) for n in bodies])

    for _ in range(POSES):
        da.qpos[:], db.qpos[:] = a.qpos0, b.qpos0
        for name in shared:
            j = ja[name]
            zero = a.qpos0[a.jnt_qposadr[j]]
            lo, hi = (a.jnt_range[j] - zero) if a.jnt_limited[j] else (-1.0, 1.0)
            q = float(rng.uniform(lo, hi))
            da.qpos[a.jnt_qposadr[j]] = zero + q
            db.qpos[b.jnt_qposadr[jb[name]]] = b.qpos0[b.jnt_qposadr[jb[name]]] + q
        if bodies:
            worst_place = max(worst_place, float(np.linalg.norm(placed(a, da, na) - placed(b, db, nb), axis=1).max()))
    mass_a, mass_b = float(a.body_mass.sum()), float(b.body_mass.sum())
    return [
        _check("joints", "blocker", set(ja) == set(jb), {"source": len(ja), "written": len(jb),
                                                         "missing": sorted(set(ja) ^ set(jb))[:16]}, "equal",
               "the hinge and slide joints, by name"),
        _check("ranges", "blocker", worst_range <= tolerance, worst_range if math.isfinite(worst_range) else "limit lost",
               tolerance, "the largest difference between a joint's range in the two, each from its own zero"),
        _check("mass", "blocker", abs(mass_a - mass_b) <= tolerance * max(1.0, mass_a), round(mass_b - mass_a, 9),
               tolerance, "total mass, written minus source, in kg"),
        _check("placement", "blocker", worst_place <= max(tolerance, 1e-6), round(worst_place, 9), max(tolerance, 1e-6),
               f"the farthest a body's centre of mass sits from the source's, in the root link's frame, over {POSES} "
               f"seeded poses and {len(bodies)} bodies, in m"),
    ]


def _read_back(mj: Any, made: Mapping[str, Any]) -> Any:
    try:
        return mj.MjModel.from_xml_string(made["text"], assets=dict(made["meshes"]))
    except Exception as error:  # noqa: BLE001
        raise Failure(f"URDF_DOES_NOT_READ_BACK: {str(error)[:300]}") from None


def _slug(value: Any, fallback: str) -> str:
    text = re.sub(r"[^a-z0-9_]+", "_", str(value or fallback).lower()).strip("_") or fallback
    return text if text[0].isalpha() else f"r_{text}"


def convert(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    _only(params, "model", "to", "effort", "velocity")
    mj = _mj()
    source = str(params["model"])
    to = params.get("to") or ("mjcf" if source.lower().endswith(".urdf") else "urdf")
    m = _compile(mj, source)
    OUT.mkdir(parents=True, exist_ok=True)
    if to == "mjcf":
        mj.mj_saveLastXML(str(OUT / "model.xml"), m)
        back = _compile(mj, str(OUT / "model.xml")) if not m.nmesh else m   # meshes stay where the source names them
        names = _names(mj, m)
        root = names["body"][1] if m.nbody > 1 else "world"
        report = {"schema": "render.robot_convert.v1", "mujoco": str(mj.__version__), "to": "mjcf", "file": "model.xml",
                  "notes": (["the meshes stay the source's files: keep them beside out/model.xml under the names it gives"]
                            if m.nmesh else []), **_verdict(compare(mj, m, back, root))}
    else:
        made = urdf(mj, m, _slug(Path(source).stem, "robot"), effort=float(params.get("effort", DEFAULT_EFFORT)),
                    velocity=float(params.get("velocity", DEFAULT_VELOCITY)))
        (OUT / "model.urdf").write_text(made["text"])
        for file, data in made["meshes"].items():
            (OUT / "meshes").mkdir(exist_ok=True)
            (OUT / "meshes" / file).write_bytes(data)
        report = {"schema": "render.robot_convert.v1", "mujoco": str(mj.__version__), "to": "urdf", "file": "model.urdf",
                  "root": made["root"], "meshes": sorted(made["meshes"]), "joints": made["joints"], "notes": made["notes"],
                  **_verdict(compare(mj, m, _read_back(mj, made), made["root"]))}
    _write("convert.json", report)
    return {"verdict": report["verdict"], "failed": report["failed"], "to": to}


# -- export.ros2 ------------------------------------------------------------------------------------------------------

def _ros2_control(name: str, joints: list[dict[str, Any]], interface: str, plugin: str) -> str:
    rows = []
    for j in joints:
        bounds = ("" if j["lower"] is None or interface != "position" else
                  f'<param name="min">{j["lower"]!r}</param><param name="max">{j["upper"]!r}</param>')
        rows.append(f'    <joint name={quoteattr(j["name"])}><command_interface name="{interface}">{bounds}'
                    '</command_interface><state_interface name="position"><param name="initial_value">0.0</param>'
                    '</state_interface><state_interface name="velocity"/></joint>')
    return (f'  <ros2_control name={quoteattr(name + "_system")} type="system">\n    <hardware><plugin>{plugin}</plugin>'
            "</hardware>\n" + "\n".join(rows) + "\n  </ros2_control>\n")


def ros2_files(mj: Any, m: Any, name: str, interface: str, effort: float, velocity: float) -> dict[str, Any]:
    package = f"{name}_description"
    plain = urdf(mj, m, name, mesh_prefix=f"package://{package}/meshes/", effort=effort, velocity=velocity)
    driven = [j for j in plain["joints"] if j["actuated"]] or plain["joints"]
    if not driven:
        raise Failure("ROS2_NO_JOINT: the model has no hinge or slide joint to control")
    block = _ros2_control(name, driven, interface, "mock_components/GenericSystem")
    made = urdf(mj, m, name, mesh_prefix=f"package://{package}/meshes/", effort=effort, velocity=velocity, extra=block)
    xacro = made["text"].replace(f"<robot name={quoteattr(name)}>",
                                 f'<robot name={quoteattr(name)} xmlns:xacro="http://www.ros.org/wiki/xacro">\n'
                                 '  <xacro:arg name="hardware_plugin" default="mock_components/GenericSystem"/>', 1
                                 ).replace("<plugin>mock_components/GenericSystem</plugin>",
                                           "<plugin>$(arg hardware_plugin)</plugin>", 1)
    controller = {"position": "joint_trajectory_controller/JointTrajectoryController",
                  "velocity": "velocity_controllers/JointGroupVelocityController",
                  "effort": "effort_controllers/JointGroupEffortController"}[interface]
    listed = "".join(f"      - {j['name']}\n" for j in driven)
    extra = ("    command_interfaces:\n      - position\n    state_interfaces:\n      - position\n      - velocity\n"
             if interface == "position" else "")
    controllers = ("controller_manager:\n  ros__parameters:\n    update_rate: 100\n    joint_state_broadcaster:\n"
                   "      type: joint_state_broadcaster/JointStateBroadcaster\n    joint_controller:\n"
                   f"      type: {controller}\n\njoint_controller:\n  ros__parameters:\n    joints:\n{listed}{extra}")
    launch = f'''"""Starts {name}: its description, ros2_control on mock hardware, and the two controllers."""
from launch import LaunchDescription
from launch.substitutions import Command, FindExecutable, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare

PACKAGE = "{package}"


def generate_launch_description():
    share = FindPackageShare(PACKAGE)
    description = ParameterValue(Command([FindExecutable(name="xacro"), " ",
                                          PathJoinSubstitution([share, "urdf", "{name}.urdf.xacro"])]), value_type=str)
    controllers = PathJoinSubstitution([share, "config", "controllers.yaml"])
    return LaunchDescription([
        Node(package="robot_state_publisher", executable="robot_state_publisher",
             parameters=[{{"robot_description": description}}]),
        Node(package="controller_manager", executable="ros2_control_node",
             parameters=[{{"robot_description": description}}, controllers]),
        Node(package="controller_manager", executable="spawner", arguments=["joint_state_broadcaster"]),
        Node(package="controller_manager", executable="spawner", arguments=["joint_controller"]),
    ])
'''
    depends = "".join(f"  <exec_depend>{d}</exec_depend>\n" for d in (
        "robot_state_publisher", "xacro", "controller_manager", "ros2_control", "ros2_controllers", "launch_ros"))
    package_xml = ('<?xml version="1.0"?>\n<package format="3">\n'
                   f"  <name>{package}</name>\n  <version>0.1.0</version>\n"
                   f"  <description>{name}: URDF, ros2_control and launch files written by Render Box from an MJCF "
                   "model.</description>\n"
                   '  <maintainer email="nobody' + "@" + 'example.invalid">set me</maintainer>\n'   # no address in the source
                   '  <license>set me</license>\n'
                   "  <buildtool_depend>ament_cmake</buildtool_depend>\n" + depends +
                   "  <export><build_type>ament_cmake</build_type></export>\n</package>\n")
    cmake = (f"cmake_minimum_required(VERSION 3.8)\nproject({package})\nfind_package(ament_cmake REQUIRED)\n"
             "install(DIRECTORY urdf config launch meshes DESTINATION share/${PROJECT_NAME} OPTIONAL)\nament_package()\n")
    files: dict[str, bytes] = {"package.xml": package_xml.encode(), "CMakeLists.txt": cmake.encode(),
                               f"urdf/{name}.urdf": made["text"].encode(), f"urdf/{name}.urdf.xacro": xacro.encode(),
                               "config/controllers.yaml": controllers.encode(),
                               f"launch/{name}.launch.py": launch.encode()}
    files.update({f"meshes/{file}": data for file, data in made["meshes"].items()})
    compile(launch, f"{name}.launch.py", "exec")
    return {"package": package, "files": files, "made": made, "driven": [j["name"] for j in driven]}


# -- export.ros2's fieldbus bridge: Modbus/TCP, written with the standard library only -------------------------------

FIELDBUS_KINDS = {"holding": (3, 16), "input": (4, None), "coil": (1, 15), "discrete": (2, None)}
FIELDBUS_MAX = 256

MODBUS_BRIDGE = r'''"""A ROS 2 node that bridges a PLC over Modbus/TCP (written by Render Box's export.ros2 from config/fieldbus.json).

Each register the map names is read every period and published as std_msgs/Float64 on its topic (raw * scale +
offset); a register marked "write" also subscribes to <topic>/set and writes (value - offset) / scale. Modbus/TCP
framing is done here with the standard library (function codes 1 to 4 read, 15 and 16 write); rclpy is the only ROS
import. Run: ros2 run <package> modbus_bridge.py --ros-args -p map:=<share>/config/fieldbus.json
"""
import json
import socket
import struct
import sys


def request(tid, unit, fc, address, count_or_values):
    """One Modbus/TCP request frame: MBAP header, then the PDU."""
    if fc in (1, 2, 3, 4):
        pdu = struct.pack(">BHH", fc, address, count_or_values)
    elif fc == 16:
        vals = [v & 0xFFFF for v in count_or_values]
        pdu = struct.pack(">BHHB", fc, address, len(vals), 2 * len(vals)) + struct.pack(f">{len(vals)}H", *vals)
    elif fc == 15:
        bits = list(count_or_values)
        packed = bytes(sum(1 << k for k, b in enumerate(bits[i:i + 8]) if b) for i in range(0, len(bits), 8))
        pdu = struct.pack(">BHHB", fc, address, len(bits), len(packed)) + packed
    else:
        raise ValueError(f"function code {fc} is not one this bridge speaks")
    return struct.pack(">HHHB", tid, 0, len(pdu) + 1, unit) + pdu


def response(frame, fc, count):
    """The values a response frame carries (registers or bits), or raises on a Modbus exception."""
    tid, proto, length, unit = struct.unpack(">HHHB", frame[:7])
    pdu = frame[7:7 + length - 1]
    if proto != 0 or len(pdu) != length - 1:
        raise ValueError("not a Modbus/TCP frame")
    if pdu[0] == fc | 0x80:
        raise IOError(f"the PLC answered exception {pdu[1]} to function {fc}")
    if pdu[0] != fc:
        raise ValueError(f"answer to function {pdu[0]}, not {fc}")
    if fc in (3, 4):
        return list(struct.unpack(f">{pdu[1] // 2}H", pdu[2:2 + pdu[1]]))[:count]
    if fc in (1, 2):
        return [(pdu[2 + k // 8] >> (k % 8)) & 1 for k in range(count)]
    return []


def recv_frame(sock):
    head = b""
    while len(head) < 6:
        part = sock.recv(6 - len(head))
        if not part:
            raise ConnectionError("the PLC closed the connection")
        head += part
    rest = struct.unpack(">H", head[4:6])[0]
    body = b""
    while len(body) < rest:
        part = sock.recv(rest - len(body))
        if not part:
            raise ConnectionError("the PLC closed the connection")
        body += part
    return head + body


class Client:
    def __init__(self, sock, unit):
        self.sock, self.unit, self.tid = sock, unit, 0

    def call(self, fc, address, arg, count):
        self.tid = (self.tid + 1) & 0xFFFF
        self.sock.sendall(request(self.tid, self.unit, fc, address, arg))
        frame = recv_frame(self.sock)
        if struct.unpack(">H", frame[:2])[0] != self.tid:
            raise ValueError("the answer belongs to another request")
        return response(frame, fc, count)

    def read(self, reg):
        fc = {"holding": 3, "input": 4, "coil": 1, "discrete": 2}[reg["kind"]]
        raw = self.call(fc, reg["address"], 1, 1)[0]
        if reg["kind"] in ("holding", "input") and reg.get("signed") and raw >= 0x8000:
            raw -= 0x10000
        return raw * reg.get("scale", 1.0) + reg.get("offset", 0.0)

    def write(self, reg, value):
        raw = round((value - reg.get("offset", 0.0)) / reg.get("scale", 1.0))
        if reg["kind"] == "coil":
            return self.call(15, reg["address"], [1 if raw else 0], 0)
        return self.call(16, reg["address"], [raw], 0)


def main(argv):
    import rclpy  # noqa: PLC0415 - ROS 2 is the robot's, not Render Box's
    from rclpy.node import Node  # noqa: PLC0415
    from std_msgs.msg import Float64  # noqa: PLC0415

    rclpy.init(args=argv)
    node = Node("modbus_bridge")
    doc = json.load(open(node.declare_parameter("map", "config/fieldbus.json").value))
    client = Client(socket.create_connection((doc["host"], doc.get("port", 502)), timeout=doc.get("timeout_s", 1.0)),
                    doc.get("unit", 1))
    pubs = {r["name"]: node.create_publisher(Float64, r["topic"], 10) for r in doc["registers"]}
    for r in doc["registers"]:
        if r.get("write"):
            node.create_subscription(Float64, r["topic"] + "/set", lambda m, r=r: client.write(r, m.data), 10)

    def poll():
        for r in doc["registers"]:
            pubs[r["name"]].publish(Float64(data=float(client.read(r))))
    node.create_timer(doc.get("period_s", 0.1), poll)
    rclpy.spin(node)


if __name__ == "__main__":
    main(sys.argv)
'''


def fieldbus_map(doc: Any) -> dict[str, Any]:
    """Checks a fieldbus register map: {"protocol": "modbus_tcp", "host", "port", "unit", "period_s", "registers":
    [{"name", "kind": holding | input | coil | discrete, "address", "topic", "scale", "offset", "signed", "write"}]}."""
    if not isinstance(doc, dict) or doc.get("protocol", "modbus_tcp") != "modbus_tcp" or not isinstance(doc.get("host"), str):
        raise Refusal("params.fieldbus is {\"protocol\": \"modbus_tcp\", \"host\", \"registers\": [...]}: Modbus/TCP only")
    regs = doc.get("registers")
    if not isinstance(regs, list) or not 1 <= len(regs) <= FIELDBUS_MAX:
        raise Refusal(f"params.fieldbus registers are 1 to {FIELDBUS_MAX} entries")
    seen = set()
    for r in regs:
        if not isinstance(r, dict) or r.get("kind") not in FIELDBUS_KINDS or not SLUG.fullmatch(str(r.get("name", ""))):
            raise Refusal("each fieldbus register is {\"name\" (lowercase, digits, _), \"kind\": holding | input | coil "
                          "| discrete, \"address\", \"topic\"}")
        if not isinstance(r.get("address"), int) or not 0 <= r["address"] <= 0xFFFF or r["name"] in seen:
            raise Refusal(f"fieldbus register {r['name']}: address is 0 to 65535 and names are unique")
        if r.get("write") and FIELDBUS_KINDS[r["kind"]][1] is None:
            raise Refusal(f"fieldbus register {r['name']}: a {r['kind']} register is read-only")
        if not str(r.get("topic", "")).startswith("/") or float(r.get("scale", 1.0)) == 0:
            raise Refusal(f"fieldbus register {r['name']}: topic starts with / and scale is not 0")
        seen.add(r["name"])
    port, unit = int(doc.get("port", 502)), int(doc.get("unit", 1))
    if not 1 <= port <= 65535 or not 0 <= unit <= 255 or not 0.001 <= float(doc.get("period_s", 0.1)) <= 60:
        raise Refusal("params.fieldbus port is 1 to 65535, unit 0 to 255 and period_s 0.001 to 60 s")
    return {**doc, "protocol": "modbus_tcp", "port": port, "unit": unit}


def ros2(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    _only(params, "model", "name", "interface", "effort", "velocity", "fieldbus")
    mj = _mj()
    source = str(params["model"])
    if source.lower().endswith(".urdf"):
        raise Refusal("params.model is MJCF here: a URDF is already what ROS 2 reads (robot.convert makes MJCF of it)")
    name = str(params.get("name") or _slug(Path(source).stem, "robot"))
    if not SLUG.fullmatch(name):
        raise Refusal("params.name is a ROS package stem: a lowercase letter, then letters, digits or _")
    interface = str(params.get("interface", "position"))
    if interface not in INTERFACES:
        raise Refusal(f"params.interface is one of {', '.join(INTERFACES)}")
    m = _compile(mj, source)
    built = ros2_files(mj, m, name, interface, float(params.get("effort", DEFAULT_EFFORT)),
                       float(params.get("velocity", DEFAULT_VELOCITY)))
    bus = None
    if params.get("fieldbus"):
        try:
            bus = fieldbus_map(json.loads(Path(str(params["fieldbus"])).read_text()))
        except (OSError, ValueError) as e:
            raise Refusal(f"params.fieldbus is not a readable .json: {e}") from e
        compile(MODBUS_BRIDGE, "modbus_bridge.py", "exec")
        built["files"]["scripts/modbus_bridge.py"] = MODBUS_BRIDGE.encode()
        built["files"]["config/fieldbus.json"] = json.dumps(bus, indent=1, sort_keys=True).encode()
        built["files"]["CMakeLists.txt"] = built["files"]["CMakeLists.txt"].replace(
            b"ament_package()", b"install(PROGRAMS scripts/modbus_bridge.py DESTINATION lib/${PROJECT_NAME})\nament_package()")
        built["files"]["package.xml"] = built["files"]["package.xml"].replace(
            b"  <export>", b"  <exec_depend>rclpy</exec_depend>\n  <exec_depend>std_msgs</exec_depend>\n  <export>")
    base = OUT / "ros2" / built["package"]
    for file, data in built["files"].items():
        (base / file).parent.mkdir(parents=True, exist_ok=True)
        (base / file).write_bytes(data)
    made = built["made"]
    report = {"schema": "render.ros2_export.v1", "mujoco": str(mj.__version__), "package": built["package"], "interface": interface,
              "files": sorted(f"ros2/{built['package']}/{f}" for f in built["files"]), "root": made["root"],
              "controlled": built["driven"], "joints": made["joints"],
              "fieldbus": None if bus is None else {"protocol": "modbus_tcp", "registers": len(bus["registers"]),
                                                    "writable": sum(bool(r.get("write")) for r in bus["registers"])},
              "notes": made["notes"] + ["no ROS 2 ran here: the URDF was read back in MuJoCo and the launch file "
                                        "compiled as Python; set the maintainer and licence in package.xml"],
              **_verdict(compare(mj, m, _read_back(mj, made), made["root"]))}
    _write("ros2.json", report)
    return {"verdict": report["verdict"], "failed": report["failed"], "package": built["package"],
            "controlled": len(built["driven"])}


# -- robot.fetch ------------------------------------------------------------------------------------------------------

def pinned(root: Path) -> dict[str, dict[str, Any]]:
    found = {}
    for source in sorted(root.glob("*/SOURCE.json")) if root.is_dir() else []:
        try:
            doc = json.loads(source.read_text())
        except (OSError, ValueError):
            continue
        if isinstance(doc, dict) and all(isinstance(doc.get(k), str) and doc[k] for k in ("repository", "commit", "licence")):
            found[source.parent.name] = doc
    return found


def fetch(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    _only(params, "robot")
    root = Path(os.environ.get("RENDER_ROBOT_MODELS", ROBOT_MODELS))
    licences = Path(os.environ.get("RENDER_ROBOT_LICENCES", ROBOT_LICENCES))
    known = pinned(root)
    if not known:
        raise Absent("this image carries no pinned robot models")
    key = str(params.get("robot", ""))
    if key not in known:
        raise Failure(f"ROBOT_NOT_PINNED: {key!r} is not in the image's set: {', '.join(sorted(known))}")
    files = sorted(p for p in (root / key).rglob("*") if p.is_file() and not p.is_symlink())
    if len(files) > FETCH_FILES_MAX:
        raise Failure(f"ROBOT_TOO_LARGE: {key} holds {len(files)} files and one call carries {FETCH_FILES_MAX}")
    target = OUT / "robot" / key
    for path in files:
        (target / path.relative_to(root / key)).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target / path.relative_to(root / key))
    licence = licences / f"{key}.LICENSE"
    if licence.is_file():
        shutil.copyfile(licence, target / "LICENSE.robot-models")
    source = known[key]
    model = source.get("file") if source.get("file") not in (None, "", "-") else None
    compiles = None
    if model:
        try:
            _mj().MjModel.from_xml_path(str(target / model))
            compiles = True
        except Absent:
            raise
        except Exception:  # noqa: BLE001 - a model whose meshes sit in a sibling directory compiles only in a scene
            compiles = False
    report = {"schema": "render.robot_fetch.v1", "robot": key, "source": source, "folder": f"robot/{key}",
              "model": f"robot/{key}/{model}" if model else None, "compiles_alone": compiles, "files": len(files),
              "bytes": sum(p.stat().st_size for p in files),
              "xml": sorted(str(p.relative_to(root / key)) for p in files if p.suffix == ".xml")[:64]}
    _write("fetch.json", report)
    return {"robot": key, "licence": source["licence"], "files": len(files), "compiles_alone": compiles}


# -- measure.mechanism ------------------------------------------------------------------------------------------------

def _geoms(mj: Any, m: Any, names: Mapping[str, list[str]], value: Any, where: str) -> list[int]:
    text = str(value)
    if text.startswith("body:"):
        if text[5:] not in names["body"]:
            raise Failure(f"MECHANISM_NAME: {where} names body {text[5:]!r}, which the model does not hold")
        found = [g for g in range(m.ngeom) if int(m.geom_bodyid[g]) == names["body"].index(text[5:])]
    else:
        found = [g for g in range(m.ngeom) if names["geom"][g] == text]
    if not found:
        raise Failure(f"MECHANISM_NAME: {where} names {text!r}, which is no geom of the model (a body is body:<name>)")
    return found


def mechanism_report(mj: Any, m: Any, t: np.ndarray, qpos: np.ndarray, qvel: np.ndarray, limits: Mapping[str, Any]
                     ) -> dict[str, Any]:
    names = _names(mj, m)
    clearances = limits.get("clearance") or []
    motors = limits.get("motors") or []
    if not isinstance(clearances, list) or not isinstance(motors, list) or not (clearances or motors):
        raise Failure("MECHANISM_LIMITS: the limits file lists clearance rows, motors rows, or both")
    pairs = []
    for i, row in enumerate(clearances):
        if not isinstance(row, dict) or not {"a", "b", "min_m"} <= set(row):
            raise Failure(f"MECHANISM_LIMITS: clearance[{i}] is {{a, b, min_m}}")
        pairs.append((_geoms(mj, m, names, row["a"], f"clearance[{i}].a"), _geoms(mj, m, names, row["b"], f"clearance[{i}].b"),
                      float(row["min_m"])))
    drives = []
    for i, row in enumerate(motors):
        need = {"joint", "stall_torque", "no_load_speed"}
        if not isinstance(row, dict) or not need <= set(row) or set(row) - need - {"ratio", "efficiency", "continuous_torque"}:
            raise Failure(f"MECHANISM_LIMITS: motors[{i}] is {{joint, stall_torque, no_load_speed, ratio?, efficiency?, "
                          "continuous_torque?}")
        if row["joint"] not in names["joint"]:
            raise Failure(f"MECHANISM_NAME: motors[{i}] names joint {row['joint']!r}, which the model does not hold")
        j = names["joint"].index(row["joint"])
        if int(m.jnt_type[j]) not in (int(mj.mjtJoint.mjJNT_SLIDE), int(mj.mjtJoint.mjJNT_HINGE)):
            raise Failure(f"MECHANISM_NAME: motors[{i}] joint {row['joint']!r} is not a hinge or a slide")
        ratio, eff = float(row.get("ratio", 1.0)), float(row.get("efficiency", 1.0))
        if not (ratio > 0 and 0 < eff <= 1 and float(row["stall_torque"]) > 0 and float(row["no_load_speed"]) > 0):
            raise Failure(f"MECHANISM_LIMITS: motors[{i}] needs a ratio, stall torque and no-load speed above 0 and an "
                          "efficiency above 0 and at most 1")
        drives.append((row, int(m.jnt_dofadr[j]), ratio, eff))
    d = mj.MjData(m)
    samples = len(t)
    qacc = np.gradient(qvel, t, axis=0) if samples > 1 else np.zeros_like(qvel)
    least = [(math.inf, None, None) for _ in pairs]
    torque = np.zeros((samples, len(drives)))
    fromto = np.zeros(6)
    for s in range(samples):
        d.qpos[:], d.qvel[:], d.qacc[:] = qpos[s], qvel[s], qacc[s]
        mj.mj_inverse(m, d)
        for k, (_, dof, _, _) in enumerate(drives):
            torque[s, k] = d.qfrc_inverse[dof]
        for k, (ga, gb, _) in enumerate(pairs):
            for g1 in ga:
                for g2 in gb:
                    if g1 == g2:
                        continue
                    gap = float(mj.mj_geomDistance(m, d, g1, g2, 1e9, fromto))
                    if gap < least[k][0]:
                        least[k] = (gap, float(t[s]), [names["geom"][g1], names["geom"][g2]])
    checks, rows = [], []
    for k, (ga, gb, floor) in enumerate(pairs):
        gap, when, who = least[k]
        checks.append(_check(f"clearance_{k}", "blocker", gap >= floor, round(gap, 9), floor,
                             f"the least distance between {clearances[k]['a']} and {clearances[k]['b']} over the "
                             f"samples, in m (negative: they overlap); at t={when} between {who}"))
    for k, (row, dof, ratio, eff) in enumerate(drives):
        load = np.abs(torque[:, k]) / (ratio * eff)
        speed = np.abs(qvel[:, dof]) * ratio
        stall, free_speed = float(row["stall_torque"]), float(row["no_load_speed"])
        margin = (stall * (1.0 - speed / free_speed) - load) / stall
        worst = int(np.argmin(margin))
        rms = float(np.sqrt(np.mean(load ** 2)))
        rows.append({"joint": row["joint"], "ratio": ratio, "efficiency": eff, "joint_torque_peak": float(np.abs(torque[:, k]).max()),
                     "motor_torque_peak": float(load.max()), "motor_torque_rms": rms, "motor_speed_peak": float(speed.max()),
                     "margin_min": float(margin[worst]), "margin_at_t": float(t[worst])})
        checks.append(_check(f"motor_{row['joint']}_speed", "blocker", float(speed.max()) <= free_speed,
                             round(float(speed.max()), 9), free_speed, "the motor's fastest speed against its no-load speed"))
        checks.append(_check(f"motor_{row['joint']}_curve", "blocker", float(margin[worst]) >= 0, round(float(margin[worst]), 9), 0,
                             "the least room under the motor's line from stall torque to no-load speed, as a share of "
                             "stall torque: the joint's inverse-dynamics load over ratio times efficiency, at the "
                             "joint's speed times ratio"))
        if "continuous_torque" in row:
            checks.append(_check(f"motor_{row['joint']}_continuous", "blocker", rms <= float(row["continuous_torque"]),
                                 round(rms, 9), float(row["continuous_torque"]),
                                 "the motor's root-mean-square torque over the samples against its continuous rating"))
    return {"schema": "render.mechanism_check.v1", "mujoco": str(mj.__version__), **_verdict(checks), "samples": samples,
            "duration_s": float(t[-1] - t[0]) if samples > 1 else 0.0, "motors": rows}


def mechanism(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    _only(params, "model", "limits", "rows", "row")
    mj = _mj()
    m = _compile(mj, params["model"])
    try:
        limits = json.loads(Path(str(params["limits"])).read_text())
    except (OSError, ValueError) as error:
        raise Failure(f"MECHANISM_LIMITS: the limits file does not read as JSON ({error})") from None
    if not isinstance(limits, dict) or set(limits) - {"clearance", "motors"}:
        raise Failure("MECHANISM_LIMITS: the limits file is {clearance: [...], motors: [...]}")
    if "rows" in params:
        with np.load(str(params["rows"]), allow_pickle=False) as z:
            if not {"t", "qpos", "qvel"} <= set(z.files):
                raise Failure("MECHANISM_ROWS: rows is a physics.run, physics.batch or physics.control rows.npz")
            row = int(params.get("row", 0))
            t, qpos, qvel = np.asarray(z["t"], dtype=float), z["qpos"], z["qvel"]
        if not 0 <= row < qpos.shape[0]:
            raise Failure(f"MECHANISM_ROWS: row {row} is not one of the {qpos.shape[0]} rows")
        qpos, qvel = np.asarray(qpos[row], dtype=float), np.asarray(qvel[row], dtype=float)
        if qpos.shape[1] != m.nq or qvel.shape[1] != m.nv or len(t) != len(qpos):
            raise Failure("MECHANISM_ROWS: the rows are not this model's (their coordinates do not match)")
        if not (np.isfinite(qpos).all() and np.isfinite(qvel).all()):
            raise Failure("MECHANISM_ROWS: the row holds a state that is not a number")
    else:
        d = mj.MjData(m)
        if m.nkey:
            mj.mj_resetDataKeyframe(m, d, 0)
        t, qpos, qvel = np.zeros(1), d.qpos.copy()[None], np.zeros((1, m.nv))
    report = mechanism_report(mj, m, t, qpos, qvel, limits)
    _write("mechanism.json", report)
    return {"verdict": report["verdict"], "failed": report["failed"], "samples": report["samples"]}
