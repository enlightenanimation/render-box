# robot.convert

Render Box operation · `op:robot.convert`

Converts a robot description between MJCF and URDF and proves the result by reading it back.

- Source: ops.py (OPS['robot.convert'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: robot.convert, 机器人格式转换

## Guidance

Converts a robot description between MJCF and URDF and proves the result by reading it back. to defaults to the other form: a .urdf becomes out/model.xml (MuJoCo's own reader and writer), an .xml becomes out/model.urdf with its meshes as binary STL under out/meshes/. Each body is a link at its last joint's anchor (a body with two joints gets a 1e-9 kg link between them); a body with no joint hangs on a fixed joint; the root's free joint is dropped; a ball joint fails URDF_NO_BALL_JOINT and a free joint off the root URDF_FREE_JOINT. A joint's zero is the reference pose, effort comes from its actuator's force or control range (else effort, default 100), and velocity (default 10) is written for every joint, as MJCF states none. out/convert.json lists what changed in notes (capsules as cylinders, ellipsoids as spheres, tendons, equalities and sensors left out) and four blockers, source against written: joints (the same hinge and slide names), ranges, mass (total, kg) and placement (every body's centre of mass in the root's frame at five seeded poses, within 1e-6 m). A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for MJCF/URDF conversion proved by readback. Not for full ROS 2 packages: use export.ros2.

## Choice

- Best for: MJCF/URDF conversion proved by readback
- Not for: full ROS 2 packages
- Instead: `export.ros2`
- Costs: cpu on cpu, start 45.0 s, 2 s per call (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 600 s
- Evidence (best_for, row): ops.py OPS['robot.convert'] guidance
- Evidence (costs, estimate): design estimate: two compiles and five seeded poses of kinematics
- Evidence (limits, row): ops.py OPS['robot.convert'] params and guidance
- Evidence (instead, row): ops.py OPS['export.ros2'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row robot.convert: writes out/convert.json
- uses [urdf](../format/urdf.md) (`format:urdf`): ops.py row robot.convert: writes out/model.urdf
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): ops.py row robot.convert: its guidance names mujoco

## Linked from

- [render-box-robot-or-mechanism-model](../skill/render-box-robot-or-mechanism-model.md) (`skill:render-box-robot-or-mechanism-model`) uses this
- [Dexterous hand](../system/dexterous-hand.md) (`system:dexterous-hand`) uses this
- [Fixed-base arm and gripper](../system/fixed-base-arm-and-gripper.md) (`system:fixed-base-arm-and-gripper`) uses this
- [Wheeled and tracked robot](../system/wheeled-and-tracked-robot.md) (`system:wheeled-and-tracked-robot`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [ROS URDF XML specification](https://wiki.ros.org/urdf/XML) · Reviewed 2026-12-14 · robot.convert writes links, joints, limits, inertials and geometry in this form and reads the result back in MuJoCo.
  **Limit** · URDF has no ball joint, capsule or tendon; those are refused or approximated and listed in notes.
- [MuJoCo documentation: URDF extensions and model compilation](https://mujoco.readthedocs.io/en/stable/modeling.html) · Reviewed 2026-12-14 · A URDF becomes MJCF through MuJoCo's own URDF reader and XML writer.
  **Limit** · MuJoCo's URDF reader fuses static bodies unless told not to; the written MJCF keeps the source's mesh paths.
