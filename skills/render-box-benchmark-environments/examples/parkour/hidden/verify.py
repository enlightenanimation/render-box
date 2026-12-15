# Copied from examples/legged-gym and not rewritten for parkour-go1-rough-equivalent: hidden/success.json is this package's rule.
"""Verifier: run the submitted policy on hidden terrain seeds and levels; reward in [0, 1]. No clock is read."""
import json, sys, glob
import numpy as np, onnxruntime as ort
sys.path.insert(0, "assets"); from env import LeggedVelocity

def main():
    try: pol = ort.InferenceSession("/home/user/submission/policy.onnx")   # obs [1, n] -> action [1, nu]
    except Exception: return 0.0
    name = pol.get_inputs()[0].name; scores = []
    for inst in sorted(glob.glob("assets/instances/i*")):          # each fork: another terrain seed, friction, mass
        env = LeggedVelocity(f"{inst}/scene.xml", f"{inst}/terrain.json")
        for level in range(5):
            env.level = level
            for ep in range(4):
                obs, _ = env.reset(seed=1000 * level + ep); err = []; fell = False
                while True:
                    act = pol.run(None, {name: obs[None]})[0][0]
                    obs, _, term, trunc, info = env.step(act); err.append(info["track_err"])
                    if term or trunc: fell = term; break
                track = float(np.clip(1.0 - np.mean(err) / 1.0, 0, 1))      # 1 m/s mean error scores 0
                scores.append(0.0 if fell else track)
    return float(np.mean(scores)) if scores else 0.0

if __name__ == "__main__":
    json.dump({"reward": main()}, open("reward.json", "w"))    # unverified: the file name ALE's test.sh expects
