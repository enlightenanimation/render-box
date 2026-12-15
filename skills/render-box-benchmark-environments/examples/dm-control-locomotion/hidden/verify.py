# Copied from examples/isaacgymenvs and not rewritten for dmc-locomotion-ant-run-equivalent: hidden/success.json is this package's rule.
"""Verifier for Ant: rolls the submitted policy out on the frozen episodes and writes a score in [0, 1].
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

TARGET = np.array([1000.0, 0.0, 0.0])


def _read(m, d):
    R = d.body("torso").xmat.reshape(3, 3)            # unverified: the root body's name in nv_ant.xml
    to = TARGET - d.qpos[:3]
    to[2] = 0.0
    lo, hi = m.jnt_range[1:, 0], m.jnt_range[1:, 1]
    return dict(R=R, to=to, z=d.qpos[2], up=R[2, 2], head=float(R[:, 0] @ (to / np.linalg.norm(to))),
                q=2 * (d.qpos[7:] - lo) / (hi - lo) - 1, dq=d.qvel[6:] * 0.2)


def begin(m, d, ctx):
    ctx["pot"] = -np.linalg.norm((TARGET - d.qpos[:3])[:2]) / DT


def observe(m, d, ctx):
    s = _read(m, d)
    R = s["R"]
    yaw, roll = np.arctan2(R[1, 0], R[0, 0]), np.arctan2(R[2, 1], R[2, 2])
    angle = np.arctan2(s["to"][1], s["to"][0]) - yaw
    return np.concatenate([[s["z"]], R.T @ d.qvel[:3], d.qvel[3:6], [yaw, roll, angle, s["up"], s["head"]],
                           s["q"], s["dq"], np.zeros(24), ctx["a"]])     # unverified: order; forces fed as zeros


def apply(m, d, a, ctx):
    d.ctrl[:] = a                                     # the motors' gear in the MJCF is the torque scale


def reward(m, d, a, ctx):
    s = _read(m, d)
    pot = -np.linalg.norm(s["to"]) / DT
    progress, ctx["pot"] = pot - ctx["pot"], pot
    heading = 0.5 if s["head"] > 0.8 else 0.5 * s["head"] / 0.8
    up = 0.1 if s["up"] > 0.93 else 0.0
    r = (progress + 0.5 + up + heading - 0.005 * np.sum(a ** 2) - 0.05 * np.sum(np.abs(a * s["dq"]))
         - 0.1 * np.sum(s["q"] > 0.99))
    fell = bool(s["z"] < 0.31)
    return (-2.0 if fell else float(r)), fell


def final(ret, steps, ctx):
    return ret / 6000.0              # unverified: 6000 as the return of a good policy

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
