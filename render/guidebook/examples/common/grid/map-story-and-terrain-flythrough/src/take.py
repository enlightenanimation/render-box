import json, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "out")
(OUT / "frames").mkdir(parents=True, exist_ok=True)


def encode(fps):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", str(OUT / "frames" / "%04d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", str(OUT / "take.mp4")], check=True)

# Shaded relief from an elevation grid, a route revealed by distance, three pins at projected positions.
W, H, FRAMES = 960, 540, 150
y, x = np.mgrid[0:H, 0:W] / 100.0
z = 300 * np.exp(-((x - 3) ** 2 + (y - 2) ** 2)) + 500 * np.exp(-((x - 6.5) ** 2 + (y - 3.2) ** 2) / 1.5) + 40 * np.sin(x * 2) * np.cos(y * 3)
gy, gx = np.gradient(z, 100.0)
az, alt = np.radians(315), np.radians(45)
slope, aspect = np.arctan(np.hypot(gx, gy) / 0.01), np.arctan2(-gx, gy)
shade = np.clip(np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - aspect), 0, 1)
tint = np.stack([110 + 0.15 * z, 150 + 0.05 * z, 90 + 0.02 * z], -1)
base = np.clip(tint * (0.45 + 0.55 * shade[..., None]), 0, 255).astype(np.uint8)
places = [("Camp", (120, 420)), ("Pass", (480, 250)), ("Summit", (820, 140))]
pts = np.array([p for _, p in places], float)
legs = np.linalg.norm(np.diff(pts, axis=0), axis=1); total = legs.sum()
for k in range(FRAMES):
    img = Image.fromarray(base.copy()); d = ImageDraw.Draw(img)
    dist = total * min(1.0, k / (FRAMES - 30))
    line, done = [tuple(pts[0])], 0.0
    for i, leg in enumerate(legs):
        if dist >= done + leg:
            line.append(tuple(pts[i + 1])); done += leg
        else:
            line.append(tuple(pts[i] + (pts[i + 1] - pts[i]) * (dist - done) / leg)); break
    d.line(line, fill=(220, 30, 30), width=5)
    reached = [0] + [i + 1 for i in range(len(legs)) if dist >= legs[: i + 1].sum() - 1e-6]
    for i in reached:
        nx, (px, py) = places[i][0], places[i][1]
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=(255, 255, 255), outline=(0, 0, 0)); d.text((px + 10, py - 18), nx, fill=(0, 0, 0))
    d.line([(40, 510), (140, 510)], fill=(0, 0, 0), width=3); d.text((40, 490), "1 km", fill=(0, 0, 0))
    img.save(OUT / "frames" / f"{k + 1:04d}.png")
encode(30)
(OUT / "facts.json").write_text(json.dumps({"pins": [p for _, p in places], "route_end": list(line[-1]), "frames": FRAMES, "size": [W, H]}))
