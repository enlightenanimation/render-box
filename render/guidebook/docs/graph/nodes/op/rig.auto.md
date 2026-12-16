# rig.auto

Render Box operation · `op:rig.auto`

Gives a model a control rig with Rigify, which ships inside Blender (GPL): one of Rigify's template metarigs (template: human, the default, with face and fingers; basic_human; basic_quadruped) is scaled evenly to the model's height,...

- Source: ops.py (OPS['rig.auto'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: rig.auto, 自动骨骼绑定

## Guidance

Gives a model a control rig with Rigify, which ships inside Blender (GPL): one of Rigify's template metarigs (template: human, the default, with face and fingers; basic_human; basic_quadruped) is scaled evenly to the model's height, stood on its lowest point and centred, the rig is generated, and every mesh in the file is bound to it (bind: auto, the default, is Blender's automatic weights and falls back to envelope weights when a vertex is left with none; envelope; none leaves the meshes unbound). mesh is a .blend, .glb, .gltf, .fbx or .obj that stands along Z and holds no armature. The template's proportions are kept: bones are not moved to the model's own joints, so a figure in a T or A pose with ordinary proportions fits and a stylized one (a huge head, short legs) does not; fit it yourself in a blender.render script from the kept metarig. Writes out/<name>.blend (meshes, the rig and the metarig), out/<name>.glb and out/report.json (render.rig_facts.v1: template, bind used, fit_scale, height_m, bones, deform_bones, unweighted_vertices by mesh, seconds). Fails RIG_UNWEIGHTED when more than 1 percent of a mesh's vertices follow no bone, RIG_NO_MESH, RIG_ALREADY_RIGGED, RIG_NO_HEIGHT, RIG_GENERATE_FAILED; an image whose Blender lacks Rigify fails NOT_IN_IMAGE. Not yet run on a hosted machine. Look at the result in poses before animating: the report proves weights exist, not that they bend well. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for Rigify rigs for humans and quadrupeds. Not for creatures templates do not fit: use rig.build.

## Choice

- Best for: Rigify rigs for humans and quadrupeds
- Not for: creatures templates do not fit
- Instead: `rig.build`
- Costs: cpu on cpu, start 45.0 s, 60 s per call (estimate)
- Limits: wall 900 s
- Evidence (best_for, row): ops.py OPS['rig.auto'] guidance
- Evidence (costs, estimate): design estimate: Blender's start, the model read, Rigify's generate for the full human template, automatic weights on a mesh of some tens of thousands of vertic
- Evidence (limits, row): ops.py OPS['rig.auto'] params and guidance
- Evidence (instead, row): ops.py OPS['rig.build'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row rig.auto: its guidance names Blender

## Linked from

- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
- [render-box-character-showcase-and-turnaround](../skill/render-box-character-showcase-and-turnaround.md) (`skill:render-box-character-showcase-and-turnaround`) uses this
- [render-box-procedural](../skill/render-box-procedural.md) (`skill:render-box-procedural`) uses this
- [render-pipeline-game-cinematics](../skill/render-pipeline-game-cinematics.md) (`skill:render-pipeline-game-cinematics`) uses this
- [render-studio](../skill/render-studio.md) (`skill:render-studio`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Blender manual: Rigify](https://docs.blender.org/manual/en/latest/addons/rigging/rigify/index.html) · Reviewed 2026-12-13 · rig.auto places one of Rigify's template metarigs on the model, generates the rig and binds the meshes with automatic weights.
  **Limit** · The metarig is scaled evenly to the model's height, not fitted to its joints. A model that is not in a rest pose of the template's proportions needs its bones moved, and automatic weights need a look at the shoulders and hips.
