"""``rl.train``: reinforcement learning on CPU in one robot environment package, PPO (on-policy) or SAC (off-policy),
in NumPy with its own small networks and hand-written gradients.

The package (``render.robot_env.v1`` ``.zip``) is loaded by ``rbenv`` beside this file; its reward is the package's
own (reward terms, or 1 at the success predicate). ``algorithm`` ppo collects ``rollout_steps`` control steps a round
from resets drawn from ``seed``, estimates advantages with GAE and takes clipped-surrogate steps with Adam; sac keeps a
replay buffer, two Q networks with slowly following targets and a tuned temperature, and takes one gradient step per
control step after ``warmup`` random steps. Both act through a tanh-squashed Gaussian whose deterministic action is
``tanh(mean) * act_scale``: exactly the shared policy contract, so the trained policy is ``out/policy.json`` with
``out/weights.npz`` (``kind`` mlp, ``W0, b0, ...``, ``obs_norm`` from the observations seen), which ``env.rollout``
runs and ``policy.check`` exports to ONNX. ``out/training.json`` holds the curve (mean episode return of the
deterministic policy on ``eval_episodes`` fixed resets, before training and after each round), the settings, the
versions and ``output_hash``; one machine repeats a call to the bit.

Small networks and one world at a time: this is the CPU method a reviewer can rerun, not a thousand-world GPU run."""
from __future__ import annotations

import hashlib
import json
import math
import sys
import zipfile
from pathlib import Path
from typing import Any, Mapping

KIND = "render.rl_train.v1"
POLICY_KIND = "render.policy.v1"
STEPS_MAX = 2_000_000           # control steps of training a call
PARAMS = {"package", "algorithm", "steps", "seed", "hidden", "rollout_steps", "epochs", "lr", "gamma", "eval_episodes",
          "warmup", "batch", "clip"}


class Absent(Exception):
    pass


class Refusal(Exception):
    pass


class Failure(Exception):
    pass


def _np() -> Any:
    import numpy  # noqa: PLC0415

    return numpy


class MLP:
    """tanh hidden layers, a linear last layer; ``backward`` gives parameter gradients and the input gradient."""

    def __init__(self, sizes: list[int], rng: Any, last_scale: float = 0.01) -> None:
        np = _np()
        self.params = []
        for k, (n_in, n_out) in enumerate(zip(sizes[:-1], sizes[1:])):
            scale = last_scale if k == len(sizes) - 2 else 1.0
            self.params += [rng.standard_normal((n_out, n_in)) * scale * math.sqrt(1.0 / n_in), np.zeros(n_out)]

    def forward(self, x: Any) -> tuple[Any, list[Any]]:
        np = _np()
        acts, h = [x], x
        layers = len(self.params) // 2
        for k in range(layers):
            h = h @ self.params[2 * k].T + self.params[2 * k + 1]
            if k < layers - 1:
                h = np.tanh(h)
            acts.append(h)
        return h, acts

    def backward(self, acts: list[Any], grad: Any) -> tuple[list[Any], Any]:
        grads = [None] * len(self.params)
        layers = len(self.params) // 2
        for k in reversed(range(layers)):
            if k < layers - 1:
                grad = grad * (1.0 - acts[k + 1] ** 2)
            grads[2 * k], grads[2 * k + 1] = grad.T @ acts[k], grad.sum(axis=0)
            grad = grad @ self.params[2 * k]
        return grads, grad


class Adam:
    def __init__(self, params: list[Any], lr: float) -> None:
        np = _np()
        self.params, self.lr, self.t = params, lr, 0
        self.m, self.v = [np.zeros_like(p) for p in params], [np.zeros_like(p) for p in params]

    def step(self, grads: list[Any], clip: float = 1.0) -> None:
        np = _np()
        norm = math.sqrt(sum(float((g * g).sum()) for g in grads))
        scale = min(1.0, clip / (norm + 1e-12))
        self.t += 1
        for p, g, m, v in zip(self.params, grads, self.m, self.v):
            g = g * scale
            m *= 0.9
            m += 0.1 * g
            v *= 0.999
            v += 0.001 * g * g
            p -= self.lr * (m / (1 - 0.9 ** self.t)) / (np.sqrt(v / (1 - 0.999 ** self.t)) + 1e-8)


