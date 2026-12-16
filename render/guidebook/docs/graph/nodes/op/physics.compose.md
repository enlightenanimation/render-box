# physics.compose

Render Box operation · `op:physics.compose`

Composes a robot task scene as MuJoCo MJCF from a fixture library and samples its resets.

- Source: ops.py (OPS['physics.compose'])
- Status: offered
- State: world_source
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: physics.compose, 物理场景组合布置

## Guidance

Composes a robot task scene as MuJoCo MJCF from a fixture library and samples its resets. scene is a JSON file: fixtures, each with kind, name, pos [x, y] in metres, yaw in degrees and optional size overrides; objects, each with name, shape (box, cylinder or sphere), size (MuJoCo half-sizes), mass, count and on (a fixture, a fixture.surface such as shelf.level2, or floor); cameras, each with name, pos and look_at; an optional robot {file} to include; an optional floor [half x, half y]. The library: table, shelf (levels), bin, conveyor (a belt on a slide joint with a velocity actuator), pallet_rack, pallet, guard (a fence panel), and articulated furniture: cabinet (hinged door), drawer_unit (sliding drawers), door (a leaf on a hinge in a frame) and lidded_box (hinged lid), each with its handles and joint limits. Fixtures that overlap on the floor refuse the call. resets (default 20) poses are drawn with seed so no two objects on a surface overlap within clearance (default 0.01 m). Writes out/scene.xml (the first reset as body poses, the first 100 resets as keyframes unless a robot is included), out/resets.json and out/scene.json: every fixture's support surfaces, every joint with its range, the share of valid resets and the library. Settle it with physics.run (kinetic energy, penetration) and prove the success test with physics.control; physics.batch runs the resets. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world source. Save only editable source selected for reuse. Merge text by unit or line. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for robot task scenes from a fixture library. Not for single conveyors: use mjcf.conveyor.

## Choice

- Best for: robot task scenes from a fixture library
- Not for: single conveyors
- Instead: `mjcf.conveyor`
- Costs: cpu on cpu, start 45.0 s, 1 s per call (estimate)
- Limits: Fixtures that overlap on the floor refuse the call; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 300 s
- Evidence (best_for, row): ops.py OPS['physics.compose'] guidance
- Evidence (costs, estimate): design estimate, not a live call: plain Python placement and an XML write
- Evidence (limits, row): ops.py OPS['physics.compose'] params and guidance
- Evidence (instead, row): ops.py OPS['mjcf.conveyor'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row physics.compose: writes out/resets.json
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): ops.py row physics.compose: its guidance names mujoco

## Linked from

- [render-box-scene-and-task-environment](../skill/render-box-scene-and-task-environment.md) (`skill:render-box-scene-and-task-environment`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [MuJoCo XML reference](https://mujoco.readthedocs.io/en/stable/XMLreference.html) · Reviewed 2026-12-14 · physics.compose writes bodies, hinge and slide joints with ranges, free joints, cameras with xyaxes, a velocity actuator and keyframes as the MJCF reference defines them.
  **Limit** · Placement keeps footprints apart on each surface; stacking, contact settling and penetration are left to physics.run.
