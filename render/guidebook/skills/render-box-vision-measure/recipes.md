# Vision recipes

Starting scripts for a `bash` `sandbox.run` on the open image, written for this skill from the libraries' documented
APIs and the image's build checks (which load every model below). They have not run as a CI job: run each on its
self-test pair (step 2 of the loop) before you trust it. Decode first, inside the same call:

```bash
#!/bin/bash
set -euo pipefail
. /opt/tools/env.sh 2>/dev/null || true
export HOME=/work/home HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
mkdir -p out frames
ffmpeg -v error -i shot.mp4 -vf fps=24 frames/f_%04d.png
/opt/tools/venv/bin/python pose.py 24 > out/pose.json
```

## 1. Pose: jitter, limb-length CV, worst frame (tool venv)

```python
import glob, json, sys
import numpy as np, cv2, mediapipe as mp
from mediapipe.tasks.python import BaseOptions, vision
fps = float(sys.argv[1])
opts = vision.PoseLandmarkerOptions(base_options=BaseOptions(model_asset_path="/opt/tools/models/pose_landmarker_full.task"),
                                    running_mode=vision.RunningMode.VIDEO, num_poses=1)
pts, world, found = [], [], []
with vision.PoseLandmarker.create_from_options(opts) as marker:
    for i, path in enumerate(sorted(glob.glob("frames/f_*.png"))):
        rgb = cv2.cvtColor(cv2.imread(path), cv2.COLOR_BGR2RGB)
        res = marker.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb), round(i * 1000 / fps))
        ok = bool(res.pose_landmarks)
        found.append(ok)
        pts.append([[l.x, l.y] for l in res.pose_landmarks[0]] if ok else None)
        world.append([[l.x, l.y, l.z] for l in res.pose_world_landmarks[0]] if ok else None)
BONES = {"l_upper_arm": (11, 13), "l_forearm": (13, 15), "r_upper_arm": (12, 14), "r_forearm": (14, 16),
         "l_thigh": (23, 25), "l_shin": (25, 27), "r_thigh": (24, 26), "r_shin": (26, 28)}
cv_by_bone, worst = {}, None
for name, (a, b) in BONES.items():
    lens = np.array([np.linalg.norm(np.subtract(w[a], w[b])) if w else np.nan for w in world])
    if np.isfinite(lens).sum() > 10:
        cv_by_bone[name] = float(np.nanstd(lens) / np.nanmean(lens))
        dev = np.abs(lens - np.nanmedian(lens)); k = int(np.nanargmax(dev))
        if worst is None or dev[k] > worst[2]:
            worst = (name, k, float(dev[k]))
jit = []
for p0, p1, p2 in zip(pts, pts[1:], pts[2:]):
    if p0 and p1 and p2:
        a, b, c = map(np.array, (p0, p1, p2))
        shoulder = np.linalg.norm(b[11] - b[12]) or 1.0
        jit.append(float(np.mean(np.linalg.norm(c - 2 * b + a, axis=1)) / shoulder))
print(json.dumps({"frames": len(found), "with_pose": int(sum(found)), "jitter": float(np.mean(jit)) if jit else None,
                  "limb_cv": cv_by_bone, "worst": {"bone": worst[0], "frame": worst[1]} if worst else None}))
```

Run the same script on the reference clip; the gate number is the jitter ratio, candidate over reference.

## 2. Identity with YuNet and SFace (tool venv)

```python
import glob, json, sys
import numpy as np, cv2
zoo = "/opt/tools/models/opencv-zoo"
rec = cv2.FaceRecognizerSF.create(f"{zoo}/face_recognition_sface/face_recognition_sface_2021dec.onnx", "")
def feature(img):
    h, w = img.shape[:2]
    det = cv2.FaceDetectorYN.create(f"{zoo}/face_detection_yunet/face_detection_yunet_2023mar.onnx", "", (w, h), 0.6, 0.3, 5000)
    _, faces = det.detect(img)
    if faces is None:
        return None
    face = max(faces, key=lambda f: f[2] * f[3])        # the largest face
    return rec.feature(rec.alignCrop(img, face))
refs = [f for f in (feature(cv2.imread(p)) for p in sorted(glob.glob("ref/*.png"))) if f is not None]
rows = []
for p in sorted(glob.glob("frames/f_*.png"))[::24]:      # 1 fps
    f = feature(cv2.imread(p))
    rows.append({"frame": p, "cos": None if f is None or not refs else
                 float(np.median([rec.match(f, r, cv2.FaceRecognizerSF_FR_COSINE) for r in refs]))})
got = [r["cos"] for r in rows if r["cos"] is not None]
print(json.dumps({"measured": len(got), "of": len(rows), "median_cos": float(np.median(got)) if got else None,
                  "worst": min(rows, key=lambda r: 9 if r["cos"] is None else r["cos"]) if rows else None}))
```

