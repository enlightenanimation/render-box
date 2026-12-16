# model.sprite_sheet

Render Box operation · `op:model.sprite_sheet`

Draws a model as game sprites at one fixed scale: ppm pixels a metre (default 64), so every sheet made at the same ppm lines up on the same grid.

- Source: ops.py (OPS['model.sprite_sheet'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: model.sprite_sheet, 三维模型转精灵图集

## Guidance

Draws a model as game sprites at one fixed scale: ppm pixels a metre (default 64), so every sheet made at the same ppm lines up on the same grid. An orthographic camera looks at the model from projection isometric (the default: 35.264 degrees down, first view turned 45), dimetric (the 2:1 game view, 30 degrees down), side or top, and turns evenly through angles views (default 8), one row each; the frames frame_start to frame_end every frame_step (default the current frame alone) are the columns. Each cell is square, the diameter of the sphere around the model over every frame at ppm plus padding pixels a side (default 2), so the model never changes size between cells; the anchor is the cell's centre, the model's bounds centre. mesh is a .blend, .glb, .gltf, .fbx or .obj standing along Z; its lights are kept, else one sun is added; Cycles on the CPU at samples (default 16), transparent background. Writes out/cells/<piece>_a<turn>_f<frame>.png, out/sheet.png and out/report.json (render.sprite_sheet.v1: ppm, metres_per_px, cell_px, rows, cols, anchor_px, each cell's place, alpha_box and, in a side view, expected and measured height in pixels). Fails SPRITE_SCALE when a measured height misses ppm by more than 2 pixels, SPRITE_NO_MESH, SPRITE_NO_HEIGHT, SPRITE_TOO_BIG (over 256 cells or a 2,048 px cell). Not yet run on a hosted machine. Pack the cells into an atlas with sprite.pack, or animate a row with sprite.flipbook. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for game sprites of a model at fixed scale. Not for modular building kits: use kit.isometric.

## Choice

- Best for: game sprites of a model at fixed scale
- Not for: modular building kits
- Instead: `kit.isometric`
- Costs: cpu on cpu, start 45.0 s, 2 s per call (estimate)
- Limits: wall 1800 s
- Evidence (best_for, row): ops.py OPS['model.sprite_sheet'] guidance
- Evidence (costs, estimate): design estimate: Blender's start and one Cycles CPU picture of a few hundred pixels at 16 samples a cell; not yet measured
- Evidence (limits, row): ops.py OPS['model.sprite_sheet'] params and guidance
- Evidence (instead, row): ops.py OPS['kit.isometric'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [PNG](../format/png.md) (`format:png`): ops.py row model.sprite_sheet: writes out/sheet.png

## Linked from

- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
- [render-box-procedural](../skill/render-box-procedural.md) (`skill:render-box-procedural`) uses this
- [render-pipeline-game-art](../skill/render-pipeline-game-art.md) (`skill:render-pipeline-game-art`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Blender manual: Cameras](https://docs.blender.org/manual/en/latest/render/cameras.html) · Reviewed 2026-12-14 · model.sprite_sheet draws through an orthographic camera, whose Orthographic Scale sets how many metres the picture spans.
  **Limit** · The manual describes the camera, not sprite work: the fixed scale (orthographic scale = cell pixels over pixels a metre) and the sphere-sized cell are Render Box's own arithmetic, checked by measuring a side view's drawn height.
