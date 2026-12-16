# robot.check

Render Box operation · `op:robot.check`

Reads a robot description (MJCF .xml or URDF .urdf, compiled by MuJoCo 4.1) and judges it in out/robot.json (render.robot_check.v1).

- Source: ops.py (OPS['robot.check'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: robot.check, 机器人模型检查

## Guidance

Reads a robot description (MJCF .xml or URDF .urdf, compiled by MuJoCo 4.1) and judges it in out/robot.json (render.robot_check.v1). Facts: every joint (type, axis, range, damping, friction loss, armature, the force its actuator can reach), every body (mass, inertia, centre of mass), every actuator (gear, control and force range), total mass, meshes, tendons, sensors. Blockers: self_collision (the deepest overlap between two of the model's own parts at keyframe 0, else the reference pose, at most max_penetration_m, default 0.001) and hold (hold_s, default 2, of steps stays finite). Warnings: named (every joint has a name), limited (every hinge and slide states a range), bounded (every actuator states a control or force range). A model that does not compile fails MODEL_DOES_NOT_COMPILE with the compiler's line. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for judging a robot description's facts. Not for format conversion: use robot.convert.

## Choice

- Best for: judging a robot description's facts
- Not for: format conversion
- Instead: `robot.convert`
- Costs: cpu on cpu, start 45.0 s, 2 s per call (estimate)
- Limits: self_collision (the deepest overlap between two of the model's own parts at keyframe 0, else the reference pose, at most max_penetration_m, ; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 600 s
- Evidence (best_for, row): ops.py OPS['robot.check'] guidance
- Evidence (costs, estimate): design estimate: one compile and hold_s of MuJoCo steps on CPU
- Evidence (limits, row): ops.py OPS['robot.check'] params and guidance
- Evidence (instead, row): ops.py OPS['robot.convert'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row robot.check: writes out/robot.json
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): ops.py row robot.check: its guidance names mujoco

## Linked from

- [render-box-robot-or-mechanism-model](../skill/render-box-robot-or-mechanism-model.md) (`skill:render-box-robot-or-mechanism-model`) uses this
- [Bimanual and mobile manipulator](../system/bimanual-and-mobile-manipulator.md) (`system:bimanual-and-mobile-manipulator`) uses this
- [Fixed-base arm and gripper](../system/fixed-base-arm-and-gripper.md) (`system:fixed-base-arm-and-gripper`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [MuJoCo documentation: URDF extensions and model compilation](https://mujoco.readthedocs.io/en/stable/modeling.html) · Reviewed 2026-12-14 · robot.check compiles MJCF or URDF with MuJoCo and reads joints, bodies and actuators from the compiled model.
  **Limit** · Self-collision is read at one pose only and the hold keeps controls fixed; it says nothing about reach or workspace.
