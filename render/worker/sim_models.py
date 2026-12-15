"""Step adapters for simulators that are not MuJoCo packages: what ``sim_env`` hands ``rl.train``, ``demo.generate`` and
``dataset.render`` for vehicles, orbits, heated rooms, pouring, scooping grains, cloth, a soft crawler and a
controlled wave or heat field.

Each class answers the ``sim_env`` interface (``reset``, ``step``, ``keys``, ``low``, ``high``, ``horizon``,
``frame_skip``, ``success_doc``, ``frozen``, ``env``, ``snapshot``, ``restore``, ``state_vector``) and two more:
``load_vector(vector)`` puts a recorded state back, and ``points()`` gives the bodies to draw (positions [k, 3],
groups [k], radii [k]), so a record of states becomes a picture.

Shared fields of a ``render.sim_env.v1`` document: ``dt`` (control step, seconds), ``horizon`` (steps), ``tolerance``
(the gap that counts as done), ``hold`` (steps the gap must stay inside it), ``reward`` (weights of the model's
terms; ``progress`` is how much the gap closed this step, ``effort`` the squared action scaled to its range).

- ``vehicle.run`` (``vehicle`` holds a ``render.vehicle.v1`` spec; ``goal`` [x, y(, z)], ``start`` [x, y(, z)],
  ``start_yaw``, ``start_spread`` metres): the same equations ``vehicle.run`` integrates, with the action in place of
  its controller. ``drone``: four rotor thrusts in newtons (motor lag, thrust limit, yaw torque, air drag, wind with
  a seeded gust), plus ground effect by Cheeseman and Bennett's 1955 law when ``control.rotor_radius`` is given;
  ``boat``: Fossen's three-degree-of-freedom hull with added mass, linear and quadratic drag, current, and heave and
  pitch from the buoyancy of the displaced volume under a wave, driven by [surge force, (sway force,) yaw moment];
  ``road``: the Pacejka bicycle driven by [steer, acceleration] with the steering rate limit, on a free road (no
  traffic or signals); ``wheeled``: [speed, yaw rate] (track speeds on soil with ``environment.terrain``). The gap is the distance to ``goal``.
- ``orbit.run`` (``orbit``: ``mu`` 1, ``start_radius`` 1, ``target_radius`` 1.5, ``max_accel`` 0.01,
  ``body_radius`` 0.3, in units where the central body's mu is given): a spacecraft in the central body's point-mass
  field steered by a thrust acceleration [ax, ay]; the gap is |a − target| / target plus the eccentricity, so a
  circular orbit at the target radius closes it. ``fuel`` weighs the velocity change spent.
- ``reduced.thermal`` (``zones``: [{``capacity`` J/K, ``loss`` W/K to outside, ``power_max`` W, ``setpoint`` and
  ``start`` in °C, ``cooling``: true allows negative power}], ``links``: [[i, j, W/K]], ``outside``: {``mean``,
  ``swing``, ``period`` s}): a lumped resistance-capacitance building; the action is each zone's heater power; the gap
  is the largest setpoint error; ``energy`` weighs kilowatt-hours.
- ``reduced.pour`` (``source``: {``radius``, ``height``, ``fill`` share}, ``target``: {``radius``, ``height``,
  ``gap`` from the lip, ``drop`` below it, ``goal`` share of its volume}, ``max_rate`` rad/s): a tilting cylinder whose
  free surface stays level; the volume it can hold at tilt θ is πR²(H − R tan θ) up to tan θ = H / 2R and πR²H² /
  (4R tan θ) beyond (an approximation past that angle); the excess leaves over the lip by the weir law and lands in
  the target when the jet's reach falls within its opening, else it spills. The action is the tilt rate; the gap is
  the target's volume error as a share of its goal; ``spill`` weighs spilled volume. A reduced model, not a fluid.
- ``reduced.scoop`` (``grains`` 100 to 400, ``grain_radius``, ``bin_width``, ``scoop_width``, ``scoop_depth``,
  ``target`` grains): two-dimensional soft-sphere grains (spring and dashpot contacts) settled in a bin and a rigid
  U-shaped scoop moved by a velocity [vx, vy]; the gap counts the grains still to collect plus how far the scoop
  is below its lift height.
- ``reduced.cloth`` (``size`` m, ``nodes`` 4 to 16 a side, ``mass`` kg, ``stiffness`` N/m, ``friction``): a
  mass-spring sheet (stretch, shear, bend) on a table, two grippers holding the corners of its first row moved by
  [v1xyz, v2xyz]; the gap is the mean distance between each node and its mirror across the middle row: a fold
  closes it. No self-collision.
- ``reduced.soft`` (``nodes`` [nx, ny], ``spacing``, ``mass``, ``stiffness``, ``segments``, ``goal`` m,
  ``friction_forward``, ``friction_back``): a planar mass-spring block whose top springs, in ``segments`` groups,
  change rest length by the action (0.7 to 1.3 times) on ground with direction-dependent friction, as scaled
  crawlers have; ``goal`` is how far the centroid must travel along x, and the gap what is left of it.
- ``reduced.field`` (``kind`` wave or heat, ``size`` m, ``nodes`` 8 to 64 a side, ``speed`` m/s for a wave,
  ``diffusivity`` m²/s for heat, ``damping`` 1/s, ``actuators`` [[x, y]] 1 to 16, ``max_amplitude``, ``disturbance``
  {``pos``, ``amplitude``, ``frequency`` Hz, 0 for a steady source}, ``region`` [x0, y0, x1, y1], ``target``): a
  scalar field on a square plate held at zero on its edges (finite differences, explicit substeps inside the
  stability limit), driven by a disturbance and by Gaussian point sources whose strengths are the action: active
  noise or vibration control of a membrane (the gap is the region's rms of u and u_t / omega) or boundary-free heat
  control of a plate (the gap is the region's rms error from ``target``). Observations: ``sensors`` (u at each
  actuator and the region mean), ``rates`` (u_t at each actuator) and ``phase`` of the disturbance.
- ``reduced.particles`` (``particles`` 9 to 100, ``density`` per sigma², ``temperature`` kT/epsilon, ``friction``
  1/tau, ``trap_stiffness`` epsilon/sigma², ``max_speed`` sigma/tau, ``goal`` [x, y] in box units 0 to 1): a
  two-dimensional Lennard-Jones fluid in a periodic box (reduced units: sigma, epsilon, mass and tau all 1; the
  potential cut and shifted at 2.5 sigma), held at its temperature by a Langevin thermostat (BAOAB splitting,
  substeps of at most 0.005 tau), with one tagged particle held in a harmonic optical trap whose centre the action
  moves at [vx, vy]: colloid steering with optical tweezers through a crowd that pushes back. The gap is the
  tagged particle's periodic distance to ``goal`` in sigma. Observations: ``tagged`` (its offset from the trap and
  from the goal), ``trap`` (the trap's offset from the goal) and ``crowd`` (the count of neighbours within 1.5 sigma
  in four quadrants around it). The same Lennard-Jones fluid ``chem.run`` integrates in three dimensions is the
  full-resolution check of a controlled case.

NumPy only, on one thread: a seed repeats to the bit.
"""
from __future__ import annotations

import copy
import math
import os
import sys
from typing import Any, Mapping

import numpy as np

G = 9.81


class Unsupported(Exception):
    """The environment file is not one this interface drives."""


def _num(doc: Mapping[str, Any], key: str, default: float, lo: float, hi: float) -> float:
    value = doc.get(key, default)
    try:
        value = float(value)
    except (TypeError, ValueError):
        raise Unsupported(f"{key} is a number") from None
    if not (math.isfinite(value) and lo <= value <= hi):
        raise Unsupported(f"{key} is {lo:g} to {hi:g}")
    return value


