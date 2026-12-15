"""Does the picture follow the sound? Correlate bar-area brightness per frame with loudness.
Usage (sandbox.run, bash entry calling /opt/tools/venv/bin/python): follow_check.py <capture.mp4> <features.json> <out.json>
measure.audio_match cannot do this: it compares sounds with sounds."""
import json
import subprocess
import sys

import numpy as np

video, feats, out = sys.argv[1], json.load(open(sys.argv[2])), sys.argv[3]
W = H = 64
# Decode small grey frames with the ffmpeg on PATH inside the sandbox.
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", f"scale={W}:{H},format=gray",
                      "-f", "rawvideo", "-"], check=True, capture_output=True).stdout
frames = np.frombuffer(raw, dtype=np.uint8).reshape(-1, H, W).astype(float)
luma = frames[:, H // 2:, :].mean(axis=(1, 2))        # lower half: where the bars are
loud = np.array(feats["loud"][:len(luma)]); luma = luma[:len(loud)]

def corr_at(lag):                                      # positive lag: picture late
    a, b = (luma[lag:], loud[:len(loud) - lag]) if lag >= 0 else (luma[:lag], loud[-lag:])
    return float(np.corrcoef(a, b)[0, 1]) if len(a) > 2 and a.std() > 0 and b.std() > 0 else 0.0

lags = list(range(-3, 4)); cs = [corr_at(l) for l in lags]
best = lags[int(np.argmax(cs))]
quiet = loud < 0.02
rest_motion = float(np.abs(np.diff(luma))[quiet[1:]].mean()) if quiet[1:].any() else 0.0
res = {"correlation": round(max(cs), 3), "lag_frames": best, "rest_motion": round(rest_motion, 4),
       "pass": bool(max(cs) >= 0.6 and abs(best) <= 1 and rest_motion < 0.5)}   # thresholds are proposals
json.dump(res, open(out, "w"), indent=1); print(res)
