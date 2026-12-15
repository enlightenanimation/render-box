"""``video.gif`` with ``max_kb``: FFmpeg writes the GIF, then gifsicle (Eddie Kohler, GPL-2.0, run as its own program,
never linked) shrinks it under a platform's file-size limit, keeping every frame and its timing.

The ladder is fixed and ordered from least to most visible loss: gifsicle's lossless ``-O3`` first, then its lossy LZW
at rising levels, then fewer colours at the strongest lossy level. The first rung under the limit is kept; its frame
count must equal FFmpeg's, or the call fails. Nothing fits: the call fails and names the smallest size reached, so the
caller lowers fps or width instead of receiving a file the platform will refuse.

usage: gif_fit.py '<json: {ffmpeg: [argv writing out/anim.gif], gifsicle, max_kb}>'
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile

OUT = "out/anim.gif"
#: (label, gifsicle arguments), least visible loss first.
LADDER = (("O3", ["-O3"]),
          *((f"lossy {level}", ["-O3", f"--lossy={level}"]) for level in (20, 40, 80, 120, 200)),
          *((f"lossy 200, {colors} colours", ["-O3", "--lossy=200", "--colors", str(colors)]) for colors in (128, 64, 32)))


def fail(message: str) -> "NoReturn":  # noqa: F821
    print("TOOL_FAILED " + message, file=sys.stderr)
    raise SystemExit(1)


def frames(gifsicle: str, path: str) -> int:
    """The number of images in a GIF, as gifsicle's ``--info`` counts them."""
    done = subprocess.run([gifsicle, "--info", path], capture_output=True, text=True)
    found = re.search(r"(\d+) images?", done.stdout)
    if done.returncode != 0 or not found:
        fail(f"gifsicle could not read {path}: {done.stderr.strip()[:300]}")
    return int(found.group(1))


def fit(gifsicle: str, source: str, limit: int, work: str) -> dict:
    """Walks the ladder from ``source``; returns the report and leaves the kept file at ``OUT``."""
    want = frames(gifsicle, source)
    start = os.path.getsize(source)
    tried = []
    if start <= limit:
        return {"bytes_before": start, "bytes": start, "frames": want, "step": "none", "tried": tried, "fits": True}
    for n, (label, args) in enumerate(LADDER):
        candidate = os.path.join(work, f"try{n}.gif")
        done = subprocess.run([gifsicle, *args, source, "-o", candidate], capture_output=True, text=True)
        if done.returncode != 0:
            fail(f"gifsicle {' '.join(args)} failed: {done.stderr.strip()[:300]}")
        size = os.path.getsize(candidate)
        tried.append({"step": label, "bytes": size})
        if size <= limit:
            got = frames(gifsicle, candidate)
            if got != want:
                fail(f"gifsicle {label} kept {got} of {want} frames")
            os.replace(candidate, OUT)
            return {"bytes_before": start, "bytes": size, "frames": got, "step": label, "tried": tried, "fits": True}
    smallest = min(tried, key=lambda t: t["bytes"])
    fail(f"no step fits {limit // 1024} KB: the smallest was {smallest['bytes'] // 1024} KB at {smallest['step']} "
         f"(from {start // 1024} KB, {want} frames); lower fps or width, or shorten the loop")


def main() -> None:
    spec = json.loads(sys.argv[1])
    done = subprocess.run(spec["ffmpeg"], capture_output=True, text=True)
    if done.returncode != 0 or not os.path.isfile(OUT):
        fail(f"ffmpeg did not write {OUT}: {done.stderr.strip()[-400:]}")
    limit = int(spec["max_kb"]) * 1024
    with tempfile.TemporaryDirectory(prefix="gif_fit_") as work:
        source = os.path.join(work, "ffmpeg.gif")
        os.replace(OUT, source)
        report = fit(spec["gifsicle"], source, limit, work)
        if report["step"] == "none":
            os.replace(source, OUT)
    report["max_kb"] = int(spec["max_kb"])
    with open("out/gif.json", "w") as f:
        json.dump(report, f, indent=1, sort_keys=True)


if __name__ == "__main__":
    main()
