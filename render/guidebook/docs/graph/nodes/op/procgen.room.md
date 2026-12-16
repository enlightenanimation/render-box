# procgen.room

Render Box operation · `op:procgen.room`

A parametric room as a GLB (out/room.glb, metres, Y up, vertex colours, our own glTF writer) from plan, a .json input: outline (3 to 64 floor corners [x, z]), height (default 2.7), thickness (default 0.15), openings [{wall, kind: door...

- Source: ops.py (OPS['procgen.room'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: procgen.room, 程序化房间布局

## Guidance

A parametric room as a GLB (out/room.glb, metres, Y up, vertex colours, our own glTF writer) from plan, a .json input: outline (3 to 64 floor corners [x, z]), height (default 2.7), thickness (default 0.15), openings [{wall, kind: door or window, at (metres along wall i, corner i to i+1, to the opening's centre), width, bottom?, top?}], cabinets [{at: [x, z], size: [w, d, h], yaw?}], ceiling (default true), wall_colour, floor_colour. Walls are cut around each opening; the floor is the outline ear-clipped. An opening that runs past its wall's end or overlaps another, or names a wall that is not there, fails the call with where it is. out/room.json gives the floor area, openings and triangles. Furnish it from the library and light and draw it with blender.render; the floor-plan view comes from blender.lineart_svg. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for parametric room GLBs. Not for landscapes: use procgen.terrain.

## Choice

- Best for: parametric room GLBs
- Not for: landscapes
- Instead: `procgen.terrain`
- Costs: cpu on cpu, start 45.0 s, 1 s per call (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 900 s
- Evidence (best_for, row): ops.py OPS['procgen.room'] guidance
- Evidence (costs, estimate): design estimate, not a live call: numpy builds the boxes and writes the GLB
- Evidence (limits, row): ops.py OPS['procgen.room'] params and guidance
- Evidence (instead, row): ops.py OPS['procgen.terrain'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [glTF binary (GLB)](../format/glb.md) (`format:glb`): ops.py row procgen.room: writes out/room.glb
- uses [JSON](../format/json.md) (`format:json`): ops.py row procgen.room: writes out/room.json

## Linked from

- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
- [render-pipeline-archviz](../skill/render-pipeline-archviz.md) (`skill:render-pipeline-archviz`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Khronos glTF 2.0 specification](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html) · Reviewed 2026-12-14 · procgen.room writes a binary glTF with POSITION, COLOR_0 and index accessors.
  **Limit** · Boxes only: no trims, frames, glazing or stairs; furniture comes from the library.
