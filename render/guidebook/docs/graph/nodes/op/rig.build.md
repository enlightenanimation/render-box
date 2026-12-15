# rig.build

Render Box operation · `op:rig.build`

Builds a whole rig a script wrote, for any body Rigify's templates do not fit (a creature, a prop, a stylized figure, a machine).

- Source: ops.py (OPS['rig.build'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: rig.build, 按数据搭建骨架

## Guidance

Builds a whole rig a script wrote, for any body Rigify's templates do not fit (a creature, a prop, a stylized figure, a machine). spec is a JSON file (render.rig_spec.v1): bones, 1 to 512, each name, head and tail in metres, roll_deg, parent, connect and deform (default true); constraints, each bone, target (a bone), type (IK, DAMPED_TRACK, COPY_ROTATION, COPY_LOCATION, STRETCH_TO), influence and, for IK, chain (default 2), which make control bones; bind, one of auto (Blender's automatic weights, the default), envelope, weights (given: weights maps each mesh name to bones, each a list of [vertex index, weight 0 to 1]) or none. mesh is a .blend, .glb, .gltf, .fbx or .obj with no armature. Writes out/<name>.blend, out/<name>.glb and out/report.json (render.rig_facts.v1: bones, deform_bones, constraints, unweighted_vertices by mesh). Fails RIG_SPEC (a name repeated, an unknown parent or a loop, a head on its tail, a bad constraint or weight), RIG_UNWEIGHTED (more than 1 percent of a mesh's vertices follow no bone), RIG_WEIGHTS_MESH, RIG_WEIGHTS_INDEX, RIG_NO_MESH, RIG_ALREADY_RIGGED. Not yet run on a hosted machine. Pose it before animating: the report proves weights exist, not that they bend well. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for script-written rigs for any body. Not for standard humans: use rig.auto.

## Choice

- Best for: script-written rigs for any body
- Not for: standard humans
- Instead: `rig.auto`
- Costs: cpu on cpu, start 45.0 s, 20 s per call (estimate)
- Limits: bones, 1 to 512, each name, head and tail in metres, roll_deg, parent, connect and deform (default true); wall 900 s
- Evidence (best_for, row): ops.py OPS['rig.build'] guidance
- Evidence (costs, estimate): design estimate: Blender's start, up to 512 bones made in edit mode, weights computed or written vertex by vertex, a .blend and a GLB; not yet measured
- Evidence (limits, row): ops.py OPS['rig.build'] params and guidance
- Evidence (instead, row): ops.py OPS['rig.auto'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row rig.build: its guidance names Blender

## Linked from

- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
- [render-box-procedural](../skill/render-box-procedural.md) (`skill:render-box-procedural`) uses this
- [render-pipeline-stop-motion](../skill/render-pipeline-stop-motion.md) (`skill:render-pipeline-stop-motion`) uses this
- [render-studio](../skill/render-studio.md) (`skill:render-studio`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this
- [2D cut-out and rigged puppet](../style/2d-cut-out-and-rigged-puppet.md) (`style:2d-cut-out-and-rigged-puppet`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Blender Python API: EditBone](https://docs.blender.org/api/current/bpy.types.EditBone.html) · Reviewed 2026-12-14 · rig.build makes each bone with EditBone's head, tail, roll, parent, use_connect and use_deform, as its spec names them.
  **Limit** · The API page lists the bone's fields; whether hand-set bones and weights bend well is a look at poses, not something the call can prove.
