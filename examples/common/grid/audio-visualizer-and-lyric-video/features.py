"""Analyse a track once into per-frame features the page reads by frame number.
Usage: features.py <audio> <out features.js> <fps> <bands>
Writes a script file (window.FEATURES = {...}) so the page needs no fetch."""
import json
import sys

import numpy as np
import librosa

audio, out, fps, nb = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
sr = 22050
y, _ = librosa.load(audio, sr=sr, mono=True)
n_frames = int(np.ceil(len(y) / sr * fps))

# One STFT column per video frame, centred on the frame's time (a late window makes the picture lag).
hop = sr / fps
S = np.abs(librosa.stft(y, n_fft=2048, hop_length=512, center=True)) ** 2
col = lambda f: min(S.shape[1] - 1, int(round(f * hop / 512)))
P = np.stack([S[:, col(f)] for f in range(n_frames)], axis=1)

# Log-spaced bands from 40 Hz to 10 kHz; raw bins would let the bass dominate.
freqs = librosa.fft_frequencies(sr=sr, n_fft=2048)
edges = np.geomspace(40, 10000, nb + 1)
bands = np.stack([P[(freqs >= lo) & (freqs < hi)].sum(axis=0) for lo, hi in zip(edges[:-1], edges[1:])])
bands = np.log1p(bands)
bands /= np.maximum(np.percentile(bands, 98, axis=1, keepdims=True), 1e-9)   # per-band level
bands = np.clip(bands, 0, 1)

# Attack in one frame, release over about eight: follow rises at once, fall slowly.
rel = np.exp(-1.0 / 8.0)
for f in range(1, n_frames):
    bands[:, f] = np.maximum(bands[:, f], bands[:, f - 1] * rel)

rms = librosa.feature.rms(y=y, frame_length=2048, hop_length=512)[0]
loud = np.array([rms[min(len(rms) - 1, col(f))] for f in range(n_frames)])
loud = np.clip(loud / max(np.percentile(loud, 98), 1e-9), 0, 1)
silent = (loud < 0.02).astype(int)   # the page must rest on these frames

data = {"fps": fps, "frames": n_frames, "bands": nb, "duration_s": round(len(y) / sr, 3),
        "band": [[round(float(v), 3) for v in bands[:, f]] for f in range(n_frames)],
        "loud": [round(float(v), 3) for v in loud], "silent": silent.tolist()}
open(out, "w").write("window.FEATURES = " + json.dumps(data, separators=(",", ":")) + ";\n")
json.dump({k: data[k] for k in ("fps", "frames", "bands", "duration_s", "loud")}, open(out.replace(".js", ".json"), "w"))
