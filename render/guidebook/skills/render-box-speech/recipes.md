# Speech recipes

Starting scripts for `sandbox.run`, written for this skill from the tools' documented interfaces; they have not run
as a CI job, so check their first output by eye. Run them from a `bash` entry as in `render-box-audio`'s recipe 0
(`/opt/tools/ml/bin/python` for librosa; plain `python3` is enough for the stdlib ones).

## 1. Words: exact match, WER, pace and gaps (stdlib)

```python
import json, re, sys
NUM = {"0": "zero", "1": "one", "2": "two", "3": "three", "4": "four", "5": "five", "6": "six", "7": "seven",
       "8": "eight", "9": "nine", "10": "ten"}
def norm(s):
    words = re.sub(r"[^a-z0-9' ]+", " ", s.lower()).split()
    return [NUM.get(w, w) for w in words]
def edits(a, b):                                    # word-level Levenshtein distance
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        prev, row[0] = row[0], i
        for j, y in enumerate(b, 1):
            prev, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, prev + (x != y))
    return row[-1]
line, take = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))   # line.json, transcript.json
ref, hyp = norm(line["text"]), norm(take["text"])
words = take["words"]
gaps = [round(b["start"] - a["end"], 3) for a, b in zip(words, words[1:])]
span = words[-1]["end"] - words[0]["start"] if words else 0
out = {"exact": ref == hyp, "wer": edits(ref, hyp) / max(len(ref), 1), "ref_words": len(ref), "hyp_words": len(hyp),
       "wps": round(len(hyp) / span, 2) if span else None, "max_gap_s": max(gaps, default=0.0), "gaps_s": gaps}
out["pass_words"] = out["exact"] if len(ref) < 10 else (out["wer"] <= 0.05 and len(ref) == len(hyp))
json.dump(out, open("out/words.json", "w"), indent=1)
print(json.dumps(out))
```

`len(ref) == len(hyp)` is a cheap guard only: a dropped or added word must still be read in the aligned words.
`max_gap_s` includes directed pauses: for `speech.gaps`, drop the gap after each word the direction names, then take
the largest of the rest (the undirected gap); for `speech.pauses`, compare those dropped gaps with their targets.

These recipes write working JSON. The gate's `numbers.report` is a `studio.report.v1` envelope whose `checks` carry
the ids `speech.words`, `speech.pauses`, `speech.gaps`, `speech.contour`, `speech.level` and `speech.voice_match`,
each with `value`, `limit`, `status` and `where` in seconds. The chosen take's lip sync is the kit's own `lipsync`
report (`mouth_opens`, `bilabials_close`).

## 2. Pitch contour, level and an F0 picture (ml venv)

```python
import json, sys
import numpy as np, librosa
from PIL import Image, ImageDraw
y, sr = librosa.load(sys.argv[1], sr=None, mono=True)
hop = 512
f0, voiced, _ = librosa.pyin(y, fmin=65, fmax=600, sr=sr, frame_length=2048, hop_length=hop)
t = librosa.times_like(f0, sr=sr, hop_length=hop)
v = voiced & np.isfinite(f0)
med = float(np.median(f0[v])) if v.any() else None
semi = 12 * np.log2(f0[v] / med) if med else np.array([])
tail = (t[v] >= t[v][-1] - 0.3) if v.any() else np.array([], bool)
slope = float(semi[tail][-5:].mean() - semi[tail][:5].mean()) if tail.sum() >= 10 else None
rms = librosa.feature.rms(y=y, frame_length=2048, hop_length=hop)[0]
clipped = float(np.mean(np.abs(y) >= 0.9999))
roll = librosa.feature.spectral_rolloff(y=y, sr=sr, hop_length=hop, roll_percent=0.99)[0]
loud = rms > np.percentile(rms, 50)                  # voiced-level frames only, so room tone does not pull it down
out = {"f0_median_hz": med, "range_semitones": float(np.ptp(np.percentile(semi, [5, 95]))) if semi.size else None,
       "final_300ms_slope_semitones": slope, "peak_dbfs": float(20 * np.log10(np.abs(y).max() + 1e-12)),
       "clipped_fraction": clipped, "rolloff99_hz": float(np.median(roll[loud[:roll.size]])) if loud.any() else None}
json.dump(out, open("out/pitch.json", "w"), indent=1)
W, H = 1200, 400                                     # F0 in the top half, RMS in dB below, 1 s grid
img = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(img)
x = lambda s: int(s / max(t[-1], 1e-6) * (W - 1))
for s in range(int(t[-1]) + 1):
    d.line([(x(s), 0), (x(s), H)], fill=(220, 220, 220))
pts = [(x(a), int(190 - (np.log2(b / 65) / np.log2(600 / 65)) * 180)) for a, b, ok in zip(t, f0, v) if ok]
if len(pts) > 1:
    d.line(pts, fill=(200, 40, 40), width=2)
db = 20 * np.log10(rms + 1e-9)
d.line([(x(a), int(390 - (max(b, -60) + 60) / 60 * 180)) for a, b in zip(t, db)], fill=(40, 40, 200), width=1)
img.save("out/f0.png")
```

