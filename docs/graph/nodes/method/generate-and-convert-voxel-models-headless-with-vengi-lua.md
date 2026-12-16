# Generate and convert voxel models headless with vengi Lua

Method · `method:generate-and-convert-voxel-models-headless-with-vengi-lua`

Write voxel generators as Lua scripts and run them through the voxconvert command line, which also converts between voxel and mesh formats and exports thumbnails, with no window.

- Source: https://github.com/vengi-voxel/vengi/blob/e0c9f2bc9e55283c0cdd27b56e78a3a823e0cc3b/CMakeLists.txt
- First published 2015-10-15 (day; repository created on GitHub) · [source](https://api.github.com/repos/vengi-voxel/vengi)
- Also called: procedural voxel, vengi lua, voxconvert, voxel to mesh
- 'voxconvert' also names, in rank order: `repo:vengi-voxel/vengi`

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

- part of [vengi](../repo/vengi-voxel--vengi.md) (`repo:vengi-voxel/vengi`): method:generate-and-convert-voxel-models-headless-with-vengi-lua summary names 'voxconvert'
