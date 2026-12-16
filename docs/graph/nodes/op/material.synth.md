# material.synth

Render Box operation · `op:material.synth`

Draws a tileable physically based material from a graph of real material names and checks it.

- Source: ops.py (OPS['material.synth'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: PBR texture, material.synth, procedural material, 程序化材质

## Guidance

Draws a tileable physically based material from a graph of real material names and checks it. graph is a .json input, studio.material_graph.v1: name, size (128 to 2048, a power of 2, default 1024), seed, tile_m (metres one tile spans), base (a measured material by name, from Physically Based's CC0 table of 122: Brick, Concrete, Rust, Iron, Stainless Steel, Gold, Marble, Office Paper, Plastic (PVC), Skin III...), pattern (none, noise: patches of second where noise passes amount; bricks: rows (even) x cols, every other row offset, joint the joint's share of a brick's height, second the joint; tiles: the same unoffset; cells: about cells stones with second between), second, scale (noise period), variation and roughness_variation (0 to 0.3), relief_mm, dirt (0 to 0.4, darkens hollows) and objects (Blender object names). Every field is exactly periodic, so the maps tile by construction. Writes out/albedo.png (sRGB), normal.png (OpenGL), roughness.png, metallic.png, height.png (16-bit), preview.png (2x2 tiled), material.json (studio.material.v1: each material's measured values and Principled BSDF inputs), pb_material.py with pb_materials.json (the Blender helper: run as blender.render's script beside the maps it builds the material and puts it on the graph's objects; imported, pb_material(base='Gold') is a Principled BSDF from the measured values) and out/metrics.json. Blockers: seamless (every map's wrap edge steps no more than 1.25x its largest inner step between neighbouring rows or columns) and physical_range (albedo within 0.3x to 1.5x of the named materials' measured span, its mean within 25% of their measured mean, metalness and roughness as measured). Warning: normals_unit. An unknown name is refused with the nearest names. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for tileable PBR materials from a material graph. Not for node trees in Blender: use nodes.build.

## Choice

- Best for: tileable PBR materials from a material graph
- Not for: node trees in Blender
- Instead: `nodes.build`
- Costs: cpu on cpu, start 45.0 s, 3 s per call (estimate)
- Limits: seamless (every map's wrap edge steps no more than 1; An unknown name is refused with the nearest names; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 600 s
- Evidence (best_for, row): ops.py OPS['material.synth'] guidance
- Evidence (costs, estimate): design estimate: NumPy fields at 1024 px (five octaves of noise, a 3x3 cell search) and five PNGs written; not yet measured
- Evidence (limits, row): ops.py OPS['material.synth'] params and guidance
- Evidence (instead, row): ops.py OPS['nodes.build'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row material.synth: writes out/material.json
- uses [PNG](../format/png.md) (`format:png`): ops.py row material.synth: writes out/albedo.png
- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row material.synth: its guidance names Blender

## Linked from

- [render-box-3d-game-ready-model-and-prop](../skill/render-box-3d-game-ready-model-and-prop.md) (`skill:render-box-3d-game-ready-model-and-prop`) uses this
- [render-box-architecture-and-interior-walkthrough](../skill/render-box-architecture-and-interior-walkthrough.md) (`skill:render-box-architecture-and-interior-walkthrough`) uses this
- [render-box-environment-and-diorama](../skill/render-box-environment-and-diorama.md) (`skill:render-box-environment-and-diorama`) uses this
- [render-box-materials](../skill/render-box-materials.md) (`skill:render-box-materials`) uses this
- [render-box-procedural](../skill/render-box-procedural.md) (`skill:render-box-procedural`) uses this
- [render-box-product-ad](../skill/render-box-product-ad.md) (`skill:render-box-product-ad`) uses this
- [render-box-title-and-logo-sting](../skill/render-box-title-and-logo-sting.md) (`skill:render-box-title-and-logo-sting`) uses this
- [render-pipeline-archviz](../skill/render-pipeline-archviz.md) (`skill:render-pipeline-archviz`) uses this
- [render-pipeline-commercial](../skill/render-pipeline-commercial.md) (`skill:render-pipeline-commercial`) uses this
- [render-pipeline-product-viz](../skill/render-pipeline-product-viz.md) (`skill:render-pipeline-product-viz`) uses this
- [render-pipeline-stop-motion](../skill/render-pipeline-stop-motion.md) (`skill:render-pipeline-stop-motion`) uses this
- [render-studio](../skill/render-studio.md) (`skill:render-studio`) uses this
- [render-studio-look-dev](../skill/render-studio-look-dev.md) (`skill:render-studio-look-dev`) uses this
- [Hand-painted 3D](../style/hand-painted-3d.md) (`style:hand-painted-3d`) uses this
- [Hand-painted game texture](../style/hand-painted-3d--hand-painted-game-texture.md) (`style:hand-painted-3d/hand-painted-game-texture`) uses this
- [Stylised PBR with painted detail](../style/hand-painted-3d--stylised-pbr-with-painted-detail.md) (`style:hand-painted-3d/stylised-pbr-with-painted-detail`) uses this
- [Paper, collage, clay and stop-motion](../style/paper-collage-clay-and-stop-motion.md) (`style:paper-collage-clay-and-stop-motion`) uses this
- [Photoreal 3D](../style/photoreal-3d.md) (`style:photoreal-3d`) uses this
- [Stylized 3D](../style/stylized-3d.md) (`style:stylized-3d`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Tile-Based Texture Mapping on Graphics Hardware](https://graphics.stanford.edu/papers/tile_mapping_gh2004/) · Reviewed 2026-12-12 · For material.synth, inspect repeated texture boundaries both at full size and at lower resolutions where filtering can expose seams.
  **Limit** · The paper studies tile mapping. Check normal maps, material plausibility and conspicuous repetition independently of the color seam score.
- [Physically Based material table at the worker’s recorded revision](https://raw.githubusercontent.com/AntonPalmqvist/physically-based-api/bed520ab9800de4fc9800304f6557f85ce788e69/deploy/v2/materials.json) · Reviewed 2026-12-12 · material.synth takes graph and optional seed. Named base and secondary materials start from this data. Pattern, tile_m and relief_mm in the graph affect procedural map generation.
  **Limit** · The upstream table supplies material properties. The worker synthesizes detail and normal maps. A named material does not establish measured spatial texture or a calibrated response under arbitrary lights.
