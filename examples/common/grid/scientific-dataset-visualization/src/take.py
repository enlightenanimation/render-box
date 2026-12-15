import json, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "out")
(OUT / "frames").mkdir(parents=True, exist_ok=True)


def encode(fps):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", str(OUT / "frames" / "%04d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", str(OUT / "take.mp4")], check=True)

# A 2D diffusion field (the dataset), one fixed colour scale for every frame, a legend and a time stamp.
ANCHORS = np.array([[68, 1, 84], [59, 82, 139], [33, 145, 140], [94, 201, 98], [253, 231, 37]], float)  # viridis stops
LUT = np.stack([np.interp(np.linspace(0, 4, 256), np.arange(5), ANCHORS[:, c]) for c in range(3)], 1).astype(np.uint8)
NX, NY, FRAMES, W, H = 160, 90, 48, 960, 540
y, x = np.mgrid[0:NY, 0:NX]
u = 40 * np.exp(-((x - 50) ** 2 + (y - 45) ** 2) / 30.0) + 25 * np.exp(-((x - 115) ** 2 + (y - 30) ** 2) / 20.0)
steps = [u.copy()]
for _ in range(FRAMES - 1):
    for _ in range(6):
        u = u + 0.2 * (np.roll(u, 1, 0) + np.roll(u, -1, 0) + np.roll(u, 1, 1) + np.roll(u, -1, 1) - 4 * u)
    steps.append(u.copy())
LO, HI = 0.0, float(steps[0].max())  # fixed once from the whole dataset (the first step holds the maximum)
probe = (50, 45)
for k, field in enumerate(steps):
    idx = np.clip(((field - LO) / (HI - LO) * 255).round(), 0, 255).astype(int)
    img = Image.fromarray(LUT[idx]).resize((800, 450), Image.NEAREST)
    frame = Image.new("RGB", (W, H), (250, 250, 250))
    frame.paste(img, (20, 45))
    bar = Image.fromarray(np.repeat(LUT[::-1][:, None, :], 30, 1)).resize((30, 450), Image.NEAREST)
    frame.paste(bar, (850, 45))
    d = ImageDraw.Draw(frame)
    d.text((890, 45), f"{HI:.1f} K", fill=(0, 0, 0)); d.text((890, 485), f"{LO:.1f} K", fill=(0, 0, 0))
    d.text((20, 15), f"Temperature excess, t = {k * 6 * 0.2:.1f} s", fill=(0, 0, 0))
    frame.save(OUT / "frames" / f"{k + 1:04d}.png")
encode(12)
px = (20 + probe[0] * 5 + 2, 45 + probe[1] * 5 + 2)
(OUT / "facts.json").write_text(json.dumps({"lo": LO, "hi": HI, "probe_pixel": px, "probe_value_f1": float(steps[0][probe[1], probe[0]]),
                                            "lut": LUT.tolist(), "frames": FRAMES, "size": [W, H]}))
