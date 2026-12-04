#!/usr/bin/env bash
# Asset or matte gate in one sandbox.run call (runtime bash).
#   run_asset_checks.sh asset gate_portal   inputs: gate_portal.blend, parts.json, dump_asset.py (yours), asset_checks.py
#   run_asset_checks.sh matte courtyard     inputs: matte.blend, brief.json, camera.json, dump_matte.py (yours), asset_checks.py
# Blender is not on PATH: call it by its full path. Your dump scripts use Blender's Python API and stay in your world
# (GPL-3.0-or-later).
set -euo pipefail
MODE="$1"; ID="$2"
BLENDER=/opt/render/blender/blender
PY=/opt/tools/venv/bin/python
mkdir -p out
if [ "$MODE" = asset ]; then
  # The dump measures each part, sweeps every joint, exports out/$ID.glb, re-imports it and writes out/asset_dump.json.
  "$BLENDER" -b "$ID.blend" --python-exit-code 1 -P dump_asset.py -- parts.json out
  # glTF Transform is a light-set tool. Its absence is recorded, never skipped silently.
  if command -v gltf-transform >/dev/null 2>&1; then
    set +e; gltf-transform validate "out/$ID.glb" > out/gltf_validate.txt 2>&1; code=$?; set -e
    echo "exit=$code" >> out/gltf_validate.txt
  else
    echo "not_measured: gltf-transform is not on this image" > out/gltf_validate.txt
  fi
  "$PY" asset_checks.py asset parts.json out/asset_dump.json out/gltf_validate.txt out
else
  # The dump ray-casts a 320x180 grid every frame of the move and writes out/matte_dump.json.
  "$BLENDER" -b matte.blend --python-exit-code 1 -P dump_matte.py -- brief.json out
  "$PY" asset_checks.py matte brief.json out/matte_dump.json camera.json out
fi
