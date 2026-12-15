"""Score a submission on the frozen episodes: tests/verify.py of the ALE task. Runs in sandbox.run with
/opt/tools/gfx/bin/python (MuJoCo 4.1, NumPy). The submission is /home/user/submission/actions.npz:
actions [episode, step, 4] in [-1, 1]. Written, not run."""
import json
import sys
from pathlib import Path

import mujoco
import numpy as np

HERE = Path(__file__).parent / "assets"
SUB = Path("/home/user/submission/actions.npz")
SCALE, LOW, HIGH, SKIP, HORIZON, RADIUS = 0.01, [-0.2, 0.5, 0.06], [0.2, 0.7, 0.6], 5, 500, 0.05


def episode(model, row, actions):
    data = mujoco.MjData(model)
    mujoco.mj_resetData(model, data)
    obj = model.joint("objjoint").qposadr[0]
    data.qpos[obj:obj + 3] = row["obj"]
    model.site("goal").pos[:] = row["goal"]
    data.mocap_pos[0] = [0.0, 0.6, 0.2]
    mujoco.mj_forward(model, data)
    for a in actions[:HORIZON]:
        a = np.clip(a, -1, 1)
        data.mocap_pos[0] = np.clip(data.mocap_pos[0] + SCALE * a[:3], LOW, HIGH)
        data.ctrl[:] = [a[3], -a[3]]          # unverified: the original's gripper sign
        mujoco.mj_step(model, data, SKIP)
        if not np.isfinite(data.qpos).all():
            return False
        if np.linalg.norm(data.site("tcp").xpos - data.site("goal").xpos) <= RADIUS:
            return True
    return False


def main():
    reward = 0.0
    if SUB.exists():
        model = mujoco.MjModel.from_xml_path(str(HERE / "scene.xml"))
        eps = {k: np.array(v) for k, v in json.loads((HERE / "episodes.json").read_text()).items()}           # obj [N, 3], goal [N, 3]
        acts = np.load(SUB)["actions"]
        n = len(eps["obj"])
        wins = sum(episode(model, {"obj": eps["obj"][i], "goal": eps["goal"][i]}, acts[i])
                   for i in range(min(n, len(acts))))
        reward = wins / n
    json.dump({"reward": reward}, sys.stdout)


if __name__ == "__main__":
    main()
