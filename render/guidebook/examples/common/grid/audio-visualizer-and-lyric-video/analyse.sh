#!/bin/bash
# Entry for sandbox.run (runtime "bash"). Inputs: this file, features.py, track.wav.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
mkdir -p out/page
/opt/tools/ml/bin/python "$HERE/features.py" "$HERE/track.wav" out/page/features.js 30 16
