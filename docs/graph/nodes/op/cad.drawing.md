# cad.drawing

Render Box operation · `op:cad.drawing`

A dimensioned three-view drawing of a part, projected from its STL (binary or ASCII, up to 500,000 triangles) with no CAD kernel.

- Source: ops.py (OPS['cad.drawing'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: cad.drawing, 零件三视图

## Guidance

A dimensioned three-view drawing of a part, projected from its STL (binary or ASCII, up to 500,000 triangles) with no CAD kernel. STL carries no unit: every length is read as millimetres, in the pose the file holds, Z up. out/drawing.svg is one landscape sheet (a4, the default, or a3) in third-angle projection: the front view (X right, Z up), the top view above it and the right-side view beside it, all at one standard scale (10:1 down to 1:100, the largest that fits), each with its two overall dimensions in mm on dimension lines. The lines are the mesh's open edges and the edges whose faces turn by more than crease_deg (default 20), so a curved face shows its outline only where the mesh creases; hidden edges are not separated: every one is drawn solid. out/drawing.json gives the scale, the size, each view's extents and line count. The dimension texts are read back from the written sheet against the mesh before the call ends, and a part that fits no scale fails by name. It dimensions the overall extents only: add hole and feature dimensions on a page over the SVG. Give it cad.build's out/model.stl; turn the SVG into a PDF with svg.render or web.pdf. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for dimensioned three-view drawings from an STL. Not for modelling the part: use cad.build.

## Choice

- Best for: dimensioned three-view drawings from an STL
- Not for: modelling the part
- Instead: `cad.build`
- Costs: cpu on cpu, start 45.0 s, 4 s per call (estimate)
- Limits: A dimensioned three-view drawing of a part, projected from its STL (binary or ASCII, up to 500,000 triangles) with no CAD kernel; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 600 s
- Evidence (best_for, row): ops.py OPS['cad.drawing'] guidance
- Evidence (costs, estimate): design estimate, not a live call: one numpy pass over the triangles' edges
- Evidence (limits, row): ops.py OPS['cad.drawing'] params and guidance
- Evidence (instead, row): ops.py OPS['cad.build'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row cad.drawing: writes out/drawing.json
- uses [SVG](../format/svg.md) (`format:svg`): ops.py row cad.drawing: writes out/drawing.svg

## Linked from

- [render-box-3d-print-and-cad-part](../skill/render-box-3d-print-and-cad-part.md) (`skill:render-box-3d-print-and-cad-part`) uses this
- [render-box-exploded-view-assembly-film](../skill/render-box-exploded-view-assembly-film.md) (`skill:render-box-exploded-view-assembly-film`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [STL file format (Library of Congress format description)](https://www.loc.gov/preservation/digital/formats/fdd/fdd000504.shtml) · Reviewed 2026-12-14 · cad.drawing reads the triangles of an STL file, which carries no unit, and projects their sharp and open edges into three views with the part's extents as dimensions.
  **Limit** · Only the overall extents are dimensioned and hidden edges are not separated from visible ones, so the sheet is a first drawing and not a toleranced manufacturing drawing.
