# mesh.fracture

Render Box operation · `op:mesh.fracture`

Cuts a convex solid into Voronoi pieces before a destruction run: the pre-fracture of game and film effects (exact convex clipping in NumPy, on CPU).

- Source: ops.py (OPS['mesh.fracture'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: mesh.fracture, 网格破碎切块

## Guidance

Cuts a convex solid into Voronoi pieces before a destruction run: the pre-fracture of game and film effects (exact convex clipping in NumPy, on CPU). It decides the pieces, not where a real crack would run. The solid is box [sx, sy, sz] (centred on the origin) or mesh, a convex .obj (a concave one fails by name: split it first); pieces (2 to 300) seeds are drawn inside it with seed, and with impact [x, y, z] a cluster share (0.5) of them round that point, so pieces are small where it is hit. The pieces tile the solid: pieces.json's volume_error_rel says how exactly. Writes out/pieces/piece_NNN.obj (each piece, for Blender or a page), out/fracture.xml (a floor at the solid's lowest point, each piece a free body with an inline convex mesh shrunk by gap (0.002) toward its centroid, density (1000 kg/m^3), and with impactor_radius, impactor_mass, impactor_pos and impactor_vel a sphere thrown at it; keyframe 0 is the start: run it with physics.run or physics.batch and measure it with physics.measure), out/pieces.json (each piece's volume, centroid and vertex count; smallest and largest) and out/report.json. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for pre-cut Voronoi pieces for destruction. Not for where a real crack runs: use fracture.crack.

## Choice

- Best for: pre-cut Voronoi pieces for destruction
- Not for: where a real crack runs
- Instead: `fracture.crack`
- Costs: cpu on cpu, start 45.0 s, 5.0 s per call (estimate)
- Limits: pieces (2 to 300) seeds are drawn inside it with seed, and with impact [x, y, z] a cluster share (0; wall 900 s
- Evidence (best_for, row): ops.py OPS['mesh.fracture'] guidance
- Evidence (costs, estimate): estimate from a Mac run, 14 Dec 2026: a box cut into 20 pieces in well under a second in NumPy; the cut costs about the square of the piece count
- Evidence (limits, row): ops.py OPS['mesh.fracture'] params and guidance
- Evidence (instead, row): ops.py OPS['fracture.crack'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row mesh.fracture: writes out/pieces.json
- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row mesh.fracture: its guidance names Blender
- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row mesh.fracture: its guidance names numpy

## Linked from

- [render-box-game-engines-physics](../skill/render-box-game-engines-physics.md) (`skill:render-box-game-engines-physics`) uses this
- [render-box-interactive-simulation-demo](../skill/render-box-interactive-simulation-demo.md) (`skill:render-box-interactive-simulation-demo`) uses this
- [Fracture and destruction](../system/fracture-and-destruction.md) (`system:fracture-and-destruction`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Muller, Chentanez and Kim, Real Time Dynamic Fracture with Volumetric Approximate Convex Decompositions (ACM SIGGRAPH 2013)](https://doi.org/10.1145/2461912.2461934) · Reviewed 2026-12-14 · mesh.fracture cuts convex Voronoi pieces and clusters seeds at the impact point, the convex-piece practice this paper builds on; run the pieces with physics.run and judge the break by piece count, sizes and travel.
  **Limit** · Voronoi pieces are a look decided before the run; they do not follow stress, so crack paths and fragment-size laws of a real material are not predicted.
- [Aurenhammer, Voronoi diagrams: a survey of a fundamental geometric data structure (ACM Computing Surveys 1991)](https://doi.org/10.1145/116873.116880) · Reviewed 2026-12-14 · Each mesh.fracture piece is the solid clipped by the bisector half-spaces to nearer seeds, a Voronoi cell, so the pieces tile the solid; check volume_error_rel in pieces.json.
  **Limit** · The cut is exact only for a convex solid; a concave mesh must be split into convex parts first.
