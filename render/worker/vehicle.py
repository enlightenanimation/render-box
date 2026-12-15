"""``vehicle.run``: rows of one vehicle driven by its own closed-loop controller: a car on a road with traffic and
signals, a wheeled or tracked robot, a boat in waves and current, or a quadrotor in wind.

    python vehicle.py drive <spec json>

The LLM writes ``vehicle.json`` (``render.vehicle.v1``)::

    {"schema": "render.vehicle.v1", "system": "road" | "wheeled" | "boat" | "drone",
     "body": {...}, "controller": {"kind": ...}, "path": [[x, y(, z)], ...], "loop": false, "speed": 10,
     "goal_radius": 1.0, "road": {"lanes": [{"id", "points": [[x, y], ...], "width": 3.5}],
                                  "signals": [{"lane", "s", "green", "red", "offset"}]},
     "ego_lane": "l0", "traffic": [{"lane", "s", "v", "length"}],
     "environment": {"current": [vx, vy], "waves": {"height", "period", "direction"},
                     "wind": [vx, vy, vz], "gust_sd": 0.5,
                     "terrain": {"kc", "kphi", "n", "c", "phi_deg", "K", "lateral_mu"}},
     "objective": {"measure": "tracking_rms_m", "goal": "min"}}

Models (SI units, z up, yaw from +x):

* ``road``: a dynamic bicycle (x, y, yaw, vx, vy, yaw rate) whose front and rear tyres follow Pacejka's magic formula
  (``B``, ``C``, ``E``, peak ``mu`` times the axle load), blended to the kinematic bicycle below 2 m/s, with steering
  angle and rate limits, aerodynamic drag and rolling resistance. Traffic follows its lane by the intelligent driver
  model (Treiber, Hennecke and Helbing 2000), stopping at red signals and behind the car ahead (the ego car included).
  Controllers: ``pure_pursuit`` (default) or ``mpc`` (a linear time-varying model-predictive steering law on the
  kinematic bicycle's path errors, solved in closed form each step, then clipped), each with a speed law that keeps
  the intelligent driver model's gap to the car or red signal ahead.
* ``wheeled``: a differential-drive or tracked body: wheel speed and acceleration limits and a track ``slip`` that
  takes a share of the commanded yaw rate (0 for wheels). Controller ``pure_pursuit``. With ``environment.terrain``
  the body is a tracked vehicle on deformable soil: each track (``contact_length`` by ``contact_width``, half of
  ``mass``) sinks by Bekker's pressure-sinkage law z = (p / (kc / b + kphi))^(1/n), pays the compaction resistance
  b (kc / b + kphi) z^(n+1) / (n+1), and pulls by the Janosi-Hanamoto shear law
  (A c + W tan phi)(1 - K / (i L) (1 - exp(-i L / K))) at its own slip i, so the tracks are speed-commanded and the
  hull's speed and yaw rate follow from the force and moment balance (implicit each step), turning against a skid
  moment lateral_mu W L / 4. Defaults are Wong's dry sand (kc 990 N/m^(n+1), kphi 1528430 N/m^(n+2), n 1.1, c 1040 Pa,
  phi 28 degrees, K 0.025 m). Soil that resists more than the tracks can pull leaves the vehicle immobilised.
* ``boat``: Fossen's three-degree-of-freedom surface model (surge, sway, yaw) with added mass, linear and quadratic
  drag, the Coriolis terms of both, and drag computed on the velocity relative to a uniform current; plus heave and
  pitch from the buoyancy of the hull's displaced volume (a box hull cut in 16 stations) under a regular deep-water
  wave. Controllers: ``los`` (integral line-of-sight guidance, which crabs into a current, with a heading PD law and
  a surge PI law) or ``station`` (PD on position and heading, which needs ``sway_max``).
* ``drone``: a rigid quadrotor in the X form: four rotors whose thrust lags its command (``motor_tau``) and is
  clipped at ``thrust_max``, yaw torque in proportion to thrust, linear drag on the air-relative velocity, and wind as
  a mean plus a seeded Ornstein-Uhlenbeck gust. Controller ``cascade``: a position PD law with the reference's
  acceleration fed forward, a geometric attitude law on SO(3) (Lee, Leok and McClamroch 2010) and the mixer. The
  reference is the path at ``speed`` or a ``trajectory`` input (``render.trajectory.v1`` from ``plan.motion``).

Rows differ by ``seed`` (gusts and wave phase) and, with a ``vary`` input (``[{"name": "body.mass", "lo", "hi"}]``,
dotted names into the spec), by a stratified sample of those values: a design scored under its controller, one row a
design. The report names the best row by ``objective`` and ranks each varied name by its rank correlation with it.

Outputs: ``out/rows.npz`` (``row_id``, ``t``, ``state`` [row, sample, x y z roll pitch yaw speed], ``reference``
[row, sample, xyz], ``traffic`` [row, sample, car, xy] when there is traffic, ``values`` [row, varied name]),
``out/measures.json``, ``out/report.json`` and for ``export_row`` ``out/cache/tracks.json`` (``render.tracks.v1``: the
vehicle and each traffic car) for previs to place a model along. NumPy on one thread: a seed repeats to the bit.
"""
from __future__ import annotations

import json
import math
import os
import sys
import time
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import physics as P  # noqa: E402
import sim_cache as SC  # noqa: E402

SCHEMA = "render.vehicle.v1"
SYSTEMS = ("road", "wheeled", "boat", "drone")
CONTROLLERS = {"road": ("pure_pursuit", "mpc"), "wheeled": ("pure_pursuit",), "boat": ("los", "station"),
               "drone": ("cascade",)}
ROWS_MAX = 64
STEPS_MAX = 200_000
TRAFFIC_MAX = 64
WORK_MAX = 30_000_000
VARY_MAX = 16
G = 9.81
RHO_WATER = 1025.0
STATIONS = 16

BODY = {
    "road": {"mass": 1500.0, "iz": 2250.0, "lf": 1.2, "lr": 1.6, "width": 1.8, "length": 4.5, "mu": 1.0, "B": 10.0,
             "C": 1.9, "E": 0.97, "steer_max": 0.6, "steer_rate": 1.2, "accel_max": 3.0, "brake_max": 8.0,
             "drag": 0.4, "rolling": 0.015},
    "wheeled": {"track_width": 0.5, "wheel_speed_max": 1.5, "accel_max": 1.0, "slip": 0.0, "radius": 0.35,
                "mass": 60.0, "iz": 6.0, "contact_length": 0.6, "contact_width": 0.15},
    "boat": {"mass": 180.0, "length": 4.0, "beam": 1.5, "height": 0.8, "iz": 240.0, "added_surge": 0.05,
             "added_sway": 0.8, "added_yaw": 0.3, "drag_lin": [20.0, 80.0, 60.0], "drag_quad": [15.0, 120.0, 80.0],
             "thrust_max": 400.0, "yaw_max": 300.0, "sway_max": 0.0},
    "drone": {"mass": 1.0, "arm": 0.17, "inertia": [0.0082, 0.0082, 0.0149], "thrust_max": 6.0, "yaw_ratio": 0.016,
              "motor_tau": 0.03, "drag": 0.25},
}
GAINS = {
    "pure_pursuit": {"lookahead": 4.0, "lookahead_gain": 0.4, "speed_gain": 1.0},
    "mpc": {"horizon": 20, "q_lat": 1.0, "q_yaw": 2.0, "r_steer": 4.0, "speed_gain": 1.0},
    "los": {"lookahead": 8.0, "sigma": 0.2, "kp_yaw": 400.0, "kd_yaw": 300.0, "kp_u": 300.0, "ki_u": 30.0},
    "station": {"kp": [200.0, 200.0, 300.0], "kd": [300.0, 300.0, 250.0]},
    "cascade": {"kp": [6.0, 6.0, 8.0], "kd": [4.0, 4.0, 5.0], "kr": [100.0, 100.0, 25.0], "kw": [14.0, 14.0, 8.0]},
}
TERRAIN = {"kc": 990.0, "kphi": 1528430.0, "n": 1.1, "c": 1040.0, "phi_deg": 28.0, "K": 0.025, "lateral_mu": 0.5}
IDM = {"v0": 13.9, "T": 1.5, "a": 1.4, "b": 2.0, "s0": 2.0, "delta": 4.0}


