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

Reads a .blend's facts without rendering it, in the image's Blender (worker/blender_facts.py), and judges them (worker/scene_facts.py). Writes out/facts.json (render.scene_facts.v1: the scene, frame range, fps and engine; objects by type; each mesh's vertices, faces, scale, dimensions, material slots, whether it is closed and the volume its faces enclose; materials, the unused ones and the meshes with none; every image and linked library and whether its file is there; the renderable meshes' world bounds; each camera's lens, sensor and clip; each light's type and watts; the world's light) and out/metrics.json (studio.report.v1). Blockers: missing_textures (an image neither packed nor on disk), missing_libraries, active_camera, bounds (a vertex not finite or past 1e7 units). Warnings: unapplied_scale (any axis not 1, a negative one named mirrored), flipped_normals (a closed mesh whose own faces enclose a negative volume), no_material, lighting (no lights and a dark world). frame sets the scene's frame first. A mesh's own data is read, without modifiers; meshes past 500,000 vertices, or past 3 million in all, are listed unchecked. Every Blender session call carries the same facts in its run record's metrics, so a scene edited by exec reports what it broke. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. It writes only reports and metrics, never world source; a report kept in a world belongs to the version it read. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row blender.check: writes out/facts.json
- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row blender.check: its guidance names Blender

## Linked from

- [Rig a machine from measured joint axes, then check overlap and foot slip](../method/rig-a-machine-from-measured-joint-axes-and-check-overlap-and-foot-slip.md) (`method:rig-a-machine-from-measured-joint-axes-and-check-overlap-and-foot-slip`) uses this
- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Blender Scene.frame_set API source](https://raw.githubusercontent.com/blender/blender/main/source/blender/makesrna/intern/rna_scene_api.cc) · Reviewed 2026-12-12 · blender.check takes a blend and optional frame. Blender sets the scene time before the companion gathers transforms, bounds and cameras for named checks.
  **Limit** · These facts reflect a sampled scene state. They cannot establish rendered visibility, image quality or correct animation over all frames.
