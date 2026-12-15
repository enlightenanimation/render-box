# measure.clearance

Render Box operation · `op:measure.clearance`

Checks the distances a cell must keep over a recorded motion: an arm and a fence, a gripper and a fixture, a robot and the operator's zone (MuJoCo mj_geomDistance on CPU).

- Source: ops.py (OPS['measure.clearance'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: measure.clearance, 最小间距安全区检测

## Guidance

Checks the distances a cell must keep over a recorded motion: an arm and a fence, a gripper and a fixture, a robot and the operator's zone (MuJoCo mj_geomDistance on CPU). model is the .xml, trace the physics.run rows.npz (row picks one row, 0), clearance a .json {"pairs": [{"a", "b" body names, "min_m"}], "zones": [{"name", "box": [x0, y0, z0, x1, y1, z1], "bodies": [...]}]}. Measures per pair the least signed distance between their geoms, when, and the share of samples below min_m; per zone the share of samples a named body is inside and the first time. clear, the blocker, is true when no pair goes below min_m and no zone is entered. Writes out/clearance.json (the distance series), out/metrics.json, out/report.json. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for distances a cell keeps over a motion. Not for a mechanism's motors: use measure.mechanism.

## Choice

- Best for: distances a cell keeps over a motion
- Not for: a mechanism's motors
- Instead: `measure.mechanism`
- Costs: cpu on cpu, start 45.0 s, 5.0 s per call (estimate)
- Limits: wall 900 s
- Evidence (best_for, row): ops.py OPS['measure.clearance'] guidance
- Evidence (costs, estimate): estimate: a geom-pair distance per pair per sample; a thousand samples of a few pairs in about a second
- Evidence (limits, row): ops.py OPS['measure.clearance'] params and guidance
- Evidence (instead, row): ops.py OPS['measure.mechanism'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row measure.clearance: writes out/clearance.json
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): ops.py row measure.clearance: its guidance names mujoco

## Linked from

- [render-box-exploded-view-assembly-film](../skill/render-box-exploded-view-assembly-film.md) (`skill:render-box-exploded-view-assembly-film`) uses this
- [render-box-game-engines-physics](../skill/render-box-game-engines-physics.md) (`skill:render-box-game-engines-physics`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Gilbert, Johnson and Keerthi, A fast procedure for computing the distance between complex objects in three-dimensional space (1988)](https://doi.org/10.1109/56.2083) · Reviewed 2026-12-14 · MuJoCo's mj_geomDistance, which measure.clearance calls per geom pair, is a GJK-family distance query between convex shapes.
  **Limit** · Meshes are measured by their convex hulls, so a concave part reads closer than it is; split it into convex pieces (mesh.collision_set) for a tight number.
- [MuJoCo documentation, API reference: mj_geomDistance](https://mujoco.readthedocs.io/en/stable/APIreference/APIfunctions.html#mj-geomdistance) · Reviewed 2026-12-14 · The signed distance and search limit measure.clearance reports.
  **Limit** · Distances beyond the search limit read as the limit; a pair far apart reports min_m plus one metre.
