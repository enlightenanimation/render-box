#!/bin/bash
# conform.sh name=clip.mp4 ...: every clip to 1280x720, 24 fps, exactly 144 frames (first and last kept),
# sample frames for measuring, the sound stretched to 6.000 s, and a first/last-frame sheet.
set -e
mkdir -p out/samples work
/opt/tools/venv/bin/python conform.py "$@"