def _num(v: Any, what: str) -> float:
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(float(v)):
        P.fail(f"{what} is a finite number")
    return float(v)


def _points(v: Any, dim: int, what: str, least: int = 2) -> np.ndarray:
    try:
        a = np.asarray(v, dtype=np.float64)
    except (TypeError, ValueError):
        a = np.zeros(0)
    if a.ndim != 2 or a.shape[0] < least or a.shape[1] not in (dim, 3 if dim == 2 else dim) or \
            not np.isfinite(a).all():
        P.fail(f"{what} is a list of at least {least} [x, y{', z' if dim == 3 else ''}] points")
    return a[:, :dim].copy()


class Polyline:
    """A path by arc length: nearest point, the point ``s`` metres on, heading and curvature there."""

    def __init__(self, pts: np.ndarray, loop: bool = False):
        if loop and np.linalg.norm(pts[0] - pts[-1]) > 1e-9:
            pts = np.vstack([pts, pts[:1]])
        seg = np.diff(pts, axis=0)
        keep = np.r_[True, np.linalg.norm(seg, axis=1) > 1e-9]
        self.p = pts[keep]
        if len(self.p) < 2:
            P.fail("a path needs two distinct points")
        self.seg = np.diff(self.p, axis=0)
        self.len = np.linalg.norm(self.seg, axis=1)
        self.s = np.r_[0.0, np.cumsum(self.len)]
        self.total = float(self.s[-1])
        self.loop = loop

    def project(self, q: np.ndarray) -> tuple[float, float]:
        """Arc length of the nearest point and the signed lateral offset (left positive) in the xy plane."""
        d = q[None, :2] - self.p[:-1, :2]
        sg = self.seg[:, :2]
        ll = np.maximum((sg ** 2).sum(1), 1e-18)
        u = np.clip((d * sg).sum(1) / ll, 0.0, 1.0)
        near = self.p[:-1, :2] + u[:, None] * sg
        dist = np.linalg.norm(q[None, :2] - near, axis=1)
        i = int(np.argmin(dist))
        cross = sg[i, 0] * d[i, 1] - sg[i, 1] * d[i, 0]
        return float(self.s[i] + u[i] * self.len[i]), float(math.copysign(dist[i], cross) if cross else dist[i])

    def at(self, s: float) -> np.ndarray:
        s = s % self.total if self.loop else min(max(s, 0.0), self.total)
        i = int(np.clip(np.searchsorted(self.s, s, side="right") - 1, 0, len(self.len) - 1))
        return self.p[i] + (s - self.s[i]) / self.len[i] * self.seg[i]

    def heading(self, s: float) -> float:
        s = s % self.total if self.loop else min(max(s, 0.0), self.total)
        i = int(np.clip(np.searchsorted(self.s, s, side="right") - 1, 0, len(self.len) - 1))
        return math.atan2(self.seg[i, 1], self.seg[i, 0])

    def curvature(self, s: float, h: float = 1.0) -> float:
        a, b = self.heading(s - h), self.heading(s + h)
        return _wrap(b - a) / (2 * h)


def _wrap(a: float) -> float:
    return (a + math.pi) % (2 * math.pi) - math.pi


def _set(doc: dict, name: str, value: float) -> None:
    keys = name.split(".")
    if keys[0] not in ("body", "controller", "environment") or len(keys) < 2:
        P.fail(f"vary name {name!r} starts with body., controller. or environment.")
    cur = doc
    for k in keys[:-1]:
        cur = cur.setdefault(k, {})
        if not isinstance(cur, dict):
            P.fail(f"vary name {name!r} does not name a number in the spec")
    leaf = keys[-1]
    if leaf[-2:] in ("_0", "_1", "_2") and isinstance(cur.get(leaf[:-2]), list):
        cur[leaf[:-2]] = list(cur[leaf[:-2]])
        cur[leaf[:-2]][int(leaf[-1])] = value
    else:
        cur[leaf] = value


def read_vehicle(path: str) -> dict[str, Any]:
    try:
        doc = json.loads(Path(path).read_text())
    except (OSError, ValueError) as e:
        P.fail(f"params.vehicle is not a readable .json: {e}")
    if not isinstance(doc, dict) or doc.get("schema") != SCHEMA:
        P.fail(f"params.vehicle must say \"schema\": \"{SCHEMA}\"")
    system = doc.get("system")
    if system not in SYSTEMS:
        P.fail(f"vehicle.system is one of {', '.join(SYSTEMS)}")
    return doc


