"""One step interface, so ``rl.train`` and ``demo.generate`` drive simulators that are not MuJoCo packages.

An environment is either a ``render.robot_env.v1`` package ``.zip`` (``rbenv.Core``) or a ``render.sim_env.v1``
``.json`` naming another simulator's own stepping code. Each adapter answers what the two operations read from a
``Core``: ``reset(seed=)``, ``step(action)`` → (observations by key, reward, terminated, truncated, info with
``success`` and ``diverged``), ``keys``, ``low``, ``high``, ``horizon``, ``frame_skip``, ``success_doc`` (holding
``reward`` when the reward is declared), ``frozen`` (``None``), ``env`` (``id`` and ``control_hz``), and for planning
and recording ``snapshot()``, ``restore(snapshot)`` and ``state_vector()``.

``ADAPTERS`` maps the simulator's operation name to its adapter. Today:

- ``crowd.run``: ``crowd.py``'s own ``setup`` and ``step``. One agent (``control.agent``, default 0) is driven by the
  action, a velocity [vx, vy] in m/s up to ``control.max_speed`` (default 2); every other agent keeps ``crowd.run``'s
  own rule and steers around the driven one as around any neighbour, and is pushed clear of it as of an obstacle. Observations: ``goal`` (the driven agent's goal
  minus its position), ``velocity`` and ``neighbours`` (the four nearest agents' offsets, far ones at ``reach``).
  Reward terms (weights in ``reward``): ``progress`` (metres closer to the goal this step, default 1), ``contact``
  (overlapping neighbours, default 1) and ``effort`` (squared speed, default 0). Success: within ``success_radius``
  (default 0.5 m) of the goal, which ends the episode.

- ``vehicle.run``, ``orbit.run``, ``reduced.thermal``, ``reduced.pour``, ``reduced.scoop``, ``reduced.cloth``,
  ``reduced.soft``, ``reduced.field`` and ``reduced.particles``: the adapters in ``sim_models.py`` (its docstring gives each one's fields, action and gap).

Every adapter also answers ``load_vector(state)`` and ``points()``, so ``record_points`` turns a record's states into
the ``points.npz`` that ``dataset.render`` draws. A simulator another round adds joins by its own adapter class, with
the same attributes.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Mapping

SCHEMA = "render.sim_env.v1"


sys.path.insert(0, str(Path(__file__).parent))
import sim_models  # noqa: E402

Unsupported = sim_models.Unsupported


class CrowdEnv:
    """``crowd.run``'s crowd with one agent under the action."""

    NEIGHBOURS = 4

    def __init__(self, doc: Mapping[str, Any], work: Path) -> None:
        import numpy as np  # noqa: PLC0415

        sys.path.insert(0, str(Path(__file__).parent))
        import crowd  # noqa: PLC0415

        self.np, self.crowd_mod = np, crowd
        work.mkdir(parents=True, exist_ok=True)
        (work / "crowd.json").write_text(json.dumps(doc.get("crowd")))
        try:
            self.crowd = crowd.read_crowd(str(work / "crowd.json"))
        except SystemExit as error:
            raise Unsupported(f"the crowd did not load: {error}") from None
        control = doc.get("control", {})
        self.agent = int(control.get("agent", 0))
        if not 0 <= self.agent < self.crowd["agents"]:
            raise Unsupported(f"control.agent is 0 to {self.crowd['agents'] - 1}")
        top = float(control.get("max_speed", 2.0))
        self.low, self.high = np.full(2, -top), np.full(2, top)
        self.dt, self.reach = float(doc.get("dt", 0.1)), float(doc.get("reach", 2.0))
        self.horizon, self.frame_skip = int(doc.get("horizon", 100)), 1
        weights = {"progress": 1.0, "contact": 1.0, "effort": 0.0, **doc.get("reward", {})}
        self.weights = {k: float(v) for k, v in weights.items()}
        self.success_radius = float(doc.get("success_radius", 0.5))
        self.keys = [{"name": "goal", "dim": 2}, {"name": "velocity", "dim": 2},
                     {"name": "neighbours", "dim": 2 * self.NEIGHBOURS}]
        self.success_doc = {"reward": self.weights, "success": f"within {self.success_radius} m of the goal"}
        self.frozen = None
        self.env = {"id": str(doc.get("id", "crowd")), "control_hz": round(1 / self.dt, 6)}
        self.reset(seed=0)

    def reset(self, seed: Any = None, episode: Any = None) -> dict[str, Any]:
        np = self.np
        if episode is not None:
            raise Unsupported("a crowd environment has no frozen episode list")
        seed = int(np.random.default_rng(seed).integers(2 ** 31)) if seed is not None else 0
        self.state = self.crowd_mod.setup(self.crowd, seed, self.reach)
        self.vel = np.zeros_like(self.state["pos"])
        self.steps = 0
        return self.obs()

    def _gap(self) -> float:
        return float(self.np.linalg.norm(self.state["goal"][self.agent] - self.state["pos"][self.agent]))

    def obs(self) -> dict[str, Any]:
        np, a, pos = self.np, self.agent, self.state["pos"]
        offsets = np.delete(pos, a, axis=0) - pos[a]
        near = np.full((self.NEIGHBOURS, 2), self.reach)
        if len(offsets):
            order = np.argsort(np.linalg.norm(offsets, axis=1))[:self.NEIGHBOURS]
            near[:len(order)] = np.clip(offsets[order], -self.reach, self.reach)
        return {"goal": self.state["goal"][a] - pos[a], "velocity": self.vel[a].copy(), "neighbours": near.ravel()}

    def step(self, action: Any) -> tuple[dict[str, Any], float, bool, bool, dict[str, Any]]:
        np, a = self.np, self.agent
        action = np.clip(np.asarray(action, dtype=float), self.low, self.high)
        before, start = self._gap(), self.state["pos"][a].copy()
        self.vel = self.crowd_mod.step(self.state, self.vel, self.crowd, self.dt, self.reach)
        self.state["pos"][a] = start + action * self.dt          # the driven agent goes where the action says
        x0, y0, x1, y1 = self.crowd["area"]
        r = self.state["radius"][a]
        self.state["pos"][a] = np.clip(self.state["pos"][a], [x0 + r, y0 + r], [x1 - r, y1 - r])
        for cx, cy, cr in self.crowd["obstacles"]:
            d = self.state["pos"][a] - (cx, cy)
            dist = float(np.linalg.norm(d))
            if dist < cr + r:
                self.state["pos"][a] = (cx, cy) + d / max(dist, 1e-9) * (cr + r)
        self.vel[a] = action
        others = np.arange(len(self.state["pos"])) != a        # the crowd yields to the driven body, as to an obstacle
        d = self.state["pos"][others] - self.state["pos"][a]
        dist = np.linalg.norm(d, axis=1)
        reach = self.state["radius"][others] + r
        hit = dist < reach
        if hit.any():
            moved = self.state["pos"][a] + d[hit] / np.maximum(dist[hit], 1e-9)[:, None] * reach[hit][:, None]
            self.state["pos"][np.nonzero(others)[0][hit]] = moved
        gaps = np.linalg.norm(np.delete(self.state["pos"], a, axis=0) - self.state["pos"][a], axis=1)
        contact = int((gaps < np.delete(self.state["radius"], a) + r - 1e-6).sum())
        after = self._gap()
        w = self.weights
        reward = w["progress"] * (before - after) - w["contact"] * contact - w["effort"] * float(action @ action)
        self.steps += 1
        success = after <= self.success_radius
        info = {"success": bool(success), "diverged": False, "contact": contact}
        return self.obs(), float(reward), bool(success), self.steps >= self.horizon, info

    def snapshot(self) -> Any:
        return ({k: v.copy() for k, v in self.state.items()}, self.vel.copy(), self.steps)

    def restore(self, snap: Any) -> None:
        self.state, self.vel, self.steps = {k: v.copy() for k, v in snap[0].items()}, snap[1].copy(), snap[2]

    def state_vector(self) -> Any:
        return self.np.concatenate([self.state["pos"].ravel(), self.vel.ravel()])

    def load_vector(self, vector: Any) -> None:
        vector, n = self.np.asarray(vector, dtype=float), self.state["pos"].size
        if len(vector) != 2 * n:
            raise Unsupported(f"a crowd state has {2 * n} numbers, the record {len(vector)}")
        self.state["pos"] = vector[:n].reshape(self.state["pos"].shape).copy()
        self.vel = vector[n:].reshape(self.vel.shape).copy()

    def points(self) -> tuple[Any, Any, Any]:
        np, pos = self.np, self.state["pos"]
        groups = np.zeros(len(pos), dtype=int)
        groups[self.agent] = 1
        return np.c_[pos, np.zeros(len(pos))], groups, np.asarray(self.state["radius"], dtype=float)


