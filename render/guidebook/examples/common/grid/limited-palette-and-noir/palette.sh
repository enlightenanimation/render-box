#!/bin/bash
# Limited palette and noir, first test: a two-second test clip reduced to four colours.
# Runs in sandbox.run (runtime bash; ffmpeg is on PATH). Written, not run.
# Under test: hue, curves, palettegen and paletteuse in the sandbox's FFmpeg build.
# Avoided on purpose: eq, boxblur, hqdn3d, smartblur (they need a GPL build).
set -euo pipefail
mkdir -p out work

W=512; H=288; FPS=24; SECONDS_LONG=2

# 1. the plain clip: FFmpeg's own moving test picture
ffmpeg -hide_banner -y -f lavfi -i "testsrc2=size=${W}x${H}:rate=${FPS}:duration=${SECONDS_LONG}" \
  -pix_fmt yuv420p -c:v libopenh264 out/plain.mp4      # unverified: encoder name inside the sandbox; ffmpeg.run lists libopenh264

# 2. the noir base: remove colour, then steepen the middle of the curve
#    hue=s=0     -> saturation zero
#    curves=...  -> blacks pulled down, whites pushed up (an S curve)
NOIR="hue=s=0,curves=all='0/0 0.25/0.12 0.5/0.5 0.75/0.9 1/1'"

# 3. build a palette of exactly four colours from the noir clip...
ffmpeg -hide_banner -y -i out/plain.mp4 \
  -vf "${NOIR},palettegen=max_colors=4:reserve_transparent=0:stats_mode=full" \
  -frames:v 1 work/palette.png

# 4. ...and map every frame onto it without dither (flat shapes, like a print)
ffmpeg -hide_banner -y -i out/plain.mp4 -i work/palette.png \
  -lavfi "[0:v]${NOIR}[g];[g][1:v]paletteuse=dither=none" \
  -pix_fmt yuv420p -c:v libopenh264 out/noir.mp4       # unverified: same encoder caveat

# 5. count the colours of one frame before the video encode blurs them.
#    The palette step is exact on the frame; the MP4 is lossy, so the count is taken
#    from a PNG of the mapped frame, not from the MP4.
ffmpeg -hide_banner -y -i out/plain.mp4 -i work/palette.png \
  -lavfi "[0:v]${NOIR}[g];[g][1:v]paletteuse=dither=none" -frames:v 1 work/frame.png

/opt/tools/venv/bin/python - <<'PY'
# numpy and Pillow are in this venv (per the sandbox.run guidance)
import json
import numpy as np
from PIL import Image
a = np.asarray(Image.open("work/frame.png").convert("RGB")).reshape(-1, 3)
colours, counts = np.unique(a, axis=0, return_counts=True)
total = int(counts.sum())
report = {
    "unique_colours": int(len(colours)),
    "colours": [
        {"hex": "#%02X%02X%02X" % tuple(int(v) for v in c), "share": round(int(n) / total, 4)}
        for c, n in sorted(zip(colours, counts), key=lambda t: -t[1])
    ],
    # black area share: the noir sub-look wants 40 to 70 % here; a test card will not reach it
    "share_below_luma_0_1": round(float((a.mean(axis=1) < 25.5).mean()), 4),
}
json.dump(report, open("out/colours.json", "w"), indent=1)
print(report["unique_colours"], "colours")
PY

echo "wrote out/plain.mp4 out/noir.mp4 out/colours.json"
