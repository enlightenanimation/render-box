"""``rbenv``: one runtime for every robot environment package (``render.robot_env.v1``).

A package is files (scene, robot, reset, observations, task; success predicate and frozen episodes apart), so an
environment needs no code of its own. ``Core`` loads one into MuJoCo and is the whole behaviour: ``reset`` draws
``reset.json`` from a seed or takes row ``k`` of the frozen episode list, ``step`` holds the action for
``sim_hz / control_hz`` simulation steps, and each step evaluates the package's predicate or reward terms.
``PackageEnv`` is the same thing as a Gymnasium environment, and ``register`` gives it an id
(``rb/<id>-v0``), so a suite that takes an environment id loads the package unchanged.

What it does, by file:

- ``env.json``: the simulation step is ``1 / sim_hz``; a control step is ``sim_hz / control_hz`` of them; an episode
  is truncated at ``horizon`` control steps.
- ``robot.json``: the action is clipped to ``action.low``/``high``. ``joint_position``, ``joint_velocity`` and
  ``torque`` write one number an actuator to ``ctrl`` (the actuator's own type in the scene does the rest). The
  task-space controllers take ``[dx, dy, dz]`` first, a step of the end effector of ``scale`` metres a unit
  (default ``TASK_SCALE``), added to a target that never runs more than ``TARGET_LEAD`` ahead of the hand, then
  one number for each gripper actuator. ``ik_pose``: ``actuators`` are the arm's position actuators and each
  control step sets their joint targets by damped least squares on the end-effector site's Jacobian
  (``damping``); ``osc_pose``: ``actuators`` are the arm's motors and every simulation step sets
  ``J^T (kp e - kd J qdot)`` plus the bias forces, divided by each gear; both read ``controller.gripper`` for the
  gripper's actuators. ``mocap_weld``: the target is the pose of the mocap body ``controller.mocap``, which the
  scene welds to the hand, and ``actuators`` are the gripper's. All three move position only: the end effector's
  orientation is whatever the arm or the weld leaves it.
- ``robot.json`` ``actuator_scale``: ``{actuator: factor}`` makes a position servo that much stronger where it goes to the same
  positions. MuJoCo Menagerie's Panda closes its hand with about 2 N; the real one takes 30 to 70 N.
- ``reset.json``: ``fixed`` values, then each variable's draw (``uniform``, ``normal``, ``choice``; ``on`` adds a
  site's position to a planar draw; ``yaw`` turns the body about z), drawn again while a ``reject`` atom holds
  (``Unsupported`` after ``RESET_TRIES``), then ``settle_steps`` simulation steps. A target on a body with a free
  joint writes ``qpos``; on any other body, or a site, it edits the model's position, which is why the episode list
  carries such targets as named columns beside ``states``.
- ``observe.json``: a dict of arrays by key; ``privileged`` keys only in ``obs_mode="state"``. ``stack`` and
  ``pad_to`` are not built.
- ``success.json``: ``and``, ``or``, ``not``, ``held {steps, of}`` over the atoms; ``on`` and ``in`` read the
  region site's box (its half sizes): ``in`` is inside the box, ``on`` is within its footprint and above its centre
  by at most ``ON_REACH``. Reward terms are ``tolerance`` (1 inside ``[lo, hi]``, falling linearly to 0 over
  ``margin``), weighted and normalised to [0, 1]. A ``velocity`` atom reads the world's axes, or with ``frame`` ``own`` the body's.

The reads, draws and values the benchmarks need are data too: ``qpos`` and ``qvel`` whole (as a read, and as a reset
target, where a position draw is an offset from the start: the model's default with ``fixed`` set), a list of ``joints``, ``+`` joined fields, the
key options ``minus``, ``slice``, ``apply`` (``cos``, ``sin``, ``cos_sin``) and ``clip``, a ``lidar`` key, a ``choice``
of cells with ``noise``, the value atoms in ``VALUES`` compared by ``lt``, ``gt``, ``lo`` and ``hi``, ``cost`` terms
(reported in ``info``) and a ``terminate`` node. ``robot.end_effector`` is needed only by a task-space controller, and
a scene that includes a file the package does not carry is refused as ``ROBOT_FILE_MISSING``. A stand-in robot file gives
way to the real model where the machine holds it (``scene_model``); ``Core.robot_model`` says which one ran.

A **set** ``set:<prefix>`` is the bodies ``<prefix>_0``, ``<prefix>_1``, ... (a flexcomp's vertices, a rope's links, a
cup of particles): a thing at their mean position, a read (``/pos``, ``/points``, ``/spread``) and two value atoms,
``spread`` (the box they fill, along ``axis`` or its longest side) and ``share_in`` (the share of them inside a region
site). ``sensor:<name>/value`` reads a MuJoCo sensor (touch, force, a tactile array). ``reset.json`` ``tracks`` replay
actors: each a mocap body moved through ``[x, y, yaw]`` points ``hz`` apart, joined by straight lines and held at the
last. Controller ``place_once`` writes its action into ``controller.targets`` (reset targets) on an episode's first
step and ignores later actions: a puzzle solved by one placement before the world runs.

``episodes(package, count, seed)`` draws the frozen list ``hidden/episodes.npz`` once. Needs MuJoCo and NumPy;
Gymnasium only for ``PackageEnv`` and ``register``.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import tempfile
from xml.etree import ElementTree
from pathlib import Path
from typing import Any, Mapping

import mujoco
import numpy as np

RESET_TRIES = 200
ON_SINK = 0.002         # metres a resting thing may sit below the region's centre plane: soft contact lets it sink
ON_REACH = 0.05        # metres above a region's centre plane that still count as "on" it
UPRIGHT_COS = 0.9      # a body is upright when its z axis is within about 26 degrees of the world's
STATIC_SPEED = 0.01    # m/s and rad/s under which a body is static
DIRECT = ("joint_position", "joint_velocity", "torque")
TASK = ("ik_pose", "osc_pose", "mocap_weld")
PLACE = ("place_once",)
TARGET_WIDTH = {"pos": 3, "pos.xy": 2, "quat": 4}   # numbers a reset target takes; every other target takes one
VALUES = ("spread", "share_in", "distance", "distance_xy", "offset", "height", "joint", "cos", "sin", "joint_velocity", "velocity", "speed", "spin",
          "up", "control")
TASK_SCALE = 0.02      # metres of end-effector travel a unit of action a control step
TARGET_LEAD = 0.1      # metres the target may run ahead of the end effector
IK_DAMPING = 0.05
OSC_KP = 200.0
_OBJ = {"body": mujoco.mjtObj.mjOBJ_BODY, "sensor": mujoco.mjtObj.mjOBJ_SENSOR, "site": mujoco.mjtObj.mjOBJ_SITE, "joint": mujoco.mjtObj.mjOBJ_JOINT,
        "actuator": mujoco.mjtObj.mjOBJ_ACTUATOR}


class Unsupported(ValueError):
    """The package asks for something this runtime does not do, or a reset that cannot be drawn."""


def _yaw_quat(yaw: float) -> np.ndarray:
    return np.array([np.cos(yaw / 2), 0.0, 0.0, np.sin(yaw / 2)])


def tolerance(value: float, lo: float, hi: float, margin: float) -> float:
    """1 inside ``[lo, hi]``, falling linearly to 0 at ``margin`` outside it."""
    gap = max(lo - value, value - hi, 0.0)
    if gap == 0.0:
        return 1.0
    return max(0.0, 1.0 - gap / margin) if margin > 0 else 0.0


def arm_of(model: Any, actuators: Any, mode: str) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The degrees of freedom, qpos addresses and gears of the actuators a task-space controller drives."""
    actuators = np.asarray(actuators, dtype=int)
    joints = model.actuator_trnid[actuators, 0]
    if np.any(model.actuator_trntype[actuators] != mujoco.mjtTrn.mjTRN_JOINT) or np.any(model.jnt_type[joints] < 2):
        raise Unsupported(f"controller {mode} drives actuators on slide or hinge joints")
    return model.jnt_dofadr[joints], model.jnt_qposadr[joints], model.actuator_gear[actuators, 0]


