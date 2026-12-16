import json, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "out")
(OUT / "frames").mkdir(parents=True, exist_ok=True)


def encode(fps):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", str(OUT / "frames" / "%04d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", str(OUT / "take.mp4")], check=True)

# Four named parts exploded by mesh.explode (worker/explode.py), drawn as a front view in each frame.
WORKER = Path(__file__).resolve().parents[5] / "worker"
sys.path.insert(0, str(WORKER))
import physics as P
import explode
P.OUT = OUT
parts = {"base": ((-1, -1, 0), (1, 1, 0.2)), "body": ((-0.7, -0.7, 0.2), (0.7, 0.7, 1.2)), "lid": ((-0.75, -0.75, 1.2), (0.75, 0.75, 1.35)),
         "knob": ((-0.15, -0.15, 1.35), (0.15, 0.15, 1.6))}
QUADS = ([1, 3, 7, 5], [0, 4, 6, 2], [0, 1, 5, 4], [2, 6, 7, 3], [0, 2, 3, 1], [4, 5, 7, 6])
lines = []
for k, (name, (lo, hi)) in enumerate(parts.items()):
    lines.append(f"o {name}")
    lines += [f"v {(lo, hi)[i][0]} {(lo, hi)[j][1]} {(lo, hi)[m][2]}" for i in (0, 1) for j in (0, 1) for m in (0, 1)]
    lines += ["f " + " ".join(str(8 * k + 1 + q) for q in quad) for quad in QUADS]
(OUT / "parts.obj").write_text("\n".join(lines) + "\n")
FRAMES = 48
explode.views({"params": {"model": str(OUT / "parts.obj"), "frames": FRAMES, "axis": [0, 0, 1], "factor": 1.6, "stagger": 0.0,
                          "order_names": ["knob", "lid", "body", "base"]}})
doc = json.loads((OUT / "explode.json").read_text())
W, H, S = 640, 640, 120
COL = {"base": (90, 90, 100), "body": (60, 120, 190), "lid": (220, 140, 40), "knob": (200, 60, 60)}
overlap_frames = []
for k in range(FRAMES):
    img = Image.new("RGB", (W, H), (245, 245, 245)); d = ImageDraw.Draw(img); boxes = []
    for p in doc["parts"]:
        lo, hi = parts[p["name"]]; off = p["offsets"][k]
        lo = np.add(lo, off); hi = np.add(hi, off); boxes.append((lo, hi))
        d.rectangle([W / 2 + lo[0] * S, H - 60 - hi[2] * S, W / 2 + hi[0] * S, H - 60 - lo[2] * S], fill=COL[p["name"]], outline=(0, 0, 0))
        d.text((W / 2 + hi[0] * S + 10, H - 60 - (lo[2] + hi[2]) / 2 * S), p["name"], fill=(0, 0, 0))
    if any(np.all(a[1] > b[0] + 1e-9) and np.all(b[1] > a[0] + 1e-9) for i, a in enumerate(boxes) for b in boxes[i + 1:]):
        overlap_frames.append(k)
    img.save(OUT / "frames" / f"{k + 1:04d}.png")
encode(24)
(OUT / "facts.json").write_text(json.dumps({"end_overlaps": doc["end_overlaps"], "overlap_frames": overlap_frames,
                                            "first_offsets_zero": all(p["offsets"][0] == [0, 0, 0] for p in doc["parts"]),
                                            "moved": [p["name"] for p in doc["parts"] if any(p["offsets"][-1])], "frames": FRAMES, "size": [W, H]}))