def _part(doc: Mapping[str, Any], key: str) -> dict[str, Any]:
    value = doc.get(key) or {}
    if not isinstance(value, dict):
        raise Unsupported(f"{key} is an object")
    return value


def springs(p: np.ndarray, v: np.ndarray, pairs: np.ndarray, rest: np.ndarray, k: float, c: float) -> np.ndarray:
    """Forces of linear springs with dashpots along each pair."""
    d = p[pairs[:, 1]] - p[pairs[:, 0]]
    length = np.linalg.norm(d, axis=1, keepdims=True)
    u = d / np.maximum(length, 1e-9)
    rel = ((v[pairs[:, 1]] - v[pairs[:, 0]]) * u).sum(axis=1, keepdims=True)
    f = (k * (length - rest[:, None]) + c * rel) * u
    out = np.zeros_like(p)
    np.add.at(out, pairs[:, 0], f)
    np.add.at(out, pairs[:, 1], -f)
    return out


def grid_pairs(nx: int, ny: int, bend: bool) -> np.ndarray:
    """Stretch, shear and (optionally) bend pairs of an nx × ny node grid, node (i, j) at i * ny + j."""
    idx = np.arange(nx * ny).reshape(nx, ny)
    pairs = [np.c_[idx[:-1].ravel(), idx[1:].ravel()], np.c_[idx[:, :-1].ravel(), idx[:, 1:].ravel()],
             np.c_[idx[:-1, :-1].ravel(), idx[1:, 1:].ravel()], np.c_[idx[1:, :-1].ravel(), idx[:-1, 1:].ravel()]]
    if bend:
        pairs += [np.c_[idx[:-2].ravel(), idx[2:].ravel()], np.c_[idx[:, :-2].ravel(), idx[:, 2:].ravel()]]
    return np.concatenate(pairs)


class Model:
    """What every adapter shares: reward terms, the done test, snapshots and recorded states."""

    NAME = ""
    TERMS: dict[str, float] = {"progress": 1.0, "effort": 0.0}
    DT, HORIZON, TOLERANCE, HOLD = 0.1, 200, 0.05, 1
    STATE: tuple[str, ...] = ()

    def __init__(self, doc: Mapping[str, Any], work: Any) -> None:
        self.np = np
        self.dt = _num(doc, "dt", self.DT, 1e-4, 3600.0)
        self.horizon, self.frame_skip = int(_num(doc, "horizon", self.HORIZON, 1, 100_000)), 1
        self.tolerance = _num(doc, "tolerance", self.TOLERANCE, 0.0, 1e9)
        self.hold = int(_num(doc, "hold", self.HOLD, 1, 100_000))
        weights = {**self.TERMS, **_part(doc, "reward")}
        unknown = sorted(set(weights) - set(self.TERMS))
        if unknown:
            raise Unsupported(f"reward.{unknown[0]} is not a term of {self.NAME}; they are {', '.join(self.TERMS)}")
        self.weights = {k: float(v) for k, v in weights.items()}
        self.frozen = None
        self.setup(doc)
        self.scale = np.maximum(np.maximum(np.abs(self.low), np.abs(self.high)), 1e-12)
        self.success_doc = {"reward": self.weights, "success": f"{self.done_text} for {self.hold} step(s)"}
        self.env = {"id": str(doc.get("id", self.NAME)), "control_hz": round(1 / self.dt, 6)}
        self.reset(seed=0)

    # each model fills these in
    def setup(self, doc: Mapping[str, Any]) -> None:
        raise NotImplementedError

    def start(self, rng: np.random.Generator) -> dict[str, Any]:
        raise NotImplementedError

    def advance(self, a: np.ndarray) -> dict[str, float]:
        raise NotImplementedError

    def gap(self) -> float:
        raise NotImplementedError

    def obs(self) -> dict[str, Any]:
        raise NotImplementedError

    def points(self) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        raise NotImplementedError

    def broken(self) -> bool:
        return False

    @property
    def done_text(self) -> str:
        return f"gap at most {self.tolerance:g}"

    def reset(self, seed: Any = None, episode: Any = None) -> dict[str, Any]:
        if episode is not None:
            raise Unsupported(f"a {self.NAME} environment has no frozen episode list")
        self.rng = np.random.default_rng(0 if seed is None else seed if isinstance(seed, np.random.SeedSequence) else int(seed))
        self.s = self.start(self.rng)
        self.steps, self.held = 0, 0
        return self.obs()

    def step(self, action: Any) -> tuple[dict[str, Any], float, bool, bool, dict[str, Any]]:
        a = np.clip(np.asarray(action, dtype=float).reshape(self.low.shape), self.low, self.high)
        before = self.gap()
        extra = self.advance(a)
        finite = all(np.all(np.isfinite(v)) for v in self.s.values() if isinstance(v, np.ndarray))
        diverged = not finite or self.broken()
        after = before if diverged else self.gap()
        w = self.weights
        reward = w["progress"] * (before - after) - w["effort"] * float(((a / self.scale) ** 2).sum())
        reward -= sum(w[k] * v for k, v in extra.items() if k in w)
        self.steps += 1
        self.held = self.held + 1 if (not diverged and after <= self.tolerance) else 0
        success = self.held >= self.hold
        info = {"success": bool(success), "diverged": bool(diverged), "gap": float(after), **extra}
        return self.obs(), float(reward), bool(success or diverged), self.steps >= self.horizon, info

    def snapshot(self) -> Any:
        return copy.deepcopy((self.s, self.steps, self.held, self.rng.bit_generator.state))

    def restore(self, snap: Any) -> None:
        s, self.steps, self.held, state = copy.deepcopy(snap)
        self.s = s
        self.rng.bit_generator.state = state

    def state_vector(self) -> np.ndarray:
        return np.concatenate([np.ravel(np.asarray(self.s[k], dtype=float)) for k in self.STATE])

    def load_vector(self, vector: Any) -> None:
        vector, at = np.asarray(vector, dtype=float), 0
        for k in self.STATE:
            shape = np.shape(self.s[k])
            size = int(np.prod(shape)) if shape else 1
            self.s[k] = vector[at:at + size].reshape(shape).copy() if shape else float(vector[at])
            at += size
        if at != len(vector):
            raise Unsupported(f"a {self.NAME} state has {at} numbers, the record {len(vector)}")


