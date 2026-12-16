# Measure, then repair an imported mesh

Method · `method:measure-then-repair-an-imported-mesh`

For meshes from scans, marketplaces, sculpts, CAD or AI generators, import, read a mesh-quality report, merge split vertices first so non-manifold counts become truthful, then apply only the safe repairs and the fixes the report calls for (normals, decimation, UVs).

- Source: https://github.com/HoldMyBeer-gg/blenderwright/blob/04b10e5bd66809d1bf46148eeef345447522e0d8/src/blenderwright/prompts/workflows.py
- First published 2026-03-22 (day; repository created on GitHub) · [source](https://api.github.com/repos/HoldMyBeer-gg/blenderwright)
- Also called: imported mesh repair, merge vertices, mesh cleanup, non manifold

## When to use

A mesh that did not originate in Blender must become clean usable geometry.

## Decide

Measure before fixing; fix only what the report shows; merge duplicates before judging manifoldness.

## Inputs

Mesh file path.

## Method

Import and use the reported object names. Analyse quality (duplicate vertices, loose parts, zero-area faces, open boundaries, flipped normals, triangle count, UVs). Merge vertices at the default threshold when duplicates exist; run loose and degenerate removal; recalculate normals if flipped; decimate to budget; unwrap if UVs are missing; re-analyse.

## Expected artifact

A mesh whose second report shows no issues.

## Check

Second quality report against the first; render a preview.

## Failure clue

Non-manifold count taken at face value before merging; destructive repairs on a clean mesh.

## Provenance

https://github.com/HoldMyBeer-gg/blenderwright/blob/04b10e5bd66809d1bf46148eeef345447522e0d8/src/blenderwright/prompts/workflows.py

## Links

- part of [blenderwright](../repo/holdmybeer-gg--blenderwright.md) (`repo:holdmybeer-gg/blenderwright`): method:measure-then-repair-an-imported-mesh provenance names 'holdmybeer gg blenderwright'
- uses [FBX](../format/fbx.md) (`format:fbx`): read in holdmybeer-gg/blenderwright at 04b10e5bd668: src/blenderwright/prompts/workflows.py names 'fbx'
- uses [glTF binary (GLB)](../format/glb.md) (`format:glb`): read in holdmybeer-gg/blenderwright at 04b10e5bd668: src/blenderwright/prompts/workflows.py names 'glb'
- uses [Wavefront OBJ](../format/obj.md) (`format:obj`): read in holdmybeer-gg/blenderwright at 04b10e5bd668: src/blenderwright/prompts/workflows.py names 'obj'
- uses [blender](../tool/blender.md) (`tool:blender`): method:measure-then-repair-an-imported-mesh trigger names 'blender'
