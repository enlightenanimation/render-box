"""``policy.train``: a small policy trained on CPU for one robot environment package, written as a policy file.

Two methods, NumPy alone beside MuJoCo C. ``clone`` is behaviour cloning: the recorded episodes of ``env.rollout``
(``record: "states"``, so the record carries observations and actions) are fitted by a tanh network with Adam (its step falling to 0 on a cosine) on the
squared error of the action, a fifth of the episodes held out. ``search`` is augmented random search (Mania, Guy and
Recht, 2018): each iteration tries the policy's weights moved along random directions, both ways, on the same
resets, and steps toward the directions that returned more. Neither is a large-model trainer: no images, no
sequence model, no GPU. The result is ``out/policy.json`` and ``out/weights.npz`` (``policy_file.py``), which
``env.rollout`` runs, and ``out/training.json``, the curve and what it was measured on."""
from __future__ import annotations

import hashlib
import json
import sys
from collections.abc import Mapping
from pathlib import Path
from typing import Any

KIND = "render.policy_train.v1"
PARAMS = frozenset({"package", "method", "episodes", "kind", "hidden", "epochs", "iterations", "directions", "top",
                    "resets", "step_size", "noise", "seed", "only_success"})
SIM_STEPS_MAX = 20_000_000          # as env.rollout: episodes x horizon x simulation steps a control step
SAMPLES_MAX = 2_000_000             # recorded steps a clone reads
HIDDEN_MAX, LAYERS_MAX = 256, 3
CURVE_MAX = 200


class Absent(Exception):
    """The image lacks what the trainer runs on."""


class Refusal(Exception):
    """The call cannot be run as asked."""


class Failure(Exception):
    """The inputs gave no policy worth using."""


def _shape(params: Mapping[str, Any], size: int, actions: int) -> tuple[str, list[int]]:
    kind = str(params.get("kind", "mlp"))
    hidden = [int(h) for h in params.get("hidden", [32, 32])] if kind == "mlp" else []
    if kind not in ("mlp", "linear"):
        raise Refusal("params.kind is mlp or linear")
    if "hidden" in params and kind == "linear":
        raise Refusal("params.hidden sizes an mlp's layers: a linear policy has none")
    if kind == "mlp" and (not 1 <= len(hidden) <= LAYERS_MAX or any(not 1 <= h <= HIDDEN_MAX for h in hidden)):
        raise Refusal(f"params.hidden is 1 to {LAYERS_MAX} layer sizes of 1 to {HIDDEN_MAX}")
    return kind, [size, *hidden, actions]


def _spread(np: Any, rows: Any) -> Any:
    """Each column's standard deviation, and 1 for a column that does not move (a fixed height): dividing by its
    rounding noise would hand the network a random number."""
    std = rows.std(axis=0)
    return np.where(std > 1e-4 * (1.0 + np.abs(rows.mean(axis=0))), std, 1.0)


def _record(np: Any, path: Path, size: int, actions: int, only_success: bool) -> tuple[list[Any], list[Any], int]:
    """The episodes of an ``env.rollout`` record as (observations, actions) pairs, cut to each episode's own length."""
    with np.load(path) as columns:
        lacking = [name for name in ("steps", "actions", "observations") if name not in columns.files]
        if lacking:
            raise Refusal(f"params.episodes holds no {lacking[0]}: record the rollouts with env.rollout record states")
        steps = np.asarray(columns["steps"]).astype(int)
        acts, seen = np.asarray(columns["actions"], dtype=float), np.asarray(columns["observations"], dtype=float)
        ok = np.ones(len(steps), dtype=bool)
        if "diverged" in columns.files:
            ok &= ~np.asarray(columns["diverged"]).astype(bool)
        if only_success:
            if "success" not in columns.files:
                raise Refusal("params.only_success needs the record's success column")
            ok &= np.asarray(columns["success"]).astype(bool)
    if acts.ndim != 3 or seen.ndim != 3 or not len(acts) == len(seen) == len(steps) or acts.shape[2] != actions \
            or seen.shape[2] != size:
        raise Refusal(f"params.episodes actions is {list(acts.shape)} and observations {list(seen.shape)}: [episode, step, "
                      f"{actions}] and [episode, step + 1, {size}] for this package (its observation keys side by side)")
    xs, ys = [], []
    for e in np.flatnonzero(ok):
        count = int(min(steps[e], acts.shape[1], seen.shape[1]))
        x, y = seen[e, :count], acts[e, :count]
        if count < 1 or not (np.isfinite(x).all() and np.isfinite(y).all()):
            continue
        xs.append(x)
        ys.append(y)
    if not xs:
        raise Failure("params.episodes holds no episode to learn from" + (" that succeeded" if only_success else ""))
    if sum(len(x) for x in xs) > SAMPLES_MAX:
        raise Refusal(f"params.episodes holds more than {SAMPLES_MAX:,} recorded steps")
    return xs, ys, int(len(steps))


