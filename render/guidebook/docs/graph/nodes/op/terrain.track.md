# terrain.track

Render Box operation · `op:terrain.track`

Tracks and wheels on soft ground.

- Source: ops.py (OPS['terrain.track'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: Bekker, deformable terrain, terrain.track, terramechanics, tracked vehicle, 履带地面力学
- 'tracked vehicle' also names, in rank order: `system:wheeled-and-tracked-robot`

## Guidance

Tracks and wheels on soft ground. kind track (tracks, length_m of ground contact) or wheel (wheels, diameter_m), width_m, mass_kg, slope_deg; soil dry_sand (default), sandy_loam, clay or snow (Bekker constants after Wong's table), each overridden by n, kc, kphi (kN/m^(n+1), kN/m^(n+2)), c_kpa, phi_deg and k_m (shear deformation modulus). Pressure-sinkage gives sinkage and compaction resistance; Janosi-Hanamoto shear summed along the contact over samples (400) gives thrust at each slip in slips, and drawbar pull is thrust less compaction and grade resistance. path [x0, y0, x1, y1] lays the ruts of one pass (two tracks gauge_m apart, three widths by default) into out/hfield.bin, out/hfield.png and out/hfield.xml at cell_m (0.05), for physics.compose or points.grid's scenes. Measures: contact_pressure_kpa, sinkage_m, compaction_resistance_n, grade_resistance_n, thrust_n and drawbar_pull_n a slip, peak_pull_n, peak_pull_slip, pull_coefficient, mobile and closed_form_error; verdict pass needs finite, the summed thrust within tolerance (0.01) of the closed form and sinkage under clearance_m (0.3). Steady state on uniform pressure: no grousers, no multipass hardening, no bulldozing. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for tracks and wheels on soft soil. Not for road vehicles: use vehicle.run.

## Choice

- Best for: tracks and wheels on soft soil
- Not for: road vehicles
- Instead: `vehicle.run`
- Costs: cpu on cpu, start 45.0 s, 0.5 s per call (estimate)
- Limits: wall 300 s
- Evidence (best_for, row): ops.py OPS['terrain.track'] guidance
- Evidence (costs, estimate): design estimate: closed forms and one sum along the contact a slip
- Evidence (limits, row): ops.py OPS['terrain.track'] params and guidance
- Evidence (instead, row): ops.py OPS['vehicle.run'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row terrain.track: writes out/measures.json

## Linked from

- [render-box-map-story-and-terrain-flythrough](../skill/render-box-map-story-and-terrain-flythrough.md) (`skill:render-box-map-story-and-terrain-flythrough`) uses this
- [render-box-single-simulation-study](../skill/render-box-single-simulation-study.md) (`skill:render-box-single-simulation-study`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Theory of Ground Vehicles (J. Y. Wong), 4th edition](https://www.wiley.com/en-us/9780470170380) · Reviewed 2026-12-14 · terrain.track uses the book's Bekker pressure-sinkage relation, compaction resistance and Janosi-Hanamoto shear for tracks and rigid wheels, and its table of soil constants for its four named soils.
  **Limit** · Steady state on uniform pressure; the soil table values are approximate and site soils vary widely, so measured bevameter constants should replace them.
