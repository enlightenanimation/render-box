# Copied from examples/dm-control-suite and not rewritten for tdmpc2-mt30-cartpole-swingup: hidden/success.json is this package's rule.
"""Verifier for dmc-cartpole-swingup: rolls the submitted policy out on the frozen episodes and writes a score in [0, 1].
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

def begin(m, d, ctx):
    pass


def observe(m, d, ctx):
    return np.array([d.qpos[0], np.cos(d.qpos[1]), np.sin(d.qpos[1]), d.qvel[0], d.qvel[1]])


def apply(m, d, a, ctx):
    d.ctrl[0] = a[0]


def reward(m, d, a, ctx):
    upright = (np.cos(d.qpos[1]) + 1) / 2
    centered = (1 + tol(d.qpos[0], margin=2)) / 2
    small_control = (4 + tol(d.ctrl[0], margin=1, vam=0, sigmoid="quadratic")) / 5
    small_velocity = (1 + tol(d.qvel[1], margin=5)) / 2
    return float(upright * small_control * small_velocity * centered), False


def final(ret, steps, ctx):
    return ret / HORIZON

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