def _clone(np: Any, params: Mapping[str, Any], core: Any, size: int, scale: Any) -> tuple[Any, dict[str, Any], dict[str, Any]]:
    if "episodes" not in params:
        raise Refusal("method clone learns from recorded episodes: give params.episodes (env.rollout's rollouts.npz)")
    xs, ys, recorded = _record(np, Path(str(params["episodes"])), size, len(scale), bool(params.get("only_success")))
    kind, shape = _shape(params, size, len(scale))
    held = [i for i in range(len(xs)) if len(xs) >= 5 and i % 5 == 4]
    fit = [i for i in range(len(xs)) if i not in held]
    x, y = np.concatenate([xs[i] for i in fit]), np.concatenate([ys[i] for i in fit])
    mean, std = x.mean(axis=0), _spread(np, x)
    target = lambda a: np.clip(a / scale, -1.0, 1.0)  # noqa: E731
    x, y = (x - mean) / std, target(y)
    rng = np.random.default_rng(int(params.get("seed", 0)))
    layers = [[rng.normal(0.0, 1.0 / np.sqrt(a), (a, b)), np.zeros(b)] for a, b in zip(shape, shape[1:])]
    moments = [[np.zeros_like(p) for p in layer] + [np.zeros_like(p) for p in layer] for layer in layers]

    def loss_of(inputs: Any, wanted: Any) -> float:
        out = inputs
        for weight, bias in layers:
            out = np.tanh(out @ weight + bias)
        return float(np.mean((out - wanted) ** 2))

    held_xy = ((np.concatenate([xs[i] for i in held]) - mean) / std, target(np.concatenate([ys[i] for i in held]))) if held else None
    epochs, batch, rate, tick = int(params.get("epochs", 200)), 256, 3e-3, 0
    first, held_first, curve = loss_of(x, y), (loss_of(*held_xy) if held_xy else None), []
    for epoch in range(epochs):
        rate = 3e-3 * 0.5 * (1.0 + np.cos(np.pi * epoch / epochs))   # the step falls to 0 by the last pass
        order = rng.permutation(len(x))
        for start in range(0, len(x), batch):
            rows = order[start:start + batch]
            outs = [x[rows]]
            for weight, bias in layers:
                outs.append(np.tanh(outs[-1] @ weight + bias))
            grad = 2.0 * (outs[-1] - y[rows]) / (len(rows) * y.shape[1])
            tick += 1
            for index in range(len(layers) - 1, -1, -1):
                grad = grad * (1.0 - outs[index + 1] ** 2)
                steps = (outs[index].T @ grad, grad.sum(axis=0))
                grad = grad @ layers[index][0].T
                for k in (0, 1):                      # Adam, its usual constants
                    m, v = moments[index][k], moments[index][2 + k]
                    m[...] = 0.9 * m + 0.1 * steps[k]
                    v[...] = 0.999 * v + 0.001 * steps[k] ** 2
                    layers[index][k] -= rate * (m / (1 - 0.9 ** tick)) / (np.sqrt(v / (1 - 0.999 ** tick)) + 1e-8)
        curve.append(loss_of(x, y))
    last, held_last = curve[-1] if curve else first, (loss_of(*held_xy) if held_xy else None)
    if not np.isfinite(last):
        raise Failure("the fit did not stay finite: check the record's observations and actions")
    facts = {"method": "clone", "measure": "mean squared error of the action over its scale", "curve": curve,
             "first": first, "last": last, "improved": bool(last < first), "held_out_first": held_first,
             "held_out_last": held_last, "episodes_recorded": recorded, "episodes_fitted": len(fit),
             "episodes_held_out": len(held), "samples": int(len(x)), "epochs": epochs,
             "only_success": bool(params.get("only_success"))}
    return [(w, b) for w, b in layers], {"kind": kind, "hidden": shape[1:-1], "mean": mean, "std": std}, facts


