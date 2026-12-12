# measure.py joints_2d.json clay.mp4 driven.mp4 words.mp4 (frames already decoded to frames_<name>/f_NNNN.png)
# MediaPipe Pose Landmarker (full, VIDEO mode) on every frame; the same angles from Blender's own joint positions.
import glob, json, sys
import numpy as np, cv2, mediapipe as mp
from mediapipe.tasks.python import BaseOptions, vision
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

FPS, N = 24.0, 144
truth_file, clips = sys.argv[1], sys.argv[2:]
MP = {"shoulder_l": 11, "shoulder_r": 12, "elbow_l": 13, "elbow_r": 14, "wrist_l": 15, "wrist_r": 16,
      "hip_l": 23, "hip_r": 24, "knee_l": 25, "knee_r": 26, "ankle_l": 27, "ankle_r": 28, "nose": 0}


def angle(a, b, c):
    """Angle at b between b->a and b->c, degrees."""
    u, v = np.subtract(a, b), np.subtract(c, b)
    nu, nv = np.linalg.norm(u), np.linalg.norm(v)
    if nu == 0 or nv == 0:
        return np.nan
    return float(np.degrees(np.arccos(np.clip(np.dot(u, v) / (nu * nv), -1, 1))))


def curves(seq):
    """seq: list (per frame) of dict name -> (x, y) pixels, or None. Returns the three curves."""
    arm_r, arm_l, shift = [], [], []
    mids, torso = [], []
    for p in seq:
        if p is None:
            arm_r.append(np.nan); arm_l.append(np.nan); mids.append(np.nan); torso.append(np.nan)
            continue
        arm_r.append(angle(p["elbow_r"], p["shoulder_r"], p["hip_r"]))
        arm_l.append(angle(p["elbow_l"], p["shoulder_l"], p["hip_l"]))
        mh = (np.add(p["hip_l"], p["hip_r"])) / 2
        ms = (np.add(p["shoulder_l"], p["shoulder_r"])) / 2
        mids.append(mh[0]); torso.append(np.linalg.norm(ms - mh))
    mids, torso = np.array(mids), np.array(torso)
    t_len = np.nanmedian(torso[:12]) if np.isfinite(torso[:12]).any() else np.nanmedian(torso)
    base = np.nanmedian(mids[:8]) if np.isfinite(mids[:8]).any() else np.nan
    shift = (mids - base) / t_len   # sideways move of the hip centre, in torso lengths; + is screen right
    return {"arm_r": np.array(arm_r), "arm_l": np.array(arm_l), "shift": shift}


truth = json.load(open(truth_file))
tseq = [{k: f["points"][k][:2] for k in MP if k in f["points"]} for f in truth["frames"]][:N]
T = curves(tseq)

opts = vision.PoseLandmarkerOptions(base_options=BaseOptions(model_asset_path="/opt/tools/models/pose_landmarker_full.task"),
                                    running_mode=vision.RunningMode.VIDEO, num_poses=1,
                                    min_pose_detection_confidence=0.3, min_pose_presence_confidence=0.3,
                                    min_tracking_confidence=0.3)
measured, raw = {}, {}
for clip in clips:
    name = clip[:-4]
    seq = []
    paths = sorted(glob.glob(f"frames_{name}/f_*.png"))[:N]
    with vision.PoseLandmarker.create_from_options(opts) as marker:
        for i, path in enumerate(paths):
            img = cv2.imread(path)
            h, w = img.shape[:2]
            res = marker.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(img, cv2.COLOR_BGR2RGB)),
                                          round(i * 1000 / FPS))
            if res.pose_landmarks:
                L = res.pose_landmarks[0]
                seq.append({k: (L[j].x * w, L[j].y * h) for k, j in MP.items()})
            else:
                seq.append(None)
    seq += [None] * (N - len(seq))
    raw[name] = seq
    measured[name] = curves(seq)


def compare(a, b, max_lag=12):
    """Pearson r of b against a at lag 0 and at the best lag (b later than a is +), and mean abs difference there."""
    out = {}
    def at(lag):
        x, y = a[max(0, -lag):N - max(0, lag)], b[max(0, lag):N - max(0, -lag)]
        ok = np.isfinite(x) & np.isfinite(y)
        if ok.sum() < 24 or np.std(x[ok]) == 0 or np.std(y[ok]) == 0:
            return None
        return float(np.corrcoef(x[ok], y[ok])[0, 1]), float(np.mean(np.abs(x[ok] - y[ok]))), int(ok.sum())
    z = at(0)
    out["r_lag0"] = None if z is None else round(z[0], 3)
    best = None
    for lag in range(-max_lag, max_lag + 1):
        v = at(lag)
        if v and (best is None or v[0] > best[1][0]):
            best = (lag, v)
    if best:
        out.update(best_lag_frames=best[0], r_best=round(best[1][0], 3), mean_abs_diff=round(best[1][1], 3), frames=best[1][2])
    return out


