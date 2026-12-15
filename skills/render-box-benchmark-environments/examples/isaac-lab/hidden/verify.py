"""Verifier for Isaac-Cartpole (manager-based): rolls the submitted policy out on the frozen episodes and writes a score in [0, 1].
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

def begin(m, d, ctx):
    ctx["terms"] = 0.0


def observe(m, d, ctx):
    return np.concatenate([d.qpos, d.qvel])          # joint_pos_rel (default pose is zero), joint_vel_rel


def apply(m, d, a, ctx):
    d.ctrl[0] = 100.0 * a[0]                          # JointEffortActionCfg scale 100


def reward(m, d, a, ctx):
    out = bool(abs(d.qpos[0]) > 3.0)
    r = (1.0 * (not out) - 2.0 * out - 1.0 * d.qpos[1] ** 2 - 0.01 * abs(d.qvel[0]) - 0.005 * abs(d.qvel[1]))
    ctx["terms"] += r * DT                            # unverified: the reward manager multiplies weights by dt
    return r * DT, out


def final(ret, steps, ctx):
    return steps / HORIZON                            # the suite's zero-weight survival metric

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
