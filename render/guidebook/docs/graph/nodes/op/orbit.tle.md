# orbit.tle

Render Box operation · `op:orbit.tle`

Seeds orbit.run from real satellites: reads two-line element sets (a .txt of TLEs as CelesTrak or Space-Track serve them, a name line before each pair optional) with SGP4 (python-sgp4, on CPU) at the latest epoch in the file plus offset_s.

- Source: ops.py (OPS['orbit.tle'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: orbit.tle, 两行轨道根数读取

## Guidance

Seeds orbit.run from real satellites: reads two-line element sets (a .txt of TLEs as CelesTrak or Space-Track serve them, a name line before each pair optional) with SGP4 (python-sgp4, on CPU) at the latest epoch in the file plus offset_s. Writes out/orbit.json (render.orbit.v1: Earth at the origin, each satellite's position and velocity in metres in the TEME frame, mass (500 kg) each) for orbit.run, orbit.transfer or a digital twin of a constellation, out/states.json (each satellite's elements age in days and SGP4 error code; a rejected one is named) and out/report.json. orbit.run then models Earth as a point mass: trust it for hours, not weeks (no drag, J2 or Moon). State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for seeding orbits from real satellite TLEs. Not for invented bodies: use orbit.run.

## Choice

- Best for: seeding orbits from real satellite TLEs
- Not for: invented bodies
- Instead: `orbit.run`
- Costs: cpu on cpu, start 45.0 s, 2.0 s per call (estimate)
- Limits: wall 600 s
- Evidence (best_for, row): ops.py OPS['orbit.tle'] guidance
- Evidence (costs, estimate): estimate: SGP4 is microseconds a satellite; a 2,000-satellite file in well under a second
- Evidence (limits, row): ops.py OPS['orbit.tle'] params and guidance
- Evidence (instead, row): ops.py OPS['orbit.run'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row orbit.tle: writes out/orbit.json
- uses [sgp4](../tool/sgp4.md) (`tool:sgp4`): ops.py row orbit.tle: its guidance names sgp4

## Linked from

- [render-box-game-engines-physics](../skill/render-box-game-engines-physics.md) (`skill:render-box-game-engines-physics`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Vallado, Crawford, Hujsak and Kelso, Revisiting Spacetrack Report #3 (2006)](https://doi.org/10.2514/6.2006-6753) · Reviewed 2026-12-14 · The SGP4 reference implementation python-sgp4 wraps; orbit.tle reads TLEs with it into TEME positions and velocities.
  **Limit** · TLE accuracy is about a kilometre at epoch and degrades by kilometres a day; orbit.run then drops drag and J2, so a seeded run is for hours.
