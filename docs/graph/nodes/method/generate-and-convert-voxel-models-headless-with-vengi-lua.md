# Generate and convert voxel models headless with vengi Lua

Method · `method:generate-and-convert-voxel-models-headless-with-vengi-lua`

Write voxel generators as Lua scripts and run them through the voxconvert command line, which also converts between voxel and mesh formats and exports thumbnails, with no window.

- Source: https://github.com/vengi-voxel/vengi
- Also called: procedural voxel, vengi lua, voxconvert, voxel to mesh

## When to use

An agent must produce or convert voxel art in a headless engine.

## Decide

Script generation in Lua and keep conversion in the same CLI; mesh export only at the end.

## Inputs

Lua script or source model; target format; palette.

## Method

Write a Lua script using the scene-graph, brush and algorithm APIs (shapes, L-systems, noise terrain); run voxconvert with the script and output format; render a thumbnail for inspection.

## Expected artifact

Voxel file and/or mesh plus a thumbnail.

## Check

Reload the output in voxconvert and compare dimensions and palette; inspect the thumbnail.

## Failure clue

Palette lost on mesh export; script assumes an interactive editor state.

## Provenance

vengi-voxel/vengi docs/lua/, docs/voxconvert/, src/modules/voxelgenerator/tests/

## Links

- alternative to [blender](../tool/blender.md) (`tool:blender`): headless voxel-native path; vengi also ships a Blender bridge
- part of [vengi](../repo/vengi-voxel--vengi.md) (`repo:vengi-voxel/vengi`)
- uses [glTF](../format/gltf.md) (`format:gltf`)
- uses [VOX](../format/vox.md) (`format:vox`)
