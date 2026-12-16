# Copied from examples/mujoco-playground and not rewritten for mjlab-velocity-flat-go1-equivalent: hidden/success.json is this package's rule.
"""Verifier for Go1JoystickFlatTerrain: rolls the submitted policy out on the frozen episodes and writes a score in [0, 1].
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
    ctx["default"] = m.key("home").qpos[7:].copy()    # unverified: the keyframe's name
    ctx["cmd"] = np.asarray(ctx["row"]["command"], float)


def observe(m, d, ctx):
    R = d.body("trunk").xmat.reshape(3, 3)            # unverified: the base body's name
    return np.concatenate([R.T @ d.qvel[:3], d.qvel[3:6], R.T @ np.array([0, 0, -1.0]),
                           d.qpos[7:] - ctx["default"], d.qvel[6:], ctx["a"], ctx["cmd"]])   # 48; order unverified


def apply(m, d, a, ctx):
    d.ctrl[:] = ctx["default"] + 0.5 * a              # position targets; kp 35, kd 0.5 live in the model


def reward(m, d, a, ctx):
    R = d.body("trunk").xmat.reshape(3, 3)
    v = R.T @ d.qvel[:3]
    lin = np.exp(-np.sum((ctx["cmd"][:2] - v[:2]) ** 2) / 0.25)
    ang = np.exp(-(ctx["cmd"][2] - d.qvel[5]) ** 2 / 0.25)
    fell = bool(R[2, 2] < 0.0)                        # unverified: the suite's end rule
    return (0.0 if fell else float(1.0 * lin + 0.5 * ang)), fell


def final(ret, steps, ctx):
    return ret / (1.5 * HORIZON)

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