class VehicleModel(Model):
    """``vehicle.run``'s drone, boat, road car or wheeled robot under the action."""

    NAME = "vehicle.run"
    SUB = {"drone": 0.005, "boat": 0.02, "road": 0.01, "wheeled": 0.02}

    def setup(self, doc: Mapping[str, Any]) -> None:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import vehicle as V  # noqa: PLC0415

        self.V = V
        spec = doc.get("vehicle")
        if not isinstance(spec, dict) or spec.get("system") not in V.SYSTEMS:
            raise Unsupported(f"vehicle is a render.vehicle.v1 spec whose system is one of {', '.join(V.SYSTEMS)}")
        if spec.get("traffic") or spec.get("road"):
            raise Unsupported("the vehicle adapter drives a free road: no traffic, lanes or signals")
        try:
            self.r = V.resolve(spec)
        except (V.P.PhysicsFailure, KeyError, TypeError, ValueError) as error:
            raise Unsupported(f"the vehicle did not load: {error}") from None
        system, b = self.r["system"], self.r["body"]
        self.system, self.b = system, b
        dim = 3 if system == "drone" else 2
        goal = doc.get("goal", self.r["path"][-1].tolist() if self.r["path"] is not None else None)
        try:
            self.goal = np.asarray(goal, dtype=float).reshape(dim)
            self.start_at = np.asarray(doc.get("start", [0.0, 0.0, 1.0][:dim]), dtype=float).reshape(dim)
        except (TypeError, ValueError):
            raise Unsupported(f"goal and start are [x, y{', z' if dim == 3 else ''}]") from None
        self.start_yaw = _num(doc, "start_yaw", 0.0, -10.0, 10.0)
        self.spread = _num(doc, "start_spread", 0.0, 0.0, 1000.0)
        if "tolerance" not in doc:
            self.tolerance = 0.2 if system == "drone" else float(self.r["goal_radius"])
        self.sub = max(1, math.ceil(self.dt / self.SUB[system]))
        control = _part(doc, "control")
        if system == "drone":
            self.rotor_radius = _num(control, "rotor_radius", 0.0, 0.0, 1.0)
            self.mix = V.drone_mixer(b)
            self.low, self.high = np.zeros(4), np.full(4, b["thrust_max"])
            self.keys = [{"name": "goal", "dim": 3}, {"name": "velocity", "dim": 3}, {"name": "attitude", "dim": 9},
                         {"name": "rates", "dim": 3}]
            self.STATE = ("p", "v", "R", "w", "T", "gust")
        elif system == "boat":
            sway = b["sway_max"] > 0
            self.low = -np.array([b["thrust_max"], b["sway_max"], b["yaw_max"]] if sway else [b["thrust_max"], b["yaw_max"]])
            self.high = -self.low
            self.keys = [{"name": "goal", "dim": 2}, {"name": "velocity", "dim": 3}]
            self.STATE = ("x", "t", "phase")
        elif system == "road":
            self.low, self.high = np.array([-b["steer_max"], -b["brake_max"]]), np.array([b["steer_max"], b["accel_max"]])
            self.keys = [{"name": "goal", "dim": 2}, {"name": "velocity", "dim": 3}, {"name": "steer", "dim": 1}]
            self.STATE = ("x", "steer")
        else:
            top = b["wheel_speed_max"]
            self.low, self.high = np.array([-top, -2 * top / b["track_width"]]), np.array([top, 2 * top / b["track_width"]])
            self.keys = [{"name": "goal", "dim": 2}, {"name": "velocity", "dim": 2}]
            self.soil = V.soil(b, self.r["terrain"]) if self.r.get("terrain") else None
            self.STATE = ("x", "vt") if self.soil else ("x",)

    @property
    def done_text(self) -> str:
        return f"within {self.tolerance:g} m of the goal"

    def start(self, rng: np.random.Generator) -> dict[str, Any]:
        at = self.start_at + rng.uniform(-self.spread, self.spread, self.start_at.shape)
        yaw = self.start_yaw
        if self.system == "drone":
            c, s = math.cos(yaw), math.sin(yaw)
            hover = self.b["mass"] * G / 4
            return {"p": at, "v": np.zeros(3), "R": np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]]), "w": np.zeros(3),
                    "T": np.full(4, hover), "gust": np.zeros(3)}
        if self.system == "boat":
            draft = self.b["mass"] / (self.V.RHO_WATER * self.b["beam"] * self.b["length"])
            return {"x": np.array([at[0], at[1], yaw, 0, 0, 0, -draft, 0, 0, 0], dtype=float), "t": np.zeros(1),
                    "phase": np.array([rng.uniform(0, 2 * math.pi)])}
        if self.system == "road":
            return {"x": np.array([at[0], at[1], yaw, 0, 0, 0], dtype=float), "steer": np.zeros(1)}
        if getattr(self, "soil", None):
            return {"x": np.array([at[0], at[1], yaw, 0, 0], dtype=float), "vt": np.zeros(2)}
        return {"x": np.array([at[0], at[1], yaw, 0, 0], dtype=float)}

    def advance(self, a: np.ndarray) -> dict[str, float]:
        V, b, s, h = self.V, self.b, self.s, self.dt / self.sub
        for _ in range(self.sub):
            if self.system == "drone":
                tau_g = 2.0
                s["gust"] = s["gust"] - s["gust"] * h / tau_g + self.r["gust_sd"] * math.sqrt(2 * h / tau_g) * self.rng.standard_normal(3)
                factor = 1.0
                if self.rotor_radius > 0:
                    z = max(float(s["p"][2]), self.rotor_radius / 4 + 1e-6)
                    factor = min(1.5, 1.0 / (1.0 - (self.rotor_radius / (4 * z)) ** 2))
                body = dict(b, thrust_max=b["thrust_max"] * factor)
                out = V.drone_step(s, a * factor, body, self.r["wind"] + s["gust"], h, self.mix)
                s.update(out)
            elif self.system == "boat":
                tau = np.array([a[0], a[1], a[2]]) if len(a) == 3 else np.array([a[0], 0.0, a[1]])
                s["x"] = V.boat_step(s["x"], tau, b, self.r["current"], self.r["waves"], float(s["phase"][0]),
                                     float(s["t"][0]), h)
                s["t"] = s["t"] + h
            elif self.system == "road":
                limit = b["steer_rate"] * h
                s["steer"] = s["steer"] + np.clip(a[0] - s["steer"], -limit, limit)
                s["x"] = V.road_step(s["x"], float(s["steer"][0]), float(a[1]), b, h)
            elif getattr(self, "soil", None):
                # tracks on soil: the same Bekker-Wong balance vehicle.run integrates
                s["x"], s["vt"], _ = V.tracked_step(s["x"], s["vt"], float(a[0]), float(a[1]), b, self.r["terrain"],
                                                    self.soil, h)
            else:
                s["x"] = V.wheeled_step(s["x"], float(a[0]), float(a[1]), b, h)
        return {}

    def _where(self) -> np.ndarray:
        return self.s["p"] if self.system == "drone" else self.s["x"][:2]

    def gap(self) -> float:
        return float(np.linalg.norm(self.goal - self._where()))

    def broken(self) -> bool:
        return self.system == "drone" and (self.s["p"][2] < 0 or self.s["R"][2, 2] < 0)

    def obs(self) -> dict[str, Any]:
        s = self.s
        if self.system == "drone":
            return {"goal": self.goal - s["p"], "velocity": s["v"].copy(), "attitude": s["R"].ravel().copy(),
                    "rates": s["w"].copy()}
        x = s["x"]
        c, si = math.cos(x[2]), math.sin(x[2])
        d = self.goal - x[:2]
        body = np.array([c * d[0] + si * d[1], -si * d[0] + c * d[1]])
        if self.system == "boat":
            return {"goal": body, "velocity": x[3:6].copy()}
        if self.system == "road":
            return {"goal": body, "velocity": x[3:6].copy(), "steer": s["steer"].copy()}
        return {"goal": body, "velocity": x[3:5].copy()}

    def points(self) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        at = self._where()
        size = {"drone": self.b.get("arm", 0.2), "boat": self.b.get("length", 4) / 2}.get(self.system, 1.0)
        here = np.array([[at[0], at[1], at[2] if len(at) == 3 else 0.0], [*self.goal[:2], self.goal[2] if len(self.goal) == 3 else 0.0]])
        return here, np.array([0, 1]), np.array([size, size / 2])


