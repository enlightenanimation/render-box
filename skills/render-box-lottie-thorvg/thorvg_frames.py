"""Lottie frames on the CPU with ThorVG, no browser: RGBA or opaque PNGs, one per frame.

Needs the light set's graphics venv. From a bash entry in ``sandbox.run``::

    /opt/tools/gfx/bin/python thorvg_frames.py --animation shot.json --frames 0 47 --size 1920 1080 \
        --out-dir out/frames            # transparent PNGs, out/frames/f_0000.png ...
    ... --background "#808080"          # opaque, for comparing with lottie.render

Frame n is the Lottie frame n counted from the file's ``ip`` (the same n as lottie.render's ``still_frame``).
ThorVG's software canvas holds premultiplied ABGR8888 pixels; transparent output is un-premultiplied here. The
alpha check in the skill proves that conversion on your file. Prints one JSON line: total frames and files written.
It leaves with ``os._exit`` (0, or 1 on an error), as the image's own ThorVG build check does: ThorVG's ctypes
objects can crash during normal interpreter shutdown, which ``set -euo pipefail`` in ``render_layer.sh`` would turn
into a failed call. Every ``set_frame`` result is checked.
Only numpy and Pillow besides ThorVG's bindings (thorvg-python, LGPL-2.1, loaded, not copied).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image


def hex_rgb(text: str) -> tuple[int, int, int]:
    text = text.lstrip("#")
    return int(text[0:2], 16), int(text[2:4], 16), int(text[4:6], 16)


def to_rgba(buffer: object, width: int, height: int, premultiplied: bool) -> np.ndarray:
    """ThorVG's ABGR8888 words (a << 24 | b << 16 | g << 8 | r) to an H x W x 4 uint8 RGBA array."""
    words = np.asarray(buffer, dtype=np.uint32).reshape(height, width)
    rgba = np.stack([words & 0xFF, (words >> 8) & 0xFF, (words >> 16) & 0xFF, words >> 24], axis=-1).astype(np.float64)
    if premultiplied:
        alpha = rgba[..., 3:4]
        rgba[..., :3] = np.where(alpha > 0, np.minimum(255.0, rgba[..., :3] * 255.0 / np.maximum(alpha, 1.0)), 0.0)
    return np.round(rgba).astype(np.uint8)


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--animation", required=True)
    ap.add_argument("--frames", type=int, nargs=2, metavar=("FIRST", "LAST"), help="inclusive range")
    ap.add_argument("--at", type=int, nargs="+", help="these frames only")
    ap.add_argument("--size", type=int, nargs=2, required=True, metavar=("W", "H"))
    ap.add_argument("--background", help="#rrggbb for opaque frames; leave out for transparent RGBA")
    ap.add_argument("--straight", action="store_true", help="the buffer is already straight alpha: skip un-premultiply")
    ap.add_argument("--out-dir", default="out/frames")
    args = ap.parse_args(argv)

    import thorvg_python as tvg  # noqa: PLC0415  (only in the light set's /opt/tools/gfx)

    width, height = args.size
    engine = tvg.Engine(threads=0)
    canvas = tvg.SwCanvas(engine)
    canvas.set_target(width, height)
    if args.background:
        r, g, b = hex_rgb(args.background)
        back = tvg.Shape(engine)
        back.append_rect(0, 0, width, height, 0, 0, True)
        back.set_fill_color(r, g, b, 255)
        canvas.add(back)
    anim = tvg.LottieAnimation(engine)
    picture = anim.get_picture()
    if picture.load(os.path.abspath(args.animation)) != tvg.Result.SUCCESS:
        print(json.dumps({"error": "ThorVG could not load the animation", "animation": args.animation}))
        return 1
    picture.set_size(width, height)
    canvas.add(picture)
    result, total = anim.get_total_frame()
    if result != tvg.Result.SUCCESS:
        print(json.dumps({"error": "ThorVG gave no frame count"}))
        return 1
    wanted = args.at or (list(range(args.frames[0], args.frames[1] + 1)) if args.frames else [0])
    late = [n for n in wanted if n < 0 or n >= int(total)]
    if late:
        print(json.dumps({"error": "frames outside the animation", "frames": late, "total_frames": total}))
        return 1
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    # SUCCESS, or INSUFFICIENT_CONDITION when the frame asked for is already the current one (a repeated frame).
    accepted = {tvg.Result.SUCCESS, getattr(tvg.Result, "INSUFFICIENT_CONDITION", tvg.Result.SUCCESS)}
    written = []
    for n in wanted:
        result = anim.set_frame(float(n))
        if result not in accepted:
            print(json.dumps({"error": "ThorVG could not set the frame", "frame": n, "result": str(result)}))
            return 1
        canvas.update()
        canvas.draw(True)
        canvas.sync()
        rgba = to_rgba(canvas.buffer_arr, width, height, premultiplied=not args.straight)
        path = out / f"f_{n:04d}.png"
        (Image.fromarray(rgba[..., :3]) if args.background else Image.fromarray(rgba)).save(path)
        written.append(str(path))
    print(json.dumps({"total_frames": total, "written": len(written), "first": written[0], "last": written[-1]}))
    return 0


if __name__ == "__main__":
    code = main(sys.argv[1:])
    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(code)   # ThorVG's ctypes objects die with the process, not in interpreter shutdown's arbitrary order
