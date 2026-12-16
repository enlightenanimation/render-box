"""Isaac Lab task: a package whose robot is driven joint by joint becomes one manager-based environment
configuration, ``<name>_env_cfg.py`` beside ``<name>.xml``. Isaac Lab loads USD, so the module converts the scene
with Isaac Lab's own MJCF converter when it is imported. Its managers address joints and bodies of one articulation:
a site, a reset that moves a body, a rejection and a task-space controller are refused by name.

Every Isaac Lab name the module writes was read in Isaac Lab's own source (main branch, 14 Dec 2026): the action
classes and their ``scale`` and ``use_default_offset``, ``mdp.joint_pos``, ``mdp.joint_vel``, ``mdp.time_out``,
``mdp.reset_joints_by_offset``, ``MjcfConverterCfg.fix_base``, the ground plane as a spawner inside ``AssetBaseCfg``,
and the articulation's ``joint_pos`` and ``body_pos_w``, which Isaac Lab 3 wraps (``.torch``) and 2 returns as tensors."""
from __future__ import annotations

import xml.etree.ElementTree as ElementTree
from collections.abc import Mapping
from typing import Any

from ..protocol import RenderRefusal
from . import class_name, doc, draw_of, dump, joint_reads, module_name, name_of, named_refusals
from .mjx import split

ACTIONS = {"joint_position": "JointPositionActionCfg", "joint_velocity": "JointVelocityActionCfg", "torque": "JointEffortActionCfg"}


def _joints(scene: bytes, actuators: list[str], base: Any) -> tuple[list[str], list[float], bool]:
    """The joint each actuator drives, each actuator's gear, and whether the base body floats."""
    try:
        root = ElementTree.fromstring(scene)
    except ElementTree.ParseError as error:
        raise RenderRefusal("EXPORT_PACKAGE_INCOMPLETE", f"env/scene.xml is not XML: {error}") from None
    by_name = {node.get("name"): node.get("joint") for node in root.iterfind("actuator/*")}
    missing = [name for name in actuators if not by_name.get(name)]
    if missing:
        raise RenderRefusal("ISAAC_LAB_ACTUATOR", f"env/scene.xml names no joint for the actuators {missing}: Isaac Lab actions address joints")
    joints = [str(by_name[name]) for name in actuators]
    twice = sorted({joint for joint in joints if joints.count(joint) > 1})
    if twice:
        raise RenderRefusal("ISAAC_LAB_ACTUATOR", f"two actuators drive the joint {twice[0]}: a joint action holds one entry a joint")
    gears = {node.get("name"): float((node.get("gear") or "1").split()[0]) for node in root.iterfind("actuator/*")}
    floats = any(body.get("name") == base and (body.find("freejoint") is not None or any(j.get("type") == "free" for j in body.findall("joint")))
                 for body in root.iter("body"))
    return joints, [gears[name] for name in actuators], floats


def _body(ref: Any) -> str:
    kind, name = name_of(ref)
    if kind != "body":
        raise RenderRefusal("ISAAC_LAB_SITE", f"{ref} is a {kind}: the converted articulation keeps bodies and joints only")
    return f"_t(robot.data.body_pos_w)[:, robot.find_bodies({name!r})[0][0]]"


def _value(atom: Mapping[str, Any]) -> str:
    if atom.get("atom") == "distance":
        return f"torch.linalg.norm({_body(atom['a'])} - {_body(atom['b'])}, dim=-1)"
    if atom.get("atom") == "height":
        return f"({_body(atom['a'])} - env.scene.env_origins)[:, 2]"
    if atom.get("atom") in ("joint", "cos", "sin"):
        read = f"_t(robot.data.joint_pos)[:, robot.find_joints({str(atom['joint'])!r})[0][0]]"
        return read if atom["atom"] == "joint" else f"torch.{atom['atom']}({read})"
    raise RenderRefusal("ISAAC_LAB_ATOM", f"the atom {atom.get('atom')!r} has no form here: distance, height, joint, cos and sin do")


def _node(node: Mapping[str, Any]) -> str:
    for word, sign in (("and", " & "), ("or", " | ")):
        if word in node:
            return "(" + sign.join(_node(part) for part in node[word]) + ")"
    if "not" in node:
        return f"~{_node(node['not'])}"
    if "held" in node:
        raise RenderRefusal("ISAAC_LAB_HELD", "a held predicate counts steps: write it as a termination with its own buffer")
    value = _value(node)
    tests = [f"({value} {sign} {float(node[key])!r})" for key, sign in (("lo", ">="), ("gt", ">"), ("above", ">"), ("hi", "<="), ("lt", "<"))
             if isinstance(node.get(key), (int, float)) and not isinstance(node.get(key), bool)]
    if not tests:
        raise RenderRefusal("EXPORT_PREDICATE_UNREADABLE", f"the atom {node.get('atom')!r} compares by lt, gt, lo or hi")
    return "(" + " & ".join(tests) + ")"


