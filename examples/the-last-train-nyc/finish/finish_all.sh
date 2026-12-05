#!/bin/bash
# finish_all.sh <sheet frames>: every shot's parts (parts/s01/part_*.mkv ... parts/s24/) through the lens pass into
# shots/s01.mkv ... shots/s24.mkv, then cut.sh with mix.wav: out/last-train-nyc.mp4 and out/frame-sheet.jpg.
# <sheet frames> is cut.sh's: 24 frame indices, one in each shot, counted from the shot's first frame.
set -e
mkdir -p shots
py=/opt/tools/venv/bin/python; [ -x "$py" ] || py=python3
for d in $(ls -d parts/s* | sort); do
  n=$(basename "$d")
  "$py" post_video.py "shots/$n.mkv" $(ls "$d"/part_*.mkv | sort)
  echo "finished $n"
done
bash cut.sh "$1"
