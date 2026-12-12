#!/bin/bash
# One sandbox.run call (runtime bash, light set) that turns shot.json into a lossless RGBA layer and the
# evidence its checks need. Inputs: render_layer.sh, thorvg_frames.py, shot.json. Edit LAST, W, H, FPS and MID.
set -euo pipefail
PY=/opt/tools/gfx/bin/python
LAST=47 W=1920 H=1080 FPS=24 MID=24
mkdir -p out frames
# 1. every frame, transparent, kept in scratch (outputs are capped at 64 files)
$PY thorvg_frames.py --animation shot.json --frames 0 "$LAST" --size "$W" "$H" --out-dir frames
# 2. the agreement frames on black, the lottie.render page's background
$PY thorvg_frames.py --animation shot.json --at 0 "$MID" "$LAST" --size "$W" "$H" --background "#000000" --out-dir out/black
# 3. the alpha proof: ThorVG on grey against the transparent frame laid over grey by FFmpeg
$PY thorvg_frames.py --animation shot.json --at "$MID" --size "$W" "$H" --background "#808080" --out-dir out/grey
MIDPNG=$(printf 'frames/f_%04d.png' "$MID")
ffmpeg -v error -f lavfi -i "color=c=0x808080:s=${W}x${H}" -i "$MIDPNG" -filter_complex overlay -frames:v 1 out/over_grey.png
# 4. the layer: PNG frames in a MOV, lossless with alpha, for ffmpeg.run overlay onto the plate
ffmpeg -v error -framerate "$FPS" -i frames/f_%04d.png -c:v png out/layer.mov
echo "{\"frames\": $((LAST + 1)), \"layer\": \"out/layer.mov\"}"