class OrbitModel(Model):
    """A spacecraft steered by thrust in a central point-mass field."""

    NAME = "orbit.run"
    TERMS = {"progress": 1.0, "effort": 0.0, "fuel": 0.0}
    DT, HORIZON, TOLERANCE = 0.1, 3000, 0.02
    STATE = ("p", "v")
    SUBSTEPS = 10

    def setup(self, doc: Mapping[str, Any]) -> None:
        o = _part(doc, "orbit")
        self.mu = _num(o, "mu", 1.0, 1e-12, 1e30)
        self.r0 = _num(o, "start_radius", 1.0, 1e-9, 1e15)
        self.r1 = _num(o, "target_radius", 1.5, 1e-9, 1e15)
        self.body = _num(o, "body_radius", 0.3 * min(self.r0, self.r1), 0.0, min(self.r0, self.r1))
        top = _num(o, "max_accel", 0.01 * self.mu / self.r0 ** 2, 0.0, 1e12)
        self.low, self.high = np.full(2, -top), np.full(2, top)
        self.keys = [{"name": "position", "dim": 2}, {"name": "velocity", "dim": 2}, {"name": "orbit", "dim": 2}]
        self.vscale = math.sqrt(self.mu / self.r0)

    @property
    def done_text(self) -> str:
        return f"a circular orbit at radius {self.r1:g} (|a - r| / r + e at most {self.tolerance:g})"

    def start(self, rng: np.random.Generator) -> dict[str, Any]:
        angle = rng.uniform(0, 2 * math.pi)
        p = self.r0 * np.array([math.cos(angle), math.sin(angle)])
        return {"p": p, "v": self.vscale * np.array([-math.sin(angle), math.cos(angle)])}

    def _elements(self) -> tuple[float, float]:
        p, v = self.s["p"], self.s["v"]
        r = float(np.linalg.norm(p))
        energy = float(v @ v) / 2 - self.mu / r
        if energy >= 0:
            return math.inf, math.inf
        h = p[0] * v[1] - p[1] * v[0]
        e = math.sqrt(max(0.0, 1 + 2 * energy * h * h / self.mu ** 2))
        return -self.mu / (2 * energy), e

    def gap(self) -> float:
        a, e = self._elements()
        return abs(a - self.r1) / self.r1 + e if math.isfinite(a) else 1e6

    def advance(self, a: np.ndarray) -> dict[str, float]:
        h = self.dt / self.SUBSTEPS
        p, v = self.s["p"], self.s["v"]

        def acc(q: np.ndarray) -> np.ndarray:
            return -self.mu * q / float(np.linalg.norm(q)) ** 3 + a

        for _ in range(self.SUBSTEPS):
            v = v + acc(p) * h / 2
            p = p + v * h
            v = v + acc(p) * h / 2
        self.s["p"], self.s["v"] = p, v
        return {"fuel": float(np.linalg.norm(a)) * self.dt / self.vscale}

    def broken(self) -> bool:
        r = float(np.linalg.norm(self.s["p"]))
        return r < self.body or r > 20 * max(self.r0, self.r1) or not math.isfinite(self._elements()[0])

    def obs(self) -> dict[str, Any]:
        a, e = self._elements()
        return {"position": self.s["p"] / self.r1, "velocity": self.s["v"] / self.vscale,
                "orbit": np.array([min((a - self.r1) / self.r1, 10.0) if math.isfinite(a) else 10.0, min(e, 10.0)])}

    def points(self) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        return (np.array([[0.0, 0.0, 0.0], [*self.s["p"], 0.0]]), np.array([0, 1]),
                np.array([max(self.body, 0.05 * self.r1), 0.02 * self.r1]))


class ThermalModel(Model):
    """A lumped resistance-capacitance building, one heater per zone."""

    NAME = "reduced.thermal"
    TERMS = {"progress": 1.0, "effort": 0.0, "energy": 0.0}
    DT, HORIZON, TOLERANCE, HOLD = 300.0, 288, 0.5, 6

    def setup(self, doc: Mapping[str, Any]) -> None:
        zones = doc.get("zones")
        if not isinstance(zones, list) or not 1 <= len(zones) <= 64 or not all(isinstance(z, dict) for z in zones):
            raise Unsupported("zones is a list of 1 to 64 {capacity, loss, power_max, setpoint, start}")
        n = len(zones)
        self.cap = np.array([_num(z, "capacity", 2e6, 1.0, 1e12) for z in zones])
        self.loss = np.array([_num(z, "loss", 100.0, 0.0, 1e9) for z in zones])
        top = np.array([_num(z, "power_max", 3000.0, 0.0, 1e9) for z in zones])
        self.setpoint = np.array([_num(z, "setpoint", 21.0, -50, 100) for z in zones])
        self.start_t = np.array([_num(z, "start", 15.0, -50, 100) for z in zones])
        self.low = np.where([bool(z.get("cooling")) for z in zones], -top, 0.0)
        self.high = top
        self.k = np.zeros((n, n))
        for link in doc.get("links") or []:
            try:
                i, j, w = int(link[0]), int(link[1]), float(link[2])
            except (TypeError, ValueError, IndexError):
                raise Unsupported("each link is [zone, zone, W/K]") from None
            if not (0 <= i < n and 0 <= j < n and i != j and w >= 0):
                raise Unsupported("a link joins two different zones with a conductance of 0 or more")
            self.k[i, j] += w
            self.k[j, i] += w
        out = _part(doc, "outside")
        self.out_mean, self.out_swing = _num(out, "mean", 5.0, -60, 60), _num(out, "swing", 5.0, 0, 50)
        self.period = _num(out, "period", 86400.0, 60.0, 1e9)
        stiff = float(np.max((self.loss + self.k.sum(axis=1)) / self.cap))
        self.sub = max(1, math.ceil(self.dt * stiff / 0.2))
        self.keys = [{"name": "error", "dim": n}, {"name": "outside", "dim": 1}, {"name": "clock", "dim": 2}]
        self.STATE = ("T", "t")

    @property
    def done_text(self) -> str:
        return f"every zone within {self.tolerance:g} K of its setpoint"

    def start(self, rng: np.random.Generator) -> dict[str, Any]:
        return {"T": self.start_t + rng.uniform(-0.5, 0.5, len(self.start_t)), "t": np.zeros(1)}

    def _outside(self, t: float) -> float:
        return self.out_mean - self.out_swing * math.cos(2 * math.pi * t / self.period)

    def advance(self, a: np.ndarray) -> dict[str, float]:
        h, T, t = self.dt / self.sub, self.s["T"], float(self.s["t"][0])
        for _ in range(self.sub):
            flow = self.k @ T - self.k.sum(axis=1) * T
            T = T + (a + self.loss * (self._outside(t) - T) + flow) / self.cap * h
            t += h
        self.s["T"], self.s["t"] = T, np.array([t])
        return {"energy": float(np.abs(a).sum()) * self.dt / 3.6e6}

    def gap(self) -> float:
        return float(np.max(np.abs(self.s["T"] - self.setpoint)))

    def obs(self) -> dict[str, Any]:
        t = float(self.s["t"][0])
        phase = 2 * math.pi * t / self.period
        return {"error": self.s["T"] - self.setpoint, "outside": np.array([self._outside(t) - float(self.setpoint.mean())]),
                "clock": np.array([math.sin(phase), math.cos(phase)])}

    def points(self) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        n = len(self.s["T"])
        pts = np.c_[np.arange(n, dtype=float), np.zeros(n), self.s["T"] / 10]
        return pts, np.arange(n), np.full(n, 0.3)