YuNet works best on faces about 10 to 300 px across: downscale a 4K close-up before detecting.

## 3. Camera move against the plan (tool venv)

```python
import glob, json
import numpy as np, cv2
paths = sorted(glob.glob("frames/f_*.png"))
prev = cv2.cvtColor(cv2.imread(paths[0]), cv2.COLOR_BGR2GRAY)
tx, ty, rot, scale, inl = [0.0], [0.0], [0.0], [1.0], []
for p in paths[1:]:
    cur = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2GRAY)
    a = cv2.goodFeaturesToTrack(prev, maxCorners=400, qualityLevel=0.01, minDistance=8)   # pass mask= to drop the subject
    b, st, _ = cv2.calcOpticalFlowPyrLK(prev, cur, a, None)
    m, keep = cv2.estimateAffinePartial2D(a[st == 1], b[st == 1], method=cv2.RANSAC)
    inl.append(float(keep.mean()) if keep is not None else 0.0)
    if m is None:
        m = np.array([[1, 0, 0], [0, 1, 0]], float)
    tx.append(tx[-1] - m[0, 2]); ty.append(ty[-1] - m[1, 2])            # the camera moves opposite to the image
    rot.append(rot[-1] + float(np.degrees(np.arctan2(m[1, 0], m[0, 0])))); scale.append(scale[-1] * float(np.hypot(m[0, 0], m[1, 0])))
json.dump({"tx": tx, "ty": ty, "rot_deg": rot, "scale": scale, "inlier_median": float(np.median(inl))},
          open("out/flow.json", "w"))
```

Build the planned curve the same length from `camera.json` (a pan of angle a on focal length f px moves the image by
about f x a in radians), then report Pearson r, the end error over frame width and the cross-correlation lag.

## 4. Depth layers (ml venv)

```python
import glob
import numpy as np, torch
from PIL import Image
from transformers import AutoImageProcessor, AutoModelForDepthEstimation
src = "/opt/tools/models/depth-anything-v2-small"
proc, model = AutoImageProcessor.from_pretrained(src), AutoModelForDepthEstimation.from_pretrained(src).eval()
for p in sorted(glob.glob("frames/f_*.png"))[::24]:
    img = Image.open(p).convert("RGB")
    with torch.inference_mode():
        d = model(**proc(images=img, return_tensors="pt")).predicted_depth[0].numpy()
    d = (d - d.min()) / max(float(d.max() - d.min()), 1e-6)
    Image.fromarray((d * 65535).astype(np.uint16)).resize(img.size).save(p.replace("frames/", "out/depth_"))
```

Feed the 16-bit maps to the kit's not-slide check, which counts the bands. About 1.4 s a frame on one thread.

## 5. Cuts, vmaf, tracks

```python
from scenedetect import ContentDetector, detect                 # tool venv
cuts = [s[0].get_frames() for s in detect("edit.mp4", ContentDetector())][1:]
```

Compare each planned cut frame with the nearest detected one (±2 frames); list unmatched on both sides.

```bash
ffmpeg -v error -i master.mov -pix_fmt yuv420p ref.y4m             # scratch, not out/: Y4M runs to gigabytes
ffmpeg -v error -i final.mp4 -pix_fmt yuv420p dist.y4m
vmaf -r ref.y4m -d dist.y4m --json -o out/vmaf.json               # pooled_metrics.vmaf.mean and .min
rm -f ref.y4m dist.y4m
```

Only `out/` comes back from the call, so keep every large intermediate (decoded frames, Y4M) beside the inputs.

```python
import numpy as np, supervision as sv                             # tool venv
from trackers import ByteTrackTracker
tracker, ids_per_frame = ByteTrackTracker(), []
for boxes, scores in detections_per_frame:                       # your boxes from YuNet, pose or image.detect
    t = tracker.update(sv.Detections(xyxy=np.array(boxes, np.float32), confidence=np.array(scores, np.float32),
                                     class_id=np.zeros(len(boxes), int)))
    ids_per_frame.append([int(i) for i in t.tracker_id if i >= 0])
```

An identity switch is a frame where the subject's box keeps its place but its id changes; count them per shot.

## 6. Mouth curve against the audio (tool venv, then ml venv)

`mouth.py` (tool venv) writes `jawOpen` per frame; `OFFSET` is where the take starts inside the clip, in seconds.

```python
import glob, json, sys
import cv2, mediapipe as mp
from mediapipe.tasks.python import BaseOptions, vision
fps = float(sys.argv[1])
opts = vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path="/opt/tools/models/face_landmarker.task"),
                                    running_mode=vision.RunningMode.VIDEO, num_faces=1, output_face_blendshapes=True)
jaw = []
with vision.FaceLandmarker.create_from_options(opts) as marker:
    for i, path in enumerate(sorted(glob.glob("frames/f_*.png"))):
        rgb = cv2.cvtColor(cv2.imread(path), cv2.COLOR_BGR2RGB)
        res = marker.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb), round(i * 1000 / fps))
        shapes = {c.category_name: c.score for c in res.face_blendshapes[0]} if res.face_blendshapes else {}
        jaw.append(shapes.get("jawOpen"))
json.dump({"fps": fps, "jaw_open": jaw}, open("out/mouth_curve.json", "w"))
```

