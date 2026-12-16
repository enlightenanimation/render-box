"""Brutalist web: first test. Run with sandbox.run (runtime python, entry src/draw.py)."""
import json, pathlib, random
from PIL import Image, ImageDraw, ImageFont
L = json.loads(pathlib.Path("src/look.json").read_text()); B = json.loads(pathlib.Path("src/brief.json").read_text())
W, H = 480, 270; pal = L["palette"]; random.seed(11)
def rgb(c): return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
def font(px): return ImageFont.load_default(size=max(6, int(px)))
bg, ink, acc = L["ground"], L["ink"], L["accent"]
im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im); texts = []; bars = []
if L.get("aliased"): d.fontmode = "1"

d.rectangle([W * 0.06, H * 0.08, W * 0.94, H * 0.16], outline=ink, width=3)   # address-bar box
d.rectangle([W * 0.66, H * 0.26, W * 0.94, H * 0.78], fill=ink)                # hard shadow
d.rectangle([W * 0.64, H * 0.23, W * 0.92, H * 0.75], fill=pal[3], outline=ink, width=3)   # orange block
d.rectangle([W * 0.06, H * 0.82, W * 0.40, H * 0.90], fill=pal[4], outline=ink, width=3)   # yellow button
d.line([W * 0.06, H * 0.20, W * 0.60, H * 0.20], fill=pal[2], width=2)         # link underline
def bar_colour(i, top): return pal[3] if top else ink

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