class PourModel(Model):
    """A tilting cylinder pouring into a cup: a reduced model of the free surface and the jet."""

    NAME = "reduced.pour"
    TERMS = {"progress": 1.0, "effort": 0.0, "spill": 10.0}
    DT, HORIZON, TOLERANCE = 0.05, 300, 0.05
    STATE = ("theta", "src", "tgt", "spill", "flow")
    CD = 0.6

    def setup(self, doc: Mapping[str, Any]) -> None:
        src, tgt = _part(doc, "source"), _part(doc, "target")
        self.R, self.H = _num(src, "radius", 0.04, 1e-3, 1.0), _num(src, "height", 0.12, 1e-3, 2.0)
        self.fill = _num(src, "fill", 0.6, 0.0, 1.0)
        self.Rt, self.Ht = _num(tgt, "radius", 0.04, 1e-3, 1.0), _num(tgt, "height", 0.1, 1e-3, 2.0)
        self.lip_gap, self.drop = _num(tgt, "gap", 0.0, 0.0, 1.0), _num(tgt, "drop", 0.1, 0.0, 2.0)
        self.goal = _num(tgt, "goal", 0.5, 0.01, 1.0) * math.pi * self.Rt ** 2 * self.Ht
        if self.goal > self.fill * math.pi * self.R ** 2 * self.H:
            raise Unsupported("the target's goal is more than the source holds")
        top = _num(doc, "max_rate", 1.0, 1e-3, 10.0)
        self.low, self.high = np.array([-top]), np.array([top])
        self.sub = max(1, math.ceil(self.dt / 0.005))
        self.keys = [{"name": "tilt", "dim": 1}, {"name": "fill", "dim": 2}, {"name": "flow", "dim": 1}]

    @property
    def done_text(self) -> str:
        return f"the target within {self.tolerance:.0%} of its goal volume and the pour stopped"

    def start(self, rng: np.random.Generator) -> dict[str, Any]:
        fill = min(1.0, self.fill * (1 + rng.uniform(-0.05, 0.05)))
        return {"theta": 0.0, "src": fill * math.pi * self.R ** 2 * self.H, "tgt": 0.0, "spill": 0.0, "flow": 0.0}

    def held_at(self, theta: float) -> float:
        tan = math.tan(min(max(theta, 0.0), 1.55))
        area = math.pi * self.R ** 2
        if tan <= self.H / (2 * self.R):
            return area * (self.H - self.R * tan)
        return area * self.H ** 2 / (4 * self.R * tan)

    def advance(self, a: np.ndarray) -> dict[str, float]:
        h, s, spilt = self.dt / self.sub, self.s, 0.0
        flow = 0.0
        for _ in range(self.sub):
            s["theta"] = float(np.clip(s["theta"] + a[0] * h, 0.0, 1.55))
            excess = s["src"] - self.held_at(s["theta"])
            flow = 0.0
            if excess > 0:
                head = excess / (math.pi * self.R ** 2 * max(math.cos(s["theta"]), 0.05))
                flow = min(excess / h, self.CD * self.R * math.sqrt(2 * G) * head ** 1.5)
                reach = math.sqrt(2 * G * head) * math.sqrt(2 * self.drop / G)
                caught = self.lip_gap <= reach <= self.lip_gap + 2 * self.Rt
                room = math.pi * self.Rt ** 2 * self.Ht - s["tgt"]
                into = min(flow * h, room) if caught else 0.0
                s["src"] -= flow * h
                s["tgt"] += into
                s["spill"] += flow * h - into
                spilt += flow * h - into
        s["flow"] = flow
        return {"spill": spilt / self.goal}

    def gap(self) -> float:
        error = abs(self.s["tgt"] - self.goal) / self.goal
        return error if self.s["flow"] <= 0 else max(error, self.tolerance * 1.01)

    def obs(self) -> dict[str, Any]:
        s = self.s
        return {"tilt": np.array([s["theta"]]),
                "fill": np.array([s["src"] / (math.pi * self.R ** 2 * self.H), s["tgt"] / self.goal]),
                "flow": np.array([s["flow"] / self.goal])}

    def points(self) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        lip = self.lip_gap + self.Rt
        pts = np.array([[0.0, 0.0, self.drop + self.H / 2], [lip, 0.0, self.Ht / 2]])
        return pts, np.array([0, 1]), np.array([self.R, self.Rt])


class ScoopModel(Model):
    """Soft-sphere grains in a bin and a rigid scoop, in a vertical plane."""

    NAME = "reduced.scoop"
    DT, HORIZON, TOLERANCE = 0.05, 120, 0.0
    STATE = ("p", "v", "c", "cv")
    K, MASS = 200.0, 2e-3

    def setup(self, doc: Mapping[str, Any]) -> None:
        self.n = int(_num(doc, "grains", 100, 10, 400))
        self.r = _num(doc, "grain_radius", 0.006, 1e-4, 0.05)
        self.width = _num(doc, "bin_width", 0.3, 20 * self.r, 5.0)
        self.sw = _num(doc, "scoop_width", 0.06, 4 * self.r, self.width / 2)
        self.sd = _num(doc, "scoop_depth", 0.04, 2 * self.r, 1.0)
        self.target = int(_num(doc, "target", 10, 1, self.n))
        top = _num(doc, "max_speed", 0.3, 0.01, 5.0)
        self.low, self.high = np.full(2, -top), np.full(2, top)
        per_row = max(1, int(self.width / (2 * self.r)) - 1)
        rows = math.ceil(self.n / per_row)
        self.bed = 2 * self.r + (rows - 1) * math.sqrt(3) * self.r + self.r
        self.lift = self.bed + 0.03
        self.c_damp = 2 * 0.3 * math.sqrt(self.K * self.MASS)
        self.sub = max(1, math.ceil(self.dt / (0.1 * math.sqrt(self.MASS / self.K))))
        self.keys = [{"name": "scoop", "dim": 2}, {"name": "scoop_velocity", "dim": 2}, {"name": "held", "dim": 1},
                     {"name": "surface", "dim": 8}]

    @property
    def done_text(self) -> str:
        return f"{self.target} grains in the scoop lifted above {self.lift:.3f} m"

    def start(self, rng: np.random.Generator) -> dict[str, Any]:
        per_row = max(1, int(self.width / (2 * self.r)) - 1)
        i = np.arange(self.n)
        row, col = i // per_row, i % per_row
        x = 2 * self.r + col * 2 * self.r + (row % 2) * self.r
        y = self.r + row * math.sqrt(3) * self.r
        p = np.c_[x, y] + rng.uniform(-0.05, 0.05, (self.n, 2)) * self.r
        return {"p": p, "v": np.zeros((self.n, 2)), "c": np.array([self.width / 2, self.lift]), "cv": np.zeros(2)}

    def _segments(self, c: np.ndarray) -> np.ndarray:
        x0, x1, y0, y1 = c[0] - self.sw / 2, c[0] + self.sw / 2, c[1], c[1] + self.sd
        return np.array([[[x0, y0], [x0, y1]], [[x0, y0], [x1, y0]], [[x1, y0], [x1, y1]]])

    def advance(self, a: np.ndarray) -> dict[str, float]:
        h, s, r, k, cd = self.dt / self.sub, self.s, self.r, self.K, self.c_damp
        p, v, c = s["p"], s["v"], s["c"]
        for _ in range(self.sub):
            c = c + a * h
            c = np.array([np.clip(c[0], self.sw / 2, self.width - self.sw / 2), max(c[1], 0.0)])
            f = np.zeros_like(p)
            f[:, 1] -= self.MASS * G
            d = p[:, None, :] - p[None, :, :]
            dist = np.linalg.norm(d, axis=2)
            np.fill_diagonal(dist, np.inf)
            pen = np.maximum(2 * r - dist, 0.0)
            touching = pen > 0
            if touching.any():
                u = d / np.maximum(dist, 1e-12)[..., None]
                vn = ((v[:, None, :] - v[None, :, :]) * u).sum(axis=2)
                mag = np.where(touching, k * pen - cd * vn, 0.0)
                f += (np.maximum(mag, 0.0)[..., None] * u).sum(axis=1)
            for axis, lo, hi in ((0, 0.0, self.width), (1, 0.0, None)):          # bin floor and walls
                low_pen = np.maximum(lo + r - p[:, axis], 0.0)
                f[:, axis] += np.maximum(k * low_pen - cd * v[:, axis] * (low_pen > 0), 0.0)
                if hi is not None:
                    high_pen = np.maximum(p[:, axis] + r - hi, 0.0)
                    f[:, axis] -= np.maximum(k * high_pen + cd * v[:, axis] * (high_pen > 0), 0.0)
            for (q0, q1) in self._segments(c):                                    # the scoop's three walls
                seg = q1 - q0
                t = np.clip(((p - q0) @ seg) / float(seg @ seg), 0.0, 1.0)
                near = q0 + t[:, None] * seg
                off = p - near
                gap = np.linalg.norm(off, axis=1)
                pen_s = np.maximum(r - gap, 0.0)
                if (pen_s > 0).any():
                    n = off / np.maximum(gap, 1e-12)[:, None]
                    vn = ((v - a) * n).sum(axis=1)
                    f += (np.maximum(k * pen_s - cd * vn, 0.0) * (pen_s > 0))[:, None] * n
            v = v + f / self.MASS * h
            p = p + v * h
        s["p"], s["v"], s["c"], s["cv"] = p, v, c, a.copy()
        return {}

    def _held(self) -> int:
        p, c = self.s["p"], self.s["c"]
        inside = (np.abs(p[:, 0] - c[0]) < self.sw / 2) & (p[:, 1] > c[1]) & (p[:, 1] < c[1] + self.sd)
        return int(inside.sum())

    def gap(self) -> float:
        return max(0, self.target - self._held()) / self.target + 0.5 * max(0.0, self.lift - float(self.s["c"][1])) / self.lift

    def obs(self) -> dict[str, Any]:
        p = self.s["p"]
        edges = np.linspace(0, self.width, 9)
        surface = np.array([p[(p[:, 0] >= lo) & (p[:, 0] < hi), 1].max(initial=0.0) for lo, hi in zip(edges[:-1], edges[1:])])
        return {"scoop": self.s["c"] - np.array([self.width / 2, self.bed]), "scoop_velocity": self.s["cv"].copy(),
                "held": np.array([self._held() / self.target]), "surface": surface - self.bed}

    def points(self) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        p, c = self.s["p"], self.s["c"]
        pts = np.r_[np.c_[p[:, 0], np.zeros(self.n), p[:, 1]], [[c[0], 0.0, c[1]]]]
        return pts, np.r_[np.zeros(self.n, dtype=int), 1], np.r_[np.full(self.n, self.r), self.sw / 2]


