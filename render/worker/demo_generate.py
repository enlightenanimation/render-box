"""``demo.generate``: demonstrations made by a scripted expert in one robot environment package, without a policy
file of the caller's own.

Two experts. ``plan`` is a sampling planner (the cross-entropy method over action sequences with a receding
horizon): at each control step it tries ``samples`` action sequences of ``plan_steps`` control steps on copies of the
simulation, scores each by the package's reward terms, each step worth 0.7 of the one before (plus a bonus for reaching the success predicate), refits its
sampling distribution to the best fifth for ``iterations`` rounds, then takes the first action of the refitted mean. It needs
the package's ``reward`` terms in ``hidden/success.json``: a predicate alone gives the planner no slope. ``waypoints``
replays the caller's own table of actions at control steps (``waypoints.json``: ``{"steps": [...], "actions":
[[...], ...], "noise": std}``), linearly between rows and held after the last, with seeded Gaussian noise per episode:
a scripted expert written as data.

Episodes are ``count`` resets drawn from ``seed`` (or rows of the frozen list). Each runs to success, the horizon or
divergence; ``keep`` success (the default) keeps only episodes that reached the package's success predicate. Writes
``out/rollouts.npz`` in the record form of ``env.rollout`` (``success``, ``returns``, ``steps``, ``diverged``,
``states``, ``actions``, ``rewards``, ``observations``) holding the kept episodes, which ``env.rollout`` replays open
loop, the demonstration writers turn into robomimic, D4RL, Minari, LeRobot or RLDS form and ``policy.train`` clones;
``out/metrics.json`` (the expert's success rate over every episode tried, with its Wilson 95% interval, and how many
were kept) and ``out/report.json`` (versions, expert settings, observation keys, a hash of the arrays). One machine
gives the same hash for the same call."""
from __future__ import annotations

import hashlib
import json
import math
import sys
import zipfile
from pathlib import Path
from typing import Any, Mapping

KIND = "render.demo_generate.v1"
EPISODES_MAX = 256
SIM_STEPS_MAX = 200_000_000     # every simulation step a call takes, the planner's trials included
SUCCESS_BONUS = 10.0
DISCOUNT = 0.7          # a trial's later steps count less, so the first action, the one taken, decides
PARAMS = {"package", "expert", "waypoints", "count", "seed", "episodes", "keep", "samples", "plan_steps",
          "iterations", "spread"}


class Absent(Exception):
    pass


class Refusal(Exception):
    pass


class Failure(Exception):
    pass


def wilson(successes: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    if n == 0:
        return 0.0, 1.0
    p = successes / n
    centre, half = (p + z * z / (2 * n)) / (1 + z * z / n), z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, centre - half), min(1.0, centre + half)


def unpack(archive: Path, target: Path) -> Path:
    if archive.suffix.lower() != ".zip":
        raise Refusal("params.package is a .zip of the package folder")
    with zipfile.ZipFile(archive) as bundle:
        for name in bundle.namelist():
            if name.startswith("/") or ".." in Path(name).parts:
                raise Refusal(f"the package names a path outside itself: {name}")
        bundle.extractall(target)
    found = sorted(target.rglob("env/env.json"), key=lambda path: len(path.parts))
    if not found:
        raise Refusal("the package holds no env/env.json")
    return found[0].parent.parent


class Snapshot:
    """The whole simulation and runtime state of a ``rbenv.Core``, to try actions and come back."""

    FIELDS = ("qpos", "qvel", "act", "ctrl", "mocap_pos", "mocap_quat", "qacc_warmstart", "plugin_state")

    def __init__(self, core: Any) -> None:
        if hasattr(core, "snapshot"):        # a sim_env adapter keeps its own state
            self.own = core.snapshot()
            return
        self.own = None
        data = core.data
        self.arrays = {name: getattr(data, name).copy() for name in self.FIELDS if hasattr(data, name)}
        self.time, self.steps, self.target = data.time, core.steps, core.target.copy()
        self.held = dict(core._held)
        self.offset = getattr(core, "offset", None)

    def restore(self, core: Any, mujoco: Any) -> None:
        if self.own is not None:
            core.restore(self.own)
            return
        for name, value in self.arrays.items():
            getattr(core.data, name)[:] = value
        core.data.time, core.steps, core.target = self.time, self.steps, self.target.copy()
        core._held = dict(self.held)
        if self.offset is not None:
            core.offset = self.offset.copy()
        mujoco.mj_forward(core.model, core.data)


