# Copied from examples/humanoidbench and not rewritten for protomotions-steering-equivalent: hidden/success.json is this package's rule.
"""Verifier for h1-walk-v0: rolls the submitted policy out on the frozen episodes and writes a score in [0, 1].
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


def tol(x, lo=0.0, hi=0.0, margin=0.0, sigmoid="gaussian", vam=0.1):
    """dm_control's rewards.tolerance: 1 inside [lo, hi], falling to vam at one margin outside.
    unverified: written from memory of dm_control/utils/rewards.py"""
    x = np.asarray(x, float)
    inside = (lo <= x) & (x <= hi)
    if margin == 0:
        return np.where(inside, 1.0, 0.0)
    dist = np.where(x < lo, lo - x, x - hi) / margin
    if sigmoid == "gaussian":
        v = np.exp(-0.5 * (dist * np.sqrt(-2 * np.log(vam))) ** 2)
    elif sigmoid == "quadratic":
        s = dist * np.sqrt(1 - vam)
        v = np.where(np.abs(s) < 1, 1 - s ** 2, 0.0)
    else:                                   # linear
        s = dist * (1 - vam)
        v = np.where(np.abs(s) < 1, 1 - s, 0.0)
    return np.where(inside, 1.0, v)

STAND, SPEED, BAR = 1.65, 1.0, 700.0


def begin(m, d, ctx):
    pass


def observe(m, d, ctx):
    return np.concatenate([d.qpos, d.qvel])


def apply(m, d, a, ctx):
    ctx["com0"] = d.subtree_com[1][0]
    lo, hi = m.actuator_ctrlrange[:, 0], m.actuator_ctrlrange[:, 1]
    d.ctrl[:] = lo + (a + 1) * 0.5 * (hi - lo)        # unverified: the benchmark's action scaling


def reward(m, d, a, ctx):
    standing = tol(d.site("head").xpos[2], STAND, np.inf, margin=STAND / 4)       # unverified: site name
    upright = tol(d.body("torso_link").xmat[8], 0.9, np.inf, margin=1.9, sigmoid="linear", vam=0)
    small_control = (4 + np.mean(tol(d.actuator_force, margin=10, vam=0, sigmoid="quadratic"))) / 5
    com_velocity = (d.subtree_com[1][0] - ctx["com0"]) / DT
    move = (5 * tol(com_velocity, SPEED, np.inf, margin=SPEED, sigmoid="linear", vam=0) + 1) / 6
    return float(small_control * standing * upright * move), bool(d.qpos[2] < 0.2)


def final(ret, steps, ctx):
    return 1.0 if ret >= BAR else 0.0                 # the benchmark's success bar for walk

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