def site_jacobian(model: Any, data: Any, site: int, dofs: np.ndarray) -> np.ndarray:
    full = np.zeros((3, model.nv))
    mujoco.mj_jacSite(model, data, full, None, site)
    return full[:, dofs]


def lead_target(goal: np.ndarray, here: np.ndarray, reach: float = TARGET_LEAD) -> np.ndarray:
    """The goal, or the point ``reach`` metres from ``here`` toward it: a target never runs further ahead."""
    lead = np.asarray(goal, dtype=float) - here
    far = float(np.linalg.norm(lead))
    return here + (lead if far <= reach else lead * reach / far)


def ik_joint_targets(model: Any, data: Any, site: int, dofs: np.ndarray, qpos: np.ndarray, target: np.ndarray,
                     damping: float = IK_DAMPING) -> np.ndarray:
    """Joint position targets one damped least-squares step toward ``target`` (position actuators)."""
    jac = site_jacobian(model, data, site, dofs)
    dq = jac.T @ np.linalg.solve(jac @ jac.T + damping ** 2 * np.eye(3), target - data.site_xpos[site])
    return data.qpos[qpos] + dq


def osc_torques(model: Any, data: Any, site: int, dofs: np.ndarray, target: np.ndarray, kp: float = OSC_KP,
                kd: float | None = None) -> np.ndarray:
    """Joint torques of a spring and damper at the site, with the bias forces cancelled (motors, before gear)."""
    jac = site_jacobian(model, data, site, dofs)
    kd = 2.0 * np.sqrt(kp) if kd is None else kd
    force = kp * (target - data.site_xpos[site]) - kd * (jac @ data.qvel[dofs])
    return jac.T @ force + data.qfrc_bias[dofs]


ROBOT_MODELS = "/opt/tools/share/robot-models"  # where a worker image keeps real robot models; RENDER_ROBOT_MODELS moves it


def _compile(scene: Path, env: Path) -> mujoco.MjModel:
    try:
        return mujoco.MjModel.from_xml_path(str(scene))
    except ValueError as error:
        lost = re.search(r"opening file '([^']+)'", str(error))
        if lost is None:
            raise
        name = lost.group(1).replace(str(env) + "/", "")
        raise Unsupported(f"ROBOT_FILE_MISSING: env/scene.xml needs {name}, which the package does not carry") from None


def keep_integrator(model: mujoco.MjModel, scene: str, robot: str) -> None:
    """The integrator a robot's file asks for, where the scene names none: MuJoCo's attach drops it. MuJoCo Menagerie's arms ask for
    ``implicitfast``, because the damping of their servos is unstable under Euler at 2 ms: the hand then swings centimetres."""
    asked = re.search(r'integrator="(\w+)"', robot)
    if asked and "integrator=" not in scene:
        model.opt.integrator = {"euler": 0, "rk4": 1, "implicit": 2, "implicitfast": 3}[asked.group(1).lower()]


def _package_text(root: Path) -> str:
    """The package's JSON files under env/ and hidden/, where every name it reads is written."""
    return "\n".join(path.read_text(errors="replace") for folder in ("env", "hidden")
                     for path in sorted((root / folder).glob("*.json")))


def graft(stand_text: str, real_text: str, package_text: str) -> tuple[str, list[str]]:
    """The real model's file with the stand-in's reference points it lacks: every site, and each body without a joint
    the package names (with or without an attach prefix), put under the body of the same name, at the stand-in's
    place. A real model names no end-effector site of ours and a fixed marker body (a head, a tool tip) is a point the
    package defines; neither changes the model's widths. Returns the text and what was grafted."""
    try:
        tree = ElementTree.fromstring(stand_text)
    except ElementTree.ParseError:
        return real_text, []
    parent = {child: node for node in tree.iter() for child in node}
    grafted = []
    block = re.search(r"<actuator>.*?</actuator>", real_text, re.S)
    if block:                                   # a file that names no actuator (IsaacGymEnvs' ant): each takes its joint's name
        named = re.sub(r'<(\w+)(?![^>]*\bname=)([^>]*\bjoint="([^"]+)")', r'<\1 name="\3"\2', block.group(0))
        if named != block.group(0):
            real_text = real_text.replace(block.group(0), named)
            grafted.append("actuator names")
    for node in tree.iter():
        name = node.get("name")
        if node.tag not in ("site", "body") or not name or re.search(rf'<{node.tag}\b[^>]*\bname="{re.escape(name)}"', real_text):
            continue
        if node.tag == "body" and (node.find(".//joint") is not None or node.find(".//freejoint") is not None
                                   or re.search(rf"(?<![\w.-])(?:\w+_)?{re.escape(name)}(?![\w.-])", package_text) is None):
            continue
        holder = parent.get(node)
        if holder is None or holder.tag != "body" or not holder.get("name"):
            continue
        opening = re.search(rf'<body\b[^>]*\bname="{re.escape(holder.get("name"))}"[^>]*(?<!/)>', real_text)
        if opening is None:
            continue
        piece = ElementTree.tostring(node, encoding="unicode").strip()
        real_text = real_text[:opening.end()] + piece + real_text[opening.end():]
        grafted.append(f"{node.tag} {name}")
    return real_text, grafted


