# physics.assemble

Render Box operation · `op:physics.assemble`

Joins part meshes into one assembly with joints, written as MuJoCo MJCF and as URDF.

- Source: ops.py (OPS['physics.assemble'])
- Status: offered
- State: world_source
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: physics.assemble, 物理场景装配

## Guidance

Joins part meshes into one assembly with joints, written as MuJoCo MJCF and as URDF. assembly is a JSON file: name, optional base_pos, and parts, each with name, mesh (one of meshes: the call's .stl or .obj inputs, such as cad.build writes, all in the assembly's coordinates), density in kg/m3 (default 1000), parent (absent on the one base) and joint {type fixed, hinge or slide, axis, anchor (the joint's point, assembly coordinates), range, damping, effort, velocity}. Each part's mass, centre of mass and inertia tensor are integrated from its closed mesh, so an open or inside-out mesh refuses the call, as do a cycle or a second base. A closed chain (four-bar, parallel gripper, delta) adds loops [{a, b, anchor, solref}]: each joins two parts at one point with a MuJoCo connect equality and a site on each side (loopN_a, loopN_b) to measure how far it opens; URDF keeps the tree only. scale multiplies every mesh (0.001 for millimetres). free_base gives the base a free joint. Writes out/assembly.xml (bodies at their joint anchors, the meshes named beside it), out/assembly.urdf and out/assembly.json (each part's mass, volume, centre of mass and inertia, the total mass, the moving joints). Run it with physics.run; check the URDF with robot.check. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world source. Save only editable source selected for reuse. Merge text by unit or line. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for joining part meshes into an assembly with joints. Not for closed loops: use assembly.mjcf.

## Choice

- Best for: joining part meshes into an assembly with joints
- Not for: closed loops
- Instead: `assembly.mjcf`
- Costs: cpu on cpu, start 45.0 s, 1 s per call (estimate)
- Limits: Each part's mass, centre of mass and inertia tensor are integrated from its closed mesh, so an open or inside-out mesh refuses the call, as ; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 300 s
- Evidence (best_for, row): ops.py OPS['physics.assemble'] guidance
- Evidence (costs, estimate): design estimate, not a live call: one pass over each mesh's triangles
- Evidence (limits, row): ops.py OPS['physics.assemble'] params and guidance
- Evidence (instead, row): ops.py OPS['assembly.mjcf'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row physics.assemble: writes out/assembly.json
- uses [urdf](../format/urdf.md) (`format:urdf`): ops.py row physics.assemble: writes out/assembly.urdf
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): ops.py row physics.assemble: its guidance names mujoco

## Linked from

- [render-box-robot-or-mechanism-model](../skill/render-box-robot-or-mechanism-model.md) (`skill:render-box-robot-or-mechanism-model`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Tonon, Explicit exact formulas for the 3-D tetrahedron inertia tensor in terms of its vertex coordinates (Journal of Mathematics and Statistics, 2005)](https://thescipub.com/abstract/jmssp.2005.8.11) · Reviewed 2026-12-14 · physics.assemble sums the tetrahedron integrals over each mesh's triangles for its volume, centre of mass and inertia tensor.
  **Limit** · Mass properties assume one uniform density per part and a closed, outward-facing mesh; actuators are not written.
- [URDF XML specification (ROS wiki)](https://wiki.ros.org/urdf/XML) · Reviewed 2026-12-14 · physics.assemble writes each part as a URDF link and each joint with its origin, axis and limit.
  **Limit** · Only links, fixed, revolute, continuous, prismatic and floating joints, inertials and mesh geometry are written.
