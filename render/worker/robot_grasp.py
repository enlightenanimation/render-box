"""``grasp`` and ``put``: two steps of ``robot.move`` that a caller names by the object alone. NumPy and MuJoCo C.

``grasp`` looks at the shape and the place the object really has when the step starts, tries hand poses round it (from
above, tilted, from the side) and keeps the first the arm can really do: the open hand clears everything on the way in,
the joints allow the straight line in and the straight line out, and the motors carry the weight. ``put`` brings what
the hand holds over a place, sets it down, lets go and backs off. Both only write ordinary steps; ``robot_arm`` plays them.

A pose is ranked by what a parallel gripper needs: both pads meet the object on flat, opposite faces, near its centre
of mass."""
from __future__ import annotations

import math
from typing import Any, Mapping

import numpy as np

PAD, DEEP, AWAY, OVER, TRY_MOST, ROOM = 0.007, 0.006, 0.10, 0.004, 160, 0.012
KEYS = ("name", "grasp", "put", "lift_m", "tries", "speed", "touch", "clear_m", "from")
SIDES = ("above", "tilted", "side")


def hand_of(one: Any, m: Any, doc: Mapping[str, Any]) -> dict[str, Any]:
    h = doc.get("hand")
    if not isinstance(h, dict) or not {"actuator", "open", "shut"} <= set(h):
        raise one.Refusal('grasp and put need hand {actuator, open, shut}: the hand\'s actuator and its two settings (Panda: '
                          '"actuator8", 255, 0)')
    one._only("hand", h, "actuator", "open", "shut", "seconds")
    if not doc.get("fingers"):
        raise one.Refusal("grasp and put need fingers, the hand's finger bodies: they are how a lost object is noticed")
    return {"actuator": str(h["actuator"]), "open": float(h["open"]), "shut": float(h["shut"]), "seconds": float(h.get("seconds", 0.8))}


def openings(one: Any, m: Any, now: Any, arm: Any, hand: Mapping[str, Any], fingers: list[int]) -> list[dict[str, Any]]:
    """How wide the hand stands at five settings from half shut to open, and its finger joints there, found by moving the hand alone in a
    copy of the scene: a hand no wider than it must be passes between a thing and the wall beside it."""
    mj = arm.mj
    mine = {int(b) for b in range(1, m.nbody) if b in arm.own}
    dofs = [j for j in range(m.njnt) if int(m.jnt_bodyid[j]) in mine and int(m.jnt_qposadr[j]) not in set(arm.qadr.tolist())
            and int(m.jnt_type[j]) in (int(mj.mjtJoint.mjJNT_HINGE), int(mj.mjtJoint.mjJNT_SLIDE))]
    idx = np.array([int(m.jnt_qposadr[j]) for j in dofs], dtype=int)
    vel = np.array([int(m.jnt_dofadr[j]) for j in dofs], dtype=int)
    act = mj.mj_name2id(m, mj.mjtObj.mjOBJ_ACTUATOR, hand["actuator"])
    if act < 0:
        raise one.Refusal(f"hand.actuator {hand['actuator']!r} is no actuator of the model")
    if not len(idx):
        raise one.Refusal("the hand has no joints of its own to open and shut")
    kin = {b for b in range(1, m.nbody) if any(_under(m, b, f) for f in fingers)}
    geoms = [g for g in range(m.ngeom) if int(m.geom_bodyid[g]) in kin and (m.geom_contype[g] or m.geom_conaffinity[g])]
    d, out = mj.MjData(m), []
    for share in (0.4, 0.55, 0.7, 0.85, 1.0):
        d.qpos[:], d.qvel[:], d.ctrl[:] = now.qpos, 0, now.ctrl
        d.ctrl[act] = hand["shut"] + (hand["open"] - hand["shut"]) * share
        for _ in range(int(0.5 / m.opt.timestep)):
            held = d.qpos[idx].copy(), d.qvel[vel].copy()
            d.qpos[:], d.qvel[:] = now.qpos, 0                               # everything but the hand stands still
            d.qpos[idx], d.qvel[vel] = held
            mj.mj_step(m, d)
        held = d.qpos[idx].copy()
        d.qpos[:] = now.qpos
        d.qpos[idx] = held
        mj.mj_kinematics(m, d)
        at, across = d.site_xpos[arm.site], d.site_xmat[arm.site].reshape(3, 3) @ np.asarray(one.AXES[arm.close], float)
        wide = sum(_hit(mj, m, d, geoms, at, way) for way in (across, -across))
        if not math.isfinite(wide):
            raise one.Refusal("the fingers do not stand on both sides of the tool point along tool.close: check tool, fingers and hand")
        out.append({"ctrl": float(d.ctrl[act]), "idx": idx, "qpos": held, "wide": wide, "geoms": geoms})
    return out


