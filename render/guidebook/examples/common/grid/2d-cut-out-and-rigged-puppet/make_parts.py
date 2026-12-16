# Makes three flat part images for the puppet test. Run with sandbox.run (runtime python); Pillow is in the image.
import os
from PIL import Image, ImageDraw

os.makedirs("out/parts", exist_ok=True)

def part(name, w, h, colour):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=min(w, h) // 2, fill=colour)
    im.save(f"out/parts/{name}.png")

part("body", 120, 200, (60, 110, 200, 255))
part("upper_arm", 40, 110, (240, 190, 150, 255))
part("forearm", 36, 100, (225, 170, 130, 255))  # one step darker so the joint reads
part("mouth_closed", 40, 8, (90, 30, 40, 255))
part("mouth_open", 40, 24, (90, 30, 40, 255))
