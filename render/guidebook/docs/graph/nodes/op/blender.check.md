# blender.check

Render Box operation · `op:blender.check`

Reads a .blend's facts without rendering it, in the image's Blender (worker/blender_facts.py), and judges them (worker/scene_facts.py).

- Source: ops.py (OPS['blender.check'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: Blender validation, blender.check, inspect blend file, 场景文件检查

## Guidance

Reads a .blend's facts without rendering it, in the image's Blender (worker/blender_facts.py), and judges them (worker/scene_facts.py). Writes out/facts.json (render.scene_facts.v1: the scene, frame range, fps and engine; objects by type; each mesh's vertices, faces, scale, dimensions, material slots, whether it is closed and the volume its faces enclose; materials, the unused ones and the meshes with none; every image and linked library and whether its file is there; the renderable meshes' world bounds; each camera's lens, sensor and clip; each light's type and watts; the world's light) and out/metrics.json (studio.report.v1). Blockers: missing_textures (an image neither packed nor on disk), missing_libraries, active_camera, bounds (a vertex not finite or past 1e7 units). Warnings: unapplied_scale (any axis not 1, a negative one named mirrored), flipped_normals (a closed mesh whose own faces enclose a negative volume), no_material, lighting (no lights and a dark world). frame sets the scene's frame first. A mesh's own data is read, without modifiers; meshes past 500,000 vertices, or past 3 million in all, are listed unchecked. Every Blender session call carries the same facts in its run record's metrics, so a scene edited by exec reports what it broke. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for reading a .blend's facts without rendering. Not for pixels: use blender.preview.

## Choice

- Best for: reading a .blend's facts without rendering
- Not for: pixels
- Instead: `blender.preview`
- Costs: cpu on cpu, start 45.0 s, 4 s per call (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 600 s
- Evidence (best_for, row): ops.py OPS['blender.check'] guidance
- Evidence (costs, estimate): design estimate: Blender's start, the file and its textures read, every mesh's edges and triangles counted in numpy up to 3 million vertices; not yet measured
- Evidence (limits, row): ops.py OPS['blender.check'] params and guidance
- Evidence (instead, row): ops.py OPS['blender.preview'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row blender.check: writes out/facts.json
- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row blender.check: its guidance names Blender

## Linked from

- [Rig a machine from measured joint axes, then check overlap and foot slip](../method/rig-a-machine-from-measured-joint-axes-and-check-overlap-and-foot-slip.md) (`method:rig-a-machine-from-measured-joint-axes-and-check-overlap-and-foot-slip`) uses this
- [render-box-3d-game-ready-model-and-prop](../skill/render-box-3d-game-ready-model-and-prop.md) (`skill:render-box-3d-game-ready-model-and-prop`) uses this
- [render-box-architecture-and-interior-walkthrough](../skill/render-box-architecture-and-interior-walkthrough.md) (`skill:render-box-architecture-and-interior-walkthrough`) uses this
- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
- [render-box-character-showcase-and-turnaround](../skill/render-box-character-showcase-and-turnaround.md) (`skill:render-box-character-showcase-and-turnaround`) uses this
- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this
- [render-box-procedural](../skill/render-box-procedural.md) (`skill:render-box-procedural`) uses this
- [render-box-product-ad](../skill/render-box-product-ad.md) (`skill:render-box-product-ad`) uses this
- [render-box-rigged-character-and-motion-cycle](../skill/render-box-rigged-character-and-motion-cycle.md) (`skill:render-box-rigged-character-and-motion-cycle`) uses this
- [render-box-simulation-study](../skill/render-box-simulation-study.md) (`skill:render-box-simulation-study`) uses this
- [render-box-worlds](../skill/render-box-worlds.md) (`skill:render-box-worlds`) uses this
- [render-pipeline-archviz](../skill/render-pipeline-archviz.md) (`skill:render-pipeline-archviz`) uses this
- [render-pipeline-product-viz](../skill/render-pipeline-product-viz.md) (`skill:render-pipeline-product-viz`) uses this
- [render-studio](../skill/render-studio.md) (`skill:render-studio`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this
- [2D cut-out and rigged puppet](../style/2d-cut-out-and-rigged-puppet.md) (`style:2d-cut-out-and-rigged-puppet`) uses this
- [Abstract 3D motion design](../style/abstract-3d-motion-design.md) (`style:abstract-3d-motion-design`) uses this
- [Anime](../style/anime.md) (`style:anime`) uses this
- [Dither, halftone, ASCII and 1-bit](../style/dither-halftone-ascii-and-1-bit.md) (`style:dither-halftone-ascii-and-1-bit`) uses this
- [Glass and liquid gloss](../style/glass-and-liquid-gloss.md) (`style:glass-and-liquid-gloss`) uses this
- [Hand-painted 3D](../style/hand-painted-3d.md) (`style:hand-painted-3d`) uses this
- [Hand-painted game texture](../style/hand-painted-3d--hand-painted-game-texture.md) (`style:hand-painted-3d/hand-painted-game-texture`) uses this
- [Isometric and miniature](../style/isometric-and-miniature.md) (`style:isometric-and-miniature`) uses this
- [Low poly, voxel and PS1 retro](../style/low-poly-voxel-and-ps1-retro.md) (`style:low-poly-voxel-and-ps1-retro`) uses this
- [Neon night and light trails](../style/neon-night-and-light-trails.md) (`style:neon-night-and-light-trails`) uses this
- [Paper, collage, clay and stop-motion](../style/paper-collage-clay-and-stop-motion.md) (`style:paper-collage-clay-and-stop-motion`) uses this
- [Photoreal 3D](../style/photoreal-3d.md) (`style:photoreal-3d`) uses this
- [Pixel art](../style/pixel-art.md) (`style:pixel-art`) uses this
- [Sci-fi and hard surface](../style/sci-fi-and-hard-surface.md) (`style:sci-fi-and-hard-surface`) uses this
- [Splat and scanned reality](../style/splat-and-scanned-reality.md) (`style:splat-and-scanned-reality`) uses this
- [Stereo anaglyph 3D](../style/stereo-anaglyph-3d.md) (`style:stereo-anaglyph-3d`) uses this
- [Stylized 3D](../style/stylized-3d.md) (`style:stylized-3d`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Blender Scene.frame_set API source](https://raw.githubusercontent.com/blender/blender/main/source/blender/makesrna/intern/rna_scene_api.cc) · Reviewed 2026-12-12 · blender.check takes a blend and optional frame. Blender sets the scene time before the companion gathers transforms, bounds and cameras for named checks.
  **Limit** · These facts reflect a sampled scene state. They cannot establish rendered visibility, image quality or correct animation over all frames.