class Norm:
    """Running mean and spread of the observations (Welford), frozen into the policy file's ``obs_norm``."""

    def __init__(self, size: int) -> None:
        np = _np()
        self.n, self.mean, self.m2 = 0, np.zeros(size), np.zeros(size)

    def add(self, x: Any) -> None:
        self.n += 1
        delta = x - self.mean
        self.mean += delta / self.n
        self.m2 += delta * (x - self.mean)

    def std(self) -> Any:
        np = _np()
        if self.n <= 1:
            return np.ones_like(self.mean)
        s = np.sqrt(np.maximum(self.m2, 0.0) / (self.n - 1))
        return np.where(s > 1e-4 * (1.0 + np.abs(self.mean)), s, 1.0)

    def __call__(self, x: Any) -> Any:
        return (x - self.mean) / self.std()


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


def load_env(path: Path, rbenv: Any) -> Any:
    """A package ``.zip`` as ``rbenv.Core``, or a ``render.sim_env.v1`` ``.json`` as its simulator's adapter."""
    sys.path.insert(0, str(Path(__file__).parent))
    import sim_env  # noqa: PLC0415

    try:
        if path.suffix.lower() == ".json":
            return sim_env.load(path, Path("work/sim"))
        return rbenv.Core(unpack(path, Path("work/package")))
    except (rbenv.Unsupported, sim_env.Unsupported) as error:
        raise Refusal(str(error)) from None
    except (OSError, KeyError, ValueError) as error:
        raise Failure(f"the package did not load ({type(error).__name__}: {error})") from None


class World:
    """One package: flat observations, actions in [-1, 1] scaled to the package's range, resets from a seed."""

    def __init__(self, core: Any, seed: int) -> None:
        np = _np()
        self.core, self.np = core, np
        self.low, self.high = core.low, core.high
        self.centre, self.half = (core.high + core.low) / 2, (core.high - core.low) / 2
        self.seeds = np.random.SeedSequence(seed)
        self.size = sum(int(key["dim"]) for key in core.keys)

    def flat(self, obs: Mapping[str, Any]) -> Any:
        return self.np.concatenate([self.np.asarray(obs[key["name"]], dtype=float) for key in self.core.keys])

    def reset(self, seed: Any = None) -> Any:
        return self.flat(self.core.reset(seed=seed if seed is not None else self.seeds.spawn(1)[0]))

    def step(self, unit: Any) -> tuple[Any, float, bool, bool]:
        obs, reward, terminated, truncated, info = self.core.step(self.centre + self.half * unit)
        return self.flat(obs), float(reward), bool(terminated), bool(truncated)


def _log_prob(np: Any, u: Any, mu: Any, log_std: Any) -> Any:
    return (-0.5 * ((u - mu) / np.exp(log_std)) ** 2 - log_std - 0.5 * math.log(2 * math.pi)).sum(axis=-1)


def evaluate(world: World, act: Any, starts: list[Any]) -> float:
    total = 0.0
    for start in starts:
        obs = world.reset(start)
        for _ in range(world.core.horizon):
            obs, reward, terminated, truncated = world.step(act(obs))
            total += reward
            if terminated or truncated:
                break
    return total / len(starts)


