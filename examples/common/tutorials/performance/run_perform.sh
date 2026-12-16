#!/bin/bash
# sandbox.run {runtime: bash, entry: run_perform.sh} with inputs run_perform.sh, perform.bpy.py, set_set.blend:
# keys the performance and writes out/performance.blend and out/joints_2d.json (no rendering).
set -e
mkdir -p out
/opt/render/blender/blender -b set_set.blend --python perform.bpy.py -- out 2>&1 | tail -8
ls -la out