def scene_model(root: Path, robot: Mapping[str, Any]) -> tuple[mujoco.MjModel, dict[str, Any]]:
    """The package's scene compiled, and which robot ran in it. A package whose robot file is a stand-in
    (``robot.json`` ``stand_in``) runs the real model when ``stand_in.real`` names one this machine holds and the scene
    built with it has the stand-in's widths and every name the package uses; otherwise the stand-in runs, and ``why``
    says what kept the real model out. ``ran`` is ``scene`` (no stand-in), ``real`` or ``stand_in``."""
    base = _compile(root / "env/scene.xml", root / "env")
    stand = robot.get("stand_in")
    if not stand:
        return base, {"ran": "scene"}
    real = stand.get("real") or {}
    told: dict[str, Any] = {"ran": "stand_in", "stands_for": stand.get("real_model")}
    if not real.get("file"):
        return base, {**told, "why": real.get("why", "the package names no real model")}
    source = Path(os.environ.get("RENDER_ROBOT_MODELS", ROBOT_MODELS)) / str(real["model"])
    if not (source / real["file"]).is_file():
        return base, {**told, "why": f"the real model {real['model']} is not on this machine"}
    with tempfile.TemporaryDirectory() as scratch:
        env = Path(scratch) / "env"
        shutil.copytree(root / "env", env)
        target = env / stand["file"]
        # The real model's meshes beside it; a file the package holds stays. MuJoCo reads an included file's assets
        # from that file's own folder and ignores its compiler meshdir and texturedir, so what sits under those
        # folders is also put beside the file (14 Dec 2026: every menagerie H1 and Go1 swap failed on a mesh path).
        # A file in a folder of the model (MyoSuite's legacy/elbow) names its parts from there, also upwards.
        home = (source / real["file"]).parent
        folders = [os.path.normpath(value) for value in re.findall(r'(?:meshdir|texturedir|assetdir)="([^"]+)"',
                                                                   (source / real["file"]).read_text(errors="replace"))]
        beside, texts = {"."}, [((source / real["file"]).read_text(errors="replace"), ".")]
        while texts:                            # every included file's folder: MuJoCo looks for its meshes there
            text, at = texts.pop()
            for name in re.findall(r'<include\s+file="([^"]+)"', text):
                where = os.path.normpath(os.path.join(at, name))
                if (home / where).is_file() and os.path.dirname(where) + "/" not in beside:
                    beside.add(os.path.dirname(where) + "/")
                    texts.append(((home / where).read_text(errors="replace"), "."))
        for item in sorted(source.rglob("*")):
            if not item.is_file():
                continue
            rel = os.path.relpath(item, home)
            under = [os.path.relpath(rel, f) for f in folders if rel.startswith(f + os.sep)]
            for name in [rel] + [os.path.join(place, part) for place in sorted(beside) for part in under]:
                place = Path(os.path.normpath(target.parent / name))
                if place.is_relative_to(env) and not place.exists():
                    place.parent.mkdir(parents=True, exist_ok=True)
                    place.symlink_to(item.resolve())
        stand_text = target.read_text(errors="replace")
        real_text, grafted = graft(stand_text, (source / real["file"]).read_text(errors="replace"), _package_text(root))
        target.write_text(real_text)
        try:
            model = mujoco.MjModel.from_xml_path(str(env / "scene.xml"))
            keep_integrator(model, (env / "scene.xml").read_text(errors="replace"), real_text)
        except ValueError as error:
            return base, {**told, "why": f"the scene does not compile with the real model: {str(error).splitlines()[0][:200]}"}
    if (model.nq, model.nv, model.nu) != (base.nq, base.nv, base.nu):
        return base, {**told, "why": f"the real model gives nq, nv, nu {model.nq}, {model.nv}, {model.nu} and the package is written for "
                                     f"{base.nq}, {base.nv}, {base.nu}"}
    used = [("actuator", name) for name in list(robot["actuators"]) + list(robot["controller"].get("gripper", []))]
    used += [("site", robot["end_effector"])] if "end_effector" in robot else []
    # A joint or body counts when the package names it (its JSON files under env/ and hidden/): a stand-in's own link
    # names are not the real model's, and nothing reads them (14 Dec 2026: 59 Panda swaps refused on such names).
    text = _package_text(root)
    named = lambda name: re.search(rf"(?<![\w.-]){re.escape(name)}(?![\w.-])", text) is not None  # noqa: E731
    used += [(kind, name) for kind, count in (("joint", base.njnt), ("body", base.nbody)) for index in range(count)
             if (name := mujoco.mj_id2name(base, getattr(mujoco.mjtObj, "mjOBJ_" + kind.upper()), index)) and named(name)]
    lost = sorted({f"{kind} {name}" for kind, name in used
                   if name and mujoco.mj_name2id(model, getattr(mujoco.mjtObj, "mjOBJ_" + kind.upper()), name) < 0})
    if lost:
        return base, {**told, "why": f"the real model lacks {', '.join(lost[:4])}" + (f" and {len(lost) - 4} more" if len(lost) > 4 else "")}
    servos = keep_servos(base, model, list(robot["actuators"])) if robot["controller"]["type"] == "joint_position" else []
    return model, {"ran": "real", "model": real["model"], "stands_for": stand.get("real_model"),
                   **({"grafted": grafted} if grafted else {}), **({"servos": servos} if servos else {}),
                   **{key: real[key] for key in ("repository", "commit", "licence") if key in real}}


def keep_servos(base: mujoco.MjModel, model: mujoco.MjModel, names: list[str]) -> list[str]:
    """Where the package's action is a joint position and the real robot's file has a bare motor of the same name (the H1
    of MuJoCo Menagerie), the motor gets the stand-in's position servo, held to the motor's own torque limit. Otherwise an
    angle would be read as a torque. Returns the names it changed."""
    changed = []
    for name in names:
        old, new = (mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_ACTUATOR, name) for m in (base, model))
        if base.actuator_biasprm[old, 1] == 0 or model.actuator_biasprm[new, 1] != 0:
            continue
        if model.actuator_ctrllimited[new]:
            model.actuator_forcerange[new], model.actuator_forcelimited[new] = model.actuator_ctrlrange[new] * model.actuator_gainprm[new, 0], 1
        for field in ("gaintype", "biastype", "gainprm", "biasprm", "ctrlrange", "ctrllimited"):
            getattr(model, f"actuator_{field}")[new] = getattr(base, f"actuator_{field}")[old]
        changed.append(name)
    return changed


