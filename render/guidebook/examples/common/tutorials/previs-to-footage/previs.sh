#!/bin/bash
set -e
mkdir -p out
/opt/render/blender/blender -b set_set.blend --factory-startup --python previs_shot.bpy.py -- shot.json out 2>&1 | grep -v '^Fra:' | tail -40
ls -la out
