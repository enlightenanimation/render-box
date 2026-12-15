"""``crowd.run``: rows of a crowd of simple agents walking to their goals around each other and the obstacles.

    python crowd.py walk <spec json>

The LLM writes ``crowd.json`` (``render.crowd.v1``)::

    {"schema": "render.crowd.v1", "area": [x0, y0, x1, y1], "obstacles": [{"center": [x, y], "radius": r}],
     "groups": [{"id": "a", "count": 300, "spawn": [x0, y0, x1, y1], "goal": [x0, y0, x1, y1],
                 "speed": [1.3, 0.2], "radius": 0.25, "variants": ["coat_red", "coat_blue", "hat"]}]}

Every step each agent wants its preferred speed toward its goal point (drawn inside its group's goal box), steers away
from neighbours and obstacles closer than a look-ahead, is capped at 1.6 times its preferred speed, moves, and then
overlaps left between agents and with obstacles are pushed apart (``SEPARATION_PASSES``) and agents are kept inside the area. A
uniform grid finds the neighbours, so a step costs about the agent count. The rule is a social-force model with a
position correction: no learned policy, NumPy only, so the same seed repeats to the bit.

A group may list ``waypoints`` (boxes visited in order before its goal: an agent draws a point in each and moves on
within half a metre of it), and the crowd may list ``gates`` ({"center", "radius", "closed": [[t0, t1], ...]}): circles
that block like obstacles only while closed, a door or a crossing signal over time.

Rows differ by ``seed`` (``seed + row``): spawn points, goal points, preferred speeds and the variant each agent
wears. Variants are dealt so that no two agents within ``variant_reach`` metres of each other at the start wear the
same one, when the group has enough variants (default: two radii and half a metre, the agents beside one
another). The spawn is separated first, so no two agents start overlapping.

Outputs: ``out/rows.npz`` (``row_id``, ``t``, ``positions`` [row, sample, agent, xy] float32, ``yaw`` [row, sample,
agent], ``group``, ``variant`` [row, agent]), ``out/measures.json`` (per row ``collisions`` (agent pairs overlapping
by more than 10 % of their radii, counted at every sample), ``clearance_min_m``, ``obstacle_penetration_max_m``,
``reached_share``, ``stuck_share``, ``speed_mean``, ``variant_repeats`` (neighbours at the start wearing the same
variant)), ``out/report.json`` (``state_hash``, ``output_hash``), ``out/start.json`` (row 0's drawn agents, the crowd,
``dt`` and ``reach``: what a page needs to walk the same crowd with the same step, the interactive simulation
demo skill's crowd_step.mjs) and for ``export_row`` ``out/cache/tracks.json``
(``render.tracks.v1``: each agent's position (z 0) and yaw a sample, its group, variant and radius) for previs to
instance figures along.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import physics as P  # noqa: E402
import sim_cache as SC  # noqa: E402

SCHEMA = "render.crowd.v1"
AGENTS_MAX = 20_000
ROWS_MAX = 64
STEPS_MAX = 20_000
#: Agent steps a call (rows x agents x steps).
WORK_MAX = 50_000_000
GROUPS_MAX = 64
WAYPOINTS_MAX = 32
OBSTACLES_MAX = 512
VARIANTS_MAX = 256
LOOKAHEAD_S = 1.0
OVERLAP = 0.1
#: Position-correction passes a step (more passes leave fewer overlaps in a dense crowd).
SEPARATION_PASSES = 4
SPAWN_PASSES = 30


def read_crowd(path: str) -> dict[str, Any]:
    """``crowd.json`` checked, every failure naming its field."""
    try:
        doc = json.loads(Path(path).read_text())
    except (OSError, ValueError) as e:
        P.fail(f"crowd is not JSON: {str(e)[:200]}")

    def box(v: Any, field: str) -> list[float]:
        if not (isinstance(v, list) and len(v) == 4 and all(isinstance(x, (int, float)) and not isinstance(x, bool)
                                                            for x in v) and v[0] < v[2] and v[1] < v[3]):
            P.fail(f"{field} is [x0, y0, x1, y1] with x0 < x1 and y0 < y1")
        return [float(x) for x in v]

    if not isinstance(doc, dict) or doc.get("schema") != SCHEMA:
        P.fail(f"crowd.json is a {SCHEMA} document")
    area = box(doc.get("area"), "area")
    obstacles = doc.get("obstacles", [])
    if not isinstance(obstacles, list) or len(obstacles) > OBSTACLES_MAX:
        P.fail(f"obstacles lists at most {OBSTACLES_MAX} circles")
    obs = []
    for k, o in enumerate(obstacles):
        c, r = (o or {}).get("center"), (o or {}).get("radius")
        if not (isinstance(c, list) and len(c) == 2 and all(isinstance(x, (int, float)) for x in c)
                and isinstance(r, (int, float)) and r > 0):
            P.fail(f"obstacles[{k}] is {{center: [x, y], radius}}")
        obs.append([float(c[0]), float(c[1]), float(r)])
    groups = doc.get("groups")
    if not isinstance(groups, list) or not 1 <= len(groups) <= GROUPS_MAX:
        P.fail(f"groups lists 1 to {GROUPS_MAX} groups")
    out, ids = [], set()
    for k, g in enumerate(groups):
        if not isinstance(g, dict) or not isinstance(g.get("id"), str) or not g["id"] or g["id"] in ids:
            P.fail(f"groups[{k}] has its own id")
        ids.add(g["id"])
        count = g.get("count")
        speed = g.get("speed", [1.3, 0.2])
        radius = g.get("radius", 0.25)
        variants = g.get("variants", [g["id"]])
        if not isinstance(count, int) or isinstance(count, bool) or count < 1:
            P.fail(f"groups[{k}].count is a whole number of agents, at least 1")
        if not (isinstance(speed, list) and len(speed) == 2 and 0 < float(speed[0]) <= 10 and 0 <= float(speed[1]) <= 5):
            P.fail(f"groups[{k}].speed is [mean m/s (0 to 10), spread]")
        if not isinstance(radius, (int, float)) or not 0.05 <= radius <= 5:
            P.fail(f"groups[{k}].radius is 0.05 to 5 m")
        if not (isinstance(variants, list) and 1 <= len(variants) <= VARIANTS_MAX
                and all(isinstance(v, str) and v for v in variants)):
            P.fail(f"groups[{k}].variants lists 1 to {VARIANTS_MAX} names")
        waypoints = g.get("waypoints", [])
        if not isinstance(waypoints, list) or len(waypoints) > WAYPOINTS_MAX:
            P.fail(f"groups[{k}].waypoints lists at most {WAYPOINTS_MAX} boxes, visited in order before the goal")
        out.append({"id": g["id"], "count": count, "spawn": box(g.get("spawn"), f"groups[{k}].spawn"),
                    "goal": box(g.get("goal"), f"groups[{k}].goal"), "speed": [float(speed[0]), float(speed[1])],
                    "radius": float(radius), "variants": list(variants),
                    "waypoints": [box(w, f"groups[{k}].waypoints[{i}]") for i, w in enumerate(waypoints)]})
    total = sum(g["count"] for g in out)
    if total > AGENTS_MAX:
        P.fail(f"{total:,} agents: at most {AGENTS_MAX:,} a crowd")
    gates = doc.get("gates", [])
    if not isinstance(gates, list) or len(gates) > OBSTACLES_MAX:
        P.fail(f"gates lists at most {OBSTACLES_MAX} circles")
    shut = []
    for k, gate in enumerate(gates):
        c, r, closed = (gate.get("center"), gate.get("radius"), gate.get("closed")) if isinstance(gate, dict) else (None,) * 3
        if not (isinstance(c, list) and len(c) == 2 and isinstance(r, (int, float)) and r > 0 and isinstance(closed, list)
                and all(isinstance(w, list) and len(w) == 2 and 0 <= float(w[0]) < float(w[1]) for w in closed)):
            P.fail(f"gates[{k}] is {{center: [x, y], radius, closed: [[t0, t1], ...] seconds}}")
        shut.append((float(c[0]), float(c[1]), float(r), [(float(a), float(b)) for a, b in closed]))
    return {"area": area, "obstacles": np.asarray(obs, dtype=np.float64).reshape(-1, 3), "groups": out, "agents": total,
            "gates": shut}


def neighbour_pairs(pos: np.ndarray, reach: float) -> tuple[np.ndarray, np.ndarray]:
    """Index pairs (i < j) closer than ``reach``, through a uniform grid of ``reach`` cells. Pure NumPy."""
    n = len(pos)
    if n < 2:
        return np.zeros(0, dtype=np.int64), np.zeros(0, dtype=np.int64)
    cell = np.floor(pos / reach).astype(np.int64)
    cell -= cell.min(axis=0)
    width = int(cell[:, 1].max()) + 3
    key = (cell[:, 0] + 1) * width + (cell[:, 1] + 1)
    order = np.argsort(key, kind="stable")
    sorted_key = key[order]
    found_i, found_j = [], []
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            want = key + dx * width + dy
            lo = np.searchsorted(sorted_key, want, "left")
            hi = np.searchsorted(sorted_key, want, "right")
            counts = hi - lo
            total = int(counts.sum())
            if not total:
                continue
            ends = np.cumsum(counts)
            idx = np.repeat(lo - ends + counts, counts) + np.arange(total)
            found_i.append(np.repeat(np.arange(n), counts))
            found_j.append(order[idx])
    i, j = np.concatenate(found_i), np.concatenate(found_j)
    keep = i < j
    i, j = i[keep], j[keep]
    close = np.linalg.norm(pos[i] - pos[j], axis=1) < reach
    return i[close], j[close]


def deal_variants(pos: np.ndarray, group: np.ndarray, groups: Sequence[Mapping[str, Any]], reach: float,
                  rng: np.random.Generator) -> np.ndarray:
    """Each agent's variant index in its group's list: in a seeded order, the first variant no neighbour within
    ``reach`` already wears (a random one when all are taken)."""
    i, j = neighbour_pairs(pos, reach)
    near: list[list[int]] = [[] for _ in range(len(pos))]
    for a, b in zip(i.tolist(), j.tolist()):
        near[a].append(b)
        near[b].append(a)
    variant = np.full(len(pos), -1, dtype=np.int64)
    for a in rng.permutation(len(pos)).tolist():
        k = len(groups[group[a]]["variants"])
        taken = {int(variant[b]) for b in near[a] if group[b] == group[a] and variant[b] >= 0}
        free = [v for v in rng.permutation(k).tolist() if v not in taken]
        variant[a] = free[0] if free else int(rng.integers(k))
    return variant


def setup(crowd: Mapping[str, Any], seed: int, reach: float) -> dict[str, np.ndarray]:
    rng = np.random.default_rng(seed)
    pos, goal, speed, radius, group = [], [], [], [], []
    for g_index, g in enumerate(crowd["groups"]):
        x0, y0, x1, y1 = g["spawn"]
        gx0, gy0, gx1, gy1 = g["goal"]
        pos.append(np.c_[rng.uniform(x0, x1, g["count"]), rng.uniform(y0, y1, g["count"])])
        goal.append(np.c_[rng.uniform(gx0, gx1, g["count"]), rng.uniform(gy0, gy1, g["count"])])
        speed.append(np.clip(rng.normal(g["speed"][0], g["speed"][1], g["count"]), 0.2 * g["speed"][0], 3 * g["speed"][0]))
        radius.append(np.full(g["count"], g["radius"]))
        group.append(np.full(g["count"], g_index))
    out = {"pos": np.concatenate(pos), "goal": np.concatenate(goal), "speed": np.concatenate(speed),
           "radius": np.concatenate(radius), "group": np.concatenate(group)}
    spread = max(2 * float(out["radius"].max()) + 0.5, 1e-3)
    for _ in range(SPAWN_PASSES):   # a spawn box drawn at random overlaps: start everyone apart
        separate(out["pos"], out["radius"], spread, crowd["obstacles"])
    out["variant"] = deal_variants(out["pos"], out["group"], crowd["groups"], reach, rng)
    # waypoints are drawn last, so a crowd without them repeats the draws it always made
    legs = max((len(g["waypoints"]) for g in crowd["groups"]), default=0)
    route = np.repeat(out["goal"][:, None, :], legs + 1, axis=1)
    start = 0
    for g in crowd["groups"]:
        for w, (x0, y0, x1, y1) in enumerate(g["waypoints"]):
            route[start:start + g["count"], w] = np.c_[rng.uniform(x0, x1, g["count"]), rng.uniform(y0, y1, g["count"])]
        route[start:start + g["count"], len(g["waypoints"]):] = out["goal"][start:start + g["count"], None, :]
        start += g["count"]
    out["route"] = route
    out["leg"] = np.zeros(len(out["pos"]), dtype=np.int64)
    return out


def separate(pos: np.ndarray, radius: np.ndarray, reach: float, obstacles: np.ndarray) -> None:
    """Push overlapping agents apart, half each, and agents out of obstacles (in place)."""
    i, j = neighbour_pairs(pos, reach)
    if len(i):
        d = pos[j] - pos[i]
        dist = np.linalg.norm(d, axis=1)
        gap = radius[i] + radius[j] - dist
        hit = gap > 0
        if hit.any():
            n = d[hit] / np.maximum(dist[hit], 1e-9)[:, None]
            push = 0.5 * gap[hit][:, None] * n
            np.subtract.at(pos, i[hit], push)
            np.add.at(pos, j[hit], push)
    for cx, cy, r in obstacles:
        d = pos - (cx, cy)
        dist = np.linalg.norm(d, axis=1)
        inside = dist < r + radius
        if inside.any():
            pos[inside] = (cx, cy) + d[inside] / np.maximum(dist[inside], 1e-9)[:, None] * (r + radius[inside])[:, None]


def obstacles_at(crowd: Mapping[str, Any], t: float) -> np.ndarray:
    """The fixed obstacles and every gate closed at time ``t``."""
    shut = [(x, y, r) for x, y, r, windows in crowd.get("gates", ()) if any(a <= t < b for a, b in windows)]
    return np.vstack([crowd["obstacles"], np.asarray(shut).reshape(-1, 3)]) if shut else crowd["obstacles"]


def step(state: dict[str, np.ndarray], vel: np.ndarray, crowd: Mapping[str, Any], dt: float, reach: float,
         t: float = 0.0) -> np.ndarray:
    """One step at time ``t``; returns the new velocity."""
    pos, speed, radius = state["pos"], state["speed"], state["radius"]
    route, leg = state.get("route"), state.get("leg")
    if route is not None and route.shape[1] > 1:
        here = np.linalg.norm(route[np.arange(len(pos)), leg] - pos, axis=1) < radius + 0.5
        leg += here & (leg < route.shape[1] - 1)
        goal = route[np.arange(len(pos)), leg]
    else:
        goal = state["goal"]
    blocks = obstacles_at(crowd, t)
    to_goal = goal - pos
    dist = np.linalg.norm(to_goal, axis=1)
    want = to_goal / np.maximum(dist, 1e-9)[:, None] * np.minimum(speed, dist / max(dt, 1e-9))[:, None]
    steer = np.zeros_like(pos)
    i, j = neighbour_pairs(pos, reach)
    if len(i):
        d = pos[i] - pos[j]
        gap = np.linalg.norm(d, axis=1)
        room = np.maximum(gap - radius[i] - radius[j], 0.02)
        push = d / np.maximum(gap, 1e-9)[:, None] * (0.6 / room)[:, None]
        np.add.at(steer, i, push)
        np.subtract.at(steer, j, push)
    for cx, cy, r in blocks:
        d = pos - (cx, cy)
        gap = np.linalg.norm(d, axis=1)
        near = gap < r + radius + speed * LOOKAHEAD_S
        if near.any():
            room = np.maximum(gap[near] - r - radius[near], 0.02)
            steer[near] += d[near] / np.maximum(gap[near], 1e-9)[:, None] * (1.0 / room)[:, None]
    new = 0.5 * vel + 0.5 * (want + 0.25 * steer)
    fast = np.linalg.norm(new, axis=1)
    cap = 1.6 * speed
    over = fast > cap
    new[over] *= (cap[over] / fast[over])[:, None]
    pos += new * dt
    for _ in range(SEPARATION_PASSES):
        separate(pos, radius, reach, blocks)
    x0, y0, x1, y1 = crowd["area"]
    np.clip(pos[:, 0], x0 + radius, x1 - radius, out=pos[:, 0])
    np.clip(pos[:, 1], y0 + radius, y1 - radius, out=pos[:, 1])
    return new


def run_row(crowd: Mapping[str, Any], seed: int, steps: int, stride: int, dt: float, reach: float,
            variant_reach: float) -> dict[str, Any]:
    state = setup(crowd, seed, variant_reach)
    start = page_start(state, crowd, dt, reach)
    n = len(state["pos"])
    nsample = steps // stride + 1
    pos = np.zeros((nsample, n, 2))
    yaw = np.zeros((nsample, n))
    vel = np.zeros((n, 2))
    pos[0] = state["pos"]
    heading = state["goal"] - state["pos"]
    yaw[0] = np.arctan2(heading[:, 1], heading[:, 0])
    for k in range(1, steps + 1):
        vel = step(state, vel, crowd, dt, reach, (k - 1) * dt)
        if k % stride == 0:
            pos[k // stride] = state["pos"]
            moving = np.linalg.norm(vel, axis=1) > 0.05
            yaw[k // stride] = np.where(moving, np.arctan2(vel[:, 1], vel[:, 0]), yaw[k // stride - 1])
    return {"pos": pos, "yaw": yaw, "state": state, "start": start}


def page_start(state: Mapping[str, np.ndarray], crowd: Mapping[str, Any], dt: float, reach: float) -> dict[str, Any]:
    """The start a page needs to walk the same crowd with the same model (the skill's crowd_step.mjs): the agents
    as ``setup`` drew them, the crowd as read, and the step's ``dt`` and ``reach``. Written as out/start.json."""
    return {"schema": "render.crowd_start.v1", "dt": dt, "reach": reach,
            **{k: np.asarray(state[k]).tolist() for k in ("pos", "goal", "speed", "radius", "route", "leg")},
            "crowd": {"area": list(crowd["area"]), "obstacles": np.asarray(crowd["obstacles"]).tolist(),
                      "gates": [list(g) for g in crowd.get("gates", ())]}}


def measure_row(pos: np.ndarray, state: Mapping[str, np.ndarray], crowd: Mapping[str, Any], t: np.ndarray,
                variant_reach: float) -> dict[str, Any]:
    radius = state["radius"]
    collisions, clearance, inside = 0, np.inf, 0.0
    for k in range(pos.shape[0]):
        reach = 2 * float(radius.max()) + 0.5
        i, j = neighbour_pairs(pos[k], reach)
        if len(i):
            gap = np.linalg.norm(pos[k][i] - pos[k][j], axis=1) - radius[i] - radius[j]
            collisions += int((gap < -OVERLAP * np.minimum(radius[i], radius[j])).sum())
            clearance = min(clearance, float(gap.min()))
        for cx, cy, r in crowd["obstacles"]:
            depth = r + 0.0 - (np.linalg.norm(pos[k] - (cx, cy), axis=1) - radius)
            inside = max(inside, float(depth.max()))
    goal = state["goal"]
    end = pos[-1]
    reached = np.zeros(len(end), dtype=bool)
    for g_index, g in enumerate(crowd["groups"]):
        x0, y0, x1, y1 = g["goal"]
        mine = state["group"] == g_index
        reached[mine] = (end[mine, 0] >= x0) & (end[mine, 0] <= x1) & (end[mine, 1] >= y0) & (end[mine, 1] <= y1)
    reached |= np.linalg.norm(end - goal, axis=1) < 2 * radius
    speed = np.linalg.norm(np.diff(pos, axis=0), axis=2) / max(float(t[1] - t[0]), 1e-9) if len(t) > 1 else np.zeros((1, len(end)))
    tail = speed[-max(1, len(speed) // 4):].mean(axis=0)
    i, j = neighbour_pairs(pos[0], variant_reach)
    same = (state["group"][i] == state["group"][j]) & (state["variant"][i] == state["variant"][j])
    return {"collisions": collisions, "clearance_min_m": P._f(clearance if np.isfinite(clearance) else 0.0),
            "obstacle_penetration_max_m": P._f(max(0.0, inside)), "reached_share": P._f(reached.mean()),
            "stuck_share": P._f(float(((tail < 0.05) & ~reached).mean())), "speed_mean": P._f(speed.mean()),
            "variant_repeats": int(same.sum()), "diverged": bool(not np.isfinite(pos).all())}


def simulate(spec: Mapping[str, Any]) -> dict[str, Any]:
    started = time.perf_counter()
    params = spec["params"]
    crowd = read_crowd(params["crowd"])
    steps = int(params["steps"])
    stride = int(params.get("stride", max(1, steps // 100)))
    count = int(params.get("count", 1))
    dt = float(params.get("dt", 0.1))
    if not 1 <= steps <= STEPS_MAX or not 1 <= stride <= steps or not 1 <= count <= ROWS_MAX or not 0 < dt <= 1:
        P.fail(f"params.steps is 1 to {STEPS_MAX:,}, stride 1 to steps, count 1 to {ROWS_MAX} and dt 0 to 1 s")
    if count * crowd["agents"] * steps > WORK_MAX:
        P.fail(f"{count} rows of {crowd['agents']:,} agents for {steps:,} steps is past {WORK_MAX:,} agent steps a "
               "call: split the rows over calls started together")
    biggest = max(g["radius"] for g in crowd["groups"])
    variant_reach = float(params.get("variant_reach", 2 * biggest + 0.5))
    reach = max(2 * biggest + 0.5, 1e-3)
    base = int(params.get("seed", 0))
    ids = [f"r{i}" for i in range(count)]
    runs = [run_row(crowd, base + i, steps, stride, dt, reach, variant_reach) for i in range(count)]
    nsample = steps // stride + 1
    t = np.arange(nsample, dtype=np.float64) * stride * dt
    measured = [measure_row(r["pos"], r["state"], crowd, t, variant_reach) for r in runs]
    arrays = {"row_id": np.asarray(ids), "t": t,
              "positions": np.stack([r["pos"] for r in runs]).astype(np.float32),
              "yaw": np.stack([r["yaw"] for r in runs]).astype(np.float32),
              "group": runs[0]["state"]["group"].astype(np.int32),
              "variant": np.stack([r["state"]["variant"] for r in runs]).astype(np.int32),
              "diverged": np.asarray([m["diverged"] for m in measured])}
    doc = P.measures_bytes(["crowd"], ids, measured)
    P.OUT.mkdir(exist_ok=True)
    P.write_trace(arrays, P.OUT / "rows.npz")
    (P.OUT / "measures.json").write_bytes(doc)
    (P.OUT / "start.json").write_text(json.dumps(runs[0]["start"]))   # row 0's agents, for a page that walks them
    exported = None
    row = params.get("export_row")
    if row is not None:
        if not isinstance(row, int) or isinstance(row, bool) or not 0 <= row < count:
            P.fail(f"params.export_row is a row index from 0 to {count - 1}")
        state = runs[row]["state"]
        tracks = {}
        for a in range(crowd["agents"]):
            g = crowd["groups"][int(state["group"][a])]
            p = runs[row]["pos"][:, a]
            tracks[f"agent{a:05d}"] = {"pos": np.c_[p, np.zeros(len(p))], "yaw": runs[row]["yaw"][:, a],
                                       "group": g["id"], "variant": g["variants"][int(state["variant"][a])],
                                       "radius": g["radius"]}
        folder = P.OUT / "cache"
        folder.mkdir(exist_ok=True)
        SC.write_tracks(folder / "tracks.json", SC.tracks_doc(1.0 / (stride * dt), tracks))
        exported = {"row": row, "id": ids[row], "files": [{"path": "out/cache/tracks.json",
                                                            "sha256": P._sha(folder / "tracks.json")}]}
    output = P.arrays_hash(arrays)
    output.update(doc)
    final = arrays["positions"][:, -1].reshape(count, -1).astype(np.float64)
    report = {"op": "crowd.run", "engine": "numpy social force", "versions": {"numpy": np.__version__},
              "units": {"length": "m", "time": "s"}, "agents": crowd["agents"], "groups": len(crowd["groups"]),
              "rows": count, "steps": steps, "stride": stride, "samples": nsample, "dt": dt, "export": exported,
              "collisions": [m["collisions"] for m in measured],
              "determinism": "NumPy on one thread: the same seed repeats to the bit",
              "s_call": round(time.perf_counter() - started, 4),
              "state_hash": P.state_hash(final, np.zeros((count, 1))), "output_hash": output.hexdigest()}
    (P.OUT / "report.json").write_text(json.dumps(report, sort_keys=True, indent=1, default=str))
    return report


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] != "walk":
        print("usage: crowd.py walk <spec json>", file=sys.stderr)
        return 2
    spec = json.loads(argv[1])
    return P.run_verb(lambda: simulate(spec))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