class Core:
    """One package loaded into MuJoCo. ``hidden`` False loads only ``env/`` (no predicate, no episode list)."""

    def __init__(self, package: str | Path, *, obs_mode: str = "policy", hidden: bool = True) -> None:
        self.root = Path(package)
        self._sets: dict[str, np.ndarray] = {}
        read = lambda name: json.loads((self.root / name).read_text())  # noqa: E731
        self.env, self.robot = read("env/env.json"), read("env/robot.json")
        self.reset_doc, self.observe, self.task = read("env/reset.json"), read("env/observe.json"), read("env/task.json")
        self.controller = self.robot["controller"]
        self.mode = self.controller["type"]
        if self.mode not in DIRECT + TASK + PLACE:
            raise Unsupported(f"controller {self.mode} is not built: this runtime drives {', '.join(DIRECT + TASK + PLACE)}")
        if self.observe.get("stack", 1) != 1 or "pad_to" in self.observe:
            raise Unsupported("observe.json stack and pad_to are not built")
        if obs_mode not in ("policy", "state"):
            raise Unsupported("obs_mode is policy or state")
        self.model, self.robot_model = scene_model(self.root, self.robot)
        self.model.opt.timestep = 1.0 / self.env["sim_hz"]
        for name, by in self.robot.get("actuator_scale", {}).items():       # a stronger servo at the same positions
            index = self._id("actuator", name)
            self.model.actuator_gainprm[index, :3] *= float(by)
            self.model.actuator_biasprm[index, :3] *= float(by)
        self.data = mujoco.MjData(self.model)
        self.frame_skip = self.env["sim_hz"] // self.env["control_hz"]
        self.horizon = self.env["horizon"]
        self.actuators = [self._id("actuator", name) for name in self.robot["actuators"]]
        self.low = np.array(self.robot["action"]["low"], dtype=float)
        self.high = np.array(self.robot["action"]["high"], dtype=float)
        self.grip = [self._id("actuator", name) for name in self.controller.get("gripper", [])]
        if self.mode == "mocap_weld":
            self.grip = self.actuators
        if self.mode in TASK and "end_effector" not in self.robot:
            raise Unsupported(f"controller {self.mode} moves robot.end_effector, which env/robot.json does not name")
        self.hand = self._id("site", self.robot["end_effector"]) if "end_effector" in self.robot else -1
        self.target = np.zeros(3)
        self.targets = list(self.controller.get("targets", [])) if self.mode in PLACE else []
        size = len(self.actuators) if self.mode in DIRECT else (
            sum(TARGET_WIDTH.get(target.partition("/")[2], 1) for target in self.targets) if self.mode in PLACE else 3 + len(self.grip))
        if len(self.low) != size:
            raise Unsupported(f"the action has {len(self.low)} numbers and controller {self.mode} takes {size}")
        if self.mode == "mocap_weld":
            body = self._id("body", str(self.controller.get("mocap")))
            self.mocap = int(self.model.body_mocapid[body])
            if self.mocap < 0:
                raise Unsupported(f"controller.mocap {self.controller.get('mocap')!r} is not a mocap body of the scene")
        elif self.mode in TASK:
            self.arm_dofs, self.arm_qpos, self.gear = arm_of(self.model, self.actuators, self.mode)
        self.keys = [key for key in self.observe["keys"] if obs_mode == "state" or not key.get("privileged", False)]
        self.success_doc, self.eval, self.frozen = None, {}, None
        if hidden:
            self.success_doc, self.eval = read("hidden/success.json"), read("hidden/eval.json")
            frozen = self.root / "hidden/episodes.npz"
            if frozen.is_file():
                with np.load(frozen) as columns:
                    self.frozen = {name: np.array(columns[name]) for name in columns.files}
            elif frozen.with_suffix(".json").is_file():      # the same columns as lists: a package with no binary file
                self.frozen = {name: np.array(rows, dtype=float)
                               for name, rows in read("hidden/episodes.json").items()}
        self._rest = {"body_pos": self.model.body_pos.copy(), "body_quat": self.model.body_quat.copy(),
                      "site_pos": self.model.site_pos.copy()}
        self._held: dict[int, int] = {}
        self.steps = 0
        self.tracks = []
        for track in self.reset_doc.get("tracks", []):      # logged or scripted actors: mocap bodies replayed by time
            mocap = int(self.model.body_mocapid[self._body(track["body"])])
            if mocap < 0:
                raise Unsupported(f"track {track['body']!r} is not a mocap body of the scene")
            self.tracks.append((mocap, float(track["hz"]), np.asarray(track["points"], dtype=float)))
        for key in self.keys:      # a wrong dim is a package fault the lint cannot see: it needs the model
            if len(self._key(key)) != key["dim"]:
                raise Unsupported(f"observation {key['name']} reads {len(self._key(key))} numbers, not dim {key['dim']}")

    # --- names -------------------------------------------------------------------------------------------------

    def _id(self, kind: str, name: str) -> int:
        if isinstance(name, str) and name.startswith(kind + ":"):   # "site:goal" names the site goal
            name = name[len(kind) + 1:]
        found = mujoco.mj_name2id(self.model, _OBJ[kind], name)
        if found < 0:
            raise Unsupported(f"the scene holds no {kind} {name!r}")
        return found

    def _free(self, body: int) -> int | None:
        """The qpos address of ``body``'s free joint, or None when it has none."""
        if self.model.body_jntnum[body] == 1:
            joint = self.model.body_jntadr[body]
            if self.model.jnt_type[joint] == mujoco.mjtJoint.mjJNT_FREE:
                return int(self.model.jnt_qposadr[joint])
        return None

    def _members(self, prefix: str) -> np.ndarray:
        """The bodies of a set: ``<prefix>_0``, ``<prefix>_1``, ... (a flexcomp's vertices, a rope's links, particles)."""
        if prefix not in self._sets:
            pattern = re.compile(re.escape(prefix) + r"_\d+")
            found = [i for i in range(self.model.nbody) if pattern.fullmatch(mujoco.mj_id2name(self.model, _OBJ["body"], i) or "")]
            if not found:
                raise Unsupported(f"the scene holds no body of the set {prefix!r} ({prefix}_0, {prefix}_1, ...)")
            self._sets[prefix] = np.array(found)
        return self._sets[prefix]

    def _pos(self, ref: str) -> np.ndarray:
        kind, _, name = ref.partition(":")
        if kind == "set":
            return self.data.xpos[self._members(name)].mean(axis=0)
        return (self.data.xpos if kind == "body" else self.data.site_xpos)[self._id(kind, name)]

    # --- reset -------------------------------------------------------------------------------------------------

    def _set(self, target: str, value: Any) -> None:
        if target in ("qpos", "qvel"):       # the whole vector: positions are offsets from the start (the model's default and ``fixed``)
            if target == "qpos":
                self.data.qpos[:] += np.asarray(value, dtype=float)
            else:
                self.data.qvel[:] = np.asarray(value, dtype=float)
            return
        head, _, field = target.partition("/")
        kind, _, name = head.partition(":")
        value = np.atleast_1d(np.asarray(value, dtype=float))
        index = self._id(kind, name)
        if kind == "joint":
            if field == "qvel":
                self.data.qvel[self.model.jnt_dofadr[index]] = value[0]
            else:
                self.data.qpos[self.model.jnt_qposadr[index]] = value[0]
            return
        if kind == "site":
            self.model.site_pos[index, :len(value)] = value
            return
        at = self._free(index)
        pos = self.data.qpos[at:at + 3] if at is not None else self.model.body_pos[index]
        quat = self.data.qpos[at + 3:at + 7] if at is not None else self.model.body_quat[index]
        if field == "pos":
            pos[:] = value
        elif field == "pos.xy":
            pos[:2] = value
        elif field == "pos.z":
            pos[2] = value[0]
        elif field == "quat":
            quat[:] = value / np.linalg.norm(value)
        else:
            quat[:] = _yaw_quat(float(value[0]))

    def _draw(self, rng: np.random.Generator) -> dict[str, np.ndarray]:
        """One draw of every variable: the values by target, in the file's order."""
        drawn: dict[str, np.ndarray] = {}
        for variable in self.reset_doc.get("variables", []):
            size = {"qpos": self.model.nq, "qvel": self.model.nv}.get(variable["target"])
            wide = lambda v: np.broadcast_to(np.asarray(v, dtype=float), (size,)) if size else v  # noqa: E731
            if "uniform" in variable:
                value = rng.uniform(wide(variable["uniform"]["lo"]), wide(variable["uniform"]["hi"]))
            elif "normal" in variable:
                value = rng.normal(wide(variable["normal"]["mean"]), wide(variable["normal"]["sd"]))
            else:
                value = np.atleast_1d(np.asarray(variable["choice"][int(rng.integers(len(variable["choice"])))], dtype=float))
            value = np.atleast_1d(np.asarray(value, dtype=float))
            if "noise" in variable:      # a choice of cells, then a place within the cell
                value = value + rng.uniform(-variable["noise"], variable["noise"], value.shape)
            if "on" in variable:
                surface = self._rest["site_pos"][self._id("site", variable["on"])]
                value = value + surface[:len(value)]
            drawn[variable["target"]] = value
            if "yaw" in variable:
                drawn[variable["target"].partition("/")[0] + "/yaw"] = np.array([rng.uniform(*variable["yaw"])])
        return drawn

    def _start(self) -> None:
        mujoco.mj_resetData(self.model, self.data)
        self.model.body_pos[:], self.model.body_quat[:] = self._rest["body_pos"], self._rest["body_quat"]
        self.model.site_pos[:] = self._rest["site_pos"]
        self._held, self.steps = {}, 0
        for target, value in self.reset_doc.get("fixed", {}).items():
            self._set(target, value)
        self._replay()

    def _replay(self) -> None:
        """Each track's actor at this moment: ``[x, y, yaw]`` points ``hz`` apart, joined by straight lines, held at the last."""
        for mocap, hz, points in self.tracks:
            at = min(self.data.time * hz, len(points) - 1.0)
            low = int(at)
            high = min(low + 1, len(points) - 1)
            x, y, yaw = points[low] + (at - low) * (points[high] - points[low])
            self.data.mocap_pos[mocap, :2] = (x, y)
            self.data.mocap_quat[mocap] = _yaw_quat(float(yaw))

    def _hold(self) -> None:
        """A joint-position action's servos start at the pose the reset gave, not at zero: the arm does not drop or leap
        while the scene settles, nor in the first step before the policy acts."""
        if self.mode != "joint_position":
            return
        for index in self.actuators:
            gain, (at, slope) = self.model.actuator_gainprm[index, 0], self.model.actuator_biasprm[index, :2]
            if slope != 0 and gain != 0:
                ctrl = -(at + slope * self.data.actuator_length[index]) / gain
                self.data.ctrl[index] = np.clip(ctrl, *self.model.actuator_ctrlrange[index]) if self.model.actuator_ctrllimited[index] else ctrl

    def reset(self, seed: int | None = None, episode: int | None = None) -> dict[str, np.ndarray]:
        """A new episode: row ``episode`` of the frozen list, or a draw of ``reset.json`` from ``seed``."""
        if episode is not None:
            if self.frozen is None:
                raise Unsupported("the package holds no hidden/episodes.npz")
            self._start()
            row = self.frozen["states"][episode]
            self.data.qpos[:], self.data.qvel[:] = row[:self.model.nq], row[self.model.nq:]
            for name, column in self.frozen.items():
                if name != "states":
                    self._set(name, column[episode])
            self._replay()
            mujoco.mj_forward(self.model, self.data)
            self._hold()
            self._anchor()
            return self.obs()
        rng = np.random.default_rng(seed)
        for _ in range(RESET_TRIES):
            self._start()
            self.drawn = self._draw(rng)
            for target, value in self.drawn.items():
                self._set(target, value)
            mujoco.mj_forward(self.model, self.data)
            if not any(self._atom(atom) for atom in self.reset_doc.get("reject", [])):
                break
        else:
            raise Unsupported(f"no draw of reset.json passed its reject atoms in {RESET_TRIES} tries")
        self._hold()
        self._anchor()
        for _ in range(self.reset_doc.get("settle_steps", 0)):
            if self.mode == "osc_pose":
                self._osc()                      # the arm holds its pose while the scene settles
            self._replay()
            mujoco.mj_step(self.model, self.data)
        self.data.time = 0.0
        self._replay()
        mujoco.mj_forward(self.model, self.data)
        return self.obs()

    def state(self) -> dict[str, np.ndarray]:
        """What one row of the frozen list holds: ``states`` and each model edit the last reset made."""
        row = {"states": np.concatenate([self.data.qpos, self.data.qvel])}
        for target, value in getattr(self, "drawn", {}).items():
            head, _, field = target.partition("/")
            kind, _, name = head.partition(":")
            if kind == "site" or (kind == "body" and self._free(self._id("body", name)) is None):
                row[target] = value
        return row

    def poses(self) -> dict[str, Any]:
        """Where everything named stands now, in the world frame, each ``[x, y, z, qw, qx, qy, qz]``: every named
        body and site, and ``robot_base``, the body under the world that carries the robot's first actuator."""
        def named(kind: str, count: int, pos: np.ndarray, quat: Any) -> dict[str, list[float]]:
            names = ((i, mujoco.mj_id2name(self.model, _OBJ[kind], i)) for i in range(count))
            return {name: [float(v) for v in (*pos[i], *quat(i))] for i, name in names if name}

        def site_quat(i: int) -> np.ndarray:
            quat = np.zeros(4)
            mujoco.mju_mat2Quat(quat, self.data.site_xmat[i])
            return quat

        bodies = named("body", self.model.nbody, self.data.xpos, lambda i: self.data.xquat[i])
        bodies.pop("world", None)
        base = None
        if self.actuators and self.model.actuator_trntype[self.actuators[0]] == mujoco.mjtTrn.mjTRN_JOINT:
            root = int(self.model.body_rootid[self.model.jnt_bodyid[self.model.actuator_trnid[self.actuators[0], 0]]])
            name = mujoco.mj_id2name(self.model, _OBJ["body"], root)
            base = {"body": name, "pose": bodies[name]} if name in bodies else None
        return {"bodies": bodies, "sites": named("site", self.model.nsite, self.data.site_xpos, site_quat),
                "robot_base": base}

    # --- observe -----------------------------------------------------------------------------------------------

    def _span(self, index: int, field: str) -> tuple[int, int]:
        """Where a joint's ``qpos`` or ``qvel`` starts and how many numbers it holds."""
        wide = {0: (7, 6), 1: (4, 3)}.get(int(self.model.jnt_type[index]), (1, 1))
        return (int(self.model.jnt_qposadr[index]), wide[0]) if field == "qpos" else (int(self.model.jnt_dofadr[index]), wide[1])

    def _one(self, kind: str, index: int, field: str) -> np.ndarray:
        if kind == "joint" and field in ("qpos", "qvel"):
            at, size = self._span(index, field)
            return (self.data.qpos if field == "qpos" else self.data.qvel)[at:at + size].copy()
        if kind in ("body", "site") and field in ("pos", "pos.xy", "pos.z"):
            pos = (self.data.xpos if kind == "body" else self.data.site_xpos)[index]
            return {"pos": pos, "pos.xy": pos[:2], "pos.z": pos[2:3]}[field].copy()
        if kind == "body" and field == "quat":
            return self.data.xquat[index].copy()
        if kind == "body" and field == "up":
            return self.data.xmat[index].reshape(3, 3)[:, 2].copy()
        if kind == "body" and field in ("linvel", "angvel"):
            velocity = np.zeros(6)
            mujoco.mj_objectVelocity(self.model, self.data, mujoco.mjtObj.mjOBJ_BODY, index, velocity, 0)
            return velocity[3:] if field == "linvel" else velocity[:3]
        if kind == "site" and field == "quat":
            quat = np.zeros(4)
            mujoco.mju_mat2Quat(quat, self.data.site_xmat[index])
            return quat
        if kind == "sensor" and field == "value":
            at, size = int(self.model.sensor_adr[index]), int(self.model.sensor_dim[index])
            return self.data.sensordata[at:at + size].copy()
        if kind == "actuator" and field in ("ctrl", "force"):
            return (self.data.ctrl if field == "ctrl" else self.data.actuator_force)[index:index + 1].copy()
        raise Unsupported(f"the read {kind}:<name>/{field} is not one this runtime does")

    def _read(self, read: str) -> np.ndarray:
        """``qpos`` or ``qvel`` whole, or ``<kind>:<name>/<field>`` with fields joined by ``+``."""
        if read in ("qpos", "qvel"):
            return (self.data.qpos if read == "qpos" else self.data.qvel).copy()
        head, _, fields = str(read).partition("/")
        kind, _, name = head.partition(":")
        if kind == "set" and name and fields:
            points = self.data.xpos[self._members(name)]
            parts = {"pos": lambda: points.mean(axis=0), "points": points.ravel, "spread": lambda: points.max(axis=0) - points.min(axis=0)}
            if not set(fields.split("+")) <= set(parts):
                raise Unsupported(f"the read {read!r}: a set reads pos, points or spread")
            return np.concatenate([parts[field]() for field in fields.split("+")])
        if kind not in _OBJ or not name or not fields:
            raise Unsupported(f"the read {read!r} is not qpos, qvel or <kind>:<name>/<field>")
        index = self._id(kind, name)
        return np.concatenate([self._one(kind, index, field) for field in fields.split("+")])

    def _lidar(self, spec: Mapping[str, Any]) -> np.ndarray:
        """A range sensor without rays: ``bins`` sectors around the body's heading, each holding
        ``max(0, 1 - distance / max)`` of the nearest listed thing in it (planar distance)."""
        body, bins, reach = self._body(spec["from"]), int(spec["bins"]), float(spec["max"])
        origin, frame = self.data.xpos[body], self.data.xmat[body].reshape(3, 3)
        out = np.zeros(bins)
        for ref in spec["to"]:
            local = frame.T @ (self._pos(ref) - origin)
            sector = int((np.arctan2(local[1], local[0]) % (2 * np.pi)) / (2 * np.pi) * bins) % bins
            out[sector] = max(out[sector], 1.0 - float(np.linalg.norm(local[:2])) / reach)
        return out

    def _key(self, key: Mapping[str, Any]) -> np.ndarray:
        """One observation key: its read, then ``minus``, ``slice``, ``apply`` and ``clip`` in that order."""
        default = None
        if "lidar" in key:
            value = self._lidar(key["lidar"])
        elif "joints" in key:
            spans = [self._span(self._id("joint", name), key["read"]) for name in key["joints"]]
            source = self.data.qpos if key["read"] == "qpos" else self.data.qvel
            value = np.concatenate([source[at:at + size] for at, size in spans])
            default = np.concatenate([self.model.qpos0[at:at + size] for at, size in spans]) if key["read"] == "qpos" else 0.0
        else:
            value = self._read(key["read"])
            default = self.model.qpos0 if key["read"] == "qpos" else None
        if "minus" in key:
            if key["minus"] == "default" and default is None:
                raise Unsupported(f"observation {key['name']}: minus default is for qpos reads")
            value = value - (default if key["minus"] == "default" else self._read(key["minus"]))
        if "slice" in key:
            value = value[key["slice"][0]:key["slice"][1]]
        if "apply" in key:
            value = {"cos": np.cos(value), "sin": np.sin(value), "cos_sin": np.concatenate([np.cos(value), np.sin(value)])}[key["apply"]]
        if "clip" in key:
            value = np.clip(value, key["clip"][0], key["clip"][1])
        return np.asarray(value, dtype=float)

    def obs(self) -> dict[str, np.ndarray]:
        return {key["name"]: self._key(key) for key in self.keys}

    # --- the predicate -----------------------------------------------------------------------------------------

    def _value(self, atom: Mapping[str, Any]) -> float:
        """The number a value atom compares, or a reward or cost term scores."""
        kind = atom["atom"]
        if kind in ("distance", "distance_xy", "offset"):
            gap = self._pos(atom["a"]) - self._pos(atom["b"])
            if kind == "offset":
                return float(gap["xyz".index(atom["axis"])])
            return float(np.linalg.norm(gap if kind == "distance" else gap[:2]))
        if kind == "height":
            return float(self._pos(atom["a"])[2])
        if kind in ("joint", "cos", "sin", "joint_velocity"):
            joint = self._id("joint", atom["joint"])
            if kind == "joint_velocity":
                return float(self.data.qvel[self.model.jnt_dofadr[joint]])
            angle = float(self.data.qpos[self.model.jnt_qposadr[joint]])
            return angle if kind == "joint" else float(np.cos(angle) if kind == "cos" else np.sin(angle))
        if kind in ("velocity", "speed", "spin", "up"):
            body = self._body(atom["a"])
            if kind == "up":
                return float(self.data.xmat[body].reshape(3, 3)[2, 2])
            moving = self._one("body", body, "angvel" if kind == "spin" else "linvel")
            if atom.get("frame") == "own":                                     # along the body's own axes, not the world's
                moving = self.data.xmat[body].reshape(3, 3).T @ moving
            return float(moving["xyz".index(atom["axis"])]) if kind == "velocity" else float(np.linalg.norm(moving))
        if kind == "spread":
            points = self.data.xpos[self._members(atom["a"].partition(":")[2])]
            extent = points.max(axis=0) - points.min(axis=0)
            return float(extent["xyz".index(atom["axis"])] if "axis" in atom else extent.max())
        if kind == "share_in":
            site = self._id("site", atom["region"])
            points = self.data.xpos[self._members(atom["a"].partition(":")[2])] - self.data.site_xpos[site]
            local = points @ self.data.site_xmat[site].reshape(3, 3)
            return float(np.mean(np.all(np.abs(local) <= self.model.site_size[site], axis=1)))
        if kind == "control":
            return float(np.mean(np.square(self.data.ctrl[self.actuators]))) if self.actuators else 0.0
        raise Unsupported(f"the atom {kind!r} has no value: {', '.join(VALUES)} do")

    def _body(self, ref: str) -> int:
        return self._id("body", ref.partition(":")[2])

    def _atom(self, atom: Mapping[str, Any]) -> bool:
        kind = atom["atom"]
        if kind in VALUES:               # a value compared by lt, gt, lo and hi, whichever the atom states
            value = self._value(atom)
            return bool(("lt" not in atom or value < atom["lt"]) and ("gt" not in atom or value > atom["gt"])
                        and ("lo" not in atom or value >= atom["lo"]) and ("hi" not in atom or value <= atom["hi"]))
        if kind in ("on", "in"):
            site = self._id("site", atom["region"])
            local = self.data.site_xmat[site].reshape(3, 3).T @ (self._pos(atom["a"]) - self.data.site_xpos[site])
            half = self.model.site_size[site]
            if kind == "in":
                return bool(np.all(np.abs(local) <= half))
            return bool(np.all(np.abs(local[:2]) <= half[:2]) and -ON_SINK <= local[2] <= half[2] + ON_REACH)
        if kind == "contact":
            a, b = self._body(atom["a"]), self._body(atom["b"])
            for contact in self.data.contact[:self.data.ncon]:
                pair = {int(self.model.geom_bodyid[contact.geom1]), int(self.model.geom_bodyid[contact.geom2])}
                if pair == {a, b} and contact.dist <= 0:
                    return True
            return False
        if kind == "upright":
            return bool(self.data.xmat[self._body(atom["a"])].reshape(3, 3)[2, 2] >= UPRIGHT_COS)
        velocity = np.zeros(6)
        mujoco.mj_objectVelocity(self.model, self.data, mujoco.mjtObj.mjOBJ_BODY, self._body(atom["a"]), velocity, 0)
        return bool(np.all(np.abs(velocity) < STATIC_SPEED))

    def _node(self, node: Mapping[str, Any], advance: bool) -> bool:
        if "and" in node:
            return all([self._node(part, advance) for part in node["and"]])     # a list: every held node counts
        if "or" in node:
            return any([self._node(part, advance) for part in node["or"]])
        if "not" in node:
            return not self._node(node["not"], advance)
        if "held" in node:
            inner = self._node(node["held"]["of"], advance)
            count = self._held.get(id(node), 0)
            if advance:
                count = count + 1 if inner else 0
                self._held[id(node)] = count
            return count >= node["held"]["steps"]
        return self._atom(node)

    def success(self, advance: bool = False) -> bool:
        """Whether the predicate holds now; ``advance`` counts this control step toward every ``held`` node."""
        if self.success_doc is None or "success" not in self.success_doc:
            return False
        return self._node(self.success_doc["success"], advance)

    def _bands(self, terms: Any) -> list[tuple[float, float]]:
        """Each term's weight and its tolerance score in [0, 1]; an absent or null bound is open."""
        out = []
        for term in terms:
            band = term["tolerance"]
            lo = -np.inf if band.get("lo") is None else band["lo"]
            hi = np.inf if band.get("hi") is None else band["hi"]
            out.append((float(term.get("weight", 1)), tolerance(self._value(term), lo, hi, band.get("margin", 0))))
        return out

    def cost(self) -> float | None:
        """The cost terms' weighted sum of how far each value is outside its safe band, or None with no cost."""
        terms = (self.success_doc or {}).get("cost")
        if not terms:
            return None
        return float(sum(weight * (1.0 - score) for weight, score in self._bands(terms)))

    def reward(self) -> float | None:
        """The reward terms' weighted mean in [0, 1], or None when the package scores by a predicate."""
        terms = (self.success_doc or {}).get("reward")
        if not terms:
            return None
        return self.score(terms)

    # --- step --------------------------------------------------------------------------------------------------

    def _anchor(self) -> None:
        """The task-space target starts at the end effector; a mocap body keeps its own offset from it."""
        if self.hand < 0:
            return
        self.target = self.data.site_xpos[self.hand].copy()
        self.offset = self.data.mocap_pos[self.mocap] - self.target if self.mode == "mocap_weld" else np.zeros(3)

    def _osc(self) -> None:
        """The arm's motor torques toward the target for this simulation step."""
        mujoco.mj_forward(self.model, self.data)
        kp = float(self.controller.get("kp", OSC_KP))
        kd = float(self.controller.get("kd", 2.0 * np.sqrt(kp)))
        self.data.ctrl[self.actuators] = osc_torques(self.model, self.data, self.hand, self.arm_dofs, self.target,
                                                     kp, kd) / self.gear

    def _command(self, action: np.ndarray) -> None:
        """Writes the action to the model for this control step."""
        if self.mode in PLACE:
            if self.steps == 0:      # one placement before the world runs; later actions are ignored
                at = 0
                for target in self.targets:
                    width = TARGET_WIDTH.get(target.partition("/")[2], 1)
                    self._set(target, action[at:at + width])
                    at += width
                mujoco.mj_forward(self.model, self.data)
            return
        if self.mode in DIRECT:
            self.data.ctrl[self.actuators] = action
            return
        here = self.data.site_xpos[self.hand]
        self.target = lead_target(self.target + self.task_scale * action[:3], here)
        self.data.ctrl[self.grip] = action[3:]
        if self.mode == "mocap_weld":
            self.data.mocap_pos[self.mocap] = self.target + self.offset
        elif self.mode == "ik_pose":
            self.data.ctrl[self.actuators] = ik_joint_targets(
                self.model, self.data, self.hand, self.arm_dofs, self.arm_qpos, self.target,
                float(self.controller.get("damping", IK_DAMPING)))

    # --- for a planner: put the world back, step it without its observations --------------------------------------

    @property
    def control_s(self) -> float:
        return 1.0 / float(self.env["control_hz"])

    @property
    def task_scale(self) -> float:
        """Metres the end effector's target moves for an action of 1, in the task-space controllers."""
        return float(self.controller.get("scale", TASK_SCALE))

    def snapshot(self) -> tuple[Any, ...]:
        """All that ``step`` changes, so that ``restore`` puts the world back to this moment to the bit."""
        kind = mujoco.mjtState.mjSTATE_INTEGRATION
        state = np.empty(mujoco.mj_stateSize(self.model, kind))
        mujoco.mj_getState(self.model, self.data, state, kind)
        return state, self.target.copy(), self.steps, dict(self._held)

    def restore(self, held: tuple[Any, ...], settle: bool = False) -> None:
        """Back to ``snapshot``; ``settle`` also brings positions of bodies and sites up to date."""
        mujoco.mj_setState(self.model, self.data, held[0], mujoco.mjtState.mjSTATE_INTEGRATION)
        self.target, self.steps, self._held = held[1].copy(), held[2], dict(held[3])
        if settle or self.mode not in DIRECT:
            mujoco.mj_forward(self.model, self.data)

    def advance(self, action: Any) -> tuple[float, bool]:
        """One control step: its reward and whether the episode ended by itself, without the observations."""
        reward, terminated, _ = self._advance(action)
        return reward, terminated

    def score(self, terms: Any) -> float:
        """Reward terms given by a caller, on the present state: their weighted mean in [0, 1]."""
        pairs = self._bands(terms)
        return float(sum(weight * score for weight, score in pairs) / sum(weight for weight, _ in pairs))

    def step(self, action: Any) -> tuple[dict[str, np.ndarray], float, bool, bool, dict[str, Any]]:
        reward, terminated, info = self._advance(action)
        return self.obs(), reward, terminated, self.steps >= self.horizon, info

    def _advance(self, action: Any) -> tuple[float, bool, dict[str, Any]]:
        action = np.clip(np.asarray(action, dtype=float).reshape(len(self.low)), self.low, self.high)
        self._command(action)
        bad = self.data.warning[mujoco.mjtWarning.mjWARN_BADQACC]
        bad.number = 0
        for _ in range(self.frame_skip):
            if self.mode == "osc_pose":
                self._osc()
            self._replay()
            mujoco.mj_step(self.model, self.data)
        self.steps += 1
        diverged = bad.number > 0 or not (np.all(np.isfinite(self.data.qpos)) and np.all(np.isfinite(self.data.qvel)))
        done = False if diverged else self.success(advance=True)
        shaped = None if diverged else self.reward()
        reward = float(done) if shaped is None else shaped
        ended = not diverged and "terminate" in (self.success_doc or {}) and self._node(self.success_doc["terminate"], False)
        terminated = diverged or ended or (done and bool(self.eval.get("end_on_success", False)))
        info = {"success": done, "diverged": diverged}
        if not diverged and self.cost() is not None:
            info["cost"] = self.cost()
        return reward, terminated, info


