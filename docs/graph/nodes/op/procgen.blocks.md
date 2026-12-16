# procgen.blocks

Render Box operation · `op:procgen.blocks`

Stacked blocks as a GLB (out/blocks.glb) from grid, a .json input: rows (strings, one character a cell: a height 0 to 9 or a to z for 10 to 35, '.' for none), cell (metres a block, default 1), colour (the sides, default #c8a26b),...

- Source: ops.py (OPS['procgen.blocks'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: procgen.blocks, 程序化方块地图

## Guidance

Stacked blocks as a GLB (out/blocks.glb) from grid, a .json input: rows (strings, one character a cell: a height 0 to 9 or a to z for 10 to 35, '.' for none), cell (metres a block, default 1), colour (the sides, default #c8a26b), top_colour (each column's top block, default #b04a3a) and palette ({level: colour}). Only faces that can be seen are kept, shaded by side, so an isometric diorama, a block city, a building kit or an isometric icon reads at once in an orthographic blender.render. out/blocks.json gives the blocks, the footprint and the faces kept. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for stacked block GLBs from a grid. Not for rooms: use procgen.room.

## Choice

- Best for: stacked block GLBs from a grid
- Not for: rooms
- Instead: `procgen.room`
- Costs: cpu on cpu, start 45.0 s, 1 s per call (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 900 s
- Evidence (best_for, row): ops.py OPS['procgen.blocks'] guidance
- Evidence (costs, estimate): design estimate, not a live call: numpy keeps the visible cube faces
- Evidence (limits, row): ops.py OPS['procgen.blocks'] params and guidance
- Evidence (instead, row): ops.py OPS['procgen.room'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [glTF binary (GLB)](../format/glb.md) (`format:glb`): ops.py row procgen.blocks: writes out/blocks.glb
- uses [JSON](../format/json.md) (`format:json`): ops.py row procgen.blocks: writes out/blocks.json

## Linked from

- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Khronos glTF 2.0 specification](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html) · Reviewed 2026-12-14 · procgen.blocks writes the visible cube faces as a binary glTF with vertex colours.
  **Limit** · Cubes only: no slopes or half blocks.