ADAPTERS = {"crowd.run": CrowdEnv, **sim_models.MODELS}


def load(path: Path, work: Path) -> Any:
    """The adapter a ``render.sim_env.v1`` ``.json`` names."""
    try:
        doc = json.loads(path.read_text())
    except (OSError, ValueError) as error:
        raise Unsupported(f"the environment .json did not read ({type(error).__name__})") from None
    if not isinstance(doc, dict) or doc.get("schema") != SCHEMA:
        raise Unsupported(f"an environment .json is a {SCHEMA} document")
    simulator = doc.get("simulator")
    if simulator not in ADAPTERS:
        raise Unsupported(f"simulator {simulator!r} has no step adapter; these do: {', '.join(sorted(ADAPTERS))}")
    return ADAPTERS[simulator](doc, work)


def record_points(env: Any, states: Any) -> dict[str, Any]:
    """``points.npz`` arrays from recorded states [episode, step, n]: points [frame, body, 3], groups, radius and
    ``frame_index`` [frame, 2] (episode, step). Rows padded with NaN after an episode ended are left out."""
    import numpy as np  # noqa: PLC0415

    states = np.asarray(states, dtype=float)
    if states.ndim != 3:
        raise Unsupported("a record holds states [episode, step, n]")
    frames, index, groups, radius = [], [], None, None
    for e in range(states.shape[0]):
        for t in range(states.shape[1]):
            row = states[e, t]
            if not np.all(np.isfinite(row)):
                continue
            env.load_vector(row)
            pts, groups, radius = env.points()
            frames.append(np.asarray(pts, dtype=float))
            index.append((e, t))
    if not frames:
        raise Unsupported("the record holds no finished state")
    return {"points": np.stack(frames), "groups": np.asarray(groups), "radius": np.asarray(radius, dtype=float),
            "frame_index": np.asarray(index, dtype=np.int64)}
