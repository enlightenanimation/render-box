"""tests/verify.py: score a submitted policy on the frozen states. The submission is
/home/user/submission/policy.py with act(obs: dict) -> 7 numbers in [-1, 1]. The verifier owns the simulator,
the controller and the predicate; the policy sees only observe.json's keys. Runs on /opt/tools/gfx/bin/python
(MuJoCo 4.1, mink 1.4, NumPy). Written, not run."""
import importlib.util
import json
import sys
from pathlib import Path

import mujoco
import numpy as np

HERE = Path(__file__).parent / "assets"
SUB = Path("/home/user/submission/policy.py")
SUBSTEPS, HORIZON, OPEN_BELOW = 25, 600, -0.14      # 500 Hz / 20 Hz
POS_MAX, ROT_MAX = 0.05, 0.5
EEF = "gripper0_grip_site"                           # unverified: robosuite's site name


def observe(model, data):
    return {"robot0_joint_pos": data.qpos[:7].copy(), "robot0_gripper_qpos": data.qpos[7:9].copy(),
            "robot0_eef_pos": data.site(EEF).xpos.copy(), "robot0_eef_mat": data.site(EEF).xmat.copy()}


def arm_torque(model, data, target_pos):
    """A position-only operational-space step standing in for OSC_POSE: J^T (kp e - kd v) + gravity."""
    jac = np.zeros((3, model.nv))
    mujoco.mj_jacSite(model, data, jac, None, model.site(EEF).id)
    err = target_pos - data.site(EEF).xpos
    vel = jac @ data.qvel
    tau = jac.T @ (150.0 * err - 2 * np.sqrt(150.0) * vel)
    return tau[:7] + data.qfrc_bias[:7]


def episode(model, state, act):
    data = mujoco.MjData(model)
    data.qpos[:], data.qvel[:] = state[:model.nq], state[model.nq:]
    mujoco.mj_forward(model, data)
    joint = model.joint("wooden_cabinet_1_middle_level").qposadr[0]
    for _ in range(HORIZON):
        a = np.clip(np.asarray(act(observe(model, data)), dtype=float), -1, 1)
        target = data.site(EEF).xpos + POS_MAX * a[:3]          # unverified: rotation part of the action is dropped here
        for _ in range(SUBSTEPS):
            data.ctrl[:7] = arm_torque(model, data, target)     # unverified: assumes 7 torque actuators then the gripper
            data.ctrl[7:] = a[6]
            mujoco.mj_step(model, data)
        if not np.isfinite(data.qpos).all():
            return False
        if data.qpos[joint] < OPEN_BELOW:
            return True
    return False


def main():
    reward = 0.0
    if SUB.exists():
        spec = importlib.util.spec_from_file_location("policy", SUB)
        policy = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(policy)
        model = mujoco.MjModel.from_xml_path(str(HERE / "scene.xml"))
        states = {k: np.array(v) for k, v in json.loads((HERE / "episodes.json").read_text()).items()}["states"]       # [50, nq + nv]
        reward = sum(episode(model, s, policy.act) for s in states) / len(states)
    json.dump({"reward": float(reward)}, sys.stdout)


if __name__ == "__main__":
    main()
