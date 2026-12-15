# model.preview

Render Box operation · `op:model.preview`

One 3D model file drawn to out/preview.png with F3D (BSD-3-Clause) in software, the camera fitted to the whole model from view (iso by default, front, side or top; Z up), and out/preview.json (the view, size and backend).

- Source: ops.py (OPS['model.preview'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: inspect 3D asset, model.preview, turntable preview, 模型转台预览

## Guidance

One 3D model file drawn to out/preview.png with F3D (BSD-3-Clause) in software, the camera fitted to the whole model from view (iso by default, front, side or top; Z up), and out/preview.json (the view, size and backend). Reads .step, .stp, .iges, .igs, .stl, .obj, .ply, .glb, .gltf, .3mf, .fbx, .dae, .off, .vtp. Use it to look at a cad.build part from another side, or at any mesh before it goes into a scene. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for a quick software picture of a 3D file. Not for final Blender frames: use blender.render.

## Choice

- Best for: a quick software picture of a 3D file
- Not for: final Blender frames
- Instead: `blender.render`
- Costs: cpu on cpu, start 45.0 s, 6 s per call (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 600 s
- Evidence (best_for, row): ops.py OPS['model.preview'] guidance
- Evidence (costs, estimate): design estimate: the F3D interpreter's start, the file read and one software render; not yet measured
- Evidence (limits, row): ops.py OPS['model.preview'] params and guidance
- Evidence (instead, row): ops.py OPS['blender.render'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row model.preview: writes out/preview.json
- uses [PNG](../format/png.md) (`format:png`): ops.py row model.preview: writes out/preview.png
- uses [f3d](../tool/f3d.md) (`tool:f3d`): ops.py row model.preview: its guidance names f3d

## Linked from

- [render-box-3d-assets](../skill/render-box-3d-assets.md) (`skill:render-box-3d-assets`) uses this
- [render-box-3d-game-ready-model-and-prop](../skill/render-box-3d-game-ready-model-and-prop.md) (`skill:render-box-3d-game-ready-model-and-prop`) uses this
- [render-box-3d-print-and-cad-part](../skill/render-box-3d-print-and-cad-part.md) (`skill:render-box-3d-print-and-cad-part`) uses this
- [render-box-character-showcase-and-turnaround](../skill/render-box-character-showcase-and-turnaround.md) (`skill:render-box-character-showcase-and-turnaround`) uses this
- [render-box-engineering-report-with-plots](../skill/render-box-engineering-report-with-plots.md) (`skill:render-box-engineering-report-with-plots`) uses this
- [render-box-rigged-character-and-motion-cycle](../skill/render-box-rigged-character-and-motion-cycle.md) (`skill:render-box-rigged-character-and-motion-cycle`) uses this
- [render-box-robot-or-mechanism-model](../skill/render-box-robot-or-mechanism-model.md) (`skill:render-box-robot-or-mechanism-model`) uses this
- [render-box-scene-and-task-environment](../skill/render-box-scene-and-task-environment.md) (`skill:render-box-scene-and-task-environment`) uses this
- [render-box-sim-ready-asset-preparation](../skill/render-box-sim-ready-asset-preparation.md) (`skill:render-box-sim-ready-asset-preparation`) uses this
- [render-box-social-short-with-captions](../skill/render-box-social-short-with-captions.md) (`skill:render-box-social-short-with-captions`) uses this
- [render-pipeline-product-viz](../skill/render-pipeline-product-viz.md) (`skill:render-pipeline-product-viz`) uses this
- [render-pipeline-stop-motion](../skill/render-pipeline-stop-motion.md) (`skill:render-pipeline-stop-motion`) uses this
- [render-studio](../skill/render-studio.md) (`skill:render-studio`) uses this
- [Hand-painted 3D](../style/hand-painted-3d.md) (`style:hand-painted-3d`) uses this
- [Low poly, voxel and PS1 retro](../style/low-poly-voxel-and-ps1-retro.md) (`style:low-poly-voxel-and-ps1-retro`) uses this
- [Sci-fi and hard surface](../style/sci-fi-and-hard-surface.md) (`style:sci-fi-and-hard-surface`) uses this
- [Splat and scanned reality](../style/splat-and-scanned-reality.md) (`style:splat-and-scanned-reality`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [F3D upstream project](https://github.com/f3d-app/f3d) · Reviewed 2026-12-12 · For model.preview, fix the input orientation, view, width and height. F3D fits the camera to the model. Record the projection and background when comparing silhouettes.
  **Limit** · The open Docker image carries F3D only on amd64. Projection and background are not call parameters. Use a second view to check depth and openings.
