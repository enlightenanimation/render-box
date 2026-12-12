#!/bin/bash
# sandbox.run {runtime: bash, entry: measure.sh, argv: [clay.mp4, driven.mp4, words.mp4]} with measure.py and
# joints_2d.json: MediaPipe pose on every frame of each clip at 24 fps, angles over time, a plot and the numbers.
set -euo pipefail
. /opt/tools/env.sh 2>/dev/null || true
export HOME=/work/home HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
export MPLCONFIGDIR="$HOME/mpl"
mkdir -p out "$HOME" "$MPLCONFIGDIR"
for clip in "$@"; do
  name="${clip%.mp4}"
  mkdir -p "frames_$name"
  ffmpeg -v error -i "$clip" -vf "fps=24,scale=1280:720" -frames:v 144 "frames_$name/f_%04d.png"
  ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames:format=duration -of json "$clip" > "out/probe_$name.json"
done
/opt/tools/venv/bin/python measure.py joints_2d.json "$@"
ls -la out
