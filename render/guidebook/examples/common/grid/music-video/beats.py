"""Beat map for a song: beats, downbeats, bar numbers and frame numbers.
Usage: beats.py <audio> <out.json> <fps>
Runs inside sandbox.run under /opt/tools/ml/bin/python (beat_this 1.1.0, librosa 1.0.1)."""
import json
import sys

import numpy as np
import librosa
from beat_this.inference import File2Beats  # class confirmed in beat_this/inference.py

audio, out, fps = sys.argv[1], sys.argv[2], float(sys.argv[3])

# dbn=False keeps madmom (non-commercial model files) out of the run.
# The image bakes final0.ckpt and links it into the worker's torch hub cache (render_cpu.sh), so the short
# name resolves with no download. Read in the image recipe, not run.
tracker = File2Beats(checkpoint_path="final0", device="cpu", dbn=False)
beats, downbeats = tracker(audio)  # two arrays of times in seconds
beats = np.asarray(beats, dtype=float)
downbeats = np.asarray(downbeats, dtype=float)
if len(beats) < 8:
    sys.exit("fewer than 8 beats found: not a steady-pulse song, plan by hand")

# Lost tracking shows as neighbouring intervals that differ wildly.
iv = np.diff(beats)
jumpy = float(np.mean(np.abs(np.diff(iv)) > 0.4 * iv[:-1])) if len(iv) > 2 else 0.0

# Check the downbeat phase with low-band energy: kicks usually sit on beat one.
y, sr = librosa.load(audio, sr=22050, mono=True)
S = np.abs(librosa.stft(y, n_fft=2048, hop_length=512))
freqs = librosa.fft_frequencies(sr=sr, n_fft=2048)
low = S[freqs < 150].sum(axis=0)
low_at = lambda t: float(low[min(len(low) - 1, int(round(t * sr / 512)))])
per_bar = int(round(np.median(np.diff(np.searchsorted(beats, downbeats))))) if len(downbeats) > 2 else 4
first = int(np.searchsorted(beats, downbeats[0] - 0.05)) if len(downbeats) else 0
phase_energy = [float(np.mean([low_at(t) for t in beats[p::per_bar]])) for p in range(per_bar)]

rows = []
for i, t in enumerate(beats):
    k = i - first
    rows.append({"t_s": round(float(t), 4), "frame": int(round(t * fps)),
                 "bar": k // per_bar + 1 if k >= 0 else 0, "beat_in_bar": k % per_bar + 1 if k >= 0 else 0})
json.dump({"fps": fps, "tempo_bpm_median": round(60.0 / float(np.median(iv)), 2), "beats_per_bar": per_bar,
           "duration_s": round(len(y) / sr, 3), "beats": rows, "downbeats": [round(float(t), 4) for t in downbeats],
           "check": {"jumpy_share": round(jumpy, 3), "low_energy_by_phase": phase_energy,
                     "tracker_phase": first % per_bar, "loudest_phase": int(np.argmax(phase_energy))}},
          open(out, "w"), indent=1)
