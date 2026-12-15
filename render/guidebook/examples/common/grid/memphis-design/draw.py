"""Memphis design: first test. Run with sandbox.run (runtime python, entry src/draw.py)."""
import json, math, pathlib, random
from PIL import Image, ImageDraw, ImageFont
L = json.loads(pathlib.Path("src/look.json").read_text()); B = json.loads(pathlib.Path("src/brief.json").read_text())
W, H = 480, 270; pal = L["palette"]; random.seed(11)
def rgb(c): return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
def font(px): return ImageFont.load_default(size=max(6, int(px)))
bg, ink, acc = L["ground"], L["ink"], L["accent"]
im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im); texts = []; bars = []
if L.get("aliased"): d.fontmode = "1"

for _ in range(L.get("confetti", 28)):                                            # confetti
    x, y, s, c = random.uniform(0, W), random.uniform(0, H), random.uniform(5, 11), random.choice(pal[2:])
    a = random.uniform(0, 6.28); d.polygon([(x + s * math.cos(a + t), y + s * math.sin(a + t)) for t in (0, 2.09, 4.19)], fill=c)
for k in range(3):                                             # squiggles
    y0 = random.uniform(10, H - 10); x0 = random.uniform(0, W * 0.6)
    d.line([(x0 + i * 4, y0 + 5 * math.sin(i * 0.9)) for i in range(30)], fill=ink, width=3)
for gx in range(int(W * 0.70), W - 8, 12):                     # dot grid on a mint block
    pass
d.rectangle([W * 0.70, H * 0.10, W * 0.96, H * 0.55], fill=pal[3], outline=ink, width=3)
for gx in range(int(W * 0.72), int(W * 0.95), 12):
    for gy in range(int(H * 0.13), int(H * 0.53), 12): d.ellipse([gx, gy, gx + 4, gy + 4], fill=ink)
d.ellipse([W * 0.72, H * 0.60, W * 0.90, H * 0.92], fill=pal[5], outline=ink, width=3)
if L.get("yellow_block"): d.rectangle([0, H * 0.80, W * 0.66, H], fill=pal[4], outline=ink, width=3)
d.rectangle([W * 0.07, H * 0.24, W * 0.62, H * 0.66], fill=ink)               # offset shadow block
d.rectangle([W * 0.05, H * 0.20, W * 0.60, H * 0.62], fill=pal[2], outline=ink, width=3)
def bar_colour(i, top): return (pal[2], pal[3], pal[4], pal[5])[i % 4]

def place(kind):
    tc = L.get("text", ink)
    if kind == "title":
        x, y = B["x"], B["y"]
        if L.get("centre"): x = W / 2 - len(B["words"]) * B["font"] * 0.28
        texts.append((x, y, B["words"], B["font"], tc)); texts.append((x, y + B["sub_dy"], B["sub"], B["sub_font"], tc))
    if kind == "chart":
        rows = B["rows"]; base, top = 230, 60; hi = max(r["value"] for r in rows)
        bw = B["bar_w"]; x0s = L.get("chart_x", 40); gap = (W * 0.58 - x0s - bw * len(rows)) / max(1, len(rows) - 1)
        for i, r in enumerate(rows):
            bh = r["value"] / hi * (base - top); x0 = x0s + i * (bw + gap); col = bar_colour(i, r["value"] == hi)
            if L["kind"] == "pattern2":
                d.rectangle([x0 - 3, base - bh - 3, x0 + bw + 3, base], fill=bg)
                for yy_ in range(int(base - bh), base, 4): d.line([x0, yy_, x0 + bw, yy_], fill=ink, width=2)
                d.rectangle([x0, base - bh, x0 + bw, base], outline=ink, width=2)
            elif L["kind"] == "midcentury":
                d.rectangle([x0, base - bh, x0 + bw, base], fill=col); d.rectangle([x0 + 4, base - bh + 4, x0 + bw + 4, base], outline=ink, width=2)
            else:
                d.rectangle([x0, base - bh, x0 + bw, base], fill=col, outline=ink if L["kind"] in ("pattern", "web") else None, width=2)
            bars.append((x0, base - bh, bw, bh, col)); texts.append((x0, base + 4, r["label"], 14, tc))
        d.line([30, base, W * 0.6, base], fill=tc, width=1); texts.append((40, 22, B["title"], 20, tc))
    if L.get("plate"):                                             # a solid plate behind the words
        for (x, y, s, px, c) in texts:
            w_ = d.textlength(s, font=font(px)); d.rectangle([x - 4, y - 2, x + w_ + 4, y + px + 4], fill=L["plate"], outline=ink, width=2)
    if L.get("aliased"): d.fontmode = "1"
    for (x, y, s, px, c) in texts: d.text((x, y), s, fill=c, font=font(px))
place(B["kind"])
if L.get("grain"):                                                  # paper grain, per cent of full scale
    import numpy as np
    a = np.asarray(im).astype(float); rng = np.random.default_rng(3)
    a += rng.normal(0, L["grain"] / 100 * 255 / 2, a.shape[:2])[..., None]; im = Image.fromarray(a.clip(0, 255).astype("uint8"))
out = pathlib.Path("out"); out.mkdir(exist_ok=True); im.save(out / "frame.png")
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
       f'<rect id="bg" x="0" y="0" width="{W}" height="{H}" fill="{L.get("plate", bg)}"/>']
for (x0, y0, bw_, bh_, col) in bars:
    svg.append(f'<rect class="bar" x="{x0:.2f}" y="{y0:.2f}" width="{bw_:.2f}" height="{bh_:.2f}" fill="{col}"/>')
fam, wt = L["type"]
for (x, y, s, px, c) in texts:
    svg.append(f'<text x="{x:.1f}" y="{y + px:.1f}" font-family="{fam}" font-weight="{wt}" font-size="{int(px)}px" fill="{c}">{s}</text>')
(out / "frame.svg").write_text("".join(svg) + "</svg>")
