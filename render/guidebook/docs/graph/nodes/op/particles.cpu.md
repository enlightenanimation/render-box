# particles.cpu

Render Box operation · `op:particles.cpu`

Simulates liquid or granular material in 2D on the CPU, with containers, moving gates, inflow, drains and floating bodies, and judges it.

- Source: ops.py (OPS['particles.cpu'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: fluid simulation, granular simulation, particles.cpu, sand, 液体模拟, 颗粒模拟
- 'fluid simulation' also names, in rank order: `system:liquids`, `op:particles.batch`
- 'sand' also names, in rank order: `skill:render-box-simulation-study`

## Guidance

Simulates liquid or granular material in 2D on the CPU, with containers, moving gates, inflow, drains and floating bodies, and judges it. material water or honey is a position-based fluid (one density constraint a particle, XSPH viscosity); sand or powder is position-based granular contact with static and kinetic Coulomb friction (powder adds cohesion). scene is a render.media_scene.v1 .json: {"box": [x0, y0, x1, y1] (the walls), "blocks": [[x0, y0, x1, y1]] filled at the spacing, "circles": [[x, y, r]] and "boxes": [[x0, y0, x1, y1]] (fixed obstacles and containers), "gates": [{"box": [...], "path": [[t, dx, dy], ...]}] (a valve, a piston or a sweeping wall moved on a schedule), "inflow": [{"box": [...], "rate": particles/s, "velocity": [vx, vy], "start", "stop"}], "drains": [[x0, y0, x1, y1]] (particles there leave and count as outflow), "bodies": [{"radius", "center": [x, y], "density": kg/m²}] (discs pushed by the particles and pushing back, without rotation)}, metres, y up, at most 20,000 particles. spacing (0.02 m), dt (0.002 s), iterations (4), viscosity, friction, cohesion and gravity_y override the material. Measures a row: particles_final, inflow, outflow, lost, mass_balanced (start plus inflow less outflow equals the count), penetration_max_m, speed_max, kinetic_j, front_x, top_y, bodies, density_error_mean (fluids) and repose_angle_deg (granular: the pile flank fitted between 20 % and 80 % of its height); verdict pass needs finite, mass balanced, nothing outside the box, obstacles held to half a spacing and, for a fluid, density error at most density_tolerance (0.05). Rows by seed or one varied parameter; fit one parameter within bounds to a render.media_target.v1 .json (for example a measured angle of repose). Writes out/rows.npz (positions and alive a sample, bodies), out/measures.json and out/report.json. Repeats to the bit. 2D only: say so; for a 3D splash on a GPU use particles.batch. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for 2D liquid or granular scenes judged on CPU. Not for many copies on a GPU: use particles.batch.

## Choice

- Best for: 2D liquid or granular scenes judged on CPU
- Not for: many copies on a GPU
- Instead: `particles.batch`
- Costs: cpu on cpu, start 45.0 s, 10.0 s per call (estimate)
- Limits: kg/m²}] (discs pushed by the particles and pushing back, without rotation)}, metres, y up, at most 20,000 particles; verdict pass needs finite, mass balanced, nothing outside the box, obstacles held to half a spacing and, for a fluid, density error at most ; wall 1800 s
- Evidence (best_for, row): ops.py OPS['particles.cpu'] guidance
- Evidence (costs, estimate): estimate from a Mac run, 14 Dec 2026: a 459-particle water column for 300 steps in 2.2 s; 351 sand particles for 500 steps in 1.4 s; a step costs about the part
- Evidence (limits, row): ops.py OPS['particles.cpu'] params and guidance
- Evidence (instead, row): ops.py OPS['particles.batch'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row particles.cpu: writes out/measures.json
- uses [boxes](../tool/boxes.md) (`tool:boxes`): ops.py row particles.cpu: its guidance names boxes

## Linked from

- [render-box-interactive-simulation-demo](../skill/render-box-interactive-simulation-demo.md) (`skill:render-box-interactive-simulation-demo`) uses this
- [render-box-single-simulation-study](../skill/render-box-single-simulation-study.md) (`skill:render-box-single-simulation-study`) uses this
- [render-studio](../skill/render-studio.md) (`skill:render-studio`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this
- [render-studio-lighting](../skill/render-studio-lighting.md) (`skill:render-studio-lighting`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Position Based Fluids](https://doi.org/10.1145/2461912.2461984) · Reviewed 2026-12-14 · particles.cpu's water and honey enforce one density constraint a particle with a relaxed Lagrange multiplier and add XSPH viscosity.
  **Limit** · Clamping the density constraint to compression and two-dimensional kernels make it a demonstration and teaching solver, not an engineering CFD result.
- [Unified Particle Physics for Real-Time Applications](https://doi.org/10.1145/2601097.2601152) · Reviewed 2026-12-14 · particles.cpu's sand and powder resolve contacts as position constraints with static and kinetic Coulomb friction and optional cohesion, as this paper's granular model does.
  **Limit** · Static and kinetic friction act on positions, without rolling resistance, so angles of repose depend on spacing and iterations; calibrate with a fit before quoting a number.
