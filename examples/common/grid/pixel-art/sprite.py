"""Pixel art first test: a 32 x 32 cube sprite, 8 colours, 4-frame bob, enlarged 16 times.

Run with sandbox.run (runtime python, entry sprite.py). Pillow only. Writes out/frame_0..3.png
(32 px), out/big_0..3.png (512 px), out/strip.png and out/report.json.
"""
import json
import os
from PIL import Image

# The palette comes first: 8 entries, index 0 is transparent.
PALETTE = [
    (0, 0, 0),        # 0 transparent
    (26, 28, 44),     # 1 outline
    (93, 39, 93),     # 2 right face (darkest)
    (177, 62, 83),    # 3 left face (mid)
    (239, 125, 87),   # 4 top face (lightest; light comes from the top left)
    (255, 205, 117),  # 5 highlight
    (41, 54, 111),    # 6 ground shadow
    (244, 244, 244),  # 7 sparkle
]
SIZE, SCALE, FRAMES = 32, 16, 4
BOB = [0, 1, 2, 1]  # whole pixels only: no sub-pixel motion


def new_frame():
    im = Image.new("P", (SIZE, SIZE), 0)
    flat = []
    for rgb in PALETTE:
        flat.extend(rgb)
    im.putpalette(flat + [0] * (768 - len(flat)))
    return im


def draw_cube(im, dy):
    px = im.load()
    cx, top = 16, 8 - dy
    # Ground shadow stays put while the cube bobs.
    for x in range(9, 23):
        for y in range(27, 29):
            px[x, y] = 6
    # Top face: a 2:1 diamond (two pixels across for one up).
    for row in range(5):
        half = 2 * row + 1
        for x in range(cx - half, cx + half + 1):
            px[x, top + row] = 4
            px[x, top + 9 - row] = 4
    # Side faces, 10 px tall, following the diamond's lower edges.
    for x in range(cx - 10, cx + 10):
        drop = (x - (cx - 10)) // 2 if x < cx else (cx + 9 - x) // 2
        y0 = top + 5 + drop
        for y in range(y0, y0 + 10):
            if 0 <= y < SIZE:
                px[x, y] = 3 if x < cx else 2
    # One highlight pixel row on the near top edge, one sparkle.
    for x in range(cx - 2, cx + 2):
        px[x, top + 9] = 5
    px[cx - 6, top + 3] = 7
    # Outline: any empty pixel that touches a cube colour (2..5, 7).
    solid = {(x, y) for x in range(SIZE) for y in range(SIZE) if px[x, y] in (2, 3, 4, 5, 7)}
    for (x, y) in list(solid):
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < SIZE and 0 <= ny < SIZE and px[nx, ny] in (0, 6):
                px[nx, ny] = 1
    return im


def main():
    os.makedirs("out", exist_ok=True)
    report = {"frames": []}
    strip = Image.new("RGBA", (SIZE * SCALE * FRAMES, SIZE * SCALE), (0, 0, 0, 0))
    for i in range(FRAMES):
        small = draw_cube(new_frame(), BOB[i])
        small.info["transparency"] = 0
        rgba = small.convert("RGBA")
        rgba.save("out/frame_%d.png" % i)
        big = rgba.resize((SIZE * SCALE, SIZE * SCALE), Image.Resampling.NEAREST)  # whole-number, no smoothing
        big.save("out/big_%d.png" % i)
        strip.paste(big, (i * SIZE * SCALE, 0))
        # The three checks, measured here so the report can be read without opening a picture.
        colours = {p for p in rgba.getdata() if p[3] > 0}
        alphas = {p[3] for p in rgba.getdata()}
        s, b = rgba.load(), big.load()
        blocks_ok = all(b[x * SCALE + dx, y * SCALE + dy] == s[x, y]
                        for x in range(SIZE) for y in range(SIZE) for dx in (0, SCALE - 1) for dy in (0, SCALE - 1))
        report["frames"].append({"index": i, "colours": len(colours), "alphas": sorted(alphas), "blocks_ok": blocks_ok})
    strip.save("out/strip.png")
    report["pass"] = all(f["colours"] <= 8 and f["blocks_ok"] and set(f["alphas"]) <= {0, 255} for f in report["frames"])
    with open("out/report.json", "w") as fh:
        json.dump(report, fh, indent=1)


if __name__ == "__main__":
    main()