def _under(m: Any, b: int, top: int) -> bool:
    while b and b != top:
        b = int(m.body_parentid[b])
    return b == top


def shapes(mj: Any, m: Any, body: int) -> list[int]:
    """The colliding shapes of a loose body and all that is joined on it."""
    root = int(m.body_rootid[body])
    return [g for g in range(m.ngeom) if int(m.body_rootid[int(m.geom_bodyid[g])]) == root and (m.geom_contype[g] or m.geom_conaffinity[g])]


def cloud(mj: Any, m: Any, d: Any, body: int) -> np.ndarray:
    """Points on the hull of every shape of the body, in the world."""
    out = []
    ball = np.array([[math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)]
                     for b in np.linspace(-math.pi / 2, math.pi / 2, 9) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)])
    ring = np.array([[math.cos(a), math.sin(a), z] for z in (-1, 1) for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)])
    box = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float)
    kind = mj.mjtGeom
    for g in shapes(mj, m, body):
        t, size = int(m.geom_type[g]), m.geom_size[g]
        if t == int(kind.mjGEOM_MESH):
            k = int(m.geom_dataid[g])
            p = m.mesh_vert[int(m.mesh_vertadr[k]):int(m.mesh_vertadr[k]) + int(m.mesh_vertnum[k])]
        elif t == int(kind.mjGEOM_BOX):
            p = box * size
        elif t == int(kind.mjGEOM_CYLINDER):
            p = ring * [size[0], size[0], size[1]]
        elif t == int(kind.mjGEOM_CAPSULE):
            p = np.concatenate([ball * size[0] + [0, 0, s * size[1]] for s in (-1, 1)])
        elif t == int(kind.mjGEOM_SPHERE):
            p = ball * size[0]
        elif t == int(kind.mjGEOM_ELLIPSOID):
            p = ball * size
        else:
            continue
        out.append(p @ d.geom_xmat[g].reshape(3, 3).T + d.geom_xpos[g])
    return np.concatenate(out) if out else np.zeros((0, 3))


def _hit(mj: Any, m: Any, d: Any, geoms: list[int], start: np.ndarray, way: np.ndarray) -> float:
    """Distance along a ray to the first of these shapes, or inf."""
    least = math.inf
    for g in geoms:
        if int(m.geom_type[g]) == int(mj.mjtGeom.mjGEOM_MESH):
            far = mj.mj_rayMesh(m, d, g, start, way, None)
        else:
            far = mj.mju_rayGeom(d.geom_xpos[g], d.geom_xmat[g], m.geom_size[g], start, way, int(m.geom_type[g]), None)
        if far >= 0:
            least = min(least, float(far))
    return least


