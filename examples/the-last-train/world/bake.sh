#!/usr/bin/env bash
# bake.sh: the last train and the rat, worked out once for the pictures and the sound (out/bake.json).
#   sandbox.run {runtime: bash, entry: bake.sh} with bake.py and params.json. It repeats byte for byte.
set -euo pipefail
py=/opt/tools/venv/bin/python; [ -x "$py" ] || py=python3
"$py" bake.py params.json out
test -s out/bake.json
