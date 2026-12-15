#!/bin/bash
# Entry for sandbox.run (runtime "bash"). Inputs: this file, beats.py, plan_cuts.py, song.wav, shots.json.
# The audio interpreter with beat_this and librosa is /opt/tools/ml/bin/python (sandbox.run guidance).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
mkdir -p out/song
/opt/tools/ml/bin/python "$HERE/beats.py" "$HERE/song.wav" out/song/beats.json 30
# plan_cuts.py needs only the standard library, so the same interpreter serves.
/opt/tools/ml/bin/python "$HERE/plan_cuts.py" out/song/beats.json "$HERE/shots.json" out/plan.json