def _square(mj: Any, m: Any, d: Any, geoms: list[int]) -> list[tuple[np.ndarray, np.ndarray]]:
    """Hand directions that meet the object's own faces squarely: the fingers close along one of its axes, and the hand points as
    near to straight down as that allows, or leans about that axis."""
    out, kind, down = [], mj.mjtGeom, np.array([0.0, 0, -1])
    for g in geoms:
        axes = d.geom_xmat[g].reshape(3, 3).T
        t = int(m.geom_type[g])
        if t == int(kind.mjGEOM_SPHERE):
            continue
        if t in (int(kind.mjGEOM_CYLINDER), int(kind.mjGEOM_CAPSULE)):       # round: any way across its length is square to it
            level = np.cross(axes[2], down)
            level = level / np.linalg.norm(level) if np.linalg.norm(level) > 0.1 else axes[0]
            axes = [axes[2], level, np.cross(axes[2], level)]
        for u in axes:
            fall = down - u * (down @ u)
            if np.linalg.norm(fall) < 0.2:
                continue
            fall /= np.linalg.norm(fall)
            beside = np.cross(u, fall)
            for lean in (0, 25, -25, 50, -50):
                p = fall * math.cos(math.radians(lean)) + beside * math.sin(math.radians(lean))
                if p[2] < -0.17:
                    out.append((p, u))
    return out[:240]


def _friction(m: Any, geoms: list[int], pads: list[int]) -> float:
    """The friction MuJoCo will use between the pads and the object: the higher priority's, else the larger."""
    a, b = max(geoms, key=lambda g: m.geom_priority[g]), max(pads, key=lambda g: m.geom_priority[g])
    if m.geom_priority[a] != m.geom_priority[b]:
        return float(m.geom_friction[a if m.geom_priority[a] > m.geom_priority[b] else b, 0])
    return float(max(m.geom_friction[geoms, 0].min(), m.geom_friction[pads, 0].min()))


def poses(mj: Any, m: Any, d: Any, body: int, came: str | None = None, base: np.ndarray | None = None, mu: float = 0.5) -> list[dict[str, Any]]:
    """Hand poses for the body, best first: ``at`` (between the pads), ``point``, ``across``, the width there and a cost."""
    points, geoms = cloud(mj, m, d, body), shapes(mj, m, body)
    if not len(points):
        return []
    root = int(m.body_rootid[body])
    mass = np.asarray(d.subtree_com[root])
    ways = [(np.array([0.0, 0, -1]), "above")]
    for tilt, name in ((math.radians(25), "tilted"), (math.radians(80), "side")):
        ways += [(np.array([math.sin(tilt) * math.cos(a), math.sin(tilt) * math.sin(a), -math.cos(tilt)]), name)
                 for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)]
    pairs = []
    for point, name in ways:
        one_ = np.cross(point, [0, 0, 1.0]) if abs(point[2]) < 0.99 else np.array([1.0, 0, 0])
        one_ /= np.linalg.norm(one_)
        two = np.cross(point, one_)
        turns = [0.0] if name == "side" else list(np.linspace(0, math.pi, 12, endpoint=False))
        if name == "above" and base is not None:                             # square to the line from the arm's base: all an arm of few joints can do
            out_way = mass - base
            turns += [math.atan2(float(out_way @ two), float(out_way @ one_)) + k * math.pi / 2 for k in (0, 1)]
        pairs += [(point, one_ * math.cos(t) + two * math.sin(t), name) for t in turns]
    pairs += [(p, u, "above" if p[2] < -0.98 else "tilted" if p[2] < -0.5 else "side") for p, u in _square(mj, m, d, geoms)]
    out = []
    for point, across, name in pairs:
        if came and name != came:
            continue
        level, far, span = np.cross(point, across), (points - mass) @ point, points @ across
        wide, top = float(np.ptp(span)) / 2 + 0.05, float(far.min())        # top: the near side; a thin thing on a floor is held near it
        for deep in sorted({round(v, 4) for v in (min(0.0, top + 0.035), top * 0.5, top + 0.012, top + 0.006)}):
            centre = mass + point * deep
            left, right = (np.array([[_hit(mj, m, d, geoms, centre + level * a + point * b - side * wide, side) for b in (-DEEP, 0, DEEP)]
                                     for a in (-PAD, 0, PAD)]) for side in (across, -across))
            on = np.isfinite(left) & np.isfinite(right)
            if on.sum() < 5 or not on[1, 1]:
                continue
            a, b = float(left[on].min()), float(right[on].min())
            width = 2 * wide - a - b
            slant = max(_slant(left, on), _slant(right, on))
            if width <= 0.004 or slant > 0.6 * mu:                          # a face this slanted is squeezed out of the fingers
                continue
            rough = float(left[on].max() - a + right[on].max() - b)         # a pad on a curve or an edge
            cost = (25 * rough + 0.8 * slant + 12 * abs(deep) + 8 * width + (9 - on.sum()) * 0.05
                    + {"above": 0, "tilted": 0.15, "side": 0.3}[name])
            out.append({"at": centre + across * ((a - b) / 2), "point": point, "across": across, "width_m": width, "cost": cost, "from": name})
    return sorted(out, key=lambda r: r["cost"])


