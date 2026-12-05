#!/bin/bash
# finish.sh <name> <still frame index> <part.mkv>...: the lens-and-film pass on a shot's parts, then a viewing mp4 and
# one still. Writes out/<name>.mkv (near lossless), out/<name>.mp4 and out/<name>_still.png.
set -e
name="$1"; still="$2"; shift 2
mkdir -p out
/opt/tools/venv/bin/python post_video.py "out/$name.mkv" "$@"
ffmpeg -v error -y -i "out/$name.mkv" -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p -movflags +faststart "out/$name.mp4"
ffmpeg -v error -y -i "out/$name.mkv" -vf "select=eq(n\,$still)" -frames:v 1 "out/${name}_still.png"
ls -la out