@named_refusals("Isaac Lab")
def export(files: Mapping[str, bytes]) -> dict[str, bytes]:
    """``{path: bytes}`` of ``<name>.xml``, ``<name>_env_cfg.py`` and ``<name>_env_cfg.notes.json``."""
    env, robot, reset = doc(files, "env/env.json"), doc(files, "env/robot.json"), doc(files, "env/reset.json")
    scored = doc(files, "hidden/success.json")
    if "env/scene.xml" not in files:
        raise RenderRefusal("EXPORT_PACKAGE_INCOMPLETE", "the package holds no env/scene.xml")
    controller = (robot.get("controller") or {}).get("type") if isinstance(robot.get("controller"), Mapping) else robot.get("controller")
    if controller not in ACTIONS:
        raise RenderRefusal("ISAAC_LAB_CONTROLLER", f"this task drives joints: the {controller} controller is Isaac Lab's own differential IK or OSC action, set by hand")
    actuators = robot.get("actuators")
    if not isinstance(actuators, list) or not actuators:
        raise RenderRefusal("EXPORT_PACKAGE_INCOMPLETE", "env/robot.json needs actuators by name")
    joints, gears, floats = _joints(files["env/scene.xml"], [str(name) for name in actuators], robot.get("base"))
    # the package's action is the actuator's own input: an absolute target, or a torque before the motor's gear
    scale = dict(zip(joints, gears)) if controller == "torque" else 1.0
    action = f"mdp.{ACTIONS[controller]}(asset_name=\"robot\", joint_names=JOINTS, scale={scale!r}" + ("" if controller == "torque" else ", use_default_offset=False") + ")"
    sim_hz, control_hz, horizon = env.get("sim_hz"), env.get("control_hz"), env.get("horizon")
    if not isinstance(sim_hz, int) or not isinstance(control_hz, int) or not isinstance(horizon, int) or control_hz <= 0 or sim_hz % control_hz:
        raise RenderRefusal("EXPORT_PACKAGE_INCOMPLETE", "env/env.json needs horizon and sim_hz as a whole multiple of control_hz")
    if reset.get("reject"):
        raise RenderRefusal("ISAAC_LAB_RESET", "a reset rejection has no event term here")
    events = []
    draws = [(target, "uniform", value, value) for target, value in (reset.get("fixed") or {}).items()]
    draws += [(variable.get("target"), *draw_of(variable)) for variable in reset.get("variables") or []]
    for index, (target, how, low, high) in enumerate(draws):
        kind, joint, fields = split(target)
        low, high = (bound[0] if isinstance(bound, list) and len(bound) == 1 else bound for bound in (low, high))
        if (kind, fields) != ("joint", ["qpos"]) or how != "uniform" or isinstance(low, list) or isinstance(high, list):
            raise RenderRefusal("ISAAC_LAB_RESET", f"the reset event draws one joint's position uniformly: it cannot set {target}")
        events.append(f"reset_{index} = EventTerm(func=mdp.reset_joints_by_offset, mode=\"reset\", params={{\"asset_cfg\": SceneEntityCfg(\"robot\", "
                      f"joint_names=[{joint!r}]), \"position_range\": ({float(low)!r}, {float(high)!r}), \"velocity_range\": (0.0, 0.0)}})")
    observed, hidden = [], []
    for key in doc(files, "env/observe.json").get("keys", []):
        if key.get("privileged"):
            hidden.append(str(key.get("name")))
            continue
        parsed = [split(read) for read in joint_reads(key)]
        kind, _, fields = parsed[0]
        read_joints = [name for _, name, _ in parsed]
        if any(k != "joint" or f != fields for k, _, f in parsed) or fields not in (["qpos"], ["qvel"]):
            raise RenderRefusal("ISAAC_LAB_OBSERVATION", f"the read {key.get('read')!r} has no observation term here: joint positions and velocities do")
        func = "joint_pos" if fields == ["qpos"] else "joint_vel"
        observed.append(f"{module_name(key.get('name'))} = ObsTerm(func=mdp.{func}, params={{\"asset_cfg\": SceneEntityCfg(\"robot\", joint_names={read_joints!r})}})")
    terms = scored.get("reward")
    if terms:
        if not isinstance(terms, list) or not all(isinstance(term, Mapping) and isinstance(term.get("tolerance"), Mapping) for term in terms):
            raise RenderRefusal("EXPORT_PREDICATE_UNREADABLE", "reward must be a list of terms, each an atom with a tolerance")
        total = sum(term.get("weight", 1) for term in terms)
        score = " + ".join(f"{term.get('weight', 1) / total!r} * tolerance({_value(term)}, {term['tolerance'].get('lo')!r}, "
                           f"{term['tolerance'].get('hi')!r}, {term['tolerance'].get('margin')!r})" for term in terms)
    elif isinstance(scored.get("success"), Mapping):
        score = "package_success(env).float()"
    else:
        raise RenderRefusal("EXPORT_PREDICATE_UNREADABLE", "hidden/success.json holds neither reward terms nor a success predicate")
    success = _node(scored["success"]) if isinstance(scored.get("success"), Mapping) else "torch.zeros(env.num_envs, dtype=torch.bool, device=env.device)"
    failed = _node(scored["terminate"]) if isinstance(scored.get("terminate"), Mapping) else None
    ends = ["time_out = DoneTerm(func=mdp.time_out, time_out=True)", "success = DoneTerm(func=package_success)"] + (["failed = DoneTerm(func=package_terminate)"] if failed else [])
    terminate = f"\n\ndef package_terminate(env):\n    robot = env.scene[\"robot\"]\n    return {failed}\n" if failed else ""
    name, cls = module_name(env.get("id")), class_name(env.get("id"))
    block = lambda rows: "\n".join("    " + row for row in rows) or "    pass"  # noqa: E731
    module = f'''"""Isaac Lab task {name}, written from the environment package {env.get("id")}."""
import os

import torch

import isaaclab.sim as sim_utils
from isaaclab.actuators import ImplicitActuatorCfg
from isaaclab.assets import ArticulationCfg, AssetBaseCfg
from isaaclab.envs import ManagerBasedRLEnvCfg, mdp
from isaaclab.managers import EventTermCfg as EventTerm
from isaaclab.managers import ObservationGroupCfg as ObsGroup
from isaaclab.managers import ObservationTermCfg as ObsTerm
from isaaclab.managers import RewardTermCfg as RewTerm
from isaaclab.managers import SceneEntityCfg
from isaaclab.managers import TerminationTermCfg as DoneTerm
from isaaclab.scene import InteractiveSceneCfg
from isaaclab.sim.converters import MjcfConverter, MjcfConverterCfg
from isaaclab.utils import configclass

USD_PATH = MjcfConverter(MjcfConverterCfg(asset_path=os.path.join(os.path.dirname(__file__), {name + ".xml"!r}), fix_base={not floats!r})).usd_path
JOINTS = {joints!r}


def _t(array):
    return getattr(array, "torch", array)   # Isaac Lab 3 wraps the state arrays; Isaac Lab 2 returns tensors


def tolerance(value, lo, hi, margin):
    below = torch.zeros_like(value) if lo is None else torch.clamp(lo - value, min=0.0)   # a null bound is open
    above = torch.zeros_like(value) if hi is None else torch.clamp(value - hi, min=0.0)
    gap = torch.maximum(below, above)
    return torch.clamp(1.0 - gap / margin, 0.0, 1.0) if margin > 0 else (gap == 0.0).float()


def package_success(env):
    robot = env.scene["robot"]
    return {success}


def package_reward(env):
    robot = env.scene["robot"]
    return {score}
{terminate}

@configclass
class {cls}SceneCfg(InteractiveSceneCfg):
    ground = AssetBaseCfg(prim_path="/World/ground", spawn=sim_utils.GroundPlaneCfg())
    robot = ArticulationCfg(prim_path="{{ENV_REGEX_NS}}/Robot", spawn=sim_utils.UsdFileCfg(usd_path=USD_PATH),
                            actuators={{"all": ImplicitActuatorCfg(joint_names_expr=JOINTS, stiffness=None, damping=None)}})


@configclass
class ActionsCfg:
    joints = {action}


@configclass
class ObservationsCfg:
    @configclass
    class PolicyCfg(ObsGroup):
{block(["    " + row for row in observed])}

    policy: PolicyCfg = PolicyCfg()


@configclass
class EventCfg:
{block(events)}


@configclass
class RewardsCfg:
    package = RewTerm(func=package_reward, weight=1.0)


@configclass
class TerminationsCfg:
{block(ends)}


@configclass
class {cls}EnvCfg(ManagerBasedRLEnvCfg):
    scene: {cls}SceneCfg = {cls}SceneCfg(num_envs=64, env_spacing=4.0)
    actions: ActionsCfg = ActionsCfg()
    observations: ObservationsCfg = ObservationsCfg()
    events: EventCfg = EventCfg()
    rewards: RewardsCfg = RewardsCfg()
    terminations: TerminationsCfg = TerminationsCfg()

    def __post_init__(self):
        self.sim.dt = {1 / sim_hz!r}
        self.decimation = {sim_hz // control_hz}
        self.sim.render_interval = self.decimation
        self.episode_length_s = {horizon / control_hz!r}
'''
    notes = {"module": f"{name}_env_cfg", "config": f"{cls}EnvCfg", "joints": joints, "privileged_keys_left_out": hidden,
             "not_expressed": ["the frozen episode list", "cameras", "settle steps", "reset positions are offsets from the converted default pose", "a cost",
                               "the scene's own actuator gains: the converted joints take Isaac Lab's implicit actuators"],
             "checked_against": "Isaac Lab's source, main branch, 14 Dec 2026: every isaaclab name and argument this module writes",
             "base": "floating" if floats else "fixed",
             "unverified": ["no Isaac Lab has imported this module", "the MJCF converter's joint and body names", "the converted scene carries the package's own floor as well as the ground plane"]}
    return {f"{name}.xml": files["env/scene.xml"], f"{name}_env_cfg.py": module.encode(), f"{name}_env_cfg.notes.json": dump(notes)}
