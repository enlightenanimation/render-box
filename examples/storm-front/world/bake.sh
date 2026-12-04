#!/usr/bin/env bash
# bake.sh: the storm front's wind and the old weathercock, worked out once for picture and sound (out/bake.json).
#   sandbox.run {runtime: bash, entry: bake.sh} with bake.py and params.json. It repeats byte for byte.
set -euo pipefail
py=/opt/tools/venv/bin/python; [ -x "$py" ] || py=python3
"$py" bake.py params.json out
test -s out/bake.json
