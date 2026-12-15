# mjcf.conveyor

Render Box operation · `op:mjcf.conveyor`

Writes a powered roller conveyor as MuJoCo XML for a factory cell, pick-and-place or warehouse scene: side rails and length / pitch rollers, each on a hinge held at speed / radius by a velocity actuator, so cartons ride at speed (m/s,...

- Source: ops.py (OPS['mjcf.conveyor'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: mjcf.conveyor, 传送带场景组件

## Guidance

Writes a powered roller conveyor as MuJoCo XML for a factory cell, pick-and-place or warehouse scene: side rails and length / pitch rollers, each on a hinge held at speed / radius by a velocity actuator, so cartons ride at speed (m/s, 0.3; negative runs backwards) from the first step with no keyframe. length (m), width (0.5), roller_d (0.05), pitch, height of the top (0.8), pos and yaw (degrees) place it; name (belt) prefixes every element so several belts share a scene. Writes out/conveyor.xml to include in physics.compose or a model, out/conveyor.json (rollers, surface speed, top height, start, end, direction) and out/report.json. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for a powered roller conveyor as MJCF. Not for whole task scenes: use physics.compose.

## Choice

- Best for: a powered roller conveyor as MJCF
- Not for: whole task scenes
- Instead: `physics.compose`
- Costs: cpu on cpu, start 45.0 s, 1.0 s per call (estimate)
- Limits: wall 300 s
- Evidence (best_for, row): ops.py OPS['mjcf.conveyor'] guidance
- Evidence (costs, estimate): estimate: writes one MJCF file, milliseconds
- Evidence (limits, row): ops.py OPS['mjcf.conveyor'] params and guidance
- Evidence (instead, row): ops.py OPS['physics.compose'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row mjcf.conveyor: writes out/conveyor.json
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): ops.py row mjcf.conveyor: its guidance names mujoco

## Linked from

- [render-box-game-engines-physics](../skill/render-box-game-engines-physics.md) (`skill:render-box-game-engines-physics`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [MuJoCo documentation, XML reference: velocity actuator](https://mujoco.readthedocs.io/en/stable/XMLreference.html#actuator-velocity) · Reviewed 2026-12-14 · Each roller is a hinge driven by a velocity servo, the MuJoCo element the reference describes; the control range pins it at speed / radius.
  **Limit** · Cartons ride on roller contact, so a carton shorter than two pitches tips between rollers; choose pitch below a third of the shortest carton.