Read `pitch.json` against the direction; show `f0.png` to the reviewers, never as a frame of the film. Run it on the
voice spec's neutral take once and keep its `f0_median_hz` and `rolloff99_hz` in the spec: `speech.voice_match`
passes when `12 * log2(f0 / f0_spec)` is within ±2 and the roll-off within 4,000 Hz of the spec's. Compare takes at
the same sample rate (a 24 kHz source cannot roll off above 12 kHz).

## 3. Mouth cues rounded to frames

```bash
printf '%s\n' "Same time tomorrow?" > line.txt
rhubarb -q -f json -d line.txt -o out/mouth.json take.wav       # amd64 only
```

```python
import json
FPS, START = 24, 264                                  # START: the cue's in-frame on the timeline
cues = json.load(open("out/mouth.json"))["mouthCues"]
frames = []
for c in cues:
    f0, f1 = START + round(c["start"] * FPS), START + round(c["end"] * FPS)
    if frames and f1 - f0 < 2:                        # merge a cue under 2 frames into the one before
        frames[-1]["f1"] = f1
    elif f1 > f0:
        frames.append({"f0": f0, "f1": f1, "shape": c["value"]})
json.dump({"fps": FPS, "cues": frames}, open("out/mouth_frames.json", "w"), indent=1)
```

Keep `out/mouth.json` as `face/<id>/mouth.json` and `out/mouth_frames.json` as `face/<id>/mouth_frames.json`.
`mouth_frames.json` is not a kit `lipsync` track (that is `{fps, frames: [{frame, open}]}`): give the kit the
Rhubarb file.

## 4. A quick lip-sync look while you work (stdlib; the gate uses the kit's `lipsync`)

```python
import json
FPS, START = 24, 264
words = json.load(open("take.transcript.json"))["words"]
mouth = json.load(open("out/mouth_frames.json"))["cues"]
shape = lambda f: next((c["shape"] for c in mouth if c["f0"] <= f < c["f1"]), "X")
rows = []
for w in words:
    f = START + w["start"] * FPS
    opens = any(shape(round(f) + k) not in ("A", "X") for k in range(-2, 3))
    closed = None
    if w["word"].lower().lstrip("'\"")[:1] in ("p", "b", "m"):
        closed = any(shape(round(f) + k) == "A" for k in range(-1, 2))
    rows.append({"word": w["word"], "frame": round(f, 1), "opens_within_2": opens, "pbm_closed_within_1": closed})
fails = [r for r in rows if not r["opens_within_2"] or r["pbm_closed_within_1"] is False]
json.dump({"rows": rows, "fails": fails}, open("out/lipsync_quick.json", "w"), indent=1)
```

This is a working look, not the gate: report it as your own measurement. The gate is the kit's `lipsync`.
