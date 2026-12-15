"""One take: src/look.json names the treatment and its stated values, src/brief.json the project (packshot still or
title sting). Writes out/still.png (packshot) or out/f00.png..f23.png (sting, 24 frames at 24 fps)."""
import io, json, math, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

L = json.loads(pathlib.Path("src/look.json").read_text()); B = json.loads(pathlib.Path("src/brief.json").read_text())
W, H = 480, 270; T = L["treat"]; rng = np.random.default_rng(7)


def hexrgb(c): return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float) / 255


def font(px, mono=False):
    return ImageFont.load_default(size=max(6, int(px)))


def blur(a, r):
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); return np.asarray(im.filter(ImageFilter.GaussianBlur(r))) / 255.0


def mask(draw_fn, w=W, h=H):
    im = Image.new("L", (w, h), 0); draw_fn(ImageDraw.Draw(im)); return np.asarray(im, float) / 255


def grain(rgb, pct, mono=True):
    if not pct: return rgb
    n = rng.normal(0, pct / 100 / 2, rgb.shape[:2])[..., None]
    return np.clip(rgb + n, 0, 1)


def product(d, cx, cy, s, fill=255):          # a bottle: body, shoulder, cap
    d.rounded_rectangle([cx - 30 * s, cy - 50 * s, cx + 30 * s, cy + 70 * s], radius=int(12 * s), fill=fill)
    d.rectangle([cx - 10 * s, cy - 78 * s, cx + 10 * s, cy - 50 * s], fill=fill)


def heat_field(t):                              # a "temperature" scene: warm product and figure on a cool ground
    y, x = np.mgrid[0:H, 0:W] / np.array([H, W])[:, None, None]
    f = 0.15 + 0.12 * y
    f += 0.75 * mask(lambda d: product(d, 330 + 40 * t, 140, 1.0))
    f += 0.55 * mask(lambda d: d.ellipse([90, 70, 170, 150], fill=255))       # a mug
    f += 0.35 * mask(lambda d: d.rectangle([110, 40, 150, 70], fill=255))      # its steam
    return blur(f, 6)


def layers(t, kind):
    """The subject as masks, so every treatment draws the same piece: ground, product, sphere, title."""
    title = B.get("words", "NOVA"); sub = B.get("sub", "")
    prod = mask(lambda d: product(d, 340, 140 - 10 * t, 1.0))
    sph = mask(lambda d: d.ellipse([200, 150, 260, 210], fill=255))
    def txt(d):
        x = 30 + (60 * t if L.get("move") == "slide" else 0)
        d.text((x, 40), title, fill=255, font=font(40)); d.text((x, 92), sub, fill=255, font=font(16))
    text = mask(txt)
    return prod, sph, text


def ramp(v, stops):
    v = np.clip(v, 0, 1) * (len(stops) - 1); i = np.minimum(v.astype(int), len(stops) - 2); f = (v - i)[..., None]
    S = np.array([hexrgb(s) for s in stops]); return S[i] * (1 - f) + S[i + 1] * f