def _slant(far: np.ndarray, on: np.ndarray) -> float:
    """How much a face leans away from the pad, as metres of depth a metre along it. Where the pad hangs over an edge, the half that
    still has the face behind it tells the lean."""
    leans = []
    for grid, seen, reach in ((far, on, PAD), (far.T, on.T, DEEP)):
        lean = 0.0
        for a, b in ((0, 2), (0, 1), (1, 2)):
            both = seen[a] & seen[b]
            if both.any():
                lean = abs(float((grid[b] - grid[a])[both].mean())) / ((b - a) * reach)
                break
        leans.append(lean)
    return math.hypot(*leans)


def _ways_in(one: Any, arm: Any, q: np.ndarray, pos: np.ndarray, rot: np.ndarray, rng: Any, most: int = 6) -> list[np.ndarray]:
    found: list[np.ndarray] = []
    for k in range(most):
        got = arm.ik(pos, rot, q if k == 0 else np.clip(q + rng.normal(0, 0.35 * (1 + k / 3), len(q)), arm.lo, arm.hi))
        if got is None:
            if k >= 2 and not found:
                break
            continue
        if not any(np.abs(got - g).max() < 0.05 for g in found):
            found.append(got)
    return found


def _names(one: Any, arm: Any, q: np.ndarray) -> dict[str, float]:
    return {n: float(v) for n, v in zip(arm.names, q)}


def pick(one: Any, arm: Any, now: Any, step: Mapping[str, Any], hand: Mapping[str, Any], base: set, clear: float, most: float, rng: Any,
         gone: set, spoiled: Mapping[str, int], wide: list) -> tuple[str, list[dict[str, Any]], dict[str, Any]]:
    """Which object to take, and its steps. ``grasp`` names one, or a list: then the highest that is not yet set down and can be
    held; one that slipped out before is tried after the others, and held another way."""
    named = step["grasp"] if isinstance(step["grasp"], list) else [step["grasp"]]
    left = [str(n) for n in named if str(n) not in gone] if isinstance(step["grasp"], list) else [str(named[0])]
    if not left:
        raise one.Failure("NO_GRASP: everything this step names was already set down")
    high = {}
    for n in left:
        b = arm.mj.mj_name2id(arm.m, arm.mj.mjtObj.mjOBJ_BODY, n)
        if b < 0:
            raise one.Refusal(f"grasp {n!r} is no loose body of the scene")
        high[n] = float(now.xpos[b][2])
    told = []
    for n in sorted(left, key=lambda n: (spoiled.get(n, 0), -high[n])):
        try:
            parts, note = grasp(one, arm, now, {**step, "grasp": n}, hand, base, clear, most, rng, wide, spoiled.get(n, 0))
            return n, parts, {"took": n, **note, **({"passed_over": told} if told else {})}
        except one.Failure as error:
            told.append(str(error))
    raise one.Failure("; ".join(told))