def resolve(doc: Mapping[str, Any]) -> dict[str, Any]:
    """The spec with every default filled in and checked: what a row runs."""
    system = doc["system"]
    body = dict(BODY[system])
    for k, v in (doc.get("body") or {}).items():
        if k not in body:
            P.fail(f"vehicle.body.{k} is not a {system} parameter; they are {', '.join(sorted(body))}")
        body[k] = [_num(x, f"vehicle.body.{k}") for x in v] if isinstance(body[k], list) else _num(v, f"vehicle.body.{k}")
    ctrl_doc = dict(doc.get("controller") or {})
    kind = ctrl_doc.pop("kind", CONTROLLERS[system][0])
    if kind not in CONTROLLERS[system]:
        P.fail(f"a {system} controller.kind is one of {', '.join(CONTROLLERS[system])}")
    gains = dict(GAINS[kind])
    for k, v in ctrl_doc.items():
        if k not in gains:
            P.fail(f"controller.{k} is not a {kind} gain; they are {', '.join(sorted(gains))}")
        gains[k] = [_num(x, f"controller.{k}") for x in v] if isinstance(gains[k], list) else _num(v, f"controller.{k}")
    env = dict(doc.get("environment") or {})
    dim = 3 if system == "drone" else 2
    road = doc.get("road") or {}
    lanes = {}
    for ln in road.get("lanes") or []:
        if not isinstance(ln, dict) or not isinstance(ln.get("id"), str):
            P.fail("each road lane is {\"id\", \"points\", \"width\"}")
        lanes[ln["id"]] = {"line": Polyline(_points(ln.get("points"), 2, f"lane {ln['id']} points")),
                           "width": _num(ln.get("width", 3.5), "lane width")}
    if system != "road" and (lanes or doc.get("traffic")):
        P.fail("road lanes and traffic belong to a road vehicle")
    loop = bool(doc.get("loop", False))
    if doc.get("ego_lane") is not None:
        if doc["ego_lane"] not in lanes:
            P.fail("vehicle.ego_lane names one of road.lanes")
        path = lanes[doc["ego_lane"]]["line"].p
    elif doc.get("path") is not None:
        path = _points(doc["path"], dim, "vehicle.path", 1 if kind in ("station", "cascade") else 2)
    else:
        path = None
    signals = []
    for sg in road.get("signals") or []:
        if sg.get("lane") not in lanes:
            P.fail("each signal names a lane of road.lanes")
        signals.append({"lane": sg["lane"], "s": _num(sg.get("s"), "signal s"), "green": _num(sg.get("green", 20), "green"),
                        "red": _num(sg.get("red", 20), "red"), "offset": _num(sg.get("offset", 0), "offset")})
    traffic = []
    for car in doc.get("traffic") or []:
        if car.get("lane") not in lanes:
            P.fail("each traffic car names a lane of road.lanes")
        traffic.append({"lane": car["lane"], "s": _num(car.get("s", 0), "traffic s"), "v": _num(car.get("v", 10), "traffic v"),
                        "length": _num(car.get("length", 4.5), "traffic length"),
                        "v0": _num(car.get("v0", IDM["v0"]), "traffic v0")})
    if len(traffic) > TRAFFIC_MAX:
        P.fail(f"at most {TRAFFIC_MAX} traffic cars")
    terrain = None
    if env.get("terrain") is not None:
        if system != "wheeled" or not isinstance(env["terrain"], dict):
            P.fail("environment.terrain is an object, and soft soil belongs to a wheeled (tracked) vehicle")
        terrain = dict(TERRAIN)
        for k, v in env["terrain"].items():
            if k not in terrain:
                P.fail(f"environment.terrain.{k} is not a soil parameter; they are {', '.join(sorted(terrain))}")
            terrain[k] = _num(v, f"environment.terrain.{k}")
        if not (terrain["kc"] >= 0 and terrain["kphi"] >= 0 and terrain["kc"] + terrain["kphi"] > 0 and terrain["n"] > 0
                and terrain["c"] >= 0 and 0 <= terrain["phi_deg"] < 90 and terrain["K"] > 0 and terrain["lateral_mu"] >= 0):
            P.fail("environment.terrain: kc, kphi, c and lateral_mu at least 0, n and K above 0, phi_deg 0 to 90")
        if not (body["mass"] > 0 and body["iz"] > 0 and body["contact_length"] > 0 and body["contact_width"] > 0):
            P.fail("a tracked vehicle on soil has mass, iz, contact_length and contact_width above 0")
    objective = doc.get("objective") or {}
    return {"terrain": terrain, "system": system, "kind": kind, "body": body, "gains": gains, "path": path, "loop": loop,
            "speed": _num(doc.get("speed", 1.0 if system == "wheeled" else 2.0 if system == "drone" else 10.0), "speed"),
            "goal_radius": _num(doc.get("goal_radius", 1.0), "goal_radius"), "lanes": lanes,
            "ego_lane": doc.get("ego_lane"), "signals": signals, "traffic": traffic,
            "current": np.asarray(env.get("current", [0.0, 0.0]), dtype=np.float64)[:2],
            "waves": env.get("waves"), "wind": np.asarray(env.get("wind", [0.0, 0.0, 0.0]), dtype=np.float64)[:3],
            "gust_sd": _num(env.get("gust_sd", 0.0), "gust_sd"),
            "objective": {"measure": objective.get("measure", "tracking_rms_m"), "goal": objective.get("goal", "min")},
            "start": doc.get("start")}


# -- traffic and signals ------------------------------------------------------------------------------------------

def signal_red(sg: Mapping[str, float], t: float) -> bool:
    return ((t + sg["offset"]) % (sg["green"] + sg["red"])) >= sg["green"]


def idm_accel(v: float, v0: float, gap: float, dv: float) -> float:
    """The intelligent driver model's acceleration at speed ``v`` with ``gap`` metres to a leader closing at ``dv``."""
    s_star = IDM["s0"] + max(0.0, v * IDM["T"] + v * dv / (2 * math.sqrt(IDM["a"] * IDM["b"])))
    free = 1.0 - (v / max(v0, 0.1)) ** IDM["delta"]
    return IDM["a"] * (free - (s_star / max(gap, 0.1)) ** 2) if math.isfinite(gap) else IDM["a"] * free


def leader_gap(lane_line: Polyline, s: float, cars: Sequence[tuple[float, float, float]], stops: Sequence[float]) -> tuple[float, float]:
    """Gap (bumper to bumper) and leader speed among ``cars`` (s, v, half length) and stop lines ahead on one lane."""
    gap, lv = math.inf, 0.0
    for cs, cv, half in cars:
        d = cs - s
        if lane_line.loop:
            d %= lane_line.total
        if 1e-6 < d and d - half < gap:
            gap, lv = d - half - 2.25, cv
    for st in stops:
        d = st - s
        if 0.0 <= d < gap + 2.25:
            gap, lv = d - 2.25, 0.0
    return gap, lv


# -- the four bodies ----------------------------------------------------------------------------------------------

def pacejka(alpha: np.ndarray | float, fz: float, b: Mapping[str, float]) -> float:
    ba = b["B"] * alpha
    return float(b["mu"] * fz * math.sin(b["C"] * math.atan(ba - b["E"] * (ba - math.atan(ba)))))


def road_step(x: np.ndarray, steer: float, accel: float, b: Mapping[str, float], dt: float) -> np.ndarray:
    """x = [px, py, yaw, vx, vy, r]."""
    px, py, yaw, vx, vy, r = x
    m, lf, lr = b["mass"], b["lf"], b["lr"]
    fx = m * accel - b["drag"] * vx * abs(vx) - b["rolling"] * m * G * math.tanh(vx)
    fx = max(-b["mu"] * m * G, min(b["mu"] * m * G, fx))
    if vx < 2.0:
        beta = math.atan(lr / (lf + lr) * math.tan(steer))
        vx_n = max(0.0, vx + fx / m * dt)
        yaw_n = yaw + vx_n / lr * math.sin(beta) * dt
        out = np.array([px + vx_n * math.cos(yaw_n + beta) * dt, py + vx_n * math.sin(yaw_n + beta) * dt, yaw_n,
                        vx_n, vx_n * math.sin(beta), vx_n / lr * math.sin(beta)])
        return out
    fzf, fzr = m * G * lr / (lf + lr), m * G * lf / (lf + lr)
    af = steer - math.atan2(vy + lf * r, vx)
    ar = -math.atan2(vy - lr * r, vx)
    fyf, fyr = pacejka(af, fzf, b), pacejka(ar, fzr, b)
    dvx = fx / m - fyf * math.sin(steer) / m + vy * r
    dvy = (fyf * math.cos(steer) + fyr) / m - vx * r
    dr = (lf * fyf * math.cos(steer) - lr * fyr) / b["iz"]
    vx, vy, r = vx + dvx * dt, vy + dvy * dt, r + dr * dt
    yaw += r * dt
    return np.array([px + (vx * math.cos(yaw) - vy * math.sin(yaw)) * dt,
                     py + (vx * math.sin(yaw) + vy * math.cos(yaw)) * dt, yaw, vx, vy, r])


