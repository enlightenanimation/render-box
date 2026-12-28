"""``env.rollout``: a policy run in the loop of one robot environment package, over many episodes.

The package (``render.robot_env.v1``, a ``.zip`` of the folder that holds ``env/`` and ``hidden/``) is loaded by
``rbenv`` beside this file. The policy is the call's own ``policy.py`` (``act(obs) -> action``, and an optional
``reset()`` called before each episode), ``actions.npz`` (``actions`` [episode, step, action], replayed open
loop), or a ``policy.json`` of the policy contract (``kind`` mlp, linear or pd_targets) with its ``weights.npz``
as ``weights``, or one of ``env_controllers``' kinds (zero, random, steps, route, sampling: scripted, no training; they
read the simulator's state, and ``report.json`` says so under ``policy_reads``). Episodes are rows of the package's frozen list (``episodes``, default every row) or ``count`` draws of its
reset from ``seed``. Episodes run one after another on one model, each from its own reset, so the same call
repeats to the bit on one machine.

``randomize`` is a .json of what changes by episode, drawn from its own ``seed``: scale ranges ``[lo, hi]`` for
``body_mass``, ``geom_friction``, ``dof_damping``, ``dof_frictionloss``, ``dof_armature`` and ``actuator_gain`` (one
draw an episode, applied to the whole model), ``action_delay_steps`` (whole control steps the action arrives late),
``action_lag_s`` (the time constant of a first-order actuator lag on the action), and ``action_noise`` and
``observation_noise`` (standard deviations). ``metrics.json`` keeps success and divergence apart: ``no_divergence``,
``success_pass`` (``success_rate`` at least ``min_success_rate``, default 0.5) and ``pass``, which needs both.

Writes ``out/metrics.json`` (success rate with its Wilson 95% interval, mean return, how many episodes diverged),
``out/rollouts.npz`` (``success``, ``returns``, ``steps``, ``diverged`` by episode; with ``record: states`` also
``states`` [episode, step, nq + nv], ``actions`` [episode, step, action], ``rewards`` [episode, step] and
``observations`` [episode, step + 1, numbers]: the observation keys side by side in ``observe.json``'s order, row 0
the reset and row ``t + 1`` what the policy saw after step ``t``; NaN after an episode's end) and
``out/report.json`` (versions, the episodes, ``observation_keys`` with each key's width, a hash of the arrays).
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import sys
import zipfile
from pathlib import Path
from typing import Any, Mapping

KIND = "render.env_rollout.v1"
EPISODES_MAX = 256
SIM_STEPS_MAX = 20_000_000          # episodes x horizon x simulation steps a control step, as physics.run
PACKAGE_FILES_MAX = 4096
PACKAGE_BYTES_MAX = 1 << 30
POSES_KIND = "render.env_poses.v1"
PARAMS = frozenset({"package", "policy", "episodes", "count", "seed", "record", "poses", "weights", "randomize",
                    "min_success_rate"})
POLICY_KINDS = ("mlp", "linear", "pd_targets")
RANDOM_SCALES = ("body_mass", "geom_friction", "dof_damping", "dof_frictionloss", "dof_armature", "actuator_gain")
RANDOM_KEYS = frozenset(RANDOM_SCALES) | {"action_delay_steps", "action_lag_s", "action_noise", "observation_noise", "seed"}
SCALE_RANGE = (0.01, 100.0)
DELAY_MAX = 64
LAG_MAX = 10.0
MIN_SUCCESS = 0.5
MAX_QVEL = 1e4
_NOMINAL = ("body_mass", "body_inertia", "geom_friction", "dof_damping", "dof_frictionloss", "dof_armature",
            "actuator_gainprm", "actuator_biasprm")


def _divergence_reason(mujoco: Any, np: Any, data: Any, before_bad: Mapping[int, int],
                       info_diverged: bool) -> tuple[str | None, float | None]:
    """Inspect MuJoCo state and warnings after stepping; returns ``(reason, max_abs_qvel)``."""
    warn = mujoco.mjtWarning
    badqacc = int(warn.mjWARN_BADQACC)
    badqvel = int(warn.mjWARN_BADQVEL)
    badqpos = int(warn.mjWARN_BADQPOS)
    qpos_finite = bool(np.all(np.isfinite(data.qpos)))
    qvel_finite = bool(np.all(np.isfinite(data.qvel)))
    qacc_finite = bool(np.all(np.isfinite(data.qacc)))
    step_qvel = (float(np.abs(data.qvel).max()) if data.qvel.size else 0.0) if qvel_finite else None
    reasons: list[str] = []
    if int(data.warning[badqacc].number) > 0:
        reasons.append("mjWARN_BADQACC")
    if int(data.warning[badqvel].number) > before_bad.get(badqvel, 0):
        reasons.append("mjWARN_BADQVEL")
    if int(data.warning[badqpos].number) > before_bad.get(badqpos, 0):
        reasons.append("mjWARN_BADQPOS")
    if not qacc_finite:
        reasons.append("nonfinite_qacc")
    if not qvel_finite:
        reasons.append("nonfinite_qvel")
    if not qpos_finite:
        reasons.append("nonfinite_qpos")
    if step_qvel is not None and step_qvel > MAX_QVEL:
        reasons.append("max_qvel_exceeded")
    if info_diverged and not reasons:
        reasons.append("step_info_diverged")
    return (",".join(reasons) if reasons else None), step_qvel


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The package or the policy gave no result worth using."""


