"""MJX environment: a package becomes one functional module, ``<name>_mjx.py`` beside ``<name>.xml``, with pure
``reset(rng)`` and ``step(data, action)`` that ``jax.vmap`` batches. The batch shares one model, so a reset that
moves a body or a site, a reset rejection and a ``held`` predicate (which keep state between steps) are refused by
name, and so is a task-space controller. The module resolves every name against the model when it is imported."""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from ..protocol import RenderRefusal
from . import doc, draw_of, dump, joint_reads, module_name, name_of, named_refusals, threshold

DIRECT = ("joint_position", "joint_velocity", "torque")
TABLES = {("joint", "qpos"): ("_QPOS", "data.qpos[_QPOS[{name!r}]]"), ("joint", "qvel"): ("_QVEL", "data.qvel[_QVEL[{name!r}]]"),
          ("body", "pos"): ("_BODY", "data.xpos[_BODY[{name!r}]]"), ("body", "quat"): ("_BODY", "data.xquat[_BODY[{name!r}]]"),
          ("site", "pos"): ("_SITE", "data.site_xpos[_SITE[{name!r}]]"), ("actuator", "ctrl"): ("_CTRL", "data.ctrl[_CTRL[{name!r}]]")}


def split(ref: Any) -> tuple[str, str, list[str]]:
    """``(kind, name, fields)`` of a read or a target such as ``body:cube/pos+quat``."""
    head, _, fields = str(ref).partition("/")
    kind, name = name_of(head)
    return kind, name, fields.split("+") if fields else []


def _number(value: Any, where: str) -> float:
    if isinstance(value, list) and len(value) == 1:  # the package form writes a bound as a list: one entry is one number
        value = value[0]
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise RenderRefusal("MJX_RESET", f"{where} must be one number: MJX resets write single joint positions")
    return float(value)


class _Names:
    """The names the module must resolve, by table."""

    def __init__(self) -> None:
        self.used: dict[str, list[str]] = {"_QPOS": [], "_QVEL": [], "_BODY": [], "_SITE": [], "_CTRL": []}

    def read(self, kind: str, name: str, field: str) -> str:
        try:
            table, form = TABLES[(kind, field)]
        except KeyError:
            raise RenderRefusal("MJX_READ", f"{kind}:{name}/{field} has no MJX form") from None
        if name not in self.used[table]:
            self.used[table].append(name)
        return form.format(name=name)

    def position(self, ref: Any) -> str:
        kind, name = name_of(ref)
        return self.read("site" if kind == "site" else "body", name, "pos")

    def value(self, atom: Mapping[str, Any]) -> str:
        if atom.get("atom") == "distance":
            return f"jp.linalg.norm({self.position(atom['a'])} - {self.position(atom['b'])})"
        if atom.get("atom") == "height":
            return f"{self.position(atom['a'])}[2]"
        if atom.get("atom") == "joint":
            return self.read("joint", str(atom["joint"]), "qpos")
        if atom.get("atom") in ("cos", "sin"):
            return f"jp.{atom['atom']}({self.read('joint', str(atom['joint']), 'qpos')})"
        raise RenderRefusal("MJX_ATOM", f"the atom {atom.get('atom')!r} has no MJX form here: distance, height, joint, cos and sin do")

    def node(self, node: Mapping[str, Any]) -> str:
        for word, form in (("and", "jp.all(jp.stack([{}]))"), ("or", "jp.any(jp.stack([{}]))")):
            if word in node:
                return form.format(", ".join(self.node(part) for part in node[word]))
        if "not" in node:
            return f"jp.logical_not({self.node(node['not'])})"
        if "held" in node:
            raise RenderRefusal("MJX_HELD", "a held predicate counts steps, and this module keeps no state between steps")
        kind = node.get("atom")
        if kind == "distance":
            return f"({self.value(node)} < {threshold(node)!r})"
        if kind in ("joint", "cos", "sin", "height"):
            tests = [f"({self.value(node)} {sign} {_number(node[key], 'an atom bound')!r})"
                     for key, sign in (("lo", ">="), ("gt", ">"), ("above", ">"), ("hi", "<="), ("lt", "<")) if key in node]
            if not tests:
                raise RenderRefusal("MJX_ATOM", f"the atom {kind!r} compares by lt, gt, lo or hi")
            return tests[0] if len(tests) == 1 else "jp.logical_and(" + ", ".join(tests[:2]) + ")"
        return self.value(node)