def wheeled_step(x: np.ndarray, v_cmd: float, w_cmd: float, b: Mapping[str, float], dt: float) -> np.ndarray:
    """x = [px, py, yaw, v, w]; wheel speeds clipped, then acceleration limited, then track slip."""
    half = b["track_width"] / 2
    vl, vr = v_cmd - w_cmd * half, v_cmd + w_cmd * half
    top = max(abs(vl), abs(vr), 1e-12)
    if top > b["wheel_speed_max"]:
        vl, vr = vl * b["wheel_speed_max"] / top, vr * b["wheel_speed_max"] / top
    v_t, w_t = (vl + vr) / 2, (vr - vl) / (2 * half)
    dv = max(-b["accel_max"] * dt, min(b["accel_max"] * dt, v_t - x[3]))
    dw = max(-2 * b["accel_max"] / half * dt, min(2 * b["accel_max"] / half * dt, w_t - x[4]))
    v, w = x[3] + dv, x[4] + dw
    yaw = x[2] + w * (1.0 - b["slip"]) * dt
    return np.array([x[0] + v * math.cos(yaw) * dt, x[1] + v * math.sin(yaw) * dt, yaw, v, w])


def soil(b: Mapping[str, float], t: Mapping[str, float]) -> dict[str, float]:
    """One track's sinkage, compaction resistance and shear limit on Bekker-Wong soil (half the weight a track)."""
    w = b["mass"] * G / 2
    width, length = b["contact_width"], b["contact_length"]
    k = t["kc"] / width + t["kphi"]
    z = (w / (width * length) / k) ** (1.0 / t["n"])
    return {"weight": w, "sinkage": z, "resistance": width * k * z ** (t["n"] + 1) / (t["n"] + 1),
            "limit": width * length * t["c"] + w * math.tan(math.radians(t["phi_deg"]))}


def track_pull(slip: float, sl: Mapping[str, float], length: float, k_shear: float) -> float:
    """Janosi-Hanamoto: the shear a track develops over its length at slip ``slip`` (signed)."""
    a = abs(slip) * length / k_shear
    share = a / 2 if a < 1e-6 else 1.0 - (1.0 - math.exp(-a)) / a
    return math.copysign(sl["limit"] * share, slip)


def track_slip(vt: float, vs: float) -> float:
    return max(-1.0, min(1.0, (vt - vs) / max(abs(vt), abs(vs), 1e-3)))


def tracked_step(x: np.ndarray, vt: np.ndarray, v_cmd: float, w_cmd: float, b: Mapping[str, float],
                 t: Mapping[str, float], sl: Mapping[str, float], dt: float) -> tuple[np.ndarray, np.ndarray, tuple]:
    """x = [px, py, yaw, v, w]; vt = [left, right] track speeds, which follow the clipped command at accel_max.
    The hull's v and w then solve the backward-Euler force and moment balance by Newton's method."""
    half = b["track_width"] / 2
    vl, vr = v_cmd - w_cmd * half, v_cmd + w_cmd * half
    top = max(abs(vl), abs(vr), 1e-12)
    if top > b["wheel_speed_max"]:
        vl, vr = vl * b["wheel_speed_max"] / top, vr * b["wheel_speed_max"] / top
    step = b["accel_max"] * dt
    vt = vt + np.clip(np.array([vl, vr]) - vt, -step, step)
    m, iz, length = b["mass"], b["iz"], b["contact_length"]
    skid = t["lateral_mu"] * m * G * length / 4

    def resid(v: float, w: float) -> np.ndarray:
        fl = track_pull(track_slip(vt[0], v - w * half), sl, length, t["K"])
        fr = track_pull(track_slip(vt[1], v + w * half), sl, length, t["K"])
        return np.array([m * (v - x[3]) / dt - (fl + fr - 2 * sl["resistance"] * math.tanh(v / 1e-3)),
                         iz * (w - x[4]) / dt - ((fr - fl) * half - skid * math.tanh(w / 1e-3))])

    z = np.array([x[3], x[4]], dtype=np.float64)
    for _ in range(40):
        r = resid(*z)
        if abs(r[0]) < 1e-9 * m and abs(r[1]) < 1e-9 * iz:
            break
        jac = np.empty((2, 2))
        for j in range(2):
            e = np.zeros(2)
            e[j] = 1e-7 * max(1.0, abs(z[j]))
            jac[:, j] = (resid(*(z + e)) - r) / e[j]
        try:
            dz = np.linalg.solve(jac, -r)
        except np.linalg.LinAlgError:
            break
        z = z + np.clip(dz, -0.5, 0.5)
    v, w = float(z[0]), float(z[1])
    yaw = x[2] + w * dt
    slips = (track_slip(vt[0], v - w * half), track_slip(vt[1], v + w * half))
    return np.array([x[0] + v * math.cos(yaw) * dt, x[1] + v * math.sin(yaw) * dt, yaw, v, w]), vt, slips


def wave_height(xy: np.ndarray, t: float, waves: Mapping[str, Any] | None, phase: float) -> np.ndarray:
    if not waves:
        return np.zeros(len(xy))
    a = float(waves.get("height", 0.0)) / 2
    period = max(float(waves.get("period", 4.0)), 0.5)
    w = 2 * math.pi / period
    k = w * w / G
    d = float(waves.get("direction", 0.0))
    return a * np.cos(k * (xy[:, 0] * math.cos(d) + xy[:, 1] * math.sin(d)) - w * t + phase)


def boat_step(x: np.ndarray, tau: np.ndarray, b: Mapping[str, Any], current: np.ndarray, waves: Any, phase: float,
              t: float, dt: float) -> np.ndarray:
    """x = [px, py, yaw, u, v, r, z, zdot, pitch, pitchdot]: (u, v, r) is the velocity relative to the water (Fossen's
    irrotational-current form), so the ground moves at R (u, v) plus the current; z is the keel's height (negative:
    below still water)."""
    px, py, yaw, u, v, r, z, zd, th, thd = x
    m = b["mass"]
    m11, m22, m33 = m * (1 + b["added_surge"]), m * (1 + b["added_sway"]), b["iz"] * (1 + b["added_yaw"])
    ur, vr = u, v
    dl, dq = b["drag_lin"], b["drag_quad"]
    damp = np.array([(dl[0] + dq[0] * abs(ur)) * ur, (dl[1] + dq[1] * abs(vr)) * vr, (dl[2] + dq[2] * abs(r)) * r])
    cor = np.array([-m22 * vr * r, m11 * ur * r, (m22 - m11) * ur * vr])
    acc = (tau - damp - cor) / np.array([m11, m22, m33])
    u, v, r = u + acc[0] * dt, v + acc[1] * dt, r + acc[2] * dt
    yaw += r * dt
    c, s = math.cos(yaw), math.sin(yaw)
    px += (c * u - s * v + current[0]) * dt
    py += (s * u + c * v + current[1]) * dt
    # heave and pitch: buoyancy of the displaced volume, station by station, under the wave
    L, B, H = b["length"], b["beam"], b["height"]
    xi = (np.arange(STATIONS) + 0.5) / STATIONS * L - L / 2
    pts = np.c_[px + xi * c, py + xi * s]
    keel = z + xi * math.sin(th)
    depth = np.clip(wave_height(pts, t, waves, phase) - keel, 0.0, H)
    f = RHO_WATER * G * B * depth * (L / STATIONS)
    iy = m * (L * L + H * H) / 12
    zeta_z, zeta_t = 2 * 0.3 * math.sqrt(RHO_WATER * G * B * L * m), 2 * 0.3 * math.sqrt(RHO_WATER * G * B * L ** 3 / 12 * iy)
    zdd = (f.sum() - m * G - zeta_z * zd) / (m * 1.5)
    thdd = ((f * xi).sum() * math.cos(th) - zeta_t * thd) / (iy * 1.5)
    zd += zdd * dt
    thd += thdd * dt
    return np.array([px, py, yaw, u, v, r, z + zd * dt, zd, th + thd * dt, thd])


