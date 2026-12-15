"""Verifier: the submitted policy drives the fixed road from 20 seeded starts; the score is the fraction of
episodes that arrive (MetaDrive's success rate). Submission: /home/user/submission/policy.onnx, observation
[1, 23] to action [1, 2]. Runs in sandbox.run on /opt/tools/gfx/bin/python. Written, not run."""
import json
import sys

import numpy as np
import onnxruntime as ort

sys.path.insert(0, "assets")
from env import Drive                                   # the visible environment, copied beside the test


def main():
    try:
        pol = ort.InferenceSession("/home/user/submission/policy.onnx")
    except Exception:
        return 0.0
    name, env, wins = pol.get_inputs()[0].name, Drive("assets/map.json"), 0
    for seed in range(20):
        obs, _ = env.reset(seed=seed)
        while True:
            obs, _, term, trunc, info = env.step(pol.run(None, {name: obs[None]})[0][0])
            if not np.isfinite(obs).all():
                break
            if term or trunc:
                wins += bool(info["arrive_dest"])
                break
    return wins / 20


if __name__ == "__main__":
    json.dump({"reward": main()}, open("reward.json", "w"))   # unverified: the file name ALE's test.sh expects
