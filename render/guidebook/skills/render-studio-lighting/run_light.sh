#!/usr/bin/env bash
# Light-only pass measurements in one sandbox.run call (runtime bash).
# Inputs beside this file: lit.blend, lighting.json, measure_light.py (yours, run by Blender), light_checks.py (shipped).
# At most 10 shots a call: each probe frame returns two PNGs, and a call returns at most 64 outputs.
set -euo pipefail
mkdir -p out/png out/png16
# Your script renders key alone, fill alone and all lights (16 and 64 samples), masks the subject, and writes
# out/light_dump.json plus out/png/ and out/png16/ (format in light_checks.py's docstring).
/opt/render/blender/blender -b lit.blend --python-exit-code 1 -P measure_light.py -- lighting.json out
/opt/tools/venv/bin/python light_checks.py lighting.json out/light_dump.json out
