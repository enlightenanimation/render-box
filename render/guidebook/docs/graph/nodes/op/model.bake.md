# model.bake

Render Box operation · `op:model.bake`

Bakes a high model's detail onto a low one in the image's Blender, Cycles on the CPU (worker/blender_bake.py): a tangent-space normal map (normal, default true), ambient occlusion (ao, default true) and the base colour (diffuse, default...

- Source: ops.py (OPS['model.bake'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: model.bake, 模型贴图烘焙

## Guidance

Bakes a high model's detail onto a low one in the image's Blender, Cycles on the CPU (worker/blender_bake.py): a tangent-space normal map (normal, default true), ambient occlusion (ao, default true) and the base colour (diffuse, default false), each out/<map>.png at size px square (default 2048), with out/<name>_baked.blend and .glb, the low model alone. high and low are .blend, .glb, .gltf, .fbx or .obj, one mesh each. With no low, the high model is retopologised here by QuadriFlow (in Blender) to about target_faces quads (default 4000) and unwrapped by Smart UV Project; a low model without UVs is unwrapped the same way. Rays leave the low surface cage_extrusion metres outward (default 0.02). Checked before anything is written, each under its own name in out/report.json: UV_OVERLAP (the low UV faces cover more than the square), BAKE_MISSED (a map leaves more than 5% of the UV area unwritten: raise cage_extrusion), BAKE_NORMALS (the normal map's mean blue under 0.7: normals face inward or the cage crosses the surface) and RETOPO_FAILED. Hand-painted looks repaint the diffuse or AO map with image.paint and put it back on the material. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for baking high-poly detail onto a low model. Not for quick model pictures: use model.preview.

## Choice

- Best for: baking high-poly detail onto a low model
- Not for: quick model pictures
- Instead: `model.preview`
- Costs: cpu on cpu, start 45.0 s, 240 s per call (estimate)
- Limits: wall 3600 s
- Evidence (best_for, row): ops.py OPS['model.bake'] guidance
- Evidence (costs, estimate): design estimate: Blender's start, QuadriFlow on a model of some hundred thousand faces, and Cycles CPU bakes of a 2048 px normal and AO map; not yet measured
- Evidence (limits, row): ops.py OPS['model.bake'] params and guidance
- Evidence (instead, row): ops.py OPS['model.preview'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row model.bake: its guidance names Blender

## Linked from

- [render-box-assembly-and-instruction-guide](../skill/render-box-assembly-and-instruction-guide.md) (`skill:render-box-assembly-and-instruction-guide`) uses this
- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
- [render-box-brand-identity-and-style-guide](../skill/render-box-brand-identity-and-style-guide.md) (`skill:render-box-brand-identity-and-style-guide`) uses this
- [render-box-investor-pitch-film](../skill/render-box-investor-pitch-film.md) (`skill:render-box-investor-pitch-film`) uses this
- [render-box-packaging-and-label-design](../skill/render-box-packaging-and-label-design.md) (`skill:render-box-packaging-and-label-design`) uses this
- [render-box-route-and-journey-map](../skill/render-box-route-and-journey-map.md) (`skill:render-box-route-and-journey-map`) uses this
- [render-box-screen-tutorial](../skill/render-box-screen-tutorial.md) (`skill:render-box-screen-tutorial`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Blender manual: Render Baking](https://docs.blender.org/manual/en/latest/render/cycles/baking.html) · Reviewed 2026-12-14 · model.bake uses Cycles' selected-to-active bake with a cage extrusion for normal, AO and diffuse colour maps, and QuadriFlow remesh for the low model when none is given.
  **Limit** · Not yet run in the image. QuadriFlow needs a closed, manifold high model; the coverage check counts margin texels as written.