def _hat(w: np.ndarray) -> np.ndarray:
    return np.array([[0.0, -w[2], w[1]], [w[2], 0.0, -w[0]], [-w[1], w[0], 0.0]])


def _expm(w: np.ndarray) -> np.ndarray:
    th = float(np.linalg.norm(w))
    if th < 1e-12:
        return np.eye(3) + _hat(w)
    k = _hat(w / th)
    return np.eye(3) + math.sin(th) * k + (1 - math.cos(th)) * k @ k


def drone_mixer(b: Mapping[str, Any]) -> np.ndarray:
    """Rotor thrusts to [total, roll torque, pitch torque, yaw torque] for the X form (rotors 0..3 at 45, 135, 225,
    315 degrees, spinning +, -, +, -)."""
    a = b["arm"] / math.sqrt(2)
    k = b["yaw_ratio"]
    return np.array([[1, 1, 1, 1], [a, a, -a, -a], [-a, a, a, -a], [-k, k, -k, k]], dtype=np.float64)


def drone_step(x: dict, thrust_cmd: np.ndarray, b: Mapping[str, Any], wind: np.ndarray, dt: float, mix: np.ndarray) -> dict:
    tm = x["T"] + (np.clip(thrust_cmd, 0.0, b["thrust_max"]) - x["T"]) * min(1.0, dt / max(b["motor_tau"], 1e-4))
    w4 = mix @ tm
    R, om = x["R"], x["w"]
    J = np.asarray(b["inertia"])
    f = R[:, 2] * w4[0] - b["drag"] * (x["v"] - wind) - np.array([0, 0, b["mass"] * G])
    v = x["v"] + f / b["mass"] * dt
    tau = w4[1:]
    om = om + (tau - np.cross(om, J * om)) / J * dt
    R = R @ _expm(om * dt)
    u, _, vt = np.linalg.svd(R)
    return {"p": x["p"] + v * dt, "v": v, "R": u @ vt, "w": om, "T": tm}


# -- references and controllers -----------------------------------------------------------------------------------

def pursuit(line: Polyline, pos: np.ndarray, yaw: float, s_near: float, look: float) -> float:
    """Pure-pursuit curvature toward the point ``look`` metres past the nearest point."""
    tgt = line.at(s_near + look)
    dx, dy = tgt[0] - pos[0], tgt[1] - pos[1]
    ly = -math.sin(yaw) * dx + math.cos(yaw) * dy
    d2 = max(dx * dx + dy * dy, 1e-9)
    return 2 * ly / d2


def mpc_steer(line: Polyline, s: float, lat: float, yaw_err: float, v: float, b: Mapping[str, float],
              g: Mapping[str, float], dt_c: float) -> float:
    """One step of a linear time-varying MPC on the kinematic bicycle's path errors: e' = v sin(psi_e),
    psi_e' = v/L tan(delta) - v kappa, linearised, horizon N, unconstrained quadratic solved in closed form."""
    n = int(g["horizon"])
    L = b["lf"] + b["lr"]
    v = max(v, 1.0)
    A = np.array([[1.0, v * dt_c], [0.0, 1.0]])
    Bm = np.array([0.0, v / L * dt_c])
    x0 = np.array([lat, yaw_err])
    # stacked prediction X = Sx x0 + Su U + Sk (curvature as a known disturbance)
    Sx = np.zeros((2 * n, 2))
    Su = np.zeros((2 * n, n))
    Sk = np.zeros(2 * n)
    pw = [np.eye(2)]
    for i in range(n):
        pw.append(A @ pw[-1])
        Sx[2 * i:2 * i + 2] = pw[-1]
    for i in range(n):
        kap = line.curvature(s + v * dt_c * i)
        # the curvature is a known disturbance, fed forward with the steering that holds it: U is the correction
        w = np.array([0.0, -v * kap * dt_c]) + Bm * math.atan(L * kap)
        for j in range(i, n):
            Su[2 * j:2 * j + 2, i] = pw[j - i] @ Bm
            Sk[2 * j:2 * j + 2] += pw[j - i] @ w
    Q = np.kron(np.eye(n), np.diag([g["q_lat"], g["q_yaw"]]))
    D = np.eye(n) - np.eye(n, k=-1)
    Rm = g["r_steer"] * (D.T @ D) + 1e-3 * np.eye(n)
    H = Su.T @ Q @ Su + Rm
    f = Su.T @ Q @ (Sx @ x0 + Sk)
    U = -np.linalg.solve(H, f)
    return float(U[0] + math.atan(L * line.curvature(s)))


def reference_3d(line: Polyline, traj: Mapping[str, np.ndarray] | None, t: float, speed: float):
    if traj is not None:
        tt = traj["t"]
        i = int(np.clip(np.searchsorted(tt, t, side="right") - 1, 0, len(tt) - 1))
        return traj["p"][i], traj["v"][i], traj["a"][i]
    total_t = line.total / max(speed, 1e-6)
    s = min(t, total_t) * speed
    p = line.at(s)
    i = int(np.clip(np.searchsorted(line.s, s, side="right") - 1, 0, len(line.len) - 1))
    v = line.seg[i] / line.len[i] * speed if t < total_t else np.zeros(3)
    return p, v, np.zeros(3)


def read_trajectory(path: str) -> dict[str, np.ndarray]:
    try:
        doc = json.loads(Path(path).read_text())
    except (OSError, ValueError) as e:
        P.fail(f"params.trajectory is not a readable .json: {e}")
    if doc.get("schema") != "render.trajectory.v1":
        P.fail("params.trajectory must say \"schema\": \"render.trajectory.v1\" (plan.motion's out/trajectory.json)")
    out = {k: np.asarray(doc.get(k), dtype=np.float64) for k in ("t", "p", "v", "a")}
    if out["p"].ndim != 2 or out["p"].shape[1] != 3 or any(len(out[k]) != len(out["t"]) for k in ("p", "v", "a")):
        P.fail("a drone trajectory has t and p, v, a as [x, y, z] samples of the same length")
    return out


# -- one row --------------------------------------------------------------------------------------------------------