def frame(t, kind):
    prod, sph, text = layers(t, kind)
    y, x = np.mgrid[0:H, 0:W] / np.array([H, W])[:, None, None]
    P = {k: hexrgb(v) for k, v in L.get("colours", {}).items()}
    if T == "anamorphic":
        sky = P["shadow"] * (1 - y[..., None]) * 0.6 + P["dusk"] * (0.3 + 0.4 * (1 - y[..., None]))
        img = sky * 0.55
        for bx, by, r in ((60, 70, 9), (110, 110, 7), (420, 60, 10), (450, 120, 6), (160, 50, 8)):   # oval bokeh 1:2
            img += 0.35 * mask(lambda d: d.ellipse([bx - r * 0.55, by - r, bx + r * 0.55, by + r], fill=255))[..., None] * P["bokeh"]
        lit = np.clip(1.2 - x * 1.1, 0, 1)[..., None]
        img = img * (1 - prod[..., None]) + prod[..., None] * (P["shadow"] * 0.6 + P["key"] * lit * 0.9)
        img = img * (1 - sph[..., None]) + sph[..., None] * (P["shadow"] * 0.5 + P["key"] * 0.5 * lit)
        img = img * (1 - text[..., None]) + text[..., None] * P["key"]
        fy = 120 - 10 * t; streak = np.exp(-((np.arange(H) - fy) / 1.6) ** 2)[:, None] * np.exp(-((np.arange(W) - 360) / 260) ** 2)[None]
        img = img + streak[..., None] * P["flare"] * 0.9
        lum = img @ [0.2126, 0.7152, 0.0722]
        img = img + (P["key"] - 0.5)[None, None] * 0.25 * np.clip(lum - 0.4, 0, 1)[..., None] + (P["shadow"] - 0.3)[None, None] * 0.3 * np.clip(0.4 - lum, 0, 1)[..., None]
        img = grain(np.clip(img, 0, 1), L["grain"])
        bar = int(round((H - W / 2.39) / 2)); img[:bar] = 0; img[H - bar:] = 0
        return img
    if T == "infrared":
        img = np.ones((H, W, 3)) * P["sky"]
        img = img * (1 - (y > 0.62)[..., None]) + (y > 0.62)[..., None] * P["ground"]
        fol = mask(lambda d: [d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255) for cx, cy, r in ((40, 150, 45), (110, 130, 55), (180, 160, 40), (440, 140, 50), (480, 170, 45))])
        fol = np.clip(fol * (0.75 + 0.25 * rng.random((H, W))), 0, 1)
        img = img * (1 - fol[..., None]) + fol[..., None] * (P["foliage"] * (0.8 + 0.2 * (1 - y[..., None])))
        img = img * (1 - prod[..., None]) + prod[..., None] * P["skin"]
        img = img * (1 - sph[..., None]) + sph[..., None] * P["foliage_hi"]
        img = img * (1 - text[..., None]) + text[..., None] * P["skin"]
        return grain(blur(img, 0.6), L["grain"])
    if T == "thermal":
        tick = np.random.default_rng(int(round(t * 1000)))                     # a repeated sensor frame repeats its noise
        small = heat_field(t)[::3, ::3]                                          # a 160 x 90 sensor, upscaled
        f = np.asarray(Image.fromarray((small * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)) / 255.0
        f = np.clip(f + tick.normal(0, L["grain"] / 100 / 2, f.shape), 0, 1)
        img = ramp(f, L["ramp"])
        hud = Image.fromarray((img * 255).astype(np.uint8)); d = ImageDraw.Draw(hud)
        d.line([330 - 12, 140, 330 + 12, 140], fill="#FFFFFF"); d.line([330, 128, 330, 152], fill="#FFFFFF")
        for i in range(60):
            c = tuple((ramp(np.array(1 - i / 59), L["ramp"]) * 255).astype(int)); d.line([456, 40 + i * 3, 468, 40 + i * 3], fill=c, width=3)
        d.text((380, 20), "36.4 C", fill="#FFFFFF", font=font(14)); d.text((20, 250), B.get("words", "NOVA"), fill="#FFFFFF", font=font(14))
        return np.asarray(hud) / 255.0
    if T == "neon":
        img = np.ones((H, W, 3)) * P["ground"]
        city = mask(lambda d: [d.rectangle([i * 30, 120 - (i * 37 % 60), i * 30 + 26, 170], fill=255) for i in range(16)])
        img = img * (1 - city[..., None]) + city[..., None] * P["city"]
        trails = np.zeros((H, W, 3))
        for k, (col, y0) in enumerate((("magenta", 150), ("cyan", 160), ("amber", 168))):
            m = mask(lambda d: d.line([(i * 8, y0 + 6 * math.sin(i / 7 + k) - 30 * t * (k == 0)) for i in range(0, int(61 * (0.4 + 0.6 * t)) + 2)], fill=255, width=2))
            trails += blur(m, 3)[..., None] * P[col] * 1.6 + m[..., None] * 0.9
        refl = trails[::-1] * 0.35; refl[:170] = 0
        img = np.clip(img + trails + blur(refl, 2.5) * 1.0, 0, 1)
        img = img * (1 - text[..., None] * 0.9) + text[..., None] * 0.9 * P["magenta"]
        img = img + blur(text, 4)[..., None] * P["magenta"] * 0.6
        img = img + prod[..., None] * P["city"] * 0.8
        return grain(np.clip(img, 0, 1), L["grain"])
    if T in ("vector", "plotter"):
        def wire(d):
            for (a, b) in (((300, 90), (380, 90)), ((300, 90), (300, 210)), ((380, 90), (380, 210)), ((300, 210), (380, 210)),
                           ((300, 90), (320, 70)), ((380, 90), (400, 70)), ((320, 70), (400, 70)), ((400, 70), (400, 190)), ((380, 210), (400, 190))):
                d.line([(a[0] + 20 * t, a[1]), (b[0] + 20 * t, b[1])], fill=255, width=1 if T == "vector" else 2)
            for i in range(9):
                d.line([(40 + i * 25, 230), (20 + i * 30, 262)], fill=255, width=1)
            d.ellipse([200, 150, 260, 210], outline=255, width=1)
            d.text((30 + 40 * t, 40), B.get("words", "NOVA"), fill=255, font=font(40)); d.text((30, 92), B.get("sub", ""), fill=255, font=font(16))
        m = mask(wire)
        if T == "plotter":
            return np.ones((H, W, 3)) * P["paper"] * (1 - m[..., None]) + m[..., None] * P["ink"]
        glow = blur(m, 2.2) * L["halo"]
        v = np.clip(m + glow, 0, 1)
        return grain(v[..., None] * P["phosphor"], L["grain"])
    if T == "hud":
        im = Image.new("RGB", (W, H), L["colours"]["ground"]); d = ImageDraw.Draw(im, "RGBA")
        cy = L["colours"]["line"]; c = tuple(int(cy[i:i + 2], 16) for i in (1, 3, 5))
        for (x0, y0, x1, y1) in ((16, 16, 220, 120), (240, 16, 464, 254), (16, 136, 220, 254)):
            d.rectangle([x0, y0, x1, y1], fill=c + (20,), outline=c + (255,))
            for k in range(x0, x1, 8): d.line([k, y1 - 4, k, y1], fill=c)
        d.ellipse([290, 60, 414, 184], outline=c); d.ellipse([320, 90, 384, 154], outline=c)
        ang = math.radians(360 * (math.floor(t * 12) / 12)); d.line([352, 122, 352 + 62 * math.cos(ang), 122 + 62 * math.sin(ang)], fill=c, width=2)
        step = math.floor(t * 12)                                  # counters step at 12 Hz in a 24 fps clip
        d.text((24, 24), B.get("words", "NOVA"), fill=c, font=font(28)); d.text((24, 64), f"SYS {1240 + step * 17:05d}", fill=c, font=font(14))
        d.text((24, 84), B.get("sub", ""), fill=c, font=font(12))
        for r in range(6): d.text((24, 146 + r * 16), f"{r:02d}  {(step * 7 + r * 13) % 97:02d}.{(r * 31) % 10}  OK", fill=c, font=font(11))
        d.rectangle([250, 220, 250 + 30, 246], fill=L["colours"]["alert"])
        d.text((288, 226), "ALERT 03", fill=L["colours"]["alert"], font=font(12))
        return np.asarray(im) / 255.0
    if T in ("highkey", "flatvec"):
        if T == "flatvec":
            img = np.ones((H, W, 3)) * P["ground"]
            img = img * (1 - prod[..., None]) + prod[..., None] * P["accent"]
            img = img * (1 - sph[..., None]) + sph[..., None] * P["accent2"]
            sh = mask(lambda d: d.polygon([(310, 210), (370, 210), (430, 260), (370, 260)], fill=255))
            img = img * (1 - sh[..., None] * 0.12)
            return img * (1 - text[..., None]) + text[..., None] * P["ink"]
        sweep = 1 - 0.06 * np.clip((y - 0.55) * 2, 0, 1)
        img = np.ones((H, W, 3)) * sweep[..., None]
        shadow = blur(mask(lambda d: d.ellipse([290, 200, 390, 222], fill=255)), 9)
        img = img * (1 - 0.28 * shadow[..., None])
        shade = (0.86 + 0.14 * np.clip(1 - np.abs(x - 0.70) * 9, 0, 1))[..., None]
        img = img * (1 - prod[..., None]) + prod[..., None] * P["product"] * shade
        cap = mask(lambda d: d.rectangle([330, 62 - 10 * t, 350, 90 - 10 * t], fill=255))
        img = img * (1 - cap[..., None]) + cap[..., None] * P["cap"]
        img = img * (1 - text[..., None]) + text[..., None] * P["ink"]
        return np.clip(blur(img, 0.5), 0, 1)
    if T == "clay":                                              # a ray-marched clay scene: ground, sphere, box
        ang = 0.25 * t; ro = np.array([3.2 * math.sin(ang), 1.6, -3.2 * math.cos(ang)]); ta = np.array([0, 0.5, 0])
        fw = (ta - ro) / np.linalg.norm(ta - ro); rt = np.cross([0, 1, 0], fw); rt /= np.linalg.norm(rt); up = np.cross(fw, rt)
        u = (x - 0.5) * 2 * W / H; v = (0.5 - y) * 2
        rd = fw[None, None] * 1.8 + rt[None, None] * u[..., None] + up[None, None] * v[..., None]; rd /= np.linalg.norm(rd, axis=2, keepdims=True)
        def sdf(p):
            sp = np.linalg.norm(p - [0.7, 0.55, 0], axis=-1) - 0.55
            q = np.abs(p - [-0.6, 0.45, 0.3]) - [0.4, 0.45, 0.4]; bx = np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - 0.04
            return np.minimum(np.minimum(sp, bx), p[..., 1])
        tt = np.zeros((H, W))
        for _ in range(64): tt += sdf(ro + rd * tt[..., None])
        p = ro + rd * tt[..., None]; e = 1e-3
        n = np.stack([sdf(p + [e, 0, 0]) - sdf(p - [e, 0, 0]), sdf(p + [0, e, 0]) - sdf(p - [0, e, 0]), sdf(p + [0, 0, e]) - sdf(p - [0, 0, e])], -1)
        n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9
        ao = np.ones((H, W))
        for k in range(1, 6): ao -= (0.06 * k - sdf(p + n * 0.06 * k)) / 2 ** k * 2.2
        ld = np.array([0.4, 0.8, -0.45]); ld /= np.linalg.norm(ld)
        sh = np.ones((H, W)); s = np.full((H, W), 0.03)
        for _ in range(24):
            h_ = sdf(p + ld * s[..., None]); sh = np.minimum(sh, 8 * h_ / s); s += np.clip(h_, 0.02, 0.2)
        sh = np.clip(sh, 0, 1)
        sky = 0.5 + 0.5 * n[..., 1]
        lum = L["albedo"] * (L.get('fill', 0.55) * sky * np.clip(ao, 0, 1) + L.get('key', 0.6) * np.clip((n * ld).sum(-1), 0, 1) * sh)
        far = tt > 20
        bg = L.get('ground', 0.78) - 0.12 * y
        lum = np.where(far, bg, np.clip(lum, 0, 1) ** (1 / 1.6))
        img = lum[..., None] * hexrgb(L["colours"]["tint"])[None, None]
        img = img * (1 - text[..., None]) + text[..., None] * hexrgb(L["colours"]["ink"])
        return grain(img, L["grain"])
    if T == "analog":
        img = np.ones((H, W, 3)) * P["ground"] * (1 - 0.3 * y[..., None])
        img = img * (1 - prod[..., None]) + prod[..., None] * P["accent"]
        img = img * (1 - sph[..., None]) + sph[..., None] * P["accent2"]
        img = img * (1 - text[..., None]) + text[..., None] * P["ink"]
        img = 0.06 + img * 0.9; img = img + np.array([0.03, 0.0, -0.03])
        return grain(blur(np.clip(img, 0, 1), 0.8), L["grain"])
    if T in ("retro", "duotone"):
        if T == "duotone":
            f = heat_field(t); return ramp(f, [L["colours"]["dark"], L["colours"]["light"]])
        img = np.ones((H, W, 3)) * P["ground"]
        for i, k in enumerate(("pink", "orange", "purple")):
            band = ((y > 0.40 + 0.05 * i) & (y < 0.43 + 0.05 * i)).astype(float)
            img = img * (1 - band[..., None]) + band[..., None] * P[k]
        g = mask(lambda d: [d.line([(240 + gx * 12, 175), (240 + gx * 70, 270)], fill=255) for gx in range(-8, 9)] + [d.line([(0, yy), (W, yy)], fill=255) for yy in (190, 210, 240)])
        img = img * (1 - g[..., None]) + g[..., None] * P["cyan"]
        img = img * (1 - text[..., None]) + text[..., None] * P["cyan"]
        return img * (1 - prod[..., None]) + prod[..., None] * P["pink"]
    if T in ("cctv", "anaglyph", "glitch"):
        def scene(shift_near=0.0, shift_mid=0.0):          # a shop aisle: floor, shelf, product, sphere, title
            img = np.ones((H, W, 3)) * hexrgb(L.get("ground", "#8C8F94")) * (0.6 + 0.4 * y[..., None])
            fl = (y > 0.7)[..., None]; img = img * (1 - fl) + fl * hexrgb(L.get("floor", "#5B5E63"))
            pr = np.roll(prod, int(shift_mid), axis=1); sp = np.roll(sph, int(shift_near), axis=1)
            img = img * (1 - pr[..., None]) + pr[..., None] * hexrgb(L.get("product", "#D9481C"))
            img = img * (1 - sp[..., None]) + sp[..., None] * hexrgb(L.get("sphere", "#2E86AB"))
            return img * (1 - text[..., None]) + text[..., None] * hexrgb("#F4F1EA")
        lumw = np.array([0.2126, 0.7152, 0.0722])
        if T == "anaglyph":                                  # left eye to red, right eye to cyan; near things part most
            d = L["disparity"]; left = scene(+d / 2, +d / 3) @ lumw; right = scene(-d / 2, -d / 3) @ lumw
            return np.stack([left, right, right], -1)
        if T == "glitch":                                     # the neighbour: a fixed RGB split, scanlines, lifted blacks
            img = scene(); img = np.stack([np.roll(img[..., 0], 3, 1), img[..., 1], np.roll(img[..., 2], -3, 1)], -1)
            img[::2] *= 0.7; return np.clip(0.06 + 0.94 * img + np.array([0, 0.03, 0]), 0, 1)
        tick = np.random.default_rng(int(round(t * 1000)))
        g = scene() @ lumw * L.get("mono_gain", 1.0)
        img = np.stack([g, g * 1.0, g], -1) * (1 - L["chroma"]) + scene() * L["chroma"]
        small = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).resize((W // L["down"], H // L["down"]), Image.BILINEAR)
        img = np.asarray(small.resize((W, H), Image.BILINEAR)) / 255.0
        cy, cx = np.mgrid[0:H, 0:W]; nx, ny = (cx - W / 2) / (W / 2), (cy - H / 2) / (H / 2); r2 = nx * nx + ny * ny
        k = L["barrel"]; sx = np.clip((W / 2 + nx * (1 + k * r2) * W / 2).astype(int), 0, W - 1); sy = np.clip((H / 2 + ny * (1 + k * r2) * H / 2).astype(int), 0, H - 1)
        img = img[sy, sx] * (1 - 0.35 * r2[..., None])
        img = np.clip(img + tick.normal(0, L["grain"] / 100 / 2, (H, W))[..., None], 0, 1)
        im = Image.fromarray((img * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
        s = int(t * 24) // 24 + 7
        d.text((12, 10), f"CAM 03  2026-12-14 02:14:{s:02d}", fill="#FFFFFF", font=font(13), stroke_width=1, stroke_fill="#000000")
        buf = io.BytesIO(); im.save(buf, "JPEG", quality=L["jpeg_q"]); buf.seek(0)
        return np.asarray(Image.open(buf).convert("RGB")) / 255.0
    raise SystemExit(f"unknown treatment {T}")


out = pathlib.Path("out"); out.mkdir(exist_ok=True)
save = lambda a, n: Image.fromarray((np.clip(a, 0, 1) * 255).round().astype(np.uint8)).save(out / n)
if B["kind"] == "packshot":
    save(frame(0.0, "packshot"), "still.png")
else:
    hz = L.get("update_hz", 24)
    for i in range(24):
        t = math.floor(i / 24 * hz) / hz if hz < 24 else i / 24
        save(frame(t, "sting"), f"f{i:02d}.png")
