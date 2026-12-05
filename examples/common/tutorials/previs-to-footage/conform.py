import sys, os, subprocess, json
import cv2
import numpy as np

pairs = [a.split("=", 1) for a in sys.argv[1:]]
N = 144
SAMPLES = [0, 18, 36, 54, 72, 90, 108, 126, 143]
encs = subprocess.run(["ffmpeg", "-hide_banner", "-encoders"], capture_output=True, text=True).stdout
V = ["-c:v", "libx264", "-crf", "14", "-preset", "slow"] if " libx264 " in encs else ["-c:v", "libopenh264", "-b:v", "12M"]
print("encoder", V[1])
info = {}
for name, path in pairs:
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    frames = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        frames.append(f)
    n = len(frames)
    idx = [round(i * (n - 1) / (N - 1)) for i in range(N)]
    d = f"work/{name}"
    os.makedirs(d, exist_ok=True)
    for i, k in enumerate(idx):
        im = cv2.resize(frames[k], (1280, 720), interpolation=cv2.INTER_AREA)
        cv2.imwrite(f"{d}/f_{i:04d}.png", im)
        if i in SAMPLES:
            cv2.imwrite(f"out/samples/{name}_f{i:03d}.jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 92])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "24", "-i", f"{d}/f_%04d.png", "-an", *V,
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart", f"out/conf_{name}.mp4"], check=True)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                               capture_output=True, text=True).stdout.strip() or 0)
    has_a = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of",
                            "csv=p=0", path], capture_output=True, text=True).stdout.strip() != ""
    if has_a:
        tempo = max(0.5, min(2.0, dur / 6.0))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-vn", "-af",
                        f"atempo={tempo:.5f},apad=pad_dur=1,atrim=0:6", "-ar", "48000", "-ac", "2",
                        f"out/audio_{name}.wav"], check=True)
    info[name] = {"src_frames": n, "src_fps": fps, "src_seconds": dur, "has_sound": has_a,
                  "frames_kept": "source frame round(i*(n-1)/143) for i in 0..143",
                  "speed": round((n - 1) / (N - 1), 4)}
rows = []
gap = lambda h, w: np.full((h, w, 3), 255, np.uint8)
for name, _ in pairs:
    a = cv2.resize(cv2.imread(f"work/{name}/f_0000.png"), (480, 270))
    b = cv2.resize(cv2.imread(f"work/{name}/f_0143.png"), (480, 270))
    rows.append(np.hstack([a, gap(270, 8), b]))
sheet = rows[0]
for r in rows[1:]:
    sheet = np.vstack([sheet, gap(8, r.shape[1]), r])
cv2.imwrite("out/first_last_sheet.jpg", sheet, [cv2.IMWRITE_JPEG_QUALITY, 90])
json.dump(info, open("out/conform.json", "w"), indent=1)
print(json.dumps(info))
