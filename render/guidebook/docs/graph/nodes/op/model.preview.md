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

One 3D model file drawn to out/preview.png with F3D (BSD-3-Clause) in software, the camera fitted to the whole model from view (iso by default, front, side or top; Z up), and out/preview.json (the view, size and backend). Reads .step, .stp, .iges, .igs, .stl, .obj, .ply, .glb, .gltf, .3mf, .fbx, .dae, .off, .vtp. Use it to look at a cad.build part from another side, or at any mesh before it goes into a scene. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. It writes only reports and metrics, never world source; a report kept in a world belongs to the version it read. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row model.preview: writes out/preview.json
- uses [PNG](../format/png.md) (`format:png`): ops.py row model.preview: writes out/preview.png
- uses [f3d](../tool/f3d.md) (`tool:f3d`): ops.py row model.preview: its guidance names f3d

## Linked from

- [render-box-3d-assets](../skill/render-box-3d-assets.md) (`skill:render-box-3d-assets`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [F3D upstream project](https://github.com/f3d-app/f3d) · Reviewed 2026-12-12 · For model.preview, fix the input orientation, view, width and height. F3D fits the camera to the model. Record the projection and background when comparing silhouettes.
  **Limit** · The open Docker image carries F3D only on amd64. Projection and background are not call parameters. Use a second view to check depth and openings.
