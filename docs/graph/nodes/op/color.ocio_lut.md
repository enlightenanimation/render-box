# color.ocio_lut

Render Box operation · `op:color.ocio_lut`

Bakes one OpenColorIO transform into a .cube LUT that video.grade applies.

- Source: ops.py (OPS['color.ocio_lut'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: color.ocio_lut, 色彩管理查找表

## Guidance

Bakes one OpenColorIO transform into a .cube LUT that video.grade applies. transform is two colour space names from the config, [from, to]. The config is a staged .ocio file (config) or one OpenColorIO carries (builtin, default cg-config-latest). size 33 by default. Writes out/ocio.cube and out/ocio.json (the config, both names, and every colour space name the config holds, so a wrong name can be corrected). The lattice covers 0 to 1: bake from a display or log encoding, not from scene-linear values above 1. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for baking an OpenColorIO transform to a .cube. Not for applying a grade: use video.grade.

## Choice

- Best for: baking an OpenColorIO transform to a .cube
- Not for: applying a grade
- Instead: `video.grade`
- Costs: cpu on cpu, start 45.0 s, 3 s per call (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 600 s
- Evidence (best_for, row): ops.py OPS['color.ocio_lut'] guidance
- Evidence (costs, estimate): design estimate, not a live call: one OpenColorIO pass over a 33-point lattice
- Evidence (limits, row): ops.py OPS['color.ocio_lut'] params and guidance
- Evidence (instead, row): ops.py OPS['video.grade'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row color.ocio_lut: writes out/ocio.json
- uses [opencolorio](../tool/opencolorio.md) (`tool:opencolorio`): ops.py row color.ocio_lut: its guidance names OpenColorIO

## Linked from

- [render-pipeline-led-wall-virtual-production](../skill/render-pipeline-led-wall-virtual-production.md) (`skill:render-pipeline-led-wall-virtual-production`) uses this
- [render-pipeline-live-action-film](../skill/render-pipeline-live-action-film.md) (`skill:render-pipeline-live-action-film`) uses this
- [render-pipeline-vfx-shot](../skill/render-pipeline-vfx-shot.md) (`skill:render-pipeline-vfx-shot`) uses this
- [render-studio-grade-deliver](../skill/render-studio-grade-deliver.md) (`skill:render-studio-grade-deliver`) uses this
- [render-studio-plate-matchmove](../skill/render-studio-plate-matchmove.md) (`skill:render-studio-plate-matchmove`) uses this
- [render-studio-virtual-production](../skill/render-studio-virtual-production.md) (`skill:render-studio-virtual-production`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [OpenColorIO baking LUTs](https://opencolorio.readthedocs.io/en/latest/guides/using_ocio/using_ocio.html) · Reviewed 2026-12-13 · color.ocio_lut samples one OpenColorIO transform on a lattice and writes it as a .cube LUT that video.grade applies.
  **Limit** · A lattice holds only what a 3D LUT can: values outside its input range clip, and nothing checks that the clip is in the transform's source colour space.
