# cloth.sim

Render Box operation · `op:cloth.sim`

Simulates a cloth sheet or a rope with its own solver and judges it: extended position-based dynamics (XPBD) on particles joined by stretch, shear and bend constraints, NumPy on one CPU thread.

- Source: ops.py (OPS['cloth.sim'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: cloth simulation, cloth.sim, rope simulation, 布料模拟, 绳索模拟
- 'cloth simulation' also names, in rank order: `skill:render-box-simulation-study`, `system:cloth-rope-and-thin-shells`, `method:script-a-contact-simulation-with-the-ppf-python-frontend`, `method:simulate-cloth-and-rods-headless-with-pypbd`

## Guidance

Simulates a cloth sheet or a rope with its own solver and judges it: extended position-based dynamics (XPBD) on particles joined by stretch, shear and bend constraints, NumPy on one CPU thread. scene is a render.media_scene.v1 .json: {"cloth": {"shape": "sheet" or "rope", "size": [w, h] m, "resolution": [nx, ny] (sheet, at most 16,384 points), "segments" and "length" (rope), "origin": [x, y, z], "orient": "vertical" or "horizontal", "pins": none, top, corners or four_corners (sheet), none, start or ends (rope)}, "anchors": [{"point": index or [column, row], "path": [[t, x, y, z], ...]}] (scripted grips that drag, fold or swing it), "floor": z, "spheres": [[x, y, z, r]], "boxes": [[x0, y0, z0, x1, y1, z1]], "capsules": [{"a": [x, y, z], "b": [x, y, z], "r": m, "path": [[t, dx, dy, dz], ...]}] (a moving body drawn as capsules: limbs, torso, neck, each carried by its path's offset, so the cloth drapes on and is dragged by a body in motion), "friction"}, metres, z up. preset (silk, cotton, denim, leather, rubber, rope) sets density and compliances; stretch_compliance, bend_compliance, damping, density and friction override it. wind (m/s) pushes each triangle by its facing area; self_collision (default true for a sheet) keeps points thickness apart (default half the spacing). dt (1/60 s), substeps (8) and iterations (4) run it. Measures a row: strain_max (after the first tenth), strain_final_p95, penetration_max_m, self_hits, speed_final, settled, sag_m, kinetic_j; verdict pass needs finite, strain_max at most stretch_limit (0.1), penetration at most the thickness, no self hits, and settled when require_settled. Rows: count by seed, or vary one parameter over values; fit one parameter within bounds to a render.media_target.v1 .json ({"measures": {"sag_m": 0.4}}) writes out/fit.json. export_row writes out/cache/cloth.obj (the last sample) and out/cache/tracks.json (render.tracks.v1, one track a point) for Blender or previs. Writes out/rows.npz, out/measures.json and out/report.json. Repeats to the bit. Not a garment pattern tool: no seams or stitching. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for XPBD sheets and ropes simulated and judged. Not for cloth baked into a Blender scene: use cloth.drape.

## Choice

- Best for: XPBD sheets and ropes simulated and judged
- Not for: cloth baked into a Blender scene
- Instead: `cloth.drape`
- Costs: cpu on cpu, start 45.0 s, 10.0 s per call (estimate)
- Limits: [nx, ny] (sheet, at most 16,384 points), "segments" and "length" (rope), "origin"; verdict pass needs finite, strain_max at most stretch_limit (0; 1), penetration at most the thickness, no self hits, and settled when require_settled; wall 1800 s
- Evidence (best_for, row): ops.py OPS['cloth.sim'] guidance
- Evidence (costs, estimate): estimate from a Mac run, 14 Dec 2026: a 30-segment rope for 240 steps in 0.2 s; a 20 x 20 sheet over a sphere for 120 steps at 8 substeps and 4 passes in about 
- Evidence (limits, row): ops.py OPS['cloth.sim'] params and guidance
- Evidence (instead, row): ops.py OPS['cloth.drape'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row cloth.sim: writes out/measures.json
- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row cloth.sim: its guidance names Blender
- uses [boxes](../tool/boxes.md) (`tool:boxes`): ops.py row cloth.sim: its guidance names boxes
- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row cloth.sim: its guidance names numpy

## Linked from

- [render-box-interactive-simulation-demo](../skill/render-box-interactive-simulation-demo.md) (`skill:render-box-interactive-simulation-demo`) uses this
- [render-box-single-simulation-study](../skill/render-box-single-simulation-study.md) (`skill:render-box-single-simulation-study`) uses this
- [render-studio](../skill/render-studio.md) (`skill:render-studio`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this
- [render-studio-lighting](../skill/render-studio-lighting.md) (`skill:render-studio-lighting`) uses this
- [Cloth, rope and thin shells](../system/cloth-rope-and-thin-shells.md) (`system:cloth-rope-and-thin-shells`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [XPBD: Position-Based Simulation of Compliant Constrained Dynamics](https://doi.org/10.1145/2994258.2994272) · Reviewed 2026-12-14 · cloth.sim solves stretch, shear and bend as compliant distance constraints with XPBD's Lagrange multiplier update, so stiffness does not depend on the step or iteration count as in plain PBD.
  **Limit** · Jacobi passes converge more slowly than serial Gauss-Seidel, so stiff cloth stretches more at few iterations; report strain_max with the iteration count.
- [Position Based Dynamics](https://doi.org/10.1016/j.jvcir.2007.01.005) · Reviewed 2026-12-14 · cloth.sim's pins, collision projection and velocity update follow the position-based dynamics loop.
  **Limit** · Position-level collision and friction are approximations; contact forces are not reported.
