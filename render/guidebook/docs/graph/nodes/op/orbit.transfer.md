# orbit.transfer

Render Box operation · `op:orbit.transfer`

Plans a two-burn transfer between two bodies of an orbit.run file: a parking orbit to a target orbit, a chase to a station, an Earth-Mars window (Lambert's problem by universal variables, two-body Kepler motion about center, the most...

- Source: ops.py (OPS['orbit.transfer'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: orbit.transfer, 兰伯特轨道转移求解

## Guidance

Plans a two-burn transfer between two bodies of an orbit.run file: a parking orbit to a target orbit, a chase to a station, an Earth-Mars window (Lambert's problem by universal variables, two-body Kepler motion about center, the most massive body unless named; NumPy on CPU). orbit is the render.orbit.v1 .json, body the one that burns, target the one it meets, depart its departure time (0), tof the flight time, or tof_values up to 64 flight times to scan (a cut of a porkchop plot, the cheapest kept). rendezvous adds the arrival burn that matches the target's velocity; retrograde takes the long way round. Writes out/orbit.json (the input with the burns appended, for orbit.run to check the plan in the full system), out/transfer.json (dv1, dv2, dv_total_mps, the transfer's a_m and e, miss_two_body_m, the scan) and out/report.json. Positions 0 or 180 degrees apart fail by name: shift depart or tof. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for two-burn transfers between bodies. Not for stepping the system: use orbit.run.

## Choice

- Best for: two-burn transfers between bodies
- Not for: stepping the system
- Instead: `orbit.run`
- Costs: cpu on cpu, start 45.0 s, 2.0 s per call (estimate)
- Limits: json, body the one that burns, target the one it meets, depart its departure time (0), tof the flight time, or tof_values up to 64 flight ti; wall 600 s
- Evidence (best_for, row): ops.py OPS['orbit.transfer'] guidance
- Evidence (costs, estimate): estimate: one Lambert solve per flight time by bisection, milliseconds each
- Evidence (limits, row): ops.py OPS['orbit.transfer'] params and guidance
- Evidence (instead, row): ops.py OPS['orbit.run'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row orbit.transfer: writes out/orbit.json
- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row orbit.transfer: its guidance names numpy

## Linked from

- [render-box-game-engines-physics](../skill/render-box-game-engines-physics.md) (`skill:render-box-game-engines-physics`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Izzo, Revisiting Lambert's problem (2015)](https://doi.org/10.1007/s10569-014-9587-y) · Reviewed 2026-12-14 · Sets out Lambert's problem and its solvers; orbit.transfer uses the classical universal-variable form with a bracketed bisection, slower than Izzo's method but simple and robust for one revolution.
  **Limit** · Single revolution only, two-body motion about one centre; third bodies and perturbations show up only when orbit.run replays the plan, so read miss distance there.
- [Battin, An Introduction to the Mathematics and Methods of Astrodynamics (1999)](https://doi.org/10.2514/4.861543) · Reviewed 2026-12-14 · The universal-variable Kepler propagation and Stumpff functions orbit.transfer uses to carry each body to its departure and arrival times.
  **Limit** · Impulsive burns: a long low-thrust burn is not a two-impulse transfer.