def _waypoints(path: Path, np: Any, size: int) -> tuple[Any, Any, float]:
    try:
        table = json.loads(path.read_text())
        steps = np.asarray(table["steps"], dtype=float)
        actions = np.asarray(table["actions"], dtype=float)
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise Refusal(f"params.waypoints is a .json with steps and actions ({type(error).__name__})") from None
    if actions.ndim != 2 or actions.shape != (len(steps), size) or len(steps) == 0 or np.any(np.diff(steps) <= 0):
        raise Refusal(f"params.waypoints: steps rising and actions [{len(steps)}, {size}] (the package's action)")
    return steps, actions, float(table.get("noise", 0.0))


def generate(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/rollouts.npz``, ``out/metrics.json`` and ``out/report.json``."""
    unknown = sorted(set(params) - PARAMS)
    if unknown:
        raise Refusal(f"params.{unknown[0]} is not one of demo.generate's")
    try:
        import mujoco  # noqa: PLC0415
        import numpy as np  # noqa: PLC0415
    except ImportError as error:
        raise Absent(f"this image has no {error.name}") from None
    sys.path.insert(0, str(Path(__file__).parent))
    import rbenv  # noqa: PLC0415

    import sim_env  # noqa: PLC0415

    try:
        if Path(str(params["package"])).suffix.lower() == ".json":
            core = sim_env.load(Path(str(params["package"])), Path("work/sim"))
        else:
            core = rbenv.Core(unpack(Path(str(params["package"])), Path("work/package")))
    except (rbenv.Unsupported, sim_env.Unsupported) as error:
        raise Refusal(str(error)) from None
    except (OSError, KeyError, ValueError) as error:
        raise Failure(f"the package did not load ({type(error).__name__}: {error})") from None
    expert = params.get("expert", "plan")
    size = len(core.low)
    if expert == "plan" and not (core.success_doc or {}).get("reward"):
        raise Refusal("expert plan scores trials by the package's reward terms, and hidden/success.json holds none: "
                      "add reward terms or give expert waypoints")
    if expert == "waypoints":
        if "waypoints" not in params:
            raise Refusal("expert waypoints needs params.waypoints")
        table = _waypoints(Path(str(params["waypoints"])), np, size)
    elif expert != "plan":
        raise Refusal("params.expert is plan or waypoints")
    if "episodes" in params and "count" in params:
        raise Refusal("params.episodes names rows of the frozen list and params.count draws new resets: give one")
    seed = int(params.get("seed", 0))
    if "episodes" in params:
        if core.frozen is None:
            raise Refusal("the package holds no frozen episode list: give params.count")
        starts = [{"episode": int(k)} for k in params["episodes"]]
    else:
        starts = [{"seed": child} for child in np.random.SeedSequence(seed).spawn(int(params.get("count", 10)))]
    samples, plan_steps = int(params.get("samples", 32)), int(params.get("plan_steps", 8))
    iterations, spread = int(params.get("iterations", 4)), float(params.get("spread", 0.3))
    trials = samples * iterations * plan_steps if expert == "plan" else 0
    budget = len(starts) * core.horizon * core.frame_skip * (1 + trials)
    if len(starts) > EPISODES_MAX or budget > SIM_STEPS_MAX:
        raise Refusal(f"{len(starts)} episodes of {core.horizon} steps with {trials} planner trial steps each is "
                      f"{budget:,} simulation steps: at most {EPISODES_MAX} episodes and {SIM_STEPS_MAX:,} a call")
    keep_all = params.get("keep", "success") == "all"
    state_of = getattr(core, "state_vector", None) or (lambda: np.concatenate([core.data.qpos, core.data.qvel]))
    width, n_obs = len(state_of()), sum(int(key["dim"]) for key in core.keys)
    flat = lambda obs: np.concatenate([np.asarray(obs[key["name"]], dtype=float) for key in core.keys])  # noqa: E731
    rng = np.random.default_rng(seed)
    low, high = core.low, core.high
    span = (high - low) * spread

    def plan(mean: Any, sigma: Any) -> tuple[Any, Any]:
        here = Snapshot(core)
        for _ in range(iterations):
            draws = np.clip(mean + rng.standard_normal((samples, plan_steps, size)) * sigma, low, high)
            draws[0] = mean
            scores = np.empty(samples)
            for s in range(samples):
                total = 0.0
                for t in range(plan_steps):
                    _, reward, terminated, _, info = core.step(draws[s, t])
                    total += DISCOUNT ** t * (reward + (SUCCESS_BONUS if info["success"] else 0.0)
                                              - (SUCCESS_BONUS if info["diverged"] else 0.0))
                    if terminated:
                        break
                scores[s] = total
                here.restore(core, mujoco)
            elite = draws[np.argsort(scores)[-max(2, samples // 5):]]
            mean, sigma = elite.mean(axis=0), elite.std(axis=0) + 1e-3 * span
        return mean, sigma

    kept: dict[str, list[Any]] = {name: [] for name in ("success", "returns", "steps", "diverged", "states",
                                                         "actions", "rewards", "observations")}
    successes = 0
    for e, start in enumerate(starts):
        obs = core.reset(**start)
        states, actions = np.full((core.horizon, width), np.nan), np.full((core.horizon, size), np.nan)
        rewards, seen = np.full(core.horizon, np.nan), np.full((core.horizon + 1, n_obs), np.nan)
        seen[0] = flat(obs)
        mean, sigma = np.tile((low + high) / 2, (plan_steps, 1)), np.tile(span, (plan_steps, 1))
        noise = rng.standard_normal((core.horizon, size)) * table[2] if expert == "waypoints" else None
        total, info, steps = 0.0, {"success": False, "diverged": False}, 0
        for t in range(core.horizon):
            if expert == "plan":
                sequence, spreads = plan(mean, sigma)
                action = sequence[0]
                mean = np.vstack([sequence[1:], sequence[-1:]])
                sigma = np.maximum(np.vstack([spreads[1:], span[None]]), 0.2 * span)   # warm, never narrower than 0.2
            else:
                action = np.array([np.interp(t, table[0], table[1][:, j]) for j in range(size)]) + noise[t]
            action = np.clip(action, low, high)
            obs, reward, terminated, truncated, info = core.step(action)
            states[t], actions[t], rewards[t], seen[t + 1] = state_of(), action, reward, flat(obs)
            total, steps = total + reward, t + 1
            if terminated or truncated:
                break
        successes += bool(info["success"])
        if info["success"] or keep_all:
            for name, value in (("success", bool(info["success"])), ("returns", total), ("steps", steps),
                                ("diverged", bool(info["diverged"])), ("states", states), ("actions", actions),
                                ("rewards", rewards), ("observations", seen)):
                kept[name].append(value)
    n = len(starts)
    if not kept["steps"]:
        raise Failure(f"the {expert} expert reached the success predicate in 0 of {n} episodes: nothing to keep "
                      "(keep all keeps the failures too)")
    arrays = {"success": np.array(kept["success"], dtype=bool), "returns": np.array(kept["returns"]),
              "steps": np.array(kept["steps"], dtype=np.int64), "diverged": np.array(kept["diverged"], dtype=bool),
              **{name: np.stack(kept[name]) for name in ("states", "actions", "rewards", "observations")}}
    digest = hashlib.sha256()
    for name in sorted(arrays):
        digest.update(name.encode() + np.ascontiguousarray(arrays[name]).tobytes())
    out = Path("out")
    out.mkdir(exist_ok=True)
    np.savez_compressed(out / "rollouts.npz", **arrays)
    lo, hi = wilson(successes, n)
    metrics = {"kind": KIND, "environment": core.env["id"], "expert": expert, "episodes": n, "successes": successes,
               "success_rate": successes / n, "success_interval_95": [lo, hi], "kept": len(kept["steps"]),
               "keep": "all" if keep_all else "success", "mean_kept_return": float(arrays["returns"].mean())}
    (out / "metrics.json").write_text(json.dumps(metrics, indent=1, sort_keys=True) + "\n")
    report = {"kind": KIND, "mujoco": mujoco.__version__, "numpy": np.__version__, "expert": expert, "seed": seed,
              "planner": {"samples": samples, "plan_steps": plan_steps, "iterations": iterations, "spread": spread}
              if expert == "plan" else None, "horizon": core.horizon, "control_hz": core.env["control_hz"],
              "recorded": "states", "output_hash": digest.hexdigest(),
              "observation_keys": [{"name": key["name"], "dim": int(key["dim"])} for key in core.keys]}
    (out / "report.json").write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
    return {"episodes": n, "kept": metrics["kept"], "success_rate": metrics["success_rate"]}
