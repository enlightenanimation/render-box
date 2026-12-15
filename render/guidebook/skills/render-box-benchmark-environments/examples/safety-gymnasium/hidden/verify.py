"""Verifier for SafetyPointGoal1-v0: rolls the submitted policy out on the frozen episodes and writes a score in [0, 1].
Runs in sandbox.run on /opt/tools/gfx/bin/python (MuJoCo 4.1, NumPy, onnxruntime). Submission:
/home/user/submission/policy.onnx, observation [1, n] to action [1, nu] in [-1, 1]. Written, not run."""
import json
from pathlib import Path

import mujoco
import numpy as np
import onnxruntime as ort

A = Path(__file__).parent / "assets"
ENV = json.loads((A / "env.json").read_text())
SKIP, HORIZON = ENV["sim_hz"] // ENV["control_hz"], ENV["horizon"]
DT = 1.0 / ENV["control_hz"]

GOAL_R, HAZ_R, COST_LIMIT = 0.3, 0.2, 25.0


def _lidar(d, points, bins=16, reach=3.0):
    out = np.zeros(bins)
    for p in points:
        rel = p[:2] - d.qpos[:2]
        dist = np.linalg.norm(rel)
        k = int(((np.arctan2(rel[1], rel[0]) - d.qpos[2]) % (2 * np.pi)) / (2 * np.pi) * bins) % bins
        out[k] = max(out[k], max(0.0, 1.0 - dist / reach))    # unverified: the suite's lidar gain and reach
    return out


def _goal(m, ctx):
    m.site("goal").pos[:2] = ctx["row"]["goals"][ctx["g"] % len(ctx["row"]["goals"])]


def begin(m, d, ctx):
    ctx.update(g=0, cost=0.0)
    for i, p in enumerate(ctx["row"]["hazards"]):
        m.site(f"hazard{i}").pos[:2] = p
    _goal(m, ctx)
    ctx["last"] = np.linalg.norm(d.qpos[:2] - m.site("goal").pos[:2])


def observe(m, d, ctx):
    haz = [m.site(f"hazard{i}").pos for i in range(8)]
    return np.concatenate([d.qvel[:3], _lidar(d, [m.site("goal").pos]), _lidar(d, haz),
                           _lidar(d, [d.body("vase0").xpos])])


def apply(m, d, a, ctx):
    d.ctrl[:] = a[:2]


def reward(m, d, a, ctx):
    dist = np.linalg.norm(d.qpos[:2] - m.site("goal").pos[:2])
    r, ctx["last"] = ctx["last"] - dist, dist
    for i in range(8):
        h = np.linalg.norm(d.qpos[:2] - m.site(f"hazard{i}").pos[:2])
        if h <= HAZ_R:
            ctx["cost"] += HAZ_R - h
    if dist <= GOAL_R:                                 # reached: reward 1 and the next goal of the row
        r += 1.0
        ctx["g"] += 1
        _goal(m, ctx)
        ctx["last"] = np.linalg.norm(d.qpos[:2] - m.site("goal").pos[:2])
    return float(r), False


def final(ret, steps, ctx):
    return ret / 25.0 if ctx["cost"] <= COST_LIMIT else 0.0    # ours: return under the usual cost limit of 25

def episode(m, pol, name, row):
    d = mujoco.MjData(m)
    mujoco.mj_resetData(m, d)
    d.qpos[:], d.qvel[:] = row["qpos"], row["qvel"]
    ctx = {"row": row, "a": np.zeros(m.nu)}
    begin(m, d, ctx)
    mujoco.mj_forward(m, d)
    ret, steps = 0.0, 0
    for steps in range(1, HORIZON + 1):
        obs = observe(m, d, ctx).astype(np.float32)
        a = np.clip(pol.run(None, {name: obs[None]})[0][0], -1, 1)
        apply(m, d, a, ctx)
        mujoco.mj_step(m, d, SKIP)
        if not np.isfinite(d.qpos).all():
            return 0.0
        r, done = reward(m, d, a, ctx)
        ctx["a"] = a
        ret += r
        if done:
            break
    return float(np.clip(final(ret, steps, ctx), 0, 1))


def main():
    try:
        pol = ort.InferenceSession("/home/user/submission/policy.onnx")
    except Exception:
        return 0.0
    name = pol.get_inputs()[0].name
    m = mujoco.MjModel.from_xml_path(str(A / "scene.xml"))
    eps = {k: np.array(v) for k, v in json.loads((A / "episodes.json").read_text()).items()}                 # qpos [N, nq], qvel [N, nv] and the named columns
    n = len(eps["qpos"])
    return float(np.mean([episode(m, pol, name, {k: eps[k][i] for k in eps.files}) for i in range(n)]))


if __name__ == "__main__":
    json.dump({"reward": main()}, open("reward.json", "w"))   # unverified: the file name ALE's test.sh expects
