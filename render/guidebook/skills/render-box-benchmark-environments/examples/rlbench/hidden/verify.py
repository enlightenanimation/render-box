"""Scores a submitted final-state file against success.json. Written, not run.
Submission: /home/user/submission/final.npz with qpos [N, nq] and variation [N], one row an episode of episodes.json."""
import json, sys
import numpy as np
import mujoco  # in the Render Box image (4.1.0)

def main(sub="/home/user/submission/final.npz", assets="tests/assets"):
    model = mujoco.MjModel.from_xml_path(f"{assets}/env/scene.xml")
    rule = json.load(open(f"{assets}/success.json"))["by_variation"]
    try:
        data = np.load(sub)
        qpos, var = data["qpos"], data["variation"]
    except Exception:
        print(json.dumps({"reward": 0.0})); return
    ok = 0
    for row, v in zip(qpos, var):
        r = rule[str(int(v))]
        jid = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_JOINT, r["joint"])
        ok += float(row[model.jnt_qposadr[jid]] > r["above"])
    # unverified: a final-state submission can be forged; the generated verifier of the skill rolls the policy out itself
    print(json.dumps({"reward": ok / max(len(var), 1)}))

if __name__ == "__main__":
    main(*sys.argv[1:])