`lag.py` (ml venv) puts the take's RMS on the same frame grid and cross-correlates over ±0.3 s:

```python
import json, sys
import numpy as np, librosa
FPS, OFFSET = 24.0, float(sys.argv[2])
jaw = np.array([np.nan if v is None else v for v in json.load(open("out/mouth_curve.json"))["jaw_open"]])
y, sr = librosa.load(sys.argv[1], sr=48000, mono=True)
hop = int(sr / FPS)
rms = librosa.feature.rms(y=y, frame_length=2 * hop, hop_length=hop, center=True)[0]
audio = np.full(jaw.size, np.nan)
k0 = int(round(OFFSET * FPS))
n = max(0, min(rms.size, jaw.size - k0))
audio[k0:k0 + n] = rms[:n]
best, z = None, lambda v: (v - np.nanmean(v)) / (np.nanstd(v) or 1.0)
for lag in range(-int(0.3 * FPS), int(0.3 * FPS) + 1):         # lag > 0: the mouth moves after the sound
    a, m = audio[max(0, -lag):jaw.size - max(0, lag)], jaw[max(0, lag):jaw.size - max(0, -lag)]
    ok = np.isfinite(a) & np.isfinite(m)
    if ok.sum() >= FPS:
        r = float(np.corrcoef(z(a[ok]), z(m[ok]))[0, 1])
        if best is None or r > best[1]:
            best = (lag, r, int(ok.sum()))
out = {"lag_frames": best[0], "peak_r": round(best[1], 3), "frames": best[2]} if best else {"lag_frames": None}
json.dump(out, open("out/lipsync_lag.json", "w")); print(json.dumps(out))
```

Pass: `lag_frames` within ±1 and `peak_r` at least 0.4. Fewer than one second of frames with a face is
`not_applicable` with that reason, never a pass. Self-test it with the take shifted 300 ms (`OFFSET` + 0.3): the best lag must move to the window's edge,
about 7 frames, and fail.

## 7. Hands per frame against the card (tool venv)

```python
import glob, json, sys
import cv2, mediapipe as mp
from mediapipe.tasks.python import BaseOptions, vision
fps, want = float(sys.argv[1]), int(sys.argv[2])                  # want: hands the card says are in frame
opts = vision.HandLandmarkerOptions(base_options=BaseOptions(model_asset_path="/opt/tools/models/hand_landmarker.task"),
                                    running_mode=vision.RunningMode.VIDEO, num_hands=2)
counts = []
with vision.HandLandmarker.create_from_options(opts) as marker:
    for i, path in enumerate(sorted(glob.glob("frames/f_*.png"))):
        rgb = cv2.cvtColor(cv2.imread(path), cv2.COLOR_BGR2RGB)
        counts.append(len(marker.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb),
                                                  round(i * 1000 / fps)).hand_landmarks))
flips = [i for i in range(1, len(counts)) if counts[i] != counts[i - 1]]
short = [b for a, b in zip(flips, flips[1:]) if b - a < 6]          # a count that changes back within 6 frames
print(json.dumps({"match_share": sum(c == want for c in counts) / max(len(counts), 1), "flips_inside_6": short,
                  "counts": counts}))
```

Pass: `match_share` at least 0.95 and no flip inside 6 frames. Bone-length CV is not measured by this recipe yet:
report `hands.bone_cv` `not_measured` until it is written.

## 8. Flicker and warping from Farneback residual (tool venv)

```python
import glob, json
import numpy as np, cv2
paths, res = sorted(glob.glob("frames/f_*.png")), []
prev = cv2.cvtColor(cv2.imread(paths[0]), cv2.COLOR_BGR2GRAY)
h, w = prev.shape
grid = np.dstack(np.meshgrid(np.arange(w), np.arange(h))).astype(np.float32)
for p in paths[1:]:
    cur = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2GRAY)
    flow = cv2.calcOpticalFlowFarneback(cur, prev, None, 0.5, 3, 15, 3, 5, 1.2, 0)   # where each pixel came from
    warped = cv2.remap(prev, grid + flow, None, cv2.INTER_LINEAR)
    res.append(float(np.mean(np.abs(cur.astype(np.float32) - warped.astype(np.float32)))))
    prev = cur
med = float(np.median(res))
print(json.dumps({"median_residual": med, "flagged": [i + 1 for i, r in enumerate(res) if r > 3 * med],
                  "residual": res}))
```

A flagged frame is one whose residual is over 3x the shot's median. A cut inside the clip flags by design: measure
one shot at a time. Read the flagged frame before you call it flicker.
