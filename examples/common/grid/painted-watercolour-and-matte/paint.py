# Painted, watercolour and matte, first test: three depth layers painted as
# watercolour washes on paper. Runs in sandbox.run (runtime python: numpy, Pillow).
# Writes out/painted.png (treated) and out/flat.png (untreated). Written, not run.
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 512, 320
SEED = 7
rng = np.random.default_rng(SEED)   # fixed seed: the same bytes on every run
os.makedirs("out", exist_ok=True)

PAPER = np.array([0.96, 0.94, 0.89])   # warm paper white
# layers from far to near: (name, colour, polygon in pixels)
LAYERS = [
    ("sky",  (0.62, 0.76, 0.88), [(0, 0), (W, 0), (W, 200), (0, 200)]),
    ("hill", (0.46, 0.60, 0.50), [(0, 210), (120, 150), (260, 190), (400, 140), (W, 200), (W, H), (0, H)]),
    ("tree", (0.20, 0.30, 0.24), [(330, 300), (345, 120), (300, 110), (360, 40), (425, 105), (380, 118), (395, 300)]),
]


def mask_of(poly):
    """Polygon as a float mask, 1 inside."""
    im = Image.new("L", (W, H), 0)
    ImageDraw.Draw(im).polygon(poly, fill=255)
    return np.asarray(im, dtype=np.float32) / 255.0


def blur(a, radius):
    im = Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(radius)), dtype=np.float32) / 255.0


def flat_picture():
    """The untreated comparison: flat colours, hard edges, no paper."""
    img = np.ones((H, W, 3), dtype=np.float32)
    for _, colour, poly in LAYERS:
        m = mask_of(poly)[..., None]
        img = img * (1 - m) + np.array(colour, dtype=np.float32) * m
    return img


def painted_picture():
    img = np.ones((H, W, 3), dtype=np.float32) * PAPER
    n = len(LAYERS)
    for depth, (_, colour, poly) in enumerate(LAYERS):
        m = mask_of(poly)
        # 1. wobble the edge: add low-frequency noise to the mask and re-threshold softly
        wob = blur(rng.random((H, W)).astype(np.float32), 6) - 0.5
        m = np.clip((blur(m, 1.5) + wob * 0.35 - 0.5) * 6 + 0.5, 0, 1)
        # 2. pigment pools at the edge: a band just inside the shape is darker
        inner = blur(m, 5)
        edge = np.clip(m - inner, 0, 1) * 2.5            # high near the boundary, inside
        # 3. granulation: fine noise inside the wash
        gran = (rng.random((H, W)).astype(np.float32) - 0.5) * 0.06
        # 4. atmospheric depth: far layers are lighter and less saturated
        far = 1.0 - depth / (n - 1)                       # 1 for the farthest layer
        col = np.array(colour, dtype=np.float32)
        grey = col.mean()
        col = col + (grey - col) * 0.35 * far             # desaturate with distance
        col = col + (1.0 - col) * 0.30 * far              # lift toward paper with distance
        wash = col[None, None, :] * (1.0 - 0.15 * edge[..., None]) + gran[..., None]
        # 5. transparent wash: multiply over what is already on the paper
        strength = 0.85 * m[..., None]
        img = img * (1 - strength) + img * wash * strength
    # 6. paper grain multiplied at 20 %
    grain = blur(rng.random((H, W)).astype(np.float32), 0.8)
    grain = (grain - grain.mean()) / (grain.std() + 1e-6)
    img = img * (1.0 + 0.20 * 0.08 * grain[..., None])
    # 7. bare paper border: the wash stops short of the sheet edge
    yy, xx = np.mgrid[0:H, 0:W]
    border = np.minimum.reduce([xx, yy, W - 1 - xx, H - 1 - yy]).astype(np.float32)
    keep = np.clip((border - 6) / 10.0, 0, 1)[..., None]
    img = img * keep + PAPER * (1 - keep)
    return np.clip(img, 0, 1)


def save(a, path):
    Image.fromarray((a * 255 + 0.5).astype(np.uint8)).save(path, optimize=False)


save(flat_picture(), "out/flat.png")
save(painted_picture(), "out/painted.png")
print("wrote out/flat.png out/painted.png", W, H, "seed", SEED)
