#!/bin/bash
# Convert a mesh to GLB, validate it, pack it, and write the face counts. Usage: recipe.sh model.obj
# Run as sandbox.run {runtime: "bash", entry: "recipe.sh", argv: ["model.obj"]} with the model and its textures as inputs.
set -euo pipefail
src="$1"
mkdir -p out
assimp export "$src" out/model.glb -fglb2
gltf-transform validate out/model.glb > out/validate.txt
gltfpack -i out/model.glb -o out/packed.glb -cc > out/gltfpack.log
gltf-transform validate out/packed.glb >> out/validate.txt
# why: a falling face count lost geometry (a rising one is triangulation), so keep both numbers beside the files
{ echo "source:"; assimp info "$src" | grep -i faces || true; echo "glb:"; assimp info out/model.glb | grep -i faces || true; } > out/faces.txt
ls -l out
