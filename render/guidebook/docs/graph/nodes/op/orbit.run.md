# orbit.run

Render Box operation · `op:orbit.run`

Steps a many-body gravity system: planets and moons, a spacecraft and its burns, a binary, a star cluster or a toy solar system (direct pairwise forces, kick-drift-kick leapfrog, NumPy, on CPU).

- Source: ops.py (OPS['orbit.run'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: orbit.run, 卫星轨道传播

## Guidance

Steps a many-body gravity system: planets and moons, a spacecraft and its burns, a binary, a star cluster or a toy solar system (direct pairwise forces, kick-drift-kick leapfrog, NumPy, on CPU). orbit is a render.orbit.v1 .json: {"schema": "render.orbit.v1", "G" (6.674e-11, SI; 1 for dimensionless units), "softening" (a Plummer length, 0), "bodies": [{"id", "mass" kg (0: a test particle), "pos", "vel", "radius"}], "burns": [{"body", "t" s, "dv" m/s}]}, at most 2,000 bodies and 1,000 burns; a burn is impulsive, added at the first step at or after its time. dt and steps (up to 1,000,000) run it, stride samples (default steps/200). Rows (count up to 64) differ by seed only with jitter above 0: each velocity scaled by 1 + jitter x N(0, 1), row 0 the file's own; at most 4e9 pair steps a call. Measures a row: energy_drift_rel and momentum_drift_rel (the integrator's check: halve dt when they grow), min_separation_m and closest_pair, collisions (pairs closer than their radii; bodies are not merged), escaped (unbound at the end), periods_s (each body about the heaviest, from its osculating elements) and diverged. export_row writes out/cache/tracks.json (render.tracks.v1, positions scaled by export_scale) for previs and matte to place each body along its track. Writes out/rows.npz (positions and velocities [row, sample, body, xyz]), out/measures.json and out/report.json. Repeats to the bit. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for many-body gravity systems. Not for planning a transfer: use orbit.transfer.

## Choice

- Best for: many-body gravity systems
- Not for: planning a transfer
- Instead: `orbit.transfer`
- Costs: cpu on cpu, start 45.0 s, 10.0 s per call (estimate)
- Limits: [{"body", "t" s, "dv" m/s}]}, at most 2,000 bodies and 1,000 burns; dt and steps (up to 1,000,000) run it, stride samples (default steps/200); Rows (count up to 64) differ by seed only with jitter above 0; wall 1800 s
- Evidence (best_for, row): ops.py OPS['orbit.run'] guidance
- Evidence (costs, estimate): estimate from a Mac run, 14 Dec 2026: one satellite orbit of 2,000 leapfrog steps in well under a second in NumPy; a step costs about the square of the body cou
- Evidence (limits, row): ops.py OPS['orbit.run'] params and guidance
- Evidence (instead, row): ops.py OPS['orbit.transfer'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row orbit.run: writes out/measures.json
- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row orbit.run: its guidance names numpy

## Linked from

- [render-box-demonstration-generation](../skill/render-box-demonstration-generation.md) (`skill:render-box-demonstration-generation`) uses this
- [render-box-game-engines-physics](../skill/render-box-game-engines-physics.md) (`skill:render-box-game-engines-physics`) uses this
- [render-box-physics-experiment-explainer](../skill/render-box-physics-experiment-explainer.md) (`skill:render-box-physics-experiment-explainer`) uses this
- [render-box-reinforcement-learning-policy](../skill/render-box-reinforcement-learning-policy.md) (`skill:render-box-reinforcement-learning-policy`) uses this
- [Orbits and many-body gravity](../system/orbits-and-many-body-gravity.md) (`system:orbits-and-many-body-gravity`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Hairer, Lubich and Wanner, Geometric numerical integration illustrated by the Stormer-Verlet method (Acta Numerica 2003)](https://doi.org/10.1017/S0962492902000144) · Reviewed 2026-12-14 · orbit.run steps kick-drift-kick leapfrog, the Stormer-Verlet method; report energy_drift_rel and momentum_drift_rel and halve dt until they stop changing before trusting a period or a separation.
  **Limit** · Bounded energy error is a property of the method at a fixed step, not proof of accuracy: a close encounter still needs a smaller dt or softening, and a long-term ephemeris needs perturbations this direct-sum model omits.
- [Aarseth, Gravitational N-Body Simulations: Tools and Algorithms (Cambridge University Press 2003)](https://doi.org/10.1017/CBO9780511535246) · Reviewed 2026-12-14 · For a cluster or many-moon study in orbit.run, state G, softening, dt and the body count, and compare escapers and the energy error with the book's direct-summation practice.
  **Limit** · Direct summation costs the square of the body count and has no regularisation of close binaries; collisions are reported, not merged.
