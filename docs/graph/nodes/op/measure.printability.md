# measure.printability

Render Box operation · `op:measure.printability`

Judges whether a mesh can be printed on a filament printer as it lies, from its STL (binary or ASCII, up to 500,000 triangles), with no slicer.

- Source: ops.py (OPS['measure.printability'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: measure.printability, 三维打印可行性

## Guidance

Judges whether a mesh can be printed on a filament printer as it lies, from its STL (binary or ASCII, up to 500,000 triangles), with no slicer. STL carries no unit: every length is read as millimetres, and the part is judged in the pose the file holds, Z up. Five checks in out/printability.json, each with its value, its limit and where: bed_fit (the extents against bed_x, bed_y, bed_z; default 220, 220, 250), watertight (every edge joins two faces), min_wall (the thinnest wall among 400 faces sampled evenly, against min_wall_mm, default 0.8), overhang (the area that faces down past max_overhang_deg from vertical, default 45, off the bed: over 1 mm2 needs support) and bridge (the shorter side of the widest flat ceiling, against max_bridge_mm, default 10: an estimate, not a slicer's answer). verdict is pass or fail and failed names the checks. Turn the part so its largest flat face is down before the call; export the STL from cad.build's out/model.stl. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for whether an STL prints as it lies. Not for shape likeness: use measure.mesh_match.

## Choice

- Best for: whether an STL prints as it lies
- Not for: shape likeness
- Instead: `measure.mesh_match`
- Costs: cpu on cpu, start 45.0 s, 6 s per call (estimate)
- Limits: Judges whether a mesh can be printed on a filament printer as it lies, from its STL (binary or ASCII, up to 500,000 triangles), with no slic; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 600 s
- Evidence (best_for, row): ops.py OPS['measure.printability'] guidance
- Evidence (costs, estimate): design estimate, not a live call: one numpy pass over the triangles and 400 wall rays
- Evidence (limits, row): ops.py OPS['measure.printability'] params and guidance
- Evidence (instead, row): ops.py OPS['measure.mesh_match'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row measure.printability: writes out/printability.json

## Linked from

- [render-box-3d-print-and-cad-part](../skill/render-box-3d-print-and-cad-part.md) (`skill:render-box-3d-print-and-cad-part`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [STL file format (Library of Congress format description)](https://www.loc.gov/preservation/digital/formats/fdd/fdd000504.shtml) · Reviewed 2026-12-13 · measure.printability reads the triangles of an STL file, which carries no unit, and judges bed fit, closed edges, wall thickness and overhangs from them.
  **Limit** · No slicer runs. Lengths are taken as millimetres, wall thickness is sampled, and the pose is the file's own, so a pass is a first screen and not proof that a print succeeds.
