# Copied from examples/loco-mujoco and not rewritten for humanoid-motion-tracking-equivalent: hidden/success.json is this package's rule.
"""Verifier for UnitreeH1.walk: rolls the submitted policy out on the frozen episodes and writes a score in [0, 1].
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

MOTION = np.load(A / "motions" / "walk.npz")          # qpos [T, 26], qvel [T, 25], fps 100


def begin(m, d, ctx):
    ctx["k"] = int(ctx["row"]["frame"])               # the reset state is this frame of the motion


def observe(m, d, ctx):
    return np.concatenate([d.qpos[2:], d.qvel])       # 24 + 25 = 49, as the suite's default observation


def apply(m, d, a, ctx):
    lo, hi = m.actuator_ctrlrange[:, 0], m.actuator_ctrlrange[:, 1]
    d.ctrl[:] = lo + (a + 1) * 0.5 * (hi - lo)        # unverified: the suite's action scaling


def reward(m, d, a, ctx):
    ctx["k"] += 1
    ref = MOTION["qpos"][ctx["k"] % len(MOTION["qpos"])]
    track = float(np.exp(-2.0 * np.mean((d.qpos[7:] - ref[7:]) ** 2)))    # ours, not the suite's metric
    fell = not (0.6 < d.qpos[2] < 1.5)                # unverified: the suite's fall range for H1
    return (0.0 if fell else track), bool(fell)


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