def run_row(cfg: Mapping[str, Any], seed: int, steps: int, stride: int, dt: float,
            traj: Mapping[str, np.ndarray] | None) -> dict[str, Any]:
    rng = np.random.default_rng(seed)
    system, b, g = cfg["system"], cfg["body"], cfg["gains"]
    dim = 3 if system == "drone" else 2
    path = cfg["path"]
    if path is None and traj is None:
        P.fail("a vehicle needs a path, an ego_lane or (a drone) a trajectory")
    line = Polyline(path if path is not None else traj["p"][::max(1, len(traj["p"]) // 200)], cfg["loop"]) \
        if (path is None or len(path) >= 2) else None
    goal = (path[-1] if path is not None else traj["p"][-1]).astype(np.float64)
    nsample = steps // stride + 1
    state = np.zeros((nsample, 7), dtype=np.float64)
    ref = np.zeros((nsample, 3), dtype=np.float64)
    ncar = len(cfg["traffic"])
    tr_xy = np.zeros((nsample, ncar, 2), dtype=np.float64)
    phase = float(rng.uniform(0, 2 * math.pi))
    gust = np.zeros(3)
    err, lat_acc, slip, tilt, sat, margin, gaps = [], [], [], [], 0, [], []
    collisions, off_road, red_run, energy = 0, 0, 0, 0.0
    lap_time, reached_t = None, None
    cars = [dict(c) for c in cfg["traffic"]]
    start = cfg.get("start")
    # initial state on the path's start, facing along it
    p0 = (line.p[0] if line is not None else goal).copy()
    yaw0 = line.heading(0.0) if line is not None else 0.0
    if start is not None:
        sp = np.asarray(start, dtype=np.float64)
        p0[:min(len(sp), dim)] = sp[:dim]
        if len(sp) > dim:
            yaw0 = float(sp[dim])
    if system == "road":
        x = np.array([p0[0], p0[1], yaw0, cfg["speed"] * 0.0, 0.0, 0.0])
    elif system == "wheeled":
        x = np.array([p0[0], p0[1], yaw0, 0.0, 0.0])
        vt, track_slips = np.zeros(2), []
        sl = soil(b, cfg["terrain"]) if cfg.get("terrain") else None
    elif system == "boat":
        draft = b["mass"] / (RHO_WATER * b["length"] * b["beam"])
        x = np.array([p0[0], p0[1], yaw0, 0.0, 0.0, 0.0, -draft, 0.0, 0.0, 0.0])
        ilos = 0.0
        u_int = 0.0
        zs = []
        pitches = []
    else:
        mix = drone_mixer(b)
        inv_mix = np.linalg.inv(mix)
        hover = b["mass"] * G / 4
        x = {"p": p0.astype(np.float64), "v": np.zeros(3), "R": np.eye(3), "w": np.zeros(3), "T": np.full(4, hover)}
        if b["mass"] * G > 4 * b["thrust_max"]:
            P.fail("the drone cannot hover: mass times g is above four times thrust_max")
    s_prog, laps, steer = 0.0, 0, 0.0
    for k in range(steps + 1):
        t = k * dt
        if system == "road":
            pos, yaw, v = x[:2], x[2], float(math.hypot(x[3], x[4]))
            s_near, lat = line.project(pos)
            look = g.get("lookahead", 4.0) + g.get("lookahead_gain", 0.4) * v
            if cfg["kind"] == "mpc":
                steer_t = mpc_steer(line, s_near, lat, _wrap(yaw - line.heading(s_near)), v, b, g, 0.1)
            else:
                steer_t = math.atan(pursuit(line, pos, yaw, s_near, look) * (b["lf"] + b["lr"]))
            stops = [sg["s"] for sg in cfg["signals"] if sg["lane"] == cfg["ego_lane"] and signal_red(sg, t)]
            ahead = []
            for c in cars:
                cp = cfg["lanes"][c["lane"]]["line"].at(c["s"])
                cs, cl = line.project(cp)
                if abs(cl) < 2.0:
                    ahead.append((cs, c["v"], c["length"] / 2))
            gap, lv = leader_gap(line, s_near, ahead, stops)
            v_goal = 0.0 if (not cfg["loop"] and line.total - s_near < cfg["goal_radius"]) else cfg["speed"]
            acc = min(g["speed_gain"] * (v_goal - v), idm_accel(v, max(cfg["speed"], 0.1), gap, v - lv))
            acc = max(-b["brake_max"], min(b["accel_max"], acc))
            steer = float(np.clip(steer_t, steer - b["steer_rate"] * dt, steer + b["steer_rate"] * dt))
            steer = float(np.clip(steer, -b["steer_max"], b["steer_max"]))
            for sg in cfg["signals"]:
                if sg["lane"] == cfg["ego_lane"] and signal_red(sg, t):
                    if s_prog < sg["s"] <= s_near and k:
                        red_run += 1
            x = road_step(x, steer, acc, b, dt)
            lat_acc.append(abs(x[3] * x[5]))
            slip.append(abs(math.atan2(x[4], max(abs(x[3]), 0.1))))
            if abs(lat) > cfg["lanes"][cfg["ego_lane"]]["width"] / 2 if cfg["ego_lane"] else False:
                off_road += 1
            energy += abs(acc * v) * b["mass"] * dt
            # traffic: IDM along each lane; leaders are cars ahead on the lane and the ego car near it
            new = []
            for i, c in enumerate(cars):
                cl = cfg["lanes"][c["lane"]]["line"]
                same = [(o["s"], o["v"], o["length"] / 2) for j, o in enumerate(cars) if j != i and o["lane"] == c["lane"]]
                es, elat = cl.project(x[:2])
                if abs(elat) < 2.0:
                    same.append((es, float(x[3]), b["length"] / 2))
                st = [sg["s"] for sg in cfg["signals"] if sg["lane"] == c["lane"] and signal_red(sg, t)
                      and sg["s"] - c["s"] > c["v"] * c["v"] / (2 * IDM["b"] * 2) - 1]
                gp, lv2 = leader_gap(cl, c["s"], same, st)
                a = idm_accel(c["v"], c["v0"], gp, c["v"] - lv2)
                nv = max(0.0, c["v"] + max(-9.0, a) * dt)
                new.append(dict(c, v=nv, s=c["s"] + nv * dt))
            cars = new
            pos2 = x[:2]
            for c in cars:
                cp = cfg["lanes"][c["lane"]]["line"].at(c["s"])
                d = float(np.linalg.norm(cp - pos2)) - (b["length"] + c["length"]) / 2
                gaps.append(d)
                if d < -1.0:
                    collisions += 1
            s_after, _ = line.project(x[:2])
            if cfg["loop"] and s_after < s_prog - line.total / 2:
                laps += 1
                lap_time = lap_time or t
            s_prog = s_after
            e = abs(line.project(x[:2])[1])
            pose = [x[0], x[1], 0.0, 0.0, 0.0, x[2], v]
            refp = line.at(s_near)
            refp = [refp[0], refp[1], 0.0]
        elif system == "wheeled":
            pos, yaw = x[:2], x[2]
            s_near, lat = line.project(pos)
            look = g["lookahead"] + g["lookahead_gain"] * abs(x[3])
            curv = pursuit(line, pos, yaw, s_near, look)
            done = not cfg["loop"] and np.linalg.norm(pos - goal[:2]) < cfg["goal_radius"]
            v_cmd = 0.0 if done else cfg["speed"]
            if sl is not None:
                before = vt
                x, vt, ts = tracked_step(x, vt, v_cmd, v_cmd * curv, b, cfg["terrain"], sl, dt)
                # slip while the tracks hold their speed: the soil's own balance, not the hull's start-up
                if abs(vt).max() > 1e-6 and np.abs(vt - before).max() < 0.5 * b["accel_max"] * dt:
                    track_slips.append(max(abs(ts[0]), abs(ts[1])))
            else:
                x = wheeled_step(x, v_cmd, v_cmd * curv, b, dt)
            e = abs(line.project(x[:2])[1])
            energy += abs(x[3]) * dt
            pose = [x[0], x[1], 0.0, 0.0, 0.0, x[2], x[3]]
            refp = list(line.at(s_near)) + [0.0]
        elif system == "boat":
            pos, yaw = x[:2], x[2]
            c_, s_ = math.cos(yaw), math.sin(yaw)
            vc = cfg["current"]
            ground = np.array([x[3] + c_ * vc[0] + s_ * vc[1], x[4] - s_ * vc[0] + c_ * vc[1], x[5]])
            if cfg["kind"] == "station":
                err_w = goal[:2] - pos
                eb = np.array([c_ * err_w[0] + s_ * err_w[1], -s_ * err_w[0] + c_ * err_w[1],
                               _wrap(yaw0 - yaw)])
                tau = np.asarray(g["kp"]) * eb - np.asarray(g["kd"]) * ground
                e = float(np.linalg.norm(err_w))
                refp = [goal[0], goal[1], 0.0]
            else:
                s_near, lat = line.project(pos)
                ilos += cfg["speed"] * lat / math.sqrt(g["lookahead"] ** 2 + (lat + g["sigma"] * ilos) ** 2) * dt
                ilos = max(-g["lookahead"] / g["sigma"], min(g["lookahead"] / g["sigma"], ilos)) if g["sigma"] else 0.0
                chi = line.heading(s_near) - math.atan2(lat + g["sigma"] * ilos, g["lookahead"])
                done = not cfg["loop"] and np.linalg.norm(pos - goal[:2]) < cfg["goal_radius"]
                u_ref = 0.0 if done else cfg["speed"]
                yaw_err = _wrap(chi - yaw) if not done else 0.0
                u_int = 0.0 if done else float(np.clip(u_int + (u_ref - x[3]) * dt, -b["thrust_max"] / max(g["ki_u"], 1e-9), b["thrust_max"] / max(g["ki_u"], 1e-9)))
                tau = np.array([g["kp_u"] * (u_ref - x[3]) + g["ki_u"] * u_int, 0.0,
                                g["kp_yaw"] * yaw_err - g["kd_yaw"] * x[5]])
                e = abs(line.project(pos)[1])
                refp = list(line.at(s_near)) + [0.0]
            sat += int(abs(tau[0]) > b["thrust_max"] or abs(tau[2]) > b["yaw_max"] or abs(tau[1]) > b["sway_max"] + 1e-9)
            tau = np.clip(tau, [-b["thrust_max"], -b["sway_max"], -b["yaw_max"]], [b["thrust_max"], b["sway_max"], b["yaw_max"]])
            x = boat_step(x, tau, b, cfg["current"], cfg["waves"], phase, t, dt)
            energy += abs(tau[0] * x[3]) * dt
            zs.append(x[6])
            pitches.append(abs(x[8]))
            pose = [x[0], x[1], x[6], 0.0, x[8], x[2], math.hypot(ground[0], ground[1])]
        else:
            gust += (-gust / 1.0) * dt + cfg["gust_sd"] * math.sqrt(2 * dt / 1.0) * rng.standard_normal(3)
            wind = cfg["wind"] + gust
            pr, vr, ar = (goal, np.zeros(3), np.zeros(3)) if line is None and traj is None else reference_3d(line, traj, t, cfg["speed"])
            ep, ev = pr - x["p"], vr - x["v"]
            a_d = ar + np.asarray(g["kp"]) * ep + np.asarray(g["kd"]) * ev
            f_w = b["mass"] * (a_d + np.array([0, 0, G]))
            nf = float(np.linalg.norm(f_w))
            b3 = f_w / max(nf, 1e-9)
            yaw_ref = 0.0
            c1 = np.array([math.cos(yaw_ref), math.sin(yaw_ref), 0.0])
            b2 = np.cross(b3, c1)
            b2 /= max(np.linalg.norm(b2), 1e-9)
            Rd = np.c_[np.cross(b2, b3), b2, b3]
            R = x["R"]
            eR_m = 0.5 * (Rd.T @ R - R.T @ Rd)
            eR = np.array([eR_m[2, 1], eR_m[0, 2], eR_m[1, 0]])
            J = np.asarray(b["inertia"])
            torque = (-np.asarray(g["kr"]) * eR - np.asarray(g["kw"]) * x["w"]) * J + np.cross(x["w"], J * x["w"])
            total = float(f_w @ R[:, 2])
            cmd = inv_mix @ np.r_[total, torque]
            sat += int((cmd > b["thrust_max"]).any() or (cmd < 0).any())
            margin.append(1.0 - float(cmd.max()) / b["thrust_max"])
            x = drone_step(x, cmd, b, wind, dt, mix)
            tilt.append(math.degrees(math.acos(max(-1.0, min(1.0, x["R"][2, 2])))))
            e = float(np.linalg.norm(pr - x["p"]))
            energy += float(np.clip(cmd, 0, b["thrust_max"]).sum()) * dt
            yaw_now = math.atan2(x["R"][1, 0], x["R"][0, 0])
            pose = [*x["p"], math.atan2(x["R"][2, 1], x["R"][2, 2]), -math.asin(max(-1, min(1, x["R"][2, 0]))), yaw_now,
                    float(np.linalg.norm(x["v"]))]
            refp = list(pr)
        err.append(e)
        cur = np.asarray(pose[:3])
        if reached_t is None and not (cfg["loop"]) and np.linalg.norm(cur[:dim] - goal[:dim]) < cfg["goal_radius"] and k:
            reached_t = t
        if k % stride == 0:
            state[k // stride] = pose
            ref[k // stride] = refp
            for i, c in enumerate(cars):
                tr_xy[k // stride, i] = cfg["lanes"][c["lane"]]["line"].at(c["s"])
        if not np.isfinite(pose).all():
            break
    errs = np.asarray(err)
    out = {"tracking_rms_m": P._f(float(np.sqrt((errs ** 2).mean()))), "tracking_max_m": P._f(float(errs.max())),
           "reached": reached_t is not None or (cfg["loop"] and laps > 0), "time_to_goal_s": P._f(reached_t) if reached_t is not None else None,
           "speed_mean": P._f(float(state[:, 6].mean())), "energy": P._f(energy), "saturation_share": P._f(sat / (steps + 1)),
           "diverged": bool(not np.isfinite(state).all())}
    if system == "road":
        out.update({"lat_accel_max": P._f(max(lat_acc)), "slip_angle_max_deg": P._f(math.degrees(max(slip))),
                    "off_lane_share": P._f(off_road / (steps + 1)), "collisions": collisions,
                    "min_gap_m": P._f(min(gaps)) if gaps else None, "red_light_violations": red_run,
                    "lap_time_s": P._f(lap_time) if lap_time is not None else None})
    if system == "boat":
        draft = b["mass"] / (RHO_WATER * b["length"] * b["beam"])
        zz = np.asarray(zs)
        out.update({"heave_rms_m": P._f(float(np.sqrt(((zz + draft) ** 2).mean()))), "pitch_max_deg": P._f(math.degrees(max(pitches))),
                    "draft_m": P._f(float(-zz[-max(1, len(zz) // 10):].mean())), "draft_expected_m": P._f(draft)})
        if cfg["kind"] == "station":
            out["station_radius_m"] = P._f(float(errs[len(errs) // 2:].max()))
    if system == "wheeled" and sl is not None:
        ts = np.asarray(track_slips) if track_slips else np.zeros(1)
        out.update({"sinkage_m": P._f(sl["sinkage"]), "compaction_resistance_n": P._f(2 * sl["resistance"]),
                    "traction_limit_n": P._f(2 * sl["limit"]), "drawbar_margin": P._f(1 - sl["resistance"] / sl["limit"]),
                    "slip_mean": P._f(float(ts.mean())), "slip_max": P._f(float(ts.max())),
                    "immobilised": bool(sl["resistance"] >= sl["limit"])})
    if system == "drone":
        out.update({"tilt_max_deg": P._f(max(tilt)), "thrust_margin_min": P._f(min(margin)),
                    "hover_share": P._f(b["mass"] * G / (4 * b["thrust_max"]))})
    return {"state": state, "ref": ref, "traffic": tr_xy, "measures": out}


def stratified(n: int, k: int, rng: np.random.Generator) -> np.ndarray:
    """``n`` rows of ``k`` values in [0, 1): a Latin hypercube, one stratum a row in every column."""
    u = (np.argsort(rng.random((k, n)), axis=1).T + rng.random((n, k))) / n
    return u


def simulate(spec: Mapping[str, Any]) -> dict[str, Any]:
    started = time.perf_counter()
    params = spec["params"]
    doc = read_vehicle(params["vehicle"])
    steps = int(params["steps"])
    stride = int(params.get("stride", max(1, steps // 200)))
    count = int(params.get("count", 1))
    dt = float(params.get("dt", 0.01))
    if not 1 <= steps <= STEPS_MAX or not 1 <= stride <= steps or not 1 <= count <= ROWS_MAX or not 0 < dt <= 0.1:
        P.fail(f"params.steps is 1 to {STEPS_MAX:,}, stride 1 to steps, count 1 to {ROWS_MAX} and dt 0 to 0.1 s")
    if count * steps * (1 + len(doc.get("traffic") or [])) > WORK_MAX:
        P.fail(f"rows x steps x (1 + traffic cars) is past {WORK_MAX:,} a call: split the rows over calls")
    traj = read_trajectory(params["trajectory"]) if params.get("trajectory") else None
    if traj is not None and doc["system"] != "drone":
        P.fail("params.trajectory is a drone's reference")
    vary = []
    if params.get("vary"):
        try:
            vary = json.loads(Path(params["vary"]).read_text())
        except (OSError, ValueError) as e:
            P.fail(f"params.vary is not a readable .json: {e}")
        if not isinstance(vary, list) or not 1 <= len(vary) <= VARY_MAX or not all(
                isinstance(v, dict) and isinstance(v.get("name"), str) for v in vary):
            P.fail(f"params.vary lists 1 to {VARY_MAX} {{\"name\", \"lo\", \"hi\"}}")
    base = int(params.get("seed", 0))
    rng = np.random.default_rng(base)
    u = stratified(count, len(vary), rng) if vary else np.zeros((count, 0))
    values = np.zeros((count, len(vary)))
    runs = []
    for i in range(count):
        d = json.loads(json.dumps(doc))
        for j, v in enumerate(vary):
            lo, hi = _num(v.get("lo"), f"vary {v['name']} lo"), _num(v.get("hi"), f"vary {v['name']} hi")
            values[i, j] = lo + (hi - lo) * u[i, j]
            _set(d, v["name"], float(values[i, j]))
        cfg = resolve(d)
        runs.append(run_row(cfg, base + i, steps, stride, dt, traj))
    cfg0 = resolve(doc)
    ids = [f"r{i}" for i in range(count)]
    measured = [r["measures"] for r in runs]
    nsample = steps // stride + 1
    t = np.arange(nsample, dtype=np.float64) * stride * dt
    arrays = {"row_id": np.asarray(ids), "t": t, "state": np.stack([r["state"] for r in runs]).astype(np.float32),
              "reference": np.stack([r["ref"] for r in runs]).astype(np.float32), "values": values,
              "diverged": np.asarray([m["diverged"] for m in measured])}
    if cfg0["traffic"]:
        arrays["traffic"] = np.stack([r["traffic"] for r in runs]).astype(np.float32)
    obj = cfg0["objective"]
    scores = [m.get(obj["measure"]) for m in measured]
    if any(not isinstance(s, (int, float)) or isinstance(s, bool) for s in scores):
        P.fail(f"objective.measure {obj['measure']!r} is not a number every row measures")
    order = np.argsort(np.asarray(scores, dtype=np.float64) * (1 if obj["goal"] == "min" else -1), kind="stable")
    best = int(order[0])
    sens = []
    if vary and count >= 3:
        rs = np.argsort(np.argsort(scores)).astype(np.float64)
        for j, v in enumerate(vary):
            rv = np.argsort(np.argsort(values[:, j])).astype(np.float64)
            c = np.corrcoef(rv, rs)[0, 1] if rv.std() > 0 and rs.std() > 0 else 0.0
            sens.append({"name": v["name"], "rank_correlation": P._f(float(c))})
        sens.sort(key=lambda s: -abs(s["rank_correlation"]))
    doc_bytes = P.measures_bytes([cfg0["system"]], ids, measured)
    P.OUT.mkdir(exist_ok=True)
    P.write_trace(arrays, P.OUT / "rows.npz")
    (P.OUT / "measures.json").write_bytes(doc_bytes)
    exported = None
    row = params.get("export_row")
    if row is not None:
        if not isinstance(row, int) or isinstance(row, bool) or not 0 <= row < count:
            P.fail(f"params.export_row is a row index from 0 to {count - 1}")
        st = runs[row]["state"]
        tracks = {"vehicle": {"pos": st[:, :3], "yaw": st[:, 5], "group": cfg0["system"], "variant": cfg0["system"],
                              "radius": float(cfg0["body"].get("length", cfg0["body"].get("track_width", cfg0["body"].get("arm", 1.0))) / 2)}}
        for i, c in enumerate(cfg0["traffic"]):
            xy = runs[row]["traffic"][:, i]
            yaw = np.r_[np.arctan2(np.diff(xy[:, 1]), np.diff(xy[:, 0])), 0.0] if len(xy) > 1 else np.zeros(len(xy))
            if len(yaw) > 1:
                yaw[-1] = yaw[-2]
            tracks[f"car{i:03d}"] = {"pos": np.c_[xy, np.zeros(len(xy))], "yaw": yaw, "group": "traffic",
                                     "variant": "car", "radius": c["length"] / 2}
        folder = P.OUT / "cache"
        folder.mkdir(exist_ok=True)
        SC.write_tracks(folder / "tracks.json", SC.tracks_doc(1.0 / (stride * dt), tracks))
        exported = {"row": row, "id": ids[row], "files": [{"path": "out/cache/tracks.json",
                                                            "sha256": P._sha(folder / "tracks.json")}]}
    output = P.arrays_hash(arrays)
    output.update(doc_bytes)
    final = arrays["state"][:, -1].astype(np.float64)
    report = {"op": "vehicle.run", "engine": f"numpy {cfg0['system']} model", "versions": {"numpy": np.__version__},
              "system": cfg0["system"], "controller": cfg0["kind"], "units": {"length": "m", "time": "s", "angle": "rad"},
              "rows": count, "steps": steps, "stride": stride, "samples": nsample, "dt": dt, "export": exported,
              "objective": obj, "best_row": {"row": best, "id": ids[best], "score": scores[best],
                                             "values": {v["name"]: P._f(float(values[best, j])) for j, v in enumerate(vary)}},
              "sensitivity": sens, "traffic_cars": len(cfg0["traffic"]),
              "determinism": "NumPy on one thread: the same seed repeats to the bit",
              "s_call": round(time.perf_counter() - started, 4),
              "state_hash": P.state_hash(final, np.zeros((count, 1))), "output_hash": output.hexdigest()}
    (P.OUT / "report.json").write_text(json.dumps(report, sort_keys=True, indent=1, default=str))
    return report


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] != "drive":
        print("usage: vehicle.py drive <spec json>", file=sys.stderr)
        return 2
    spec = json.loads(argv[1])
    return P.run_verb(lambda: simulate(spec))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
