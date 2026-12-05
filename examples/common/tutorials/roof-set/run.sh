#!/bin/bash
set -e
mkdir -p out
/opt/render/blender/blender -b --factory-startup -P build_set.bpy.py -- "$1" out 2>&1 | tail -25
ls -la out