class ClothModel(Model):
    """A mass-spring sheet on a table, two grippers on the corners of its first row."""

    NAME = "reduced.cloth"
    DT, HORIZON, TOLERANCE = 0.05, 200, 0.02
    STATE = ("p", "v", "grip")

    def setup(self, doc: Mapping[str, Any]) -> None:
        self.size = _num(doc, "size", 0.3, 0.02, 3.0)
        self.n = int(_num(doc, "nodes", 8, 4, 16))
        self.mass = _num(doc, "mass", 0.1, 1e-3, 10.0) / self.n ** 2
        self.k = _num(doc, "stiffness", 50.0, 1.0, 1e4)
        self.friction = _num(doc, "friction", 5.0, 0.0, 100.0)
        top = _num(doc, "max_speed", 0.3, 0.01, 5.0)
        self.low, self.high = np.full(6, -top), np.full(6, top)
        self.pairs = grid_pairs(self.n, self.n, bend=True)
        self.c = 2 * 0.2 * math.sqrt(self.k * self.mass)
        self.sub = max(1, math.ceil(self.dt / (0.2 * math.sqrt(self.mass / self.k))))
        self.grips = np.array([0, self.n - 1])
        self.keys = [{"name": "grippers", "dim": 6}, {"name": "far_corners", "dim": 6}, {"name": "centroid", "dim": 3}]
        idx = np.arange(self.n * self.n).reshape(self.n, self.n)
        half = self.n // 2
        self.fold = np.c_[idx[:half].ravel(), idx[::-1][:half].ravel()]

    @property
    def done_text(self) -> str:
        return f"folded in half: nodes within {self.tolerance:g} m of their mirrors on average"

    def start(self, rng: np.random.Generator) -> dict[str, Any]:
        g = np.linspace(0, self.size, self.n)
        x, y = np.meshgrid(g, g, indexing="ij")
        p = np.c_[x.ravel(), y.ravel(), np.zeros(self.n * self.n)]
        self.rest = np.linalg.norm(p[self.pairs[:, 1]] - p[self.pairs[:, 0]], axis=1)
        p[:, :2] += rng.uniform(-0.01, 0.01, (len(p), 2)) * self.size / self.n
        return {"p": p, "v": np.zeros_like(p), "grip": p[self.grips].copy()}

    def advance(self, a: np.ndarray) -> dict[str, float]:
        h, s = self.dt / self.sub, self.s
        p, v, grip = s["p"], s["v"], s["grip"]
        vel = a.reshape(2, 3)
        for _ in range(self.sub):
            grip = grip + vel * h
            grip[:, 2] = np.maximum(grip[:, 2], 0.0)
            f = springs(p, v, self.pairs, self.rest, self.k, self.c)
            f[:, 2] -= self.mass * G
            v = (v + f / self.mass * h) * math.exp(-0.5 * h)
            p = p + v * h
            floor = p[:, 2] < 0
            p[floor, 2], v[floor, 2] = 0.0, 0.0
            v[floor, :2] *= math.exp(-self.friction * h)
            p[self.grips], v[self.grips] = grip, vel
        s["p"], s["v"], s["grip"] = p, v, grip
        return {}

    def gap(self) -> float:
        p = self.s["p"]
        return float(np.linalg.norm(p[self.fold[:, 0]] - p[self.fold[:, 1]], axis=1).mean())

    def obs(self) -> dict[str, Any]:
        p, n = self.s["p"], self.n
        return {"grippers": self.s["grip"].ravel().copy(), "far_corners": p[[n * (n - 1), n * n - 1]].ravel().copy(),
                "centroid": p.mean(axis=0)}

    def points(self) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        k = len(self.s["p"])
        groups = np.zeros(k, dtype=int)
        groups[self.grips] = 1
        return self.s["p"].copy(), groups, np.full(k, self.size / self.n / 2)