report = {"schema": "t3.measure.v1", "fps": FPS, "frames": N, "instrument": "MediaPipe Pose Landmarker full, VIDEO mode, confidence 0.3",
          "curves": {"arm_r": "right arm raise: angle at the right shoulder between elbow and hip (deg)",
                     "arm_l": "left arm raise: the same at the left shoulder (deg)",
                     "shift": "sideways move of the hip centre from its start, in torso lengths (+ screen right)"},
          "truth": "Blender joint positions projected through the shot camera (joints_2d.json)", "clips": {}}
for name, C in measured.items():
    found = sum(1 for p in raw[name] if p is not None)
    report["clips"][name] = {"pose_found_frames": found, "of": N,
                             "vs_truth": {k: compare(T[k], C[k]) for k in T},
                             "range": {k: [round(float(np.nanmin(C[k])), 2), round(float(np.nanmax(C[k])), 2)] if np.isfinite(C[k]).any() else None for k in C}}
report["truth_range"] = {k: [round(float(np.nanmin(T[k])), 2), round(float(np.nanmax(T[k])), 2)] for k in T}
# Self-test of the instrument: the clay clip measured against a planted fault (the truth with left and right swapped).
if "clay" in measured:
    report["self_test_mirror"] = {"arm_r_vs_truth_arm_l": compare(T["arm_l"], measured["clay"]["arm_r"]),
                                  "shift_vs_truth_mirrored": compare(-T["shift"], measured["clay"]["shift"])}
json.dump(report, open("out/measure.json", "w"), indent=1)
json.dump({"truth": {k: [None if not np.isfinite(v) else round(float(v), 3) for v in T[k]] for k in T},
           **{n: {k: [None if not np.isfinite(v) else round(float(v), 3) for v in C[k]] for k in C} for n, C in measured.items()}},
          open("out/series.json", "w"))

# The plot: three panels, one shared time axis.
SURF, INK, INK2, GRID = "#ffffff", "#191919", "#666666", "#e6e6e6"
STYLE = {"truth": ("Clay performance (Blender keys)", "#257de0", "-", 2.0),
         "clay": ("Clay clip read by MediaPipe", "#257de0", (0, (2, 2)), 1.2),
         "driven": ("Driven take (picture + clay clip)", "#f47230", "-", 2.0),
         "words": ("Words-only take (picture + prompt)", "#00b894", "-", 2.0)}
t = np.arange(N) / FPS
fig, axes = plt.subplots(3, 1, figsize=(9.6, 8.4), dpi=100, sharex=True, facecolor=SURF)
panels = [("arm_r", "Right arm raise (degrees)"), ("arm_l", "Left arm raise (degrees)"), ("shift", "Sideways step (torso lengths)")]
for ax, (k, title) in zip(axes, panels):
    ax.set_facecolor(SURF)
    series = [("truth", T[k])] + [(n, measured[n][k]) for n in ("clay", "driven", "words") if n in measured]
    for n, y in series:
        label, col, ls, lw = STYLE[n]
        ax.plot(t, y, color=col, linestyle=ls, linewidth=lw, label=label, solid_capstyle="round")
    ax.set_title(title, loc="left", color=INK, fontsize=11)
    ax.grid(True, color=GRID, linewidth=0.8)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=9)
axes[0].legend(loc="upper left", frameon=False, fontsize=9, labelcolor=INK, ncol=2)
axes[-1].set_xlabel("seconds", color=INK2, fontsize=10)
axes[-1].set_xlim(0, N / FPS)
fig.tight_layout()
fig.savefig("out/angles.png", facecolor=SURF)

# QC only: skeletons on four moments of each clip (never in the film).
EDGES = [("shoulder_l", "shoulder_r"), ("shoulder_l", "elbow_l"), ("elbow_l", "wrist_l"), ("shoulder_r", "elbow_r"),
         ("elbow_r", "wrist_r"), ("shoulder_l", "hip_l"), ("shoulder_r", "hip_r"), ("hip_l", "hip_r"),
         ("hip_l", "knee_l"), ("knee_l", "ankle_l"), ("hip_r", "knee_r"), ("knee_r", "ankle_r")]
rows = []
for name in measured:
    tiles = []
    for fi in (0, 36, 90, 130):
        img = cv2.imread(f"frames_{name}/f_{fi + 1:04d}.png")
        if img is None:
            img = np.zeros((720, 1280, 3), np.uint8)
        p = raw[name][fi]
        if p:
            for a, b in EDGES:
                cv2.line(img, tuple(int(v) for v in p[a]), tuple(int(v) for v in p[b]), (48, 114, 244), 3)
        tiles.append(cv2.resize(img, (480, 270)))
    rows.append(np.hstack(tiles))
cv2.imwrite("out/qc_skeletons.jpg", np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 85])
print(json.dumps(report["clips"], indent=1))
