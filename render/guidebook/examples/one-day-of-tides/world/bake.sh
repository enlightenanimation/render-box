#!/usr/bin/env bash
# bake.sh: the day, read once from NOAA's readings for the pictures and the sound (out/bake.json).
#   sandbox.run {runtime: bash, entry: bake.sh} with bake.py, params.json and data/water_level.csv. It repeats byte for byte.
set -euo pipefail
py=/opt/tools/venv/bin/python; [ -x "$py" ] || py=python3
"$py" bake.py params.json out
test -s out/bake.json
