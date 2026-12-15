"""DeepMind Control Suite task: a package scored by reward terms becomes a suite domain, ``<domain>.xml`` and
``<domain>.py`` with one task. The suite has no controller layer, no episode file and no success predicate, so a
package that needs one of those is refused by name; a reset that moves a body or a site is refused too, because
the suite's reset writes joint positions."""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from ..protocol import RenderRefusal
from . import class_name, doc, draw_of, dump, joint_reads, module_name, name_of, named_refusals

READS = {("joint", "qpos"): "physics.named.data.qpos[{name!r}]", ("joint", "qvel"): "physics.named.data.qvel[{name!r}]",
         ("body", "pos"): "physics.named.data.xpos[{name!r}]", ("body", "quat"): "physics.named.data.xquat[{name!r}]",
         ("site", "pos"): "physics.named.data.site_xpos[{name!r}]", ("actuator", "ctrl"): "physics.named.data.ctrl[{name!r}]"}


def _split(ref: Any) -> tuple[str, str, list[str]]:
    head, _, fields = str(ref).partition("/")
    kind, name = name_of(head)
    return kind, name, fields.split("+") if fields else []


def _position(ref: Any) -> str:
    kind, name = name_of(ref)
    return READS[("site" if kind == "site" else "body", "pos")].format(name=name)


def _value(term: Mapping[str, Any]) -> str:
    if term["atom"] == "distance":
        return f"np.linalg.norm({_position(term['a'])} - {_position(term['b'])})"
    if term["atom"] == "height":
        return f"{_position(term['a'])}[2]"
    return f"physics.named.data.qpos[{str(term['joint'])!r}]"


def _reset_lines(reset: Mapping[str, Any]) -> list[str]:
    lines = []
    for target, value in (reset.get("fixed") or {}).items():
        kind, name, fields = _split(target)
        if (kind, fields) != ("joint", ["qpos"]):
            raise RenderRefusal("DM_CONTROL_RESET", f"the suite's reset writes joint positions: it cannot fix {target}")
        lines.append(f"physics.named.data.qpos[{name!r}] = {value!r}")
    for variable in reset.get("variables") or []:
        kind, name, fields = _split(variable.get("target"))
        how, low, high = draw_of(variable)
        if (kind, fields) != ("joint", ["qpos"]) or how != "uniform" or isinstance(low, list) or isinstance(high, list):
            raise RenderRefusal("DM_CONTROL_RESET", f"the suite's reset draws joint positions uniformly: it cannot draw {variable.get('target')}")
        lines.append(f"physics.named.data.qpos[{name!r}] = self.random.uniform({low!r}, {high!r})")
    return lines


@named_refusals("dm_control suite")
def export(files: Mapping[str, bytes]) -> dict[str, bytes]:
    """``{path: bytes}`` of ``<domain>.xml``, ``<domain>.py`` and ``<domain>.notes.json``."""
    env, robot = doc(files, "env/env.json"), doc(files, "env/robot.json")
    scored = doc(files, "hidden/success.json")
    terms = scored.get("reward")
    if not terms:
        raise RenderRefusal("DM_CONTROL_NEEDS_REWARD", "a suite task returns a reward in [0, 1]: this package scores by a predicate")
    controller = (robot.get("controller") or {}).get("type")
    if controller != "torque":
        raise RenderRefusal("DM_CONTROL_CONTROLLER", f"the suite drives the model's own actuators: the {controller} controller has no place")
    hz, horizon = env.get("control_hz"), env.get("horizon")
    if not isinstance(hz, (int, float)) or not isinstance(horizon, int) or hz <= 0:
        raise RenderRefusal("EXPORT_PACKAGE_INCOMPLETE", "env/env.json needs control_hz and horizon")
    domain = module_name(env.get("id"))
    observed, hidden = [], []
    for key in doc(files, "env/observe.json").get("keys", []):
        if key.get("privileged"):
            hidden.append(str(key.get("name")))
            continue
        if str(key.get("read")) in ("qpos", "qvel"):  # the whole state vector
            observed.append(f"obs[{str(key.get('name'))!r}] = np.array(physics.data.{key['read']}, copy=True)")
            continue
        try:
            parts = [READS[(kind, field)].format(name=name)
                     for kind, name, fields in map(_split, joint_reads(key)) for field in fields]
        except KeyError:
            raise RenderRefusal("DM_CONTROL_OBSERVATION", f"the read {key.get('read')!r} has no suite form") from None
        if not parts:
            raise RenderRefusal("DM_CONTROL_OBSERVATION", f"the read {key.get('read')!r} names no field the suite can read")
        read = parts[0] if len(parts) == 1 else "np.concatenate([" + ", ".join(f"np.atleast_1d({part})" for part in parts) + "])"
        observed.append(f"obs[{str(key.get('name'))!r}] = np.array({read}, copy=True)")
    scores = [f"({term.get('weight', 1)!r}, rewards.tolerance({_value(term)}, bounds=({term['tolerance']['lo']!r}, {term['tolerance']['hi']!r}), "
              f"margin={term['tolerance']['margin']!r}, sigmoid='linear', value_at_margin=0.0))" for term in terms]
    body = lambda lines: "\n".join("    " + line for line in lines)  # noqa: E731
    sim_hz = env.get("sim_hz")
    step = f"  physics.model.opt.timestep = {1 / sim_hz!r}\n" if isinstance(sim_hz, (int, float)) and not isinstance(sim_hz, bool) and sim_hz > 0 else ""
    module = f'''"""Suite domain {domain}, written from the environment package {env.get("id")}."""
import collections
import os

import numpy as np
from dm_control import mujoco
from dm_control.rl import control
from dm_control.suite import base
from dm_control.utils import containers, rewards

_DEFAULT_TIME_LIMIT = {horizon / hz!r}
_CONTROL_TIMESTEP = {1 / hz!r}
SUITE = containers.TaggedTasks()


def get_model_and_assets():
  with open(os.path.join(os.path.dirname(__file__), {domain + ".xml"!r})) as handle:
    return handle.read(), {{}}


@SUITE.add()
def task(time_limit=_DEFAULT_TIME_LIMIT, random=None, environment_kwargs=None):
  physics = mujoco.Physics.from_xml_string(*get_model_and_assets())
{step}  return control.Environment(physics, {class_name(env.get("id"))}(random=random), time_limit=time_limit,
                             control_timestep=_CONTROL_TIMESTEP, **(environment_kwargs or {{}}))


class {class_name(env.get("id"))}(base.Task):

  def initialize_episode(self, physics):
{body(_reset_lines(doc(files, "env/reset.json")) + ["super().initialize_episode(physics)"])}

  def get_observation(self, physics):
    obs = collections.OrderedDict()
{body(observed)}
    return obs

  def get_reward(self, physics):
    terms = [
{body(["  " + score + "," for score in scores])}
    ]
    return float(sum(weight * score for weight, score in terms) / sum(weight for weight, _ in terms))
'''
    notes = {"domain": domain, "task": "task", "time_limit_s": horizon / hz, "control_timestep_s": 1 / hz,
             "privileged_keys_left_out": hidden,
             "not_expressed": ["the frozen episode list: the suite redraws each start from its seed", "reset rejections and settle steps"],
             "unverified": ["no dm_control has loaded this module"]}
    return {f"{domain}.xml": files["env/scene.xml"], f"{domain}.py": module.encode(), f"{domain}.notes.json": dump(notes)}
