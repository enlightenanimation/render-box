#!/bin/bash
# Boxes per frame with RF-DETR Small. Usage: recipe.sh <video> <fps>
# Run as sandbox.run {runtime: "bash", entry: "recipe.sh", argv: ["clip.mp4", "24"]} with detect.py as an input too.
set -euo pipefail
export HOME=/work/home HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
mkdir -p out frames
# why: decode with ffmpeg, because the image's supervision has no video reader
ffmpeg -v error -i "$1" -vf "fps=$2" frames/f_%04d.png
/opt/tools/ml/bin/python detect.py frames > out/detections.json