def grasp(one: Any, arm: Any, now: Any, step: Mapping[str, Any], hand: Mapping[str, Any], base: set, clear: float, most: float, rng: Any,
          wide: list, skip: int = 0) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """The four steps that take hold of ``step['grasp']``: over it, round it, squeeze, lift. ``skip`` passes over the best so many."""
    mj, m, name = arm.mj, arm.m, str(step["grasp"])
    body = mj.mj_name2id(m, mj.mjtObj.mjOBJ_BODY, name)
    if body < 0 or one._free_base(mj, m, body) is None:
        raise one.Refusal(f"grasp {name!r} is no loose body of the scene")
    came = step.get("from")
    if came is not None and came not in SIDES:
        raise one.Refusal(f"grasp.from is one of {', '.join(SIDES)}")
    up = float(step.get("lift_m", 0.12))
    arm.carry = None
    arm.d.qpos[:], arm.d.qvel[:] = now.qpos, 0
    q = np.clip(now.qpos[arm.qadr], arm.lo, arm.hi)
    arm.pose(q)
    mu = _friction(m, shapes(mj, m, body), wide[-1]["geoms"])
    ranked = poses(mj, m, arm.d, body, came, arm.d.xpos[arm.root].copy(), mu)
    root = int(m.body_rootid[body])
    kin = {b for b in range(1, m.nbody) if int(m.body_rootid[b]) == root}
    hands = {frozenset((a, b)) for a in arm.own for b in kin}
    beside = {pair for pair in (frozenset((int(m.geom_bodyid[c.geom1]), int(m.geom_bodyid[c.geom2]))) for c in (now.contact[i] for i in range(now.ncon)))
              if len(pair & kin) == 1 and not pair & arm.own}                 # what it lies on or against may rub it on the way out
    why: dict[str, int] = {}
    tried = seen = 0
    kept: list[dict] = []
    for r in ranked:
        if tried >= TRY_MOST:
            break
        if any(np.linalg.norm(r["at"] - k["at"]) < 0.004 and r["point"] @ k["point"] > 0.99 and abs(r["across"] @ k["across"]) > 0.97 for k in kept):
            continue
        kept.append(r)
        fits = next((o for o in wide if o["wide"] >= r["width_m"] + ROOM), wide[-1] if wide[-1]["wide"] >= r["width_m"] + 0.003 else None)
        tried += 1
        if fits is None:
            why["TOO_WIDE"] = why.get("TOO_WIDE", 0) + 1
            continue
        arm.set_clear(clear)
        frame = one.frame(r["point"], r["across"], arm.point, arm.close, "grasp")
        reason = "NO_REACH"
        for rot in (frame, one._other_way(frame, arm.point)):
            for q1 in _ways_in(one, arm, q, r["at"], rot, rng):
                try:
                    arm.carry = None
                    arm.d.qpos[:] = now.qpos
                    arm.d.qpos[fits["idx"]] = fits["qpos"]
                    arm.pose(q1)
                    if arm.met(base | hands)[0] < arm.clear - 1e-9 or arm.apart(hands) < 0.0005:
                        reason = "GOAL_HITS"                                  # the end of the way in is the tightest place: look there first
                        continue
                    q0 = arm.ik(r["at"] - r["point"] * AWAY, rot, q1)
                    if q0 is None:
                        reason = "LINE_BREAKS"
                        continue
                    path, _ = one._line(arm, q0, r["at"], rot, base, "grasp", closer=hands)
                    arm.hold(body)
                    out, _ = one._line(arm, path[-1], r["at"] + [0, 0, up], rot, base | hands | beside, "lift")
                    one.weigh(arm, out, body, most)
                except one.Failure as error:
                    arm.carry = None
                    reason = str(error).split(":")[0]
                    continue
                arm.carry = None
                seen += 1
                if seen <= skip:
                    break
                touch = [[name, one._name(mj, m, "BODY", arm.root)]]
                label = f"{step['name']} {name}" if step.get("name") else f"grasp {name}"
                pose = {"point": r["point"].tolist(), "across": (rot @ one.AXES[arm.close]).tolist()}
                own = {"clear_m": clear, "touch": step.get("touch", []) + touch}
                pace = float(step.get("speed", 1.0))
                return ([{"name": f"{label}: over it", "joints": _names(one, arm, q0), "ctrl": {hand["actuator"]: fits["ctrl"]}, "speed": pace, "clear_m": clear,
                          "touch": step.get("touch", [])},
                         {"name": f"{label}: round it", "pos": r["at"].tolist(), "line": True, "speed": 0.4 * pace, **pose, **own},
                         {"name": f"{label}: squeeze", "ctrl": {hand["actuator"]: hand["shut"]}, "seconds": hand["seconds"], **own},
                         {"name": f"{label}: lift", "pos": (r["at"] + [0, 0, up]).tolist(), "line": True, "carry": name, "speed": 0.3 * pace, **pose,
                          "clear_m": clear, "touch": step.get("touch", []) + touch}],
                        {"loose": fits, "from": r["from"], "width_m": round(r["width_m"], 4), "at": np.round(r["at"], 4).tolist(), "tried": tried})
        why[reason] = why.get(reason, 0) + 1
    arm.carry = None
    said = {"NO_REACH": "out of reach", "GOAL_HITS": "no room for the fingers beside it", "LINE_HITS": "something is in the way in or out", "TOO_WIDE": "too wide for the hand",
            "LINE_BREAKS": "the arm cannot go straight there", "TOO_HEAVY": "too heavy for the motors there"}
    told = "; ".join(f"{n} {said.get(k, k)}" for k, n in sorted(why.items(), key=lambda x: -x[1]))
    raise one.Failure(f"NO_GRASP: {tried} ways to hold {name} were tried and none works: {told or 'no two faces for the pads'}")