def ppo(world: World, np: Any, rng: Any, opts: Mapping[str, Any], curve: list[float], score: Any) -> tuple[MLP, Norm]:
    a, o = len(world.low), world.size
    actor, critic = MLP([o, *opts["hidden"], a], rng), MLP([o, *opts["hidden"], 1], rng, last_scale=1.0)
    log_std = np.full(a, -0.5)
    norm = Norm(o)
    opt_actor, opt_critic = Adam([*actor.params, log_std], opts["lr"]), Adam(critic.params, opts["lr"])
    obs, done_steps = world.reset(), 0
    gamma, lam, clip = opts["gamma"], 0.95, opts["clip"]
    while done_steps < opts["steps"]:
        n = min(opts["rollout_steps"], opts["steps"] - done_steps)
        xs, us, logps, rewards, values, ends, cuts = (np.zeros((n, o)), np.zeros((n, a)), np.zeros(n), np.zeros(n),
                                                      np.zeros(n + 1), np.zeros(n), np.zeros(n))
        for t in range(n):
            norm.add(obs)
            x = norm(obs)
            mu, _ = actor.forward(x[None])
            u = mu[0] + np.exp(log_std) * rng.standard_normal(a)
            xs[t], us[t], logps[t] = x, u, _log_prob(np, u, mu[0], log_std)
            values[t] = critic.forward(x[None])[0][0, 0]
            obs, rewards[t], terminated, truncated = world.step(np.tanh(u))
            ends[t], cuts[t] = terminated, terminated or truncated
            if terminated or truncated:
                obs = world.reset()
        values[n] = critic.forward(norm(obs)[None])[0][0, 0]
        advantages, running = np.zeros(n), 0.0
        for t in reversed(range(n)):
            following = 0.0 if ends[t] else values[t + 1]
            if cuts[t] and not ends[t]:          # a horizon cut: bootstrap from the state it was cut at (approximately)
                following = values[t]
            delta = rewards[t] + gamma * following - values[t]
            running = delta + gamma * lam * (0.0 if cuts[t] else running)
            advantages[t] = running
        returns = advantages + values[:n]
        advantages = (advantages - advantages.mean()) / (advantages.std() + 1e-8)
        for _ in range(opts["epochs"]):
            for batch in np.array_split(rng.permutation(n), max(1, n // opts["batch"])):
                x, u = xs[batch], us[batch]
                mu, acts = actor.forward(x)
                ratio = np.exp(_log_prob(np, u, mu, log_std) - logps[batch])
                adv = advantages[batch]
                active = np.where(adv >= 0, ratio < 1 + clip, ratio > 1 - clip)
                d_logp = -(active * ratio * adv) / len(batch)
                var = np.exp(2 * log_std)
                g_mu = d_logp[:, None] * (u - mu) / var
                g_log_std = (d_logp[:, None] * ((u - mu) ** 2 / var - 1)).sum(axis=0) - 0.001   # and a small entropy bonus
                grads, _ = actor.backward(acts, g_mu)
                opt_actor.step([*grads, g_log_std])
                np.clip(log_std, -3.0, 0.5, out=log_std)
                v, vacts = critic.forward(x)
                grads, _ = critic.backward(vacts, (v[:, 0] - returns[batch])[:, None] / len(batch))
                opt_critic.step(grads)
        done_steps += n
        curve.append(score(actor, norm))
    return actor, norm


def sac(world: World, np: Any, rng: Any, opts: Mapping[str, Any], curve: list[float], score: Any) -> tuple[MLP, Norm]:
    a, o = len(world.low), world.size
    actor = MLP([o, *opts["hidden"], 2 * a], rng)
    qs = [MLP([o + a, *opts["hidden"], 1], rng, last_scale=1.0) for _ in range(2)]
    targets = [MLP([o + a, *opts["hidden"], 1], rng) for _ in range(2)]
    for q, target in zip(qs, targets):
        target.params = [p.copy() for p in q.params]
    log_alpha, entropy_target = np.zeros(1), -float(a)
    opt_actor, opt_qs = Adam(actor.params, opts["lr"]), [Adam(q.params, opts["lr"]) for q in qs]
    opt_alpha = Adam([log_alpha], opts["lr"])
    norm, size = Norm(o), opts["steps"]
    buf_x, buf_a, buf_r, buf_x2, buf_end = (np.zeros((size, o)), np.zeros((size, a)), np.zeros(size), np.zeros((size, o)),
                                            np.zeros(size))
    gamma, tau, warmup, batch = opts["gamma"], 0.005, opts["warmup"], opts["batch"]
    raw, every = world.reset(), max(1, opts["steps"] // max(1, opts["rounds"]))

    def policy(x: Any) -> tuple[Any, Any, Any, Any, list[Any]]:
        out, acts = actor.forward(x)
        mu, log_std = out[:, :a], np.clip(out[:, a:], -5.0, 1.0)
        eps = rng.standard_normal(mu.shape)
        u = mu + np.exp(log_std) * eps
        act = np.tanh(u)
        logp = _log_prob(np, u, mu, log_std) - np.log(1 - act ** 2 + 1e-6).sum(axis=1)
        return act, logp, eps, log_std, acts

    for t in range(size):
        norm.add(raw)
        x = norm(raw)
        act = rng.uniform(-1, 1, a) if t < warmup else policy(x[None])[0][0]
        nxt, reward, terminated, truncated = world.step(act)
        buf_x[t], buf_a[t], buf_r[t], buf_x2[t], buf_end[t] = raw, act, reward, nxt, terminated
        raw = world.reset() if terminated or truncated else nxt
        if t >= warmup:
            pick = rng.integers(0, t + 1, batch)
            x, x2 = norm(buf_x[pick]), norm(buf_x2[pick])
            alpha = float(np.exp(log_alpha[0]))
            a2, logp2, _, _, _ = policy(x2)
            q_next = np.minimum(*(target.forward(np.hstack([x2, a2]))[0][:, 0] for target in targets))
            y = buf_r[pick] + gamma * (1 - buf_end[pick]) * (q_next - alpha * logp2)
            for q, opt in zip(qs, opt_qs):
                v, acts = q.forward(np.hstack([x, buf_a[pick]]))
                grads, _ = q.backward(acts, (v[:, 0] - y)[:, None] / batch)
                opt.step(grads, clip=10.0)
            act_new, logp, eps, log_std, aacts = policy(x)
            outs = [q.forward(np.hstack([x, act_new])) for q in qs]
            lower = np.argmin(np.stack([out[0][:, 0] for out in outs]), axis=0)
            d_act = np.zeros_like(act_new)
            for k, (q, (v, acts)) in enumerate(zip(qs, outs)):
                _, g_in = q.backward(acts, (lower == k)[:, None].astype(float))
                d_act += g_in[:, o:]
            du = (1 - act_new ** 2)
            sigma_eps = np.exp(log_std) * eps
            g_mu = (alpha * 2 * act_new - d_act * du) / batch
            g_log_std = (alpha * (-1 + 2 * act_new * sigma_eps) - d_act * du * sigma_eps) / batch
            g_log_std = np.where((log_std > -5.0) & (log_std < 1.0), g_log_std, 0.0)
            grads, _ = actor.backward(aacts, np.hstack([g_mu, g_log_std]))
            opt_actor.step(grads)
            opt_alpha.step([np.array([-float((logp + entropy_target).mean())])])
            for q, target in zip(qs, targets):
                for p, tp in zip(q.params, target.params):
                    tp *= 1 - tau
                    tp += tau * p
        if (t + 1) % every == 0:
            curve.append(score(actor, norm))
    return actor, norm


def train(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/policy.json``, ``out/weights.npz`` and ``out/training.json``."""
    unknown = sorted(set(params) - PARAMS)
    if unknown:
        raise Refusal(f"params.{unknown[0]} is not one of rl.train's")
    try:
        import mujoco  # noqa: PLC0415
        np = _np()
    except ImportError as error:
        raise Absent(f"this image has no {error.name}") from None
    sys.path.insert(0, str(Path(__file__).parent))
    import rbenv  # noqa: PLC0415

    algorithm = params.get("algorithm", "ppo")
    if algorithm not in ("ppo", "sac"):
        raise Refusal("params.algorithm is ppo or sac")
    core = load_env(Path(str(params["package"])), rbenv)
    seed = int(params.get("seed", 0))
    opts = {"steps": int(params.get("steps", 20_000)), "hidden": [int(h) for h in params.get("hidden", [32, 32])],
            "rollout_steps": int(params.get("rollout_steps", 1024)), "epochs": int(params.get("epochs", 6)),
            "lr": float(params.get("lr", 3e-4 if algorithm == "sac" else 1e-3)), "gamma": float(params.get("gamma", 0.97)),
            "warmup": int(params.get("warmup", 500)), "batch": int(params.get("batch", 64)),
            "clip": float(params.get("clip", 0.2))}
    if opts["steps"] > STEPS_MAX or opts["steps"] * core.frame_skip > 400_000_000:
        raise Refusal(f"params.steps is at most {STEPS_MAX:,} control steps a call")
    opts["rounds"] = max(1, opts["steps"] // opts["rollout_steps"])
    world = World(core, seed)
    rng = np.random.default_rng(seed)
    starts = np.random.SeedSequence(seed + 1_000_003).spawn(int(params.get("eval_episodes", 5)))
    a = len(core.low)

    def deterministic(actor: MLP, norm: Norm) -> Any:
        return lambda obs: np.tanh(actor.forward(norm(obs)[None])[0][0, :a])

    def score(actor: MLP, norm: Norm) -> float:
        return evaluate(world, deterministic(actor, norm), starts)

    curve: list[float] = []
    zero = MLP([world.size, *opts["hidden"], 2 * a if algorithm == "sac" else a], np.random.default_rng(seed))
    curve.append(score(zero, Norm(world.size)))
    actor, norm = (ppo if algorithm == "ppo" else sac)(world, np, rng, opts, curve, score)
    weights = {}
    for k in range(len(actor.params) // 2):
        w, b = actor.params[2 * k], actor.params[2 * k + 1]
        if k == len(actor.params) // 2 - 1:
            w, b = w[:a], b[:a]          # SAC's last layer also gives log std: the contract keeps the mean
        weights[f"W{k}"], weights[f"b{k}"] = np.ascontiguousarray(w.T), np.ascontiguousarray(b)
    out = Path("out")
    out.mkdir(exist_ok=True)
    np.savez(out / "weights.npz", **weights)
    names = [key["name"] for key in core.keys]
    policy = {"kind": "mlp", "obs": names, "act_dim": a, "hidden": opts["hidden"], "activation": "tanh",
              "weights": "weights.npz", "obs_norm": {"mean": norm.mean.tolist(), "std": norm.std().tolist()},
              "act_scale": world.half.tolist(), "act_offset": world.centre.tolist(), "made_by": "rl.train",
              "contract": POLICY_KIND}
    (out / "policy.json").write_text(json.dumps(policy, indent=1, sort_keys=True) + "\n")
    digest = hashlib.sha256()
    for name in sorted(weights):
        digest.update(name.encode() + np.ascontiguousarray(weights[name]).tobytes())
    report = {"kind": KIND, "algorithm": algorithm, "environment": core.env["id"], "seed": seed,
              "settings": {key: value for key, value in opts.items() if key != "rounds"},
              "curve": curve, "start_return": curve[0], "final_return": curve[-1], "best_return": max(curve),
              "eval_episodes": len(starts), "mujoco": mujoco.__version__, "numpy": np.__version__,
              "output_hash": digest.hexdigest()}
    (out / "training.json").write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
    return {"algorithm": algorithm, "start_return": curve[0], "final_return": curve[-1]}
