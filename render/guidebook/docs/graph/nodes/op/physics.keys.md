# physics.keys

Render Box operation · `op:physics.keys`

Turns one row of a physics.run or physics.batch result (trace, its out/rows.npz, with the same model) into an animated glTF that Blender and three.js open with every body keyed: each body a node whose translation and rotation follow...

- Source: ops.py (OPS['physics.keys'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: physics.keys, 物理结果关键帧绑定

## Guidance

Turns one row of a physics.run or physics.batch result (trace, its out/rows.npz, with the same model) into an animated glTF that Blender and three.js open with every body keyed: each body a node whose translation and rotation follow MuJoCo's own kinematics at each sampled state (every stride-th), each geom (box, sphere, capsule, cylinder, ellipsoid, plane, height field) a child mesh, so terrain and tracks are drawn as the engine saw them; mesh geoms are left to the film's own assets, keyed through their body's node. contacts true also runs the forward pass and adds a glyph per touching geom pair: a sphere at the contact point sized by the normal force, shown only while they touch (up to 64 pairs). Writes out/keys.gltf (z-up under a root turned to glTF's y-up, times in seconds) and out/keys.json (bodies, samples, each glyph's peak force). In blender.render's script, bpy.ops.import_scene.gltf(filepath='keys.gltf') brings the bodies in with their motion. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for a physics row as animated glTF. Not for measuring the run: use physics.measure.

## Choice

- Best for: a physics row as animated glTF
- Not for: measuring the run
- Instead: `physics.measure`
- Costs: cpu on cpu, start 45.0 s, 3 s per call (estimate)
- Limits: a sphere at the contact point sized by the normal force, shown only while they touch (up to 64 pairs); each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 900 s
- Evidence (best_for, row): ops.py OPS['physics.keys'] guidance
- Evidence (costs, estimate): design estimate, not a live call: MuJoCo's kinematics at each sampled state
- Evidence (limits, row): ops.py OPS['physics.keys'] params and guidance
- Evidence (instead, row): ops.py OPS['physics.measure'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [glTF](../format/gltf.md) (`format:gltf`): ops.py row physics.keys: writes out/keys.gltf
- uses [JSON](../format/json.md) (`format:json`): ops.py row physics.keys: writes out/keys.json
- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row physics.keys: its guidance names Blender
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): ops.py row physics.keys: its guidance names mujoco
- uses [three](../tool/three.md) (`tool:three`): ops.py row physics.keys: its guidance names three.js

## Linked from

- [render-box-explainer-film-of-a-simulation](../skill/render-box-explainer-film-of-a-simulation.md) (`skill:render-box-explainer-film-of-a-simulation`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [glTF 2.0 specification: animations](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html#animations) · Reviewed 2026-12-14 · physics.keys writes each body's sampled pose as translation and rotation channels and each contact glyph as stepped translation and scale.
  **Limit** · Primitive geoms and height fields are drawn as meshes; a model's own mesh geoms are not copied, only keyed through their body.
