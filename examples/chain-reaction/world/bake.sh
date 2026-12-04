#!/usr/bin/env bash
# bake.sh: the rigid bodies, once for the pictures and the sound (out/bake.json, out/bake.npz).
#   sandbox.run {runtime: bash, entry: bake.sh} with bake.py and params.json. One Blender thread, so it repeats byte for byte.
set -euo pipefail
blender="${BLENDER:-$(command -v blender || echo /opt/render/blender/blender)}"
mkdir -p out
"$blender" -b -t 1 --factory-startup --python bake.py -- params.json out 2>&1 | sed '/^Fra:/d' | tail -n 20
test -s out/bake.json && test -s out/bake.npz