@named_refusals("MJX")
def export(files: Mapping[str, bytes]) -> dict[str, bytes]:
    """``{path: bytes}`` of ``<name>.xml``, ``<name>_mjx.py`` and ``<name>_mjx.notes.json``."""
    env, robot, reset = doc(files, "env/env.json"), doc(files, "env/robot.json"), doc(files, "env/reset.json")
    scored = doc(files, "hidden/success.json")
    if "env/scene.xml" not in files:
        raise RenderRefusal("EXPORT_PACKAGE_INCOMPLETE", "the package holds no env/scene.xml")
    controller = (robot.get("controller") or {}).get("type") if isinstance(robot.get("controller"), Mapping) else robot.get("controller")
    if controller not in DIRECT:
        raise RenderRefusal("MJX_CONTROLLER", f"this module writes the action to ctrl: the {controller} controller has no place")
    actuators, action = robot.get("actuators"), robot.get("action") or {}
    if not isinstance(actuators, list) or not all(isinstance(name, str) for name in actuators) or not isinstance(action, Mapping) \
            or not isinstance(action.get("low"), list) or len(action["low"]) != len(actuators) or len(action.get("high", [])) != len(actuators):
        raise RenderRefusal("EXPORT_PACKAGE_INCOMPLETE", "env/robot.json needs actuators by name and an action low and high as long")
    sim_hz, control_hz = env.get("sim_hz"), env.get("control_hz")
    if not isinstance(sim_hz, int) or not isinstance(control_hz, int) or control_hz <= 0 or sim_hz % control_hz:
        raise RenderRefusal("EXPORT_PACKAGE_INCOMPLETE", "env/env.json needs sim_hz as a whole multiple of control_hz")
    if reset.get("reject"):
        raise RenderRefusal("MJX_RESET", "a reset rejection redraws in a loop, which a batched reset cannot do")
    name, names = module_name(env.get("id")), _Names()
    for actuator in actuators:
        names.read("actuator", actuator, "ctrl")
    lines = []
    for target, value in (reset.get("fixed") or {}).items():
        kind, joint, fields = split(target)
        if (kind, fields) != ("joint", ["qpos"]):
            raise RenderRefusal("MJX_RESET", f"the batch shares one model: the reset cannot fix {target}")
        names.read("joint", joint, "qpos")
        lines.append(f"qpos = qpos.at[_QPOS[{joint!r}]].set({_number(value, target)!r})")
    variables = reset.get("variables") or []
    for index, variable in enumerate(variables):
        kind, joint, fields = split(variable.get("target"))
        if (kind, fields) != ("joint", ["qpos"]):
            raise RenderRefusal("MJX_RESET", f"the batch shares one model: the reset cannot draw {variable.get('target')}")
        names.read("joint", joint, "qpos")
        how, first, second = draw_of(variable)
        first, second = _number(first, str(variable.get("target"))), _number(second, str(variable.get("target")))
        draw = f"jax.random.uniform(keys[{index}], (), minval={first!r}, maxval={second!r})" if how == "uniform" \
            else f"{first!r} + {second!r} * jax.random.normal(keys[{index}], ())"
        lines.append(f"qpos = qpos.at[_QPOS[{joint!r}]].set({draw})")
    observed, hidden = [], []
    for key in doc(files, "env/observe.json").get("keys", []):
        if key.get("privileged"):
            hidden.append(str(key.get("name")))
            continue
        if str(key.get("read")) in ("qpos", "qvel"):  # the whole state vector
            observed.append(f"{str(key.get('name'))!r}: data.{key['read']},")
            continue
        parts = []
        for read in joint_reads(key):
            kind, thing, fields = split(read)
            parts += [f"jp.atleast_1d({names.read(kind, thing, field)})" for field in fields]
        if not parts:
            raise RenderRefusal("MJX_READ", f"the read {key.get('read')!r} names no field")
        observed.append(f"{str(key.get('name'))!r}: " + (parts[0] if len(parts) == 1 else "jp.concatenate([" + ", ".join(parts) + "])") + ",")
    terms = scored.get("reward")
    if terms is not None and (not isinstance(terms, list) or not all(isinstance(term, Mapping) and isinstance(term.get("tolerance"), Mapping) for term in terms)):
        raise RenderRefusal("EXPORT_PREDICATE_UNREADABLE", "reward must be a list of terms, each an atom with a tolerance")
    success = names.node(scored["success"]) if isinstance(scored.get("success"), Mapping) else "jp.array(False)"
    if terms:
        scores = [f"({term.get('weight', 1)!r}, tolerance({names.value(term)}, {term['tolerance'].get('lo')!r}, {term['tolerance'].get('hi')!r}, {term['tolerance'].get('margin')!r}))," for term in terms]
        reward = "terms = [\n" + "\n".join("        " + score for score in scores) + "\n    ]\n    return sum(weight * score for weight, score in terms) / sum(weight for weight, _ in terms)"
    elif "success" in scored:
        reward = "return success(data).astype(jp.float32)"
    else:
        raise RenderRefusal("EXPORT_PREDICATE_UNREADABLE", "hidden/success.json holds neither reward terms nor a success predicate")
    kinds = {"_QPOS": ("joint", "int(MODEL.jnt_qposadr[{}])"), "_QVEL": ("joint", "int(MODEL.jnt_dofadr[{}])"), "_BODY": ("body", "{}"),
             "_SITE": ("site", "{}"), "_CTRL": ("actuator", "{}")}
    tables = "\n".join(f"{table} = {{name: {kinds[table][1].format(f'_id({kinds[table][0]!r}, name)')} for name in {used!r}}}"
                       for table, used in names.used.items())
    block = lambda rows, pad: "\n".join(pad + row for row in rows)  # noqa: E731
    module = f'''"""MJX environment {name}, written from the environment package {env.get("id")}. ``jax.vmap(reset)`` over a
batch of keys and ``jax.vmap(step)`` over the batch run it on an accelerator."""
import os

import jax
import jax.numpy as jp
import mujoco
from mujoco import mjx

MODEL = mujoco.MjModel.from_xml_path(os.path.join(os.path.dirname(__file__), {name + ".xml"!r}))
MODEL.opt.timestep = {1 / sim_hz!r}
MJX_MODEL = mjx.put_model(MODEL)
FRAME_SKIP = {sim_hz // control_hz}
HORIZON = {env.get("horizon")!r}
SETTLE_STEPS = {int(reset.get("settle_steps", 0))}
_OBJ = {{"joint": mujoco.mjtObj.mjOBJ_JOINT, "body": mujoco.mjtObj.mjOBJ_BODY, "site": mujoco.mjtObj.mjOBJ_SITE,
        "actuator": mujoco.mjtObj.mjOBJ_ACTUATOR}}


def _id(kind, name):
    found = mujoco.mj_name2id(MODEL, _OBJ[kind], name)
    if found < 0:
        raise ValueError(f"the scene holds no {{kind}} {{name!r}}")
    return found


{tables}
_ACTUATORS = jp.array([_CTRL[name] for name in {actuators!r}])
_LOW, _HIGH = jp.array({[float(x) for x in action["low"]]!r}), jp.array({[float(x) for x in action["high"]]!r})


def tolerance(value, lo, hi, margin):
    gap = jp.maximum(0.0 if lo is None else jp.maximum(lo - value, 0.0), 0.0 if hi is None else jp.maximum(value - hi, 0.0))   # a null bound is open
    return jp.where(gap == 0.0, 1.0, jp.clip(1.0 - gap / margin, 0.0, 1.0) if margin > 0 else 0.0)


def observe(data):
    return {{
{block(observed, "        ")}
    }}


def success(data):
    return {success}


def reward(data):
    {reward}


def reset(rng):
    keys = jax.random.split(rng, {max(len(variables), 1)})
    qpos = jp.array(MODEL.qpos0)
{block(lines, "    ")}
    data = mjx.make_data(MJX_MODEL).replace(qpos=qpos)
    data = jax.lax.fori_loop(0, SETTLE_STEPS, lambda _, d: mjx.step(MJX_MODEL, d), data)
    return mjx.forward(MJX_MODEL, data.replace(time=0.0))


def step(data, action):
    ctrl = data.ctrl.at[_ACTUATORS].set(jp.clip(action, _LOW, _HIGH))
    data = jax.lax.fori_loop(0, FRAME_SKIP, lambda _, d: mjx.step(MJX_MODEL, d), data.replace(ctrl=ctrl))
    return data, observe(data), reward(data), success(data)
'''
    notes = {"module": f"{name}_mjx", "frame_skip": sim_hz // control_hz, "privileged_keys_left_out": hidden,
             "not_expressed": ["the frozen episode list: reset draws from its key", "cameras", "truncation at the horizon: the caller counts steps"],
             "unverified": ["no MJX or JAX has imported this module", "whether MJX supports every element of the scene"]}
    return {f"{name}.xml": files["env/scene.xml"], f"{name}_mjx.py": module.encode(), f"{name}_mjx.notes.json": dump(notes)}
