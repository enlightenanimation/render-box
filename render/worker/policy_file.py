"""The policy file: a small policy as two files, read by ``env.rollout`` and written by ``policy.train``.

``policy.json`` is ``{"kind": "mlp" | "linear" | "pd_targets", "obs": [observation names in order], "act_dim": n,
"hidden": [..], "activation": "tanh", "weights": "weights.npz", "obs_norm": {"mean": [..], "std": [..]} or null,
"act_scale": [..]}``. ``weights.npz`` holds ``W0, b0, W1, b1, ...``, each ``W`` [inputs, outputs], so a layer is
``x @ W + b``; hidden layers pass through tanh, and the action is tanh(last layer) times ``act_scale``. ``linear`` is
the same with no hidden layer. ``pd_targets`` holds ``targets`` [step, act_dim] in ``policy.json`` and no weights: the
row of the control step is the action, the last row held. NumPy alone; nothing here runs the caller's code."""
from __future__ import annotations

import json
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any

KIND = "render.policy.v1"
KINDS = ("mlp", "linear", "pd_targets")
WEIGHTS = "weights.npz"


class Unreadable(Exception):
    """The policy files do not say a policy this reader runs."""


def forward(np: Any, layers: Sequence[tuple[Any, Any]], x: Any) -> Any:
    """tanh of every layer, the last included: the action before ``act_scale``."""
    for weight, bias in layers:
        x = np.tanh(x @ weight + bias)
    return x


def document(kind: str, obs: Sequence[str], hidden: Sequence[int], act_scale: Sequence[float],
             obs_norm: Mapping[str, Any] | None) -> dict[str, Any]:
    return {"kind": kind, "obs": list(obs), "act_dim": len(act_scale), "hidden": [int(h) for h in hidden],
            "activation": "tanh", "weights": WEIGHTS, "obs_norm": obs_norm, "act_scale": [float(v) for v in act_scale]}


def save(np: Any, out: Path, doc: Mapping[str, Any], layers: Sequence[tuple[Any, Any]]) -> None:
    out.mkdir(parents=True, exist_ok=True)
    (out / "policy.json").write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    arrays: dict[str, Any] = {}
    for index, (weight, bias) in enumerate(layers):
        arrays[f"W{index}"], arrays[f"b{index}"] = np.asarray(weight, dtype=np.float64), np.asarray(bias, dtype=np.float64)
    np.savez(out / WEIGHTS, **arrays)


def load(np: Any, path: Path, weights: Path | None, keys: Sequence[Mapping[str, Any]], action_size: int
         ) -> Callable[[int, Mapping[str, Any]], Any]:
    """``act(step, obs)`` for a policy file against an environment's observation keys and action size."""
    try:
        doc = json.loads(Path(path).read_text())
    except (OSError, ValueError) as error:
        raise Unreadable(f"policy.json did not read: {error}") from None
    if not isinstance(doc, dict) or doc.get("kind") not in KINDS:
        raise Unreadable(f"policy.json kind is not one of {', '.join(KINDS)}")
    if int(doc.get("act_dim", -1)) != action_size:
        raise Unreadable(f"policy.json act_dim is {doc.get('act_dim')} and the environment's action has {action_size} numbers")
    if doc["kind"] == "pd_targets":
        table = np.asarray(doc.get("targets", []), dtype=float)
        if table.ndim != 2 or not len(table) or table.shape[1] != action_size or not np.isfinite(table).all():
            raise Unreadable(f"policy.json targets is not a table [step, {action_size}] of numbers")
        return lambda step, obs: table[min(step, len(table) - 1)]
    if doc.get("activation", "tanh") != "tanh":
        raise Unreadable("policy.json activation is not tanh")
    width = {str(key["name"]): int(key["dim"]) for key in keys}
    names = [str(name) for name in doc.get("obs", [])]
    missing = [name for name in names if name not in width]
    if not names or missing:
        raise Unreadable(f"policy.json obs names {missing[0] if missing else 'nothing'}: the environment observes "
                         f"{', '.join(width)}")
    size = sum(width[name] for name in names)
    if weights is None:
        raise Unreadable(f"a {doc['kind']} policy needs its weights: give params.weights ({doc.get('weights', WEIGHTS)})")
    hidden = [int(h) for h in doc.get("hidden", [])] if doc["kind"] == "mlp" else []
    shape = [size, *hidden, action_size]
    with np.load(weights) as columns:
        if sorted(columns.files) != sorted(f"{letter}{i}" for i in range(len(shape) - 1) for letter in "Wb"):
            raise Unreadable(f"weights.npz holds {', '.join(sorted(columns.files))}: W0, b0 to W{len(shape) - 2}, b{len(shape) - 2} "
                             "for this policy.json")
        layers = [(np.asarray(columns[f"W{i}"], dtype=float), np.asarray(columns[f"b{i}"], dtype=float))
                  for i in range(len(shape) - 1)]
    for index, (weight, bias) in enumerate(layers):
        if weight.shape != (shape[index], shape[index + 1]) or bias.shape != (shape[index + 1],) \
                or not (np.isfinite(weight).all() and np.isfinite(bias).all()):
            raise Unreadable(f"W{index} is {list(weight.shape)} and b{index} {list(bias.shape)}: "
                             f"[{shape[index]}, {shape[index + 1]}] and [{shape[index + 1]}] of finite numbers")
    scale = np.asarray(doc.get("act_scale", []), dtype=float)
    if scale.shape != (action_size,) or not np.isfinite(scale).all():
        raise Unreadable(f"policy.json act_scale is not {action_size} numbers")
    offset = (np.asarray(doc["act_offset"], dtype=float)
              if "act_offset" in doc and doc["act_offset"] is not None else np.zeros(action_size, dtype=float))
    if offset.shape != (action_size,) or not np.isfinite(offset).all():
        raise Unreadable(f"policy.json act_offset is not {action_size} numbers")
    norm = doc.get("obs_norm")
    mean = np.asarray(norm["mean"], dtype=float) if norm else np.zeros(size)
    std = np.asarray(norm["std"], dtype=float) if norm else np.ones(size)
    if mean.shape != (size,) or std.shape != (size,) or not (std > 0).all():
        raise Unreadable(f"policy.json obs_norm mean and std are not {size} numbers with every std above 0")

    def act(step: int, obs: Mapping[str, Any]) -> Any:
        x = np.concatenate([np.asarray(obs[name], dtype=float).reshape(width[name]) for name in names])
        return forward(np, layers, (x - mean) / std) * scale + offset
    return act
