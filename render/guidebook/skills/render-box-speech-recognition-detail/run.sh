#!/bin/bash
# Speech spans of one 16 kHz mono WAV. Run as sandbox.run {runtime: "bash", entry: "run.sh", argv: ["take16k.wav"]}
# with run.sh, vad.py and the WAV as inputs.
set -euo pipefail
export HOME=/work/home HF_HUB_OFFLINE=1
mkdir -p out
/opt/tools/ml/bin/python vad.py "$1" > out/spans.json
