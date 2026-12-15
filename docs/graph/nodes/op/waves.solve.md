# waves.solve

Render Box operation · `op:waves.solve`

Solves the 2D scalar wave equation on a grid (second-order finite differences, leapfrog in time) for ripples, sound in a room, or light through slits and lenses, and checks it.

- Source: ops.py (OPS['waves.solve'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: double slit, interference, wave simulation, waves.solve, 双缝干涉, 波动模拟
- 'wave simulation' also names, in rank order: `skill:render-box-simulation-study`

## Guidance

Solves the 2D scalar wave equation on a grid (second-order finite differences, leapfrog in time) for ripples, sound in a room, or light through slits and lenses, and checks it. scene is a render.media_scene.v1 .json: {"grid": {"size": [w, h] m, "dx": cell m} (at most 1,000,000 cells), "media": [{"box" or "circle", "n": index}] (the speed is c / n: a lens, a slab, shallow water), "walls": [{"box": [x0, y0, x1, y1]} or {"circle": [x, y, r]}] (reflecting: slits, barriers), "sources": [{"point": [x, y] or "line": [x0, y0, x1, y1], "frequency", "amplitude", "phase", "start", "stop"}], "sponge": edge width m that absorbs, "screen": {"x": m} or {"y": m} (intensity averaged over the second half), "probes": [[x, y]] (arrival times), "check": {"kind": "double_slit", "d", "L", "tolerance"}}. c (1) is the base speed, frequency overrides every source, cfl (0.5, at most 0.7071) sets the step. Measures: dt, cfl, peak_u, fringe_spacing_m and peaks_m on the screen, arrival_s a probe, and with the check predicted_spacing_m (wavelength x L / d) and fringe_error; verdict pass needs finite, stable (peak under 50 times the source amplitude) and the check within tolerance (0.15). Rows over c or frequency; fit c or frequency within bounds to a render.media_target.v1 .json (an arrival time, a fringe spacing). Writes out/field.png (the last field, blue below and red above zero, walls black), out/frames/f0000.png on (frames, up to 300, evenly spaced, for media.concat or ffmpeg.run), out/rows.npz (the field every stride samples, the screen intensity), out/measures.json and out/report.json. Repeats to the bit. Scalar waves only: no polarisation, no nonlinear water waves. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for 2D wave equation: ripples, room sound, optics. Not for incompressible flow: use flow.lbm.

## Choice

- Best for: 2D wave equation: ripples, room sound, optics
- Not for: incompressible flow
- Instead: `flow.lbm`
- Costs: cpu on cpu, start 45.0 s, 5.0 s per call (estimate)
- Limits: cell m} (at most 1,000,000 cells), "media"; 5, at most 0; png on (frames, up to 300, evenly spaced, for media; wall 1800 s
- Evidence (best_for, row): ops.py OPS['waves.solve'] guidance
- Evidence (costs, estimate): estimate from a Mac run, 14 Dec 2026: a 200 x 200 double slit for 900 steps in 0.2 s; a step costs about the cell count
- Evidence (limits, row): ops.py OPS['waves.solve'] params and guidance
- Evidence (instead, row): ops.py OPS['flow.lbm'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row waves.solve: writes out/measures.json
- uses [PNG](../format/png.md) (`format:png`): ops.py row waves.solve: writes out/field.png

## Linked from

- [render-box-physics-experiment-explainer](../skill/render-box-physics-experiment-explainer.md) (`skill:render-box-physics-experiment-explainer`) uses this
- [render-box-single-simulation-study](../skill/render-box-single-simulation-study.md) (`skill:render-box-single-simulation-study`) uses this
- [Waves, optics and fields](../system/waves-optics-and-fields.md) (`system:waves-optics-and-fields`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Numerical solution of initial boundary value problems involving Maxwell's equations in isotropic media](https://doi.org/10.1109/TAP.1966.1138693) · Reviewed 2026-12-14 · waves.solve steps the scalar wave equation with centred differences in space and leapfrog in time under the same CFL limit as Yee's scheme.
  **Limit** · A second-order grid disperses waves shorter than about ten cells; keep at least ten cells a wavelength. The sponge reflects a little at grazing angles.