def _back(one: Any, arm: Any, q: np.ndarray, low: np.ndarray, point: np.ndarray, rot: np.ndarray, allow: set, hands: set, body: int,
          loose: Mapping[str, Any]) -> np.ndarray:
    """The straight way the open hand can leave by: back along itself, else up, else half as far. The object stays where it was put."""
    shut, why = arm.d.qpos[loose["idx"]].copy(), None
    try:
        for way in (-point * AWAY, np.array([0, 0, AWAY]), -point * AWAY / 2):
            arm.pose(q)
            arm.d.qpos[loose["idx"]] = loose["qpos"]
            arm.carry = None
            try:
                one._line(arm, q, low + way, rot, allow, "away", closer=hands)
                return way
            except one.Failure as error:
                why = why or error
            finally:
                arm.pose(q)
                arm.d.qpos[loose["idx"]] = shut
                arm.hold(body)
        raise why
    finally:
        arm.pose(q)


def put(one: Any, arm: Any, now: Any, step: Mapping[str, Any], hand: Mapping[str, Any], held: str | None, base: set, clear: float, most: float,
        rng: Any, loose: Mapping[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """The four steps that set the held object down with its underside at ``step['put']``: over it, down, let go, away."""
    mj, m = arm.mj, arm.m
    if held is None:
        raise one.Refusal("put sets down what a grasp or a carry step before it holds; nothing is held")
    place = one._vec(step["put"], 3, "put")
    body = mj.mj_name2id(m, mj.mjtObj.mjOBJ_BODY, held)
    root = int(m.body_rootid[body])
    kin = {b for b in range(1, m.nbody) if int(m.body_rootid[b]) == root}
    q = np.clip(now.qpos[arm.qadr], arm.lo, arm.hi)
    arm.carry = None
    arm.d.qpos[:], arm.d.qvel[:] = now.qpos, 0
    arm.pose(q)
    arm.hold(body)
    points = cloud(mj, m, arm.d, body)
    site, turn = arm.d.site_xpos[arm.site].copy(), arm.d.site_xmat[arm.site].reshape(3, 3).copy()
    middle = np.array([*(points[:, :2].min(0) + points[:, :2].max(0)) / 2, points[:, 2].min()])
    ground = np.array([-1], dtype=np.int32)
    mj.mj_ray(m, arm.d, place + [0, 0, 0.02], np.array([0.0, 0, -1]), None, 1, body, ground, None)
    under = int(m.geom_bodyid[ground[0]]) if ground[0] >= 0 else 0
    names = [[held, "world" if under == 0 else one._name(mj, m, "BODY", under)], [held, one._name(mj, m, "BODY", arm.root)]]
    hands = {frozenset((a, b)) for a in arm.own for b in kin}
    allow = base | hands | {frozenset((b, under)) for b in kin}
    arm.set_clear(clear)
    last = "NO_REACH: out of reach at every turn"
    base_at = arm.d.xpos[arm.root][:2]                                      # an arm of few joints can only turn what it holds as it swings round
    a0, a1 = (math.atan2(*(p - base_at)[::-1]) for p in (site[:2], place[:2]))
    for spin in (0, round(math.degrees(a1 - a0), 3), 45, -45, 90, -90, 135, -135, 180, 22, -22, 67, -67, 112, -112, 157, -157):
        c, s = math.cos(math.radians(spin)), math.sin(math.radians(spin))
        about = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
        rot, low = about @ turn, place + [0, 0, OVER] - about @ (middle - site)
        for q0 in _ways_in(one, arm, q, low + [0, 0, AWAY], rot, rng):
            try:
                arm.d.qpos[:] = now.qpos
                arm.pose(q0)
                gap, who = arm.met(allow)
                if gap < arm.clear - 1e-9:
                    raise one.Failure(f"GOAL_HITS: over the place {who[0]} and {who[1]} come within {gap:.4f} m")
                path, _ = one._line(arm, q0, low, rot, allow, "put")
                shut = arm.d.qpos[loose["idx"]].copy()
                arm.d.qpos[loose["idx"]] = loose["qpos"]                      # the hand opens there: its fingers need the room
                arm.pose(path[-1])
                gap, who = arm.met(allow)
                arm.d.qpos[loose["idx"]] = shut
                if gap < 0.001:
                    raise one.Failure(f"GOAL_HITS: letting go there, {who[0]} and {who[1]} come within {gap:.4f} m")
                one.weigh(arm, [q0, *path], body, most)
                point = rot @ np.asarray(one.AXES[arm.point], float)
                back = _back(one, arm, path[-1], low, point, rot, allow, hands, body, loose)
            except one.Failure as error:
                last = str(error)
                continue
            pose = {"point": point.tolist(), "across": (rot @ np.asarray(one.AXES[arm.close], float)).tolist()}
            label, pace = str(step.get("name", f"put {held}")), float(step.get("speed", 1.0))
            both = {"clear_m": clear, "touch": step.get("touch", []) + names}
            return ([{"name": f"{label}: over the place", "joints": _names(one, arm, q0), "carry": held, "speed": 0.6 * pace, **both},
                     {"name": f"{label}: down", "pos": low.tolist(), "line": True, "carry": held, "speed": 0.25 * pace, **pose, **both},
                     {"name": f"{label}: let go", "ctrl": {hand["actuator"]: loose["ctrl"]}, "seconds": hand["seconds"], **both},
                     {"name": f"{label}: away", "pos": (low + back).tolist(), "line": True, "speed": 0.5 * pace, **pose, **both}],
                    {"turned_deg": spin, "on": names[0][1]})
    arm.carry = None
    raise one.Failure(f"NO_PLACE: {held} cannot be set down at {np.round(place, 3).tolist()}: {last}")