class SoftModel(Model):
    """A planar mass-spring crawler whose top springs change rest length."""

    NAME = "reduced.soft"
    DT, HORIZON, TOLERANCE = 0.05, 400, 0.01
    STATE = ("p", "v")

    def setup(self, doc: Mapping[str, Any]) -> None:
        nodes = doc.get("nodes", [6, 3])
        try:
            self.nx, self.ny = int(nodes[0]), int(nodes[1])
        except (TypeError, ValueError, IndexError):
            raise Unsupported("nodes is [nx, ny]") from None
        if not (3 <= self.nx <= 20 and 2 <= self.ny <= 8):
            raise Unsupported("nodes is [3 to 20, 2 to 8]")
        self.h0 = _num(doc, "spacing", 0.02, 1e-3, 0.5)
        self.mass = _num(doc, "mass", 0.05, 1e-3, 10.0) / (self.nx * self.ny)
        self.k = _num(doc, "stiffness", 200.0, 1.0, 1e5)
        self.segments = int(_num(doc, "segments", 2, 1, self.nx - 1))
        self.goal_x = _num(doc, "goal", 0.1, -10.0, 10.0)
        self.mu_f, self.mu_b = _num(doc, "friction_forward", 0.5, 0, 100), _num(doc, "friction_back", 5.0, 0, 100)
        self.low, self.high = np.full(self.segments, 0.7), np.full(self.segments, 1.3)
        self.pairs = grid_pairs(self.nx, self.ny, bend=False)
        idx = np.arange(self.nx * self.ny).reshape(self.nx, self.ny)
        top_pairs = np.c_[idx[:-1, -1], idx[1:, -1]]
        self.act = np.array([int(np.where((self.pairs == q).all(axis=1))[0][0]) for q in top_pairs])
        self.group = np.minimum(np.arange(len(self.act)) * self.segments // len(self.act), self.segments - 1)
        self.c = 2 * 0.2 * math.sqrt(self.k * self.mass)
        self.sub = max(1, math.ceil(self.dt / (0.2 * math.sqrt(self.mass / self.k))))
        self.keys = [{"name": "goal", "dim": 1}, {"name": "velocity", "dim": 2}, {"name": "strain", "dim": self.segments}]

    @property
    def done_text(self) -> str:
        return f"the centroid within {self.tolerance:g} m of x = {self.goal_x:g}"

    def start(self, rng: np.random.Generator) -> dict[str, Any]:
        x, y = np.meshgrid(np.arange(self.nx) * self.h0, np.arange(self.ny) * self.h0, indexing="ij")
        p = np.c_[x.ravel(), y.ravel()]
        self.rest = np.linalg.norm(p[self.pairs[:, 1]] - p[self.pairs[:, 0]], axis=1)
        p = p + rng.uniform(-0.01, 0.01, p.shape) * self.h0
        return {"p": p, "v": np.zeros_like(p)}

    def advance(self, a: np.ndarray) -> dict[str, float]:
        h, s = self.dt / self.sub, self.s
        p, v = s["p"], s["v"]
        rest = self.rest.copy()
        rest[self.act] *= a[self.group]
        for _ in range(self.sub):
            f = springs(p, v, self.pairs, rest, self.k, self.c)
            f[:, 1] -= self.mass * G
            v = v + f / self.mass * h
            p = p + v * h
            floor = p[:, 1] < 0
            p[floor, 1], v[floor, 1] = 0.0, 0.0
            mu = np.where(v[floor, 0] > 0, self.mu_f, self.mu_b)
            v[floor, 0] *= np.exp(-mu * G / max(self.h0, 1e-3) * h)
        s["p"], s["v"] = p, v
        s["strain"] = a.copy()
        return {}

    def gap(self) -> float:
        return abs(self._left())

    def _left(self) -> float:
        return self.goal_x - (float(self.s["p"][:, 0].mean()) - float(self.h0 * (self.nx - 1) / 2))

    def obs(self) -> dict[str, Any]:
        return {"goal": np.array([self._left()]), "velocity": self.s["v"].mean(axis=0),
                "strain": self.s.get("strain", np.ones(self.segments)).copy()}

    def points(self) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        p = self.s["p"]
        return np.c_[p[:, 0], np.zeros(len(p)), p[:, 1]], np.zeros(len(p), dtype=int), np.full(len(p), self.h0 / 2)


class FieldModel(Model):
    """A wave or heat field on a square plate steered by point actuators against a disturbance."""

    NAME = "reduced.field"
    DT, HORIZON, TOLERANCE = 0.01, 300, 0.05
    STATE = ("u", "v", "t")

    def setup(self, doc: Mapping[str, Any]) -> None:
        self.kind = str(doc.get("kind", "wave"))
        if self.kind not in ("wave", "heat"):
            raise Unsupported("reduced.field kind is wave or heat")
        self.size = _num(doc, "size", 1.0, 1e-6, 1e6)
        n = int(_num(doc, "nodes", 32, 8, 64))
        self.n, self.dx = n, self.size / (n - 1)
        self.c = _num(doc, "speed", 1.0, 1e-9, 1e9)
        self.alpha = _num(doc, "diffusivity", 0.01, 1e-12, 1e9)
        self.damping = _num(doc, "damping", 0.5 if self.kind == "wave" else 0.0, 0.0, 1e6)
        self.target = _num(doc, "target", 0.0, -1e9, 1e9)
        acts = doc.get("actuators", [[0.5 * self.size, 0.5 * self.size]])
        if not isinstance(acts, list) or not 1 <= len(acts) <= 16:
            raise Unsupported("reduced.field actuators is a list of 1 to 16 [x, y] points on the plate")
        dist = _part(doc, "disturbance")
        self.d_amp = _num(dist, "amplitude", 1.0, 0.0, 1e9)
        self.freq = _num(dist, "frequency", 2.0 if self.kind == "wave" else 0.0, 0.0, 1e6)
        region = doc.get("region", [0.375 * self.size, 0.375 * self.size, 0.625 * self.size, 0.625 * self.size])
        xs = np.linspace(0.0, self.size, n)
        self.X, self.Y = np.meshgrid(xs, xs, indexing="ij")
        try:
            pts = np.asarray(acts, dtype=float).reshape(len(acts), 2)
            dpos = np.asarray(dist.get("pos", [0.2 * self.size, 0.2 * self.size]), dtype=float).reshape(2)
            x0, y0, x1, y1 = (float(v) for v in region)
        except (TypeError, ValueError):
            raise Unsupported("reduced.field actuators and disturbance.pos are [x, y]; region is [x0, y0, x1, y1]") from None
        self.mask = (self.X >= x0) & (self.X <= x1) & (self.Y >= y0) & (self.Y <= y1)
        if not self.mask.any():
            raise Unsupported("reduced.field region holds no grid node")
        self.act_pts = pts
        self.shapes = np.stack([self._bump(p) for p in pts])
        self.d_shape = self._bump(dpos)
        self.idx = [tuple(np.clip(np.rint(p / self.dx).astype(int), 0, n - 1)) for p in pts]
        top = _num(doc, "max_amplitude", 1.0, 0.0, 1e9)
        self.low, self.high = np.full(len(pts), -top), np.full(len(pts), top)
        k = len(pts)
        self.keys = [{"name": "sensors", "dim": k + 1}, {"name": "rates", "dim": k}, {"name": "phase", "dim": 2}]
        h_max = 0.5 * self.dx / self.c if self.kind == "wave" else 0.2 * self.dx ** 2 / self.alpha
        self.sub = int(math.ceil(self.dt / h_max))
        if self.sub > 5000:
            raise Unsupported(f"reduced.field needs {self.sub} substeps a control step; use fewer nodes or a shorter dt")
        self.omega = 2 * math.pi * self.freq if self.freq > 0 else math.pi * self.c / self.size

    def _bump(self, p: np.ndarray) -> np.ndarray:
        w = 1.5 * self.dx
        g = np.exp(-((self.X - p[0]) ** 2 + (self.Y - p[1]) ** 2) / (2 * w * w))
        return g / g.sum() * (1.0 / self.dx ** 2)

    def _lap(self, u: np.ndarray) -> np.ndarray:
        q = np.pad(u, 1)
        return (q[2:, 1:-1] + q[:-2, 1:-1] + q[1:-1, 2:] + q[1:-1, :-2] - 4 * u) / self.dx ** 2

    @property
    def done_text(self) -> str:
        what = "wave energy" if self.kind == "wave" else f"error from {self.target:g}"
        return f"{what} in the region (rms) at most {self.tolerance:g}"

    def start(self, rng: np.random.Generator) -> dict[str, Any]:
        t0 = rng.uniform(0.0, 1.0 / self.freq) if self.freq > 0 else 0.0
        z = np.zeros((self.n, self.n))
        return {"u": z.copy(), "v": z.copy(), "t": np.array([t0])}

    def advance(self, a: np.ndarray) -> dict[str, float]:
        h = self.dt / self.sub
        u, v, t = self.s["u"], self.s["v"], float(self.s["t"][0])
        drive = np.tensordot(a, self.shapes, axes=1)
        for _ in range(self.sub):
            d = self.d_amp * (math.sin(2 * math.pi * self.freq * t) if self.freq > 0 else 1.0) * self.d_shape
            if self.kind == "wave":
                v = v + h * (self.c ** 2 * self._lap(u) - self.damping * v + drive + d)
                v[0, :] = v[-1, :] = v[:, 0] = v[:, -1] = 0.0
                u = u + h * v
            else:
                u = u + h * (self.alpha * self._lap(u) - self.damping * u + drive + d)
                u[0, :] = u[-1, :] = u[:, 0] = u[:, -1] = 0.0
            t += h
        self.s["u"], self.s["v"], self.s["t"] = u, v, np.array([t])
        return {}

    def gap(self) -> float:
        u = self.s["u"][self.mask]
        if self.kind == "wave":
            return float(np.sqrt(np.mean(u ** 2 + (self.s["v"][self.mask] / self.omega) ** 2)))
        return float(np.sqrt(np.mean((u - self.target) ** 2)))

    def obs(self) -> dict[str, Any]:
        u, v = self.s["u"], self.s["v"]
        t = float(self.s["t"][0])
        return {"sensors": np.array([u[i] for i in self.idx] + [float(u[self.mask].mean())]),
                "rates": np.array([v[i] for i in self.idx]),
                "phase": np.array([math.sin(2 * math.pi * self.freq * t), math.cos(2 * math.pi * self.freq * t)])}

    def points(self) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        u = self.s["u"]
        lift = 0.1 * self.size / max(float(np.abs(u).max()), 1e-12) if np.abs(u).max() > 0 else 0.0
        grid = np.c_[self.X.ravel(), self.Y.ravel(), u.ravel() * lift]
        acts = np.c_[self.act_pts, np.zeros(len(self.act_pts))]
        pts = np.r_[grid, acts]
        groups = np.r_[np.zeros(len(grid), dtype=int), np.ones(len(acts), dtype=int)]
        radius = np.r_[np.full(len(grid), 0.3 * self.dx), np.full(len(acts), self.dx)]
        return pts, groups, radius


class ParticleModel(Model):
    """A tagged particle steered by an optical trap through a two-dimensional Lennard-Jones fluid."""

    NAME = "reduced.particles"
    DT, HORIZON, TOLERANCE, HOLD = 0.05, 400, 0.5, 5
    STATE = ("p", "v", "trap")
    CUT = 2.5

    def setup(self, doc: Mapping[str, Any]) -> None:
        self.n = int(_num(doc, "particles", 36, 9, 100))
        rho = _num(doc, "density", 0.4, 0.01, 0.9)
        self.box = math.sqrt(self.n / rho)
        self.kT = _num(doc, "temperature", 1.0, 0.0, 100.0)
        self.gamma = _num(doc, "friction", 1.0, 0.01, 100.0)
        self.k_trap = _num(doc, "trap_stiffness", 20.0, 0.1, 1e4)
        top = _num(doc, "max_speed", 2.0, 1e-3, 100.0)
        goal = doc.get("goal", [0.75, 0.75])
        try:
            self.goal = np.asarray(goal, dtype=float).reshape(2) % 1.0 * self.box
        except (TypeError, ValueError):
            raise Unsupported("reduced.particles goal is [x, y], each a share of the box 0 to 1") from None
        self.sub = int(math.ceil(self.dt / 0.005))
        self.low, self.high = np.full(2, -top), np.full(2, top)
        self.keys = [{"name": "tagged", "dim": 4}, {"name": "trap", "dim": 2}, {"name": "crowd", "dim": 4}]
        self.shift = 4 * (self.CUT ** -12 - self.CUT ** -6)

    @property
    def done_text(self) -> str:
        return f"the tagged particle within {self.tolerance:g} sigma of the goal"

    def _wrap(self, d: np.ndarray) -> np.ndarray:
        return d - self.box * np.rint(d / self.box)

    def _forces(self, p: np.ndarray, trap: np.ndarray) -> np.ndarray:
        d = self._wrap(p[:, None, :] - p[None, :, :])
        r2 = (d ** 2).sum(axis=2)
        np.fill_diagonal(r2, np.inf)
        r2 = np.maximum(r2, 0.64)   # a soft floor at 0.8 sigma keeps a rare deep overlap finite
        inv6 = np.where(r2 < self.CUT ** 2, r2 ** -3, 0.0)
        mag = 24 * (2 * inv6 ** 2 - inv6) / r2
        f = (mag[:, :, None] * d).sum(axis=1)
        f[0] += -self.k_trap * self._wrap(p[0] - trap)
        return f

    def start(self, rng: np.random.Generator) -> dict[str, Any]:
        side = int(math.ceil(math.sqrt(self.n)))
        cell = self.box / side
        grid = np.array([[(i + 0.5) * cell, (j + 0.5) * cell] for i in range(side) for j in range(side)])
        p = grid[rng.permutation(len(grid))[:self.n]] + rng.uniform(-0.05, 0.05, (self.n, 2)) * cell
        v = rng.normal(0.0, math.sqrt(self.kT), (self.n, 2)) if self.kT > 0 else np.zeros((self.n, 2))
        return {"p": p % self.box, "v": v, "trap": p[0].copy()}

    def advance(self, a: np.ndarray) -> dict[str, float]:
        h = self.dt / self.sub
        p, v, trap = self.s["p"], self.s["v"], self.s["trap"]
        c1 = math.exp(-self.gamma * h)
        c2 = math.sqrt((1 - c1 * c1) * self.kT)
        for _ in range(self.sub):
            trap = (trap + a * h) % self.box
            v = v + 0.5 * h * self._forces(p, trap)
            p = p + 0.5 * h * v
            v = c1 * v + c2 * self.rng.normal(size=v.shape)
            p = (p + 0.5 * h * v) % self.box
            v = v + 0.5 * h * self._forces(p, trap)
        self.s["p"], self.s["v"], self.s["trap"] = p, v, trap
        return {}

    def gap(self) -> float:
        return float(np.linalg.norm(self._wrap(self.s["p"][0] - self.goal)))

    def obs(self) -> dict[str, Any]:
        p, trap = self.s["p"], self.s["trap"]
        near = self._wrap(p[1:] - p[0])
        close = near[(near ** 2).sum(axis=1) < 1.5 ** 2]
        quad = [int(((close[:, 0] >= 0) & (close[:, 1] >= 0)).sum()), int(((close[:, 0] < 0) & (close[:, 1] >= 0)).sum()),
                int(((close[:, 0] < 0) & (close[:, 1] < 0)).sum()), int(((close[:, 0] >= 0) & (close[:, 1] < 0)).sum())]
        return {"tagged": np.r_[self._wrap(p[0] - trap), self._wrap(p[0] - self.goal)],
                "trap": self._wrap(trap - self.goal), "crowd": np.asarray(quad, dtype=float)}

    def points(self) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        p = self.s["p"]
        pts = np.r_[np.c_[p, np.zeros(self.n)], np.c_[self.goal[None], [0.0]]]
        groups = np.r_[1, np.zeros(self.n - 1, dtype=int), 2]
        return pts, groups, np.r_[np.full(self.n, 0.5), 0.3]


MODELS = {m.NAME: m for m in (VehicleModel, OrbitModel, ThermalModel, PourModel, ScoopModel, ClothModel, SoftModel,
                                    FieldModel, ParticleModel)}
