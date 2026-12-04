#!/usr/bin/env bash
# Build the previs scene from shots.json, dump its numbers, then decide every previs.* check. sandbox.run, runtime bash.
# Inputs beside this file: build_previs.py and dump_previs.py (both yours, run by Blender), previs_checks.py (shipped),
# shots.json and cuts.json (the animatic's studio.cuts.v1).
set -euo pipefail
BLENDER=/opt/render/blender/blender
mkdir -p out
# Stage 1: the builder reads shots.json and saves the scene. It must call
# bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1]) at the end.
"$BLENDER" -b --factory-startup --python-exit-code 1 -P build_previs.py -- shots.json out/previs.blend
# Stage 2: your dump opens the saved scene and writes out/dump.json (format in previs_checks.py's docstring).
"$BLENDER" -b out/previs.blend --python-exit-code 1 -P dump_previs.py -- shots.json out/dump.json
# Stage 3: the shipped checks write out/report.json, out/camera/ and out/depth/, and exit 1 on a failed blocker.
/opt/tools/venv/bin/python previs_checks.py shots.json out/dump.json cuts.json out