def _search(np: Any, params: Mapping[str, Any], core: Any, size: int, scale: Any) -> tuple[Any, dict[str, Any], dict[str, Any]]:
    if "episodes" in params or "only_success" in params:
        raise Refusal("params.episodes and params.only_success belong to method clone: method search runs the package itself")
    kind, shape = _shape({"kind": "linear", **params}, size, len(scale))
    iterations, directions = int(params.get("iterations", 50)), int(params.get("directions", 8))
    top, resets = int(params.get("top", max(1, directions // 2))), int(params.get("resets", 4))
    rate, noise = float(params.get("step_size", 0.05)), float(params.get("noise", 0.05))
    if not 1 <= top <= directions:
        raise Refusal("params.top keeps the best of params.directions: 1 to directions")
    episodes = iterations * (2 * directions + 1) * resets + 2 * resets
    if episodes * core.horizon * core.frame_skip > SIM_STEPS_MAX:
        raise Refusal(f"{episodes:,} episodes of {core.horizon} control steps is more than {SIM_STEPS_MAX:,} simulation "
                      "steps a call: fewer iterations, directions or resets")
    seeds = np.random.SeedSequence(int(params.get("seed", 0)))
    rng = np.random.default_rng(seeds.spawn(1)[0])
    names = [key["name"] for key in core.keys]
    flat = lambda obs: np.concatenate([np.asarray(obs[name], dtype=float).ravel() for name in names])  # noqa: E731
    sizes = [a * b + b for a, b in zip(shape, shape[1:])]
    norm = {"mean": np.zeros(size), "std": np.ones(size)}

    def layers_of(theta: Any) -> list[tuple[Any, Any]]:
        out, at = [], 0
        for a, b in zip(shape, shape[1:]):
            out.append((theta[at:at + a * b].reshape(a, b), theta[at + a * b:at + a * b + b]))
            at += a * b + b
        return out

    def run(theta: Any, starts: list[Any], seen: list[Any] | None = None, noise_rng: Any = None) -> float:
        layers, total = (layers_of(theta) if theta is not None else None), 0.0
        for start in starts:
            obs = core.reset(seed=start)
            for _ in range(core.horizon):
                x = flat(obs)
                if seen is not None:
                    seen.append(x)
                if layers is None:
                    action = noise_rng.uniform(-1.0, 1.0, len(scale)) * scale
                else:
                    out = (x - norm["mean"]) / norm["std"]
                    for weight, bias in layers:
                        out = np.tanh(out @ weight + bias)
                    action = out * scale
                obs, reward, terminated, truncated, info = core.step(action)
                total += reward
                if terminated or truncated:
                    break
        return total / len(starts)

    seen: list[Any] = []
    run(None, [np.random.SeedSequence(entropy=s.entropy, spawn_key=s.spawn_key) for s in seeds.spawn(resets)], seen, rng)
    table = np.asarray(seen)
    norm = {"mean": table.mean(axis=0), "std": _spread(np, table)}
    judge = seeds.spawn(resets)                       # the resets every iteration's policy is scored on
    again = lambda rows: [np.random.SeedSequence(entropy=s.entropy, spawn_key=s.spawn_key) for s in rows]  # noqa: E731
    theta = np.zeros(sum(sizes))
    if kind == "mlp":                                 # a hidden layer of zeros passes no signal: start it small
        theta = rng.normal(0.0, 0.1, len(theta))
    first = run(theta, again(judge))
    best, best_theta, curve = first, theta.copy(), []
    for _ in range(iterations):
        starts = seeds.spawn(resets)
        deltas = rng.standard_normal((directions, len(theta)))
        pairs = np.array([[run(theta + noise * d, again(starts)), run(theta - noise * d, again(starts))] for d in deltas])
        keep = np.argsort(-pairs.max(axis=1))[:top]
        spread = pairs[keep].std()
        if spread > 1e-12:
            theta = theta + rate / (top * spread) * ((pairs[keep, 0] - pairs[keep, 1])[:, None] * deltas[keep]).sum(axis=0)
        curve.append(run(theta, again(judge)))
        if curve[-1] > best:
            best, best_theta = curve[-1], theta.copy()
    facts = {"method": "search", "measure": f"mean return of the policy on the same {resets} resets each iteration",
             "curve": curve, "first": first, "last": curve[-1] if curve else first, "best": best,
             "improved": bool(best > first), "iterations": iterations, "directions": directions, "top": top,
             "resets": resets, "step_size": rate, "noise": noise, "episodes_run": episodes, "kept": "best"}
    return layers_of(best_theta), {"kind": kind, "hidden": shape[1:-1], **norm}, facts


def train(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/policy.json``, ``out/weights.npz`` and ``out/training.json`` for the call."""
    unknown = sorted(set(params) - PARAMS)
    if unknown:
        raise Refusal(f"params.{unknown[0]} is not one of policy.train's")
    try:
        import mujoco  # noqa: PLC0415 - the gfx interpreter's
        import numpy as np  # noqa: PLC0415
    except ImportError as error:
        raise Absent(f"this image has no {error.name}") from None
    sys.path.insert(0, str(Path(__file__).parent))
    import env_rollout  # noqa: PLC0415 - the runtime beside this file
    import policy_file  # noqa: PLC0415
    import rbenv  # noqa: PLC0415

    method = str(params.get("method", "clone"))
    if method not in ("clone", "search"):
        raise Refusal("params.method is clone or search")
    try:
        core = rbenv.Core(env_rollout.unpack(Path(str(params["package"])), Path("work/package")))
    except env_rollout.Refusal as error:
        raise Refusal(str(error)) from None
    except rbenv.Unsupported as error:
        raise Refusal(str(error)) from None
    except (OSError, KeyError, ValueError) as error:
        raise Failure(f"the package did not load ({type(error).__name__}: {error}): check it with render env lint") from None
    size = sum(int(key["dim"]) for key in core.keys)
    scale = np.maximum(np.abs(core.low), np.abs(core.high))
    if not (np.isfinite(scale).all() and (scale > 0).all()):
        raise Refusal("the package's action bounds are not finite and wider than 0: a policy's action is tanh times its scale")
    try:
        layers, made, facts = (_clone if method == "clone" else _search)(np, params, core, size, scale)
    except rbenv.Unsupported as error:
        raise Failure(str(error)) from None
    doc = policy_file.document(made["kind"], [key["name"] for key in core.keys], made["hidden"], scale,
                               {"mean": [float(v) for v in made["mean"]], "std": [float(v) for v in made["std"]]})
    out = Path("out")
    policy_file.save(np, out, doc, layers)
    digest = hashlib.sha256(json.dumps(doc, sort_keys=True).encode())
    for weight, bias in layers:
        digest.update(np.ascontiguousarray(weight).tobytes() + np.ascontiguousarray(bias).tobytes())
    curve = [float(v) for v in facts.pop("curve")]
    stride = max(1, -(-len(curve) // CURVE_MAX))
    training = {"kind": KIND, "environment": core.env["id"], "policy_kind": made["kind"], "hidden": made["hidden"],
                "observation": doc["obs"], "act_dim": len(scale), "seed": int(params.get("seed", 0)),
                "curve": curve[::stride], "curve_every": stride, "mujoco": mujoco.__version__, "numpy": np.__version__,
                "output_hash": digest.hexdigest(), **facts}
    (out / "training.json").write_text(json.dumps(training, indent=1, sort_keys=True) + "\n")
    return {"method": method, "first": training["first"], "last": training["last"], "improved": training["improved"]}