def episodes(package: str | Path, count: int, seed: int) -> dict[str, np.ndarray]:
    """The frozen episode list: ``count`` resets drawn once from ``seed`` (episode ``k`` from the ``k``-th child of
    the seed), as the columns of ``hidden/episodes.npz``."""
    core = Core(package, hidden=False)
    rows = []
    for child in np.random.SeedSequence(seed).spawn(count):
        core.reset(seed=child)
        rows.append(core.state())
    return {name: np.stack([row[name] for row in rows]) for name in rows[0]}


def _gym():
    import gymnasium  # noqa: PLC0415 - only the Gymnasium face needs it

    return gymnasium


def package_env(package: str | Path, *, obs_mode: str = "policy", episodes: bool = False):
    """The package as a ``gymnasium.Env``. ``reset(options={"episode": k})`` takes row ``k`` of the frozen list;
    ``episodes`` True takes the rows in order, one a reset."""
    gymnasium = _gym()

    class PackageEnv(gymnasium.Env):
        metadata = {"render_modes": []}

        def __init__(self) -> None:
            self.core = Core(package, obs_mode=obs_mode)
            self.action_space = gymnasium.spaces.Box(self.core.low, self.core.high, dtype=np.float64)
            self.observation_space = gymnasium.spaces.Dict({
                key["name"]: gymnasium.spaces.Box(-np.inf, np.inf, (key["dim"],), dtype=np.float64) for key in self.core.keys})
            self._next = 0

        def reset(self, *, seed=None, options=None):
            super().reset(seed=seed)
            episode = (options or {}).get("episode")
            if episode is None and episodes:
                episode, self._next = self._next, (self._next + 1) % len(self.core.frozen["states"])
            if episode is None and seed is None:
                seed = int(self.np_random.integers(2 ** 31))
            obs = self.core.reset(seed=seed, episode=episode)
            return obs, {"success": self.core.success(), "instruction": self.core.task["instructions"][0]}

        def step(self, action):
            return self.core.step(action)

    return PackageEnv()


def register(package: str | Path, **kwargs: Any) -> str:
    """Registers the package with Gymnasium as ``rb/<id>-v0`` (truncated at its horizon) and answers the id."""
    gymnasium = _gym()
    name = f"rb/{json.loads((Path(package) / 'env/env.json').read_text())['id']}-v0"
    gymnasium.register(id=name, entry_point=lambda **given: package_env(package, **given), kwargs=kwargs,
                       max_episode_steps=None)
    return name
