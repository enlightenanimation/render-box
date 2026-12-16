# rig.spring

Render Box operation · `op:rig.spring`

Bakes spring bones onto a 3D rig: tails, hair, ears, a cape's strips and straps follow their animated parent with lag, overshoot and gravity, and every frame's rotation is keyed into the armature's action, so the follow-through plays in...

- Source: ops.py (OPS['rig.spring'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: rig.spring, 弹簧骨骼跟随烘焙

## Guidance

Bakes spring bones onto a 3D rig: tails, hair, ears, a cape's strips and straps follow their animated parent with lag, overshoot and gravity, and every frame's rotation is keyed into the armature's action, so the follow-through plays in blender.render and exports in the GLB (motion.spring is the 2D form). blend is a .blend with one armature (from rig.auto, rig.build or motion.retarget), animated or not; chains is a JSON file (render.spring_bones.v1): armature (a name, when the file holds several), chains, 1 to 64, each bones (names root first, each the child of the one before; at most 256 bones in all), stiffness 0 to 1 (default 0.15: the pull back towards the rigid pose each frame), damping 0 to 1 (default 0.1), gravity in m/s^2 (default 9.81) and drag 0 to 1 (default 0). A chain hangs from a bone the animation moves, never from another chain. frame_start and frame_end default to the scene's range (at most 2,400 frames). Constraints on spring bones are muted, since they would undo the bake. Writes out/<name>.blend, out/<name>.glb and out/report.json (render.spring_facts.v1: each chain's tip lag in metres, its largest, mean and last, and settled, whether the tip has stopped moving over the last tenth of the frames). Fails SPRING_SPEC, SPRING_BONE (an unknown bone or a broken chain) or SPRING_NO_ARMATURE. Not yet run on a hosted machine: look at the clip in motion. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for baked 3D spring bones on a rig. Not for 2D curve chains: use motion.spring.

## Choice

- Best for: baked 3D spring bones on a rig
- Not for: 2D curve chains
- Instead: `motion.spring`
- Costs: cpu on cpu, start 45.0 s, 10 s per call (estimate)
- Limits: armature (a name, when the file holds several), chains, 1 to 64, each bones (names root first, each the child of the one before; at most 256 bones in all), stiffness 0 to 1 (default 0; frame_start and frame_end default to the scene's range (at most 2,400 frames); wall 900 s
- Evidence (best_for, row): ops.py OPS['rig.spring'] guidance
- Evidence (costs, estimate): design estimate: Blender's start, one pose evaluation a frame and a few vector steps a bone, then a .blend and a GLB; not yet measured
- Evidence (limits, row): ops.py OPS['rig.spring'] params and guidance
- Evidence (instead, row): ops.py OPS['motion.spring'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Linked from

- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Blender Python API: PoseBone](https://docs.blender.org/api/current/bpy.types.PoseBone.html) · Reviewed 2026-12-14 · rig.spring keys each chain bone's rotation through PoseBone's rotation_quaternion and keyframe_insert, frame by frame, into the armature's action.
  **Limit** · The API page lists the pose bone's rotation fields; whether a chain's lag and overshoot look right is a look at the played frames, not something the call proves.
