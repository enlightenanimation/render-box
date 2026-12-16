import json, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "out")
(OUT / "frames").mkdir(parents=True, exist_ok=True)


def encode(fps):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", str(OUT / "frames" / "%04d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", str(OUT / "take.mp4")], check=True)

# A pendulum simulated with RK4; its period measured from the trace and set against theory.
L, G, TH0, DT, T_END, FPS, W, H = 1.0, 9.81, np.radians(20), 1 / 600, 10.0, 30, 640, 360
def f(s): return np.array([s[1], -G / L * np.sin(s[0])])
s, trace = np.array([TH0, 0.0]), []
for i in range(int(T_END / DT) + 1):
    trace.append((i * DT, s[0]))
    k1 = f(s); k2 = f(s + DT / 2 * k1); k3 = f(s + DT / 2 * k2); k4 = f(s + DT * k3)
    s = s + DT / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
t, th = np.array(trace).T
up = np.where((th[:-1] < 0) & (th[1:] >= 0))[0]
cross = t[up] + DT * (-th[up]) / (th[up + 1] - th[up])
measured = float(np.mean(np.diff(cross)))
theory = 2 * np.pi * np.sqrt(L / G) * (1 + TH0 ** 2 / 16 + 11 * TH0 ** 4 / 3072)
n = int(T_END * FPS)
for k in range(n):
    i = int(round(k / FPS / DT)); a = th[i]
    img = Image.new("RGB", (W, H), (245, 245, 240)); d = ImageDraw.Draw(img)
    px, py, r = 200, 40, 250
    bx, by = px + r * np.sin(a), py + r * np.cos(a)
    d.line([(px, py), (bx, by)], fill=(40, 40, 40), width=2); d.ellipse([bx - 14, by - 14, bx + 14, by + 14], fill=(200, 60, 40))
    xs = 380 + np.arange(0, i + 1, 20) / (T_END / DT) * 240; ys = 180 - th[: i + 1 : 20] / TH0 * 80
    d.line(list(zip(xs, ys)), fill=(30, 90, 180), width=2)
    d.text((380, 30), f"T measured {measured:.4f} s", fill=(0, 0, 0)); d.text((380, 50), f"T theory   {theory:.4f} s", fill=(0, 0, 0))
    d.text((380, 300), f"t = {k / FPS:.2f} s", fill=(0, 0, 0))
    img.save(OUT / "frames" / f"{k + 1:04d}.png")
encode(FPS)
(OUT / "facts.json").write_text(json.dumps({"measured_s": measured, "theory_s": theory, "rel_error": abs(measured - theory) / theory,
                                            "frames": n, "size": [W, H]}))
