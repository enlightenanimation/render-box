"""Verifier for hover-aviary-v0: rolls the submitted policy out on the frozen episodes and writes a score in [0, 1].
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

KF, MASS, G = 3.16e-10, 0.027, 9.8
HOVER_RPM = np.sqrt(MASS * G / (4 * KF))
TARGET = np.array([0.0, 0.0, 1.0])


def begin(m, d, ctx):
    ctx["hist"] = np.zeros((15, 4))                   # ctrl_freq // 2 past actions, as BaseRLAviary keeps


def _rpy(q):
    w, x, y, z = q
    return np.array([np.arctan2(2 * (w * x + y * z), 1 - 2 * (x * x + y * y)),
                     np.arcsin(np.clip(2 * (w * y - z * x), -1, 1)),
                     np.arctan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z))])


def observe(m, d, ctx):
    return np.concatenate([d.qpos[:3], _rpy(d.qpos[3:7]), d.qvel[:3], d.qvel[3:6], ctx["hist"].ravel()])


def apply(m, d, a, ctx):
    ctx["hist"] = np.vstack([ctx["hist"][1:], a])
    rpm = HOVER_RPM * (1 + 0.05 * a)
    d.ctrl[:] = KF * rpm ** 2                         # thrust of each rotor in newtons


def reward(m, d, a, ctx):
    dist = np.linalg.norm(TARGET - d.qpos[:3])
    r, p = _rpy(d.qpos[3:7])[:2]
    out = abs(d.qpos[0]) > 1.5 or abs(d.qpos[1]) > 1.5 or d.qpos[2] > 2.0 or abs(r) > 0.4 or abs(p) > 0.4
    return max(0.0, 2.0 - dist ** 4), bool(dist < 1e-4 or out)       # unverified: the truncation bounds


def final(ret, steps, ctx):
    return ret / (2.0 * HORIZON)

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
