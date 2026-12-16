# liquid.surface

Render Box operation · `op:liquid.surface`

Turns liquid particles into a mesh per frame for rendering, out/frames/<n>.obj (an OBJ sequence Blender imports) with out/liquid.json (each frame's vertices, triangles and enclosed volume, so a volume that drifts shows).

- Source: ops.py (OPS['liquid.surface'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: liquid.surface, 液体表面网格生成

## Guidance

Turns liquid particles into a mesh per frame for rendering, out/frames/<n>.obj (an OBJ sequence Blender imports) with out/liquid.json (each frame's vertices, triangles and enclosed volume, so a volume that drifts shows). particles is an .npz holding positions (frames x particles x 3, or particles x 3; particles.batch and physics.run write this) or a .csv of x, y, z. mode surface (default) splats each particle as a smooth bump of radius metres (default twice the cell) on a grid of cell metres (default 0.02) and takes the iso level (default 0.5) with scikit-image's marching cubes, one skin for the liquid; mode voxels fills each cell holding a particle and keeps the faces that can be seen, the chunky voxel look. At most 256 cells a side: raise cell for a large tank. It surfaces; it adds no surface tension the solver did not have. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for meshing liquid particles per frame. Not for simulating the liquid: use particles.cpu.

## Choice

- Best for: meshing liquid particles per frame
- Not for: simulating the liquid
- Instead: `particles.cpu`
- Costs: cpu on cpu, start 45.0 s, 2 s per frame (estimate)
- Limits: At most 256 cells a side; wall 3600 s
- Evidence (best_for, row): ops.py OPS['liquid.surface'] guidance
- Evidence (costs, estimate): design estimate, not a live call: a splat and marching cubes on a grid of about a hundred cells a side per frame
- Evidence (limits, row): ops.py OPS['liquid.surface'] params and guidance
- Evidence (instead, row): ops.py OPS['particles.cpu'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row liquid.surface: writes out/liquid.json
- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row liquid.surface: its guidance names Blender
- uses [scikit-image](../tool/scikit-image.md) (`tool:scikit-image`): ops.py row liquid.surface: its guidance names scikit-image

## Linked from

- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this
- [Liquids](../system/liquids.md) (`system:liquids`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [scikit-image documentation: measure.marching_cubes](https://scikit-image.org/docs/stable/api/skimage.measure.html#skimage.measure.marching_cubes) · Reviewed 2026-12-14 · liquid.surface takes the iso level of splatted particle density with scikit-image's marching cubes.
  **Limit** · The skin is as smooth as radius and cell make it; no anisotropic kernels, so thin sheets break up.
