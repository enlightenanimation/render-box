"""2D sprite, tileset and UI kit, smallest version: a kit spec, 4 tiles, a 4-frame coin, a button in 2 states,
packed into one sheet with a data file.

Run with sandbox.run (runtime python, entry kit.py). Pillow only. Writes out/sheet.png, out/sheet.json,
out/tile_test.png (3 x 3 repeat of every tile) and out/report.json.
"""
import json
import os
from PIL import Image, ImageDraw

# The kit spec comes before the first asset: cell, palette, baseline, light direction.
SPEC = {"cell": 16, "pad": 1, "extrude": 1, "light": "top-left", "baseline": 14,
        "palette": ["#1a1c2c", "#333c57", "#566c86", "#94b0c2", "#f4f4f4", "#38b764", "#257179", "#ffcd75", "#ef7d57"]}
C = SPEC["cell"]
P = [tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,) for h in SPEC["palette"]]
INK, DARK, MID, LIGHT, WHITE, GRASS, DEEP, GOLD, ORANGE = P


def tile(base, speck, seed):
    """A seamless tile: flat base with specks placed by a fixed rule that wraps at the edges."""
    im = Image.new("RGBA", (C, C), base)
    px = im.load()
    for i in range(10):
        x = (seed * 7 + i * 5) % C
        y = (seed * 3 + i * 11) % C
        px[x, y] = speck
        px[(x + 1) % C, y] = speck          # wrap, so the tile repeats without a seam
    return im


def coin(frame):
    im = Image.new("RGBA", (C, C), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    half = [5, 3, 1, 3][frame]              # the coin turns: its width changes, its baseline does not
    d.ellipse([8 - half, 4, 7 + half, SPEC["baseline"]], fill=GOLD, outline=INK)
    if half > 2:
        d.line([8 - half + 2, 6, 8 - half + 2, 9], fill=WHITE)   # highlight on the top-left, as the spec says
    return im


def button(pressed):
    im = Image.new("RGBA", (C * 3, C), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    top = 3 if pressed else 1
    d.rectangle([0, top, C * 3 - 1, 14], fill=MID, outline=INK)
    d.line([1, top + 1, C * 3 - 2, top + 1], fill=LIGHT)         # top-left light
    if not pressed:
        d.line([1, 15, C * 3 - 2, 15], fill=DARK)                # the lip that disappears when pressed
    return im


def main():
    os.makedirs("out", exist_ok=True)
    assets = [("tile_grass", tile(GRASS, DEEP, 1), True), ("tile_stone", tile(MID, DARK, 2), True),
              ("tile_water", tile(DEEP, LIGHT, 3), True), ("tile_sand", tile(GOLD, ORANGE, 4), True)]
    assets += [("coin_%d" % f, coin(f), False) for f in range(4)]
    assets += [("button_up", button(False), False), ("button_down", button(True), False)]
    gap = SPEC["pad"] + SPEC["extrude"]
    x, frames = gap, {}
    sheet = Image.new("RGBA", (sum(a[1].width + 2 * gap for a in assets), C + 2 * gap), (0, 0, 0, 0))
    for name, im, is_tile in assets:
        if is_tile:   # extrude tiles by 1 px so neighbours never bleed in when the engine filters
            big = Image.new("RGBA", (im.width + 2, im.height + 2))
            big.paste(im.resize((im.width + 2, im.height + 2), Image.Resampling.NEAREST), (0, 0))
            big.paste(im, (1, 1))
            for xx in range(im.width):
                big.putpixel((xx + 1, 0), im.getpixel((xx, 0))); big.putpixel((xx + 1, im.height + 1), im.getpixel((xx, im.height - 1)))
            for yy in range(im.height):
                big.putpixel((0, yy + 1), im.getpixel((0, yy))); big.putpixel((im.width + 1, yy + 1), im.getpixel((im.width - 1, yy)))
            sheet.paste(big, (x - 1, gap - 1))
        else:
            sheet.paste(im, (x, gap))
        frames[name] = {"frame": {"x": x, "y": gap, "w": im.width, "h": im.height}}
        x += im.width + 2 * gap
    sheet.save("out/sheet.png")
    # A plain JSON-hash layout; the engine-specific format is what sprite.pack would add.
    data = {"frames": frames, "meta": {"image": "sheet.png", "size": {"w": sheet.width, "h": sheet.height}, "scale": 1},
            "animations": {"coin_spin": ["coin_0", "coin_1", "coin_2", "coin_3"]}, "spec": SPEC}
    with open("out/sheet.json", "w") as fh:
        json.dump(data, fh, indent=1)
    # Seam test: every tile on a 3 x 3 repeat, side by side.
    test = Image.new("RGBA", (C * 3 * 4, C * 3))
    for i, (name, im, is_tile) in enumerate(a for a in assets if a[2]):
        for gx in range(3):
            for gy in range(3):
                test.paste(im, (i * C * 3 + gx * C, gy * C))
    test.save("out/tile_test.png")
    used = {p for _, im, _ in assets for p in im.getdata() if p[3] > 0}
    report = {"colours_used": len(used), "off_palette": len(used - set(P)),
              "alphas": sorted({p[3] for _, im, _ in assets for p in im.getdata()}), "frames": len(frames)}
    report["pass"] = report["off_palette"] == 0 and set(report["alphas"]) <= {0, 255}
    with open("out/report.json", "w") as fh:
        json.dump(report, fh, indent=1)


if __name__ == "__main__":
    main()
