"""Verifier: scores one recorded route with score.py. Written, not run.
The run that makes events.json needs CARLA, which Render Box does not carry; this only turns its event list into the
reward. No clock is read."""
import json
import sys

sys.path.insert(0, "/tests")
from score import driving_score  # noqa: E402

try:
    out = driving_score(json.load(open("/home/user/submission/events.json")))
    reward = out["score_composed"] / 100
except Exception:  # an absent or unreadable event list scores nothing
    reward = 0.0
json.dump({"reward": reward}, open("/logs/verifier/reward.json", "w"))  # unverified: ALE's reward path