def wilson(successes: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    """The Wilson score interval of ``successes`` in ``n`` trials (95% by default)."""
    if n == 0:
        return 0.0, 1.0
    p, z2 = successes / n, z * z
    centre = (p + z2 / (2 * n)) / (1 + z2 / n)
    half = z * math.sqrt(p * (1 - p) / n + z2 / (4 * n * n)) / (1 + z2 / n)
    return max(0.0, centre - half), min(1.0, centre + half)


def unpack(archive: Path, target: Path) -> Path:
    """The package's ``env/`` and ``hidden/`` files out of ``archive`` into ``target``; nothing else leaves it."""
    try:
        with zipfile.ZipFile(archive) as bundle:
            members = [m for m in bundle.infolist() if not m.is_dir()]
            if len(members) > PACKAGE_FILES_MAX or sum(m.file_size for m in members) > PACKAGE_BYTES_MAX:
                raise Refusal(f"params.package holds over {PACKAGE_FILES_MAX} files or {PACKAGE_BYTES_MAX >> 30} GiB")
            for member in members:
                parts = Path(member.filename).parts
                if not parts or parts[0] not in ("env", "hidden") or ".." in parts or member.filename.startswith("/"):
                    raise Refusal(f"params.package holds {member.filename}: a package is env/** and hidden/** only, "
                                  "zipped from the folder that holds them")
                (target / member.filename).parent.mkdir(parents=True, exist_ok=True)
                (target / member.filename).write_bytes(bundle.read(member))
    except zipfile.BadZipFile:
        raise Refusal("params.package is not a .zip") from None
    if not (target / "env/env.json").is_file():
        raise Refusal("params.package holds no env/env.json")
    return target


def _contract(path: Path, weights: Path | None, np: Any, keys: Any, action_size: int, control_hz: float):
    """``(reset, act, form)`` for a ``policy.json`` of the policy contract and its ``weights.npz``."""
    try:
        doc = json.loads(path.read_text())
    except (OSError, ValueError) as error:
        raise Refusal(f"params.policy .json did not read: {error}") from None
    kind = doc.get("kind") if isinstance(doc, dict) else None
    if kind not in POLICY_KINDS:
        raise Refusal(f"params.policy .json kind is {kind!r}: one of {', '.join(POLICY_KINDS)}")
    if doc.get("act_dim") != action_size:
        raise Refusal(f"params.policy act_dim is {doc.get('act_dim')!r} and the package's action has {action_size} numbers")
    if kind == "pd_targets":
        try:
            table = np.asarray(doc.get("targets"), dtype=float)
            per = float(doc.get("hz", control_hz)) / control_hz
        except (TypeError, ValueError):
            table, per = np.zeros(0), 1.0
        if table.ndim != 2 or not len(table) or table.shape[1] != action_size or not np.all(np.isfinite(table)) or per <= 0:
            raise Refusal(f"params.policy pd_targets holds targets [row, {action_size}] of finite numbers and an optional "
                          "hz (rows a second, default the control rate)")
        last = len(table) - 1
        return (lambda: None), (lambda e, t, obs: table[min(int(t * per), last)]), kind
    widths = {key["name"]: int(key["dim"]) for key in keys}
    names = doc.get("obs")
    if not isinstance(names, list) or not names or any(name not in widths for name in names):
        raise Refusal(f"params.policy obs names keys of the package's observe.json, in order: {', '.join(widths)}")
    hidden = doc.get("hidden") or []
    if kind == "linear" and hidden or doc.get("activation", "tanh") != "tanh":
        raise Refusal("params.policy: a linear policy has no hidden layer, and the activation is tanh")
    if weights is None:
        raise Refusal(f"params.policy is a {kind} policy: give its weights.npz as params.weights")
    sizes = [sum(widths[name] for name in names), *(int(h) for h in hidden), action_size]
    layers = []
    with np.load(weights) as columns:
        for k in range(len(sizes) - 1):
            if f"W{k}" not in columns.files or f"b{k}" not in columns.files:
                raise Refusal(f"params.weights holds no W{k} and b{k}: {len(sizes) - 1} layers are W0, b0, W1, b1, ...")
            weight, bias = np.asarray(columns[f"W{k}"], dtype=float), np.asarray(columns[f"b{k}"], dtype=float).ravel()
            if weight.shape == (sizes[k], sizes[k + 1]):
                weight = weight.T                    # the contract's [in, out], as policy.train writes it
            elif sizes[k] == sizes[k + 1] or weight.shape != (sizes[k + 1], sizes[k]):
                weight = weight[None]                # neither form: refused below
            if weight.shape != (sizes[k + 1], sizes[k]) or bias.shape != (sizes[k + 1],):
                raise Refusal(f"params.weights W{k} is {list(np.shape(columns[f'W{k}']))} and b{k} {list(bias.shape)}: "
                              f"[{sizes[k]}, {sizes[k + 1]}] (in, out) and [{sizes[k + 1]}]")
            layers.append((weight, bias))
    norm = doc.get("obs_norm")
    try:
        mean = np.asarray(norm["mean"], dtype=float) if norm else np.zeros(sizes[0])
        std = np.asarray(norm["std"], dtype=float) if norm else np.ones(sizes[0])
        scale = np.asarray(doc.get("act_scale", [1.0] * action_size), dtype=float)
        offset = (np.asarray(doc["act_offset"], dtype=float)
                  if "act_offset" in doc and doc["act_offset"] is not None else np.zeros(action_size, dtype=float))
    except (KeyError, TypeError, ValueError):
        raise Refusal("params.policy obs_norm is null or {mean, std}, and act_scale and act_offset lists of numbers") from None
    if (mean.shape != (sizes[0],) or std.shape != (sizes[0],) or not np.all(std > 0)
            or scale.shape != (action_size,) or not np.all(np.isfinite(scale))
            or offset.shape != (action_size,) or not np.all(np.isfinite(offset))):
        raise Refusal(f"params.policy obs_norm mean and std hold {sizes[0]} numbers (std above 0), "
                      f"and act_scale and act_offset {action_size} finite numbers")

    def act(e: int, t: int, obs: Mapping[str, Any]) -> Any:
        x = (np.concatenate([np.asarray(obs[name], dtype=float).ravel() for name in names]) - mean) / std
        for weight, bias in layers[:-1]:
            x = np.tanh(weight @ x + bias)
        return np.tanh(layers[-1][0] @ x + layers[-1][1]) * scale + offset

    return (lambda: None), act, kind


def _draws(path: Path, np: Any, n: int):
    """``(names, [episode, name] draws, noise, generator)`` for the call's ``randomize`` file."""
    try:
        doc = json.loads(path.read_text())
    except (OSError, ValueError) as error:
        raise Refusal(f"params.randomize did not read: {error}") from None
    if not isinstance(doc, dict) or set(doc) - RANDOM_KEYS:
        odd = sorted(set(doc) - RANDOM_KEYS)[0] if isinstance(doc, dict) else "the file"
        raise Refusal(f"params.randomize: {odd} is not one of {', '.join(sorted(RANDOM_KEYS))}")

    def span(name: str, least: float, most: float) -> tuple[float, float]:
        value = doc[name]
        if (not isinstance(value, list) or len(value) != 2 or any(isinstance(v, bool) or not isinstance(v, (int, float)) for v in value)
                or not least <= value[0] <= value[1] <= most):
            raise Refusal(f"params.randomize {name} is [lo, hi] with {least:g} <= lo <= hi <= {most:g}")
        return float(value[0]), float(value[1])

    rng = np.random.default_rng(int(doc.get("seed", 0)))
    names, columns = [], []
    for name in RANDOM_SCALES:
        if name in doc:
            names.append(name)
            columns.append(rng.uniform(*span(name, *SCALE_RANGE), n))
    if "action_delay_steps" in doc:
        lo, hi = span("action_delay_steps", 0, DELAY_MAX)
        if lo != int(lo) or hi != int(hi):
            raise Refusal("params.randomize action_delay_steps is whole control steps")
        names.append("action_delay_steps")
        columns.append(rng.integers(int(lo), int(hi) + 1, n).astype(float))
    if "action_lag_s" in doc:
        names.append("action_lag_s")
        columns.append(rng.uniform(*span("action_lag_s", 0.0, LAG_MAX), n))
    noise = {}
    for name in ("action_noise", "observation_noise"):
        value = doc.get(name, 0.0)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= 10:
            raise Refusal(f"params.randomize {name} is a standard deviation from 0 to 10")
        noise[name] = float(value)
    return names, (np.stack(columns, axis=1) if columns else np.zeros((n, 0))), noise, rng, int(doc.get("seed", 0))


def _scale(model: Any, nominal: Mapping[str, Any], name: str, by: float) -> None:
    """One episode's scale of one family of model parameters, from the model's own values."""
    if name == "body_mass":
        model.body_mass[:], model.body_inertia[:] = nominal["body_mass"] * by, nominal["body_inertia"] * by
    elif name == "actuator_gain":       # the gain, and a position or velocity actuator's feedback terms with it
        model.actuator_gainprm[:, 0] = nominal["actuator_gainprm"][:, 0] * by
        model.actuator_biasprm[:, 1:3] = nominal["actuator_biasprm"][:, 1:3] * by
    else:
        getattr(model, name)[:] = nominal[name] * by


def _policy(path: Path, np: Any, episodes: int, horizon: int, action_size: int):
    """``(reset, act)`` for the call's policy file: ``act(episode_index, step, obs)``."""
    if path.suffix.lower() == ".npz":
        with np.load(path) as columns:
            if "actions" not in columns.files:
                raise Refusal("params.policy .npz holds no actions array")
            actions = np.asarray(columns["actions"], dtype=float)
        if actions.ndim != 3 or actions.shape[0] != episodes or actions.shape[2] != action_size:
            raise Refusal(f"params.policy actions is {list(actions.shape)}: [episode, step, action] for {episodes} "
                          f"episodes and an action of {action_size} numbers")
        last = actions.shape[1] - 1
        return (lambda: None), (lambda e, t, obs: actions[e, min(t, last)]), "actions"
    spec = importlib.util.spec_from_file_location("caller_policy", path)
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except Exception as error:  # noqa: BLE001 - the caller's code: whatever it raises is the call's failure
        raise Failure(f"policy.py did not load: {type(error).__name__}: {error}") from None
    if not callable(getattr(module, "act", None)):
        raise Refusal("params.policy .py defines no act(obs) function")
    return getattr(module, "reset", lambda: None), (lambda e, t, obs: module.act(obs)), "policy"


def rollout(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/metrics.json``, ``out/rollouts.npz`` and ``out/report.json`` for the call."""
    unknown = sorted(set(params) - PARAMS)
    if unknown:
        raise Refusal(f"params.{unknown[0]} is not one of env.rollout's")
    try:
        import mujoco  # noqa: PLC0415 - the gfx interpreter's
        import numpy as np  # noqa: PLC0415
    except ImportError as error:
        raise Absent(f"this image has no {error.name}") from None
    sys.path.insert(0, str(Path(__file__).parent))
    import env_controllers  # noqa: PLC0415 - both beside this file
    import rbenv  # noqa: PLC0415

    root = unpack(Path(str(params["package"])), Path("work/package"))
    try:
        core = rbenv.Core(root)
    except rbenv.Unsupported as error:
        raise Refusal(str(error)) from None
    except (OSError, KeyError, ValueError) as error:
        raise Failure(f"the package did not load ({type(error).__name__}: {error}): check it with render env lint") from None
    if "episodes" in params and "count" in params:
        raise Refusal("params.episodes names rows of the frozen list and params.count draws new resets: give one")
    if "count" in params:
        seeds = np.random.SeedSequence(int(params.get("seed", 0))).spawn(int(params["count"]))
        starts = [{"seed": seed} for seed in seeds]
        named: list[int] | None = None
    else:
        if core.frozen is None:
            raise Refusal("the package holds no hidden/episodes.npz: give params.count and params.seed to draw resets")
        rows = len(core.frozen["states"])
        named = [int(k) for k in params.get("episodes", range(rows))]
        if not named or any(k != float(k) or not 0 <= k < rows for k in params.get("episodes", named)):
            raise Refusal(f"params.episodes names rows 0 to {rows - 1} of the frozen list")
        starts = [{"episode": k} for k in named]
    if len(starts) > EPISODES_MAX or len(starts) * core.horizon * core.frame_skip > SIM_STEPS_MAX:
        raise Refusal(f"{len(starts)} episodes of {core.horizon} control steps: at most {EPISODES_MAX} episodes and "
                      f"{SIM_STEPS_MAX:,} simulation steps a call")
    record = params.get("record", "none") == "states"
    policy_path = Path(str(params["policy"]))
    scripted, doc = None, None
    if policy_path.suffix.lower() == ".json":
        try:
            doc = json.loads(policy_path.read_text())
        except (OSError, ValueError) as error:
            raise Refusal(f"params.policy .json did not read: {error}") from None
    if isinstance(doc, dict) and doc.get("kind") in env_controllers.KINDS:
        if "weights" in params:
            raise Refusal(f"params.weights goes with a trained policy, not with kind {doc['kind']}")
        try:
            scripted = env_controllers.build(doc, core)
        except (env_controllers.Refusal, rbenv.Unsupported, KeyError, TypeError) as error:
            raise Refusal(f"params.policy: {type(error).__name__}: {error}") from None
        reset, act, form = (lambda: None), (lambda e, t, obs: scripted.act(t)), doc["kind"]
    elif policy_path.suffix.lower() == ".json":
        reset, act, form = _contract(policy_path, Path(str(params["weights"])) if "weights" in params else None, np,
                                     core.keys, len(core.low), float(core.env["control_hz"]))
    elif "weights" in params:
        raise Refusal("params.weights goes with a policy.json")
    else:
        reset, act, form = _policy(policy_path, np, len(starts), core.horizon, len(core.low))
    n, width = len(starts), core.model.nq + core.model.nv
    floor = float(params.get("min_success_rate", MIN_SUCCESS))
    drawn_names, drawn, noise, rng, drawn_seed = [], np.zeros((n, 0)), {"action_noise": 0.0, "observation_noise": 0.0}, None, None
    if "randomize" in params:
        drawn_names, drawn, noise, rng, drawn_seed = _draws(Path(str(params["randomize"])), np, n)
    nominal = {name: getattr(core.model, name).copy() for name in _NOMINAL}
    step_s = 1.0 / float(core.env["control_hz"])
    success, diverged = np.zeros(n, dtype=bool), np.zeros(n, dtype=bool)
    returns, steps = np.zeros(n), np.zeros(n, dtype=np.int64)
    ep_max_qvel: list[float | None] = [0.0] * n
    ep_reasons: list[str | None] = [None] * n
    warn = mujoco.mjtWarning
    badqpos, badqvel = int(warn.mjWARN_BADQPOS), int(warn.mjWARN_BADQVEL)
    states = np.full((n, core.horizon, width), np.nan) if record else None
    actions = np.full((n, core.horizon, len(core.low)), np.nan) if record else None
    rewards = np.full((n, core.horizon), np.nan) if record else None
    widths = [int(key["dim"]) for key in core.keys]
    seen = np.full((n, core.horizon + 1, sum(widths)), np.nan) if record else None
    starting: list[dict[str, Any]] = []
    flat = lambda obs: np.concatenate([np.asarray(obs[key["name"]], dtype=float) for key in core.keys])  # noqa: E731
    for e, start in enumerate(starts):
        delay, blend = 0, 1.0
        for name, value in zip(drawn_names, drawn[e]):
            if name == "action_delay_steps":
                delay = int(value)
            elif name == "action_lag_s":
                blend = 1.0 if value <= 0 else 1.0 - math.exp(-step_s / value)
            else:
                _scale(core.model, nominal, name, float(value))
        if set(drawn_names) & set(RANDOM_SCALES):
            mujoco.mj_setConst(core.model, core.data)
        asked: list[Any] = []
        held = None
        try:
            obs = core.reset(**start)
        except rbenv.Unsupported as error:
            raise Failure(f"episode {e}: {error}") from None
        reset()
        if scripted is not None:
            try:                        # the episode's own number: the same row draws the same plan however a call is cut
                scripted.reset(named[e] if named is not None else e)
            except (env_controllers.Refusal, rbenv.Unsupported) as error:
                raise Refusal(f"params.policy: {error}") from None
        if params.get("poses"):
            starting.append(core.poses())
        if record:
            seen[e, 0] = flat(obs)
        ep_success, ep_diverged, ep_reason = False, False, None
        reset_reason, reset_qvel = _divergence_reason(mujoco, np, core.data, {badqpos: 0, badqvel: 0}, False)
        ep_max_qvel[e] = reset_qvel
        if reset_reason is not None:
            ep_diverged, ep_reason = True, f"reset:{reset_reason}"
        else:
            for t in range(core.horizon):
                try:
                    shown = obs if not noise["observation_noise"] else {
                        key: np.asarray(value, dtype=float) + rng.normal(0.0, noise["observation_noise"], np.shape(value))
                        for key, value in obs.items()}
                    action = np.asarray(act(e, t, shown), dtype=float).reshape(len(core.low))
                except Exception as error:  # noqa: BLE001 - the caller's code
                    raise Failure(f"the policy failed at episode {e}, step {t}: {type(error).__name__}: {error}") from None
                if rng is not None:     # what reaches the actuators: noise, then the delay, then the first-order lag
                    if noise["action_noise"]:
                        action = action + rng.normal(0.0, noise["action_noise"], action.shape)
                    asked.append(action)
                    late = asked[max(len(asked) - 1 - delay, 0)]
                    held = late if held is None or blend >= 1.0 else held + blend * (late - held)
                    action = np.clip(held, core.low, core.high)
                before_bad = {
                    badqpos: int(core.data.warning[badqpos].number),
                    badqvel: int(core.data.warning[badqvel].number),
                }
                obs, reward, terminated, truncated, info = core.step(action)
                info_diverged = bool(info.get("diverged", False))
                step_reason, step_qvel = _divergence_reason(mujoco, np, core.data, before_bad, info_diverged)
                if step_qvel is None:
                    ep_max_qvel[e] = None
                elif ep_max_qvel[e] is not None:
                    ep_max_qvel[e] = max(ep_max_qvel[e], step_qvel)
                if step_reason is not None:
                    ep_success, ep_diverged, ep_reason = False, True, step_reason
                    if not info_diverged:
                        reward = 0.0
                else:
                    ep_success = bool(info["success"])
                returns[e] += reward
                steps[e] = t + 1
                if record:
                    states[e, t], actions[e, t] = np.concatenate([core.data.qpos, core.data.qvel]), action
                    rewards[e, t], seen[e, t + 1] = reward, flat(obs)
                if ep_diverged or terminated or truncated:
                    break
        success[e], diverged[e], ep_reasons[e] = ep_success, ep_diverged, ep_reason
    for name in _NOMINAL:           # the model as it was
        getattr(core.model, name)[:] = nominal[name]
    arrays = {"success": success, "returns": returns, "steps": steps, "diverged": diverged}
    if rng is not None:
        arrays["randomized"] = drawn
    if record:
        arrays.update(states=states, actions=actions, rewards=rewards, observations=seen)
    digest = hashlib.sha256()
    for name in sorted(arrays):
        digest.update(name.encode() + np.ascontiguousarray(arrays[name]).tobytes())
    out = Path("out")
    out.mkdir(exist_ok=True)
    np.savez_compressed(out / "rollouts.npz", **arrays)
    if params.get("poses"):     # each episode's start, for the episode writers (Habitat, MolmoSpaces)
        (out / "poses.json").write_text(json.dumps(
            {"kind": POSES_KIND, "frame": "world", "order": ["x", "y", "z", "qw", "qx", "qy", "qz"], "at": "reset",
             "environment": core.env["id"], "episode_rows": named,
             "seed": int(params.get("seed", 0)) if named is None else None, "episodes": starting},
            indent=1, sort_keys=True) + "\n")
    low, high = wilson(int(success.sum()), n)
    max_qvel = None if any(v is None for v in ep_max_qvel) else max((v for v in ep_max_qvel if v is not None), default=0.0)
    divergence_reason = "; ".join(sorted({r for r in ep_reasons if r})) or None
    mj_version = str(mujoco.__version__)
    metrics = {"kind": KIND, "environment": core.env["id"], "mujoco": mj_version, "episodes": n,
               "successes": int(success.sum()), "success_rate": float(success.mean()),
               "success_interval_95": [low, high], "mean_return": float(returns.mean()),
               "mean_steps": float(steps.mean()), "diverged": int(diverged.sum()),
               "no_divergence": not bool(diverged.any()), "max_qvel": max_qvel,
               "divergence_reason": divergence_reason, "divergence_reasons": ep_reasons,
               "min_success_rate": floor, "success_pass": bool(success.mean() >= floor)}
    metrics["pass"] = metrics["no_divergence"] and metrics["success_pass"]
    if rng is not None:             # each parameter's survival: success in the lower and the upper half of its draws
        table = []
        for k, name in enumerate(drawn_names):
            column = drawn[:, k]
            upper = column > np.median(column)
            table.append({"name": name, "drawn": [float(column.min()), float(column.max())],
                          "episodes_low": int((~upper).sum()), "episodes_high": int(upper.sum()),
                          "success_low": float(success[~upper].mean()) if (~upper).any() else None,
                          "success_high": float(success[upper].mean()) if upper.any() else None})
        metrics["randomization"] = {"seed": drawn_seed, "parameters": table, **noise}
    (out / "metrics.json").write_text(json.dumps(metrics, indent=1, sort_keys=True) + "\n")
    report = {"kind": KIND, "robot_model": core.robot_model, "mujoco": mj_version, "numpy": np.__version__, "policy": form,
              "policy_reads": env_controllers.READS.get(form, "the package's observations"), "randomized": drawn_names if rng is not None else None,
              "episode_rows": named, "seed": int(params.get("seed", 0)) if named is None else None,
              "horizon": core.horizon, "sim_hz": core.env["sim_hz"], "control_hz": core.env["control_hz"],
              "recorded": "states" if record else "none", "poses": bool(params.get("poses")), "output_hash": digest.hexdigest(),
              "max_qvel": max_qvel, "divergence_reason": divergence_reason, "divergence_reasons": ep_reasons,
              "observation_keys": [{"name": key["name"], "dim": width} for key, width in zip(core.keys, widths)]}
    (out / "report.json").write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
    return {"episodes": n, "success_rate": metrics["success_rate"], "diverged": metrics["diverged"]}
