# mesh.skin_transfer

Render Box operation · `op:mesh.skin_transfer`

Copies a rigged body's skin weights onto clothing, hair cards or a prop worn on it, so it bends with the rig: Robust Skin Weights Transfer via Weight Inpainting (Abdrashitov et al., SIGGRAPH Asia 2023; its sample code, MIT, ported to...

- Source: ops.py (OPS['mesh.skin_transfer'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: garment skinning, mesh.skin_transfer, robust weight transfer, skin weight transfer, transfer weights to clothes, 蒙皮权重传递
- 'robust weight transfer' also names, in rank order: `repo:sentfromspacevr/robust-weight-transfer`

## Guidance

Copies a rigged body's skin weights onto clothing, hair cards or a prop worn on it, so it bends with the rig: Robust Skin Weights Transfer via Weight Inpainting (Abdrashitov et al., SIGGRAPH Asia 2023; its sample code, MIT, ported to NumPy and SciPy, worker/skin_transfer.py). Each target vertex takes the weights at the closest point of the body when it lies within distance (a share of the target's bounding-box diagonal, default 0.05) and its normal within angle_deg (default 30); the rest (a skirt between the legs, a collar off the neck) are inpainted by the smoothest weights that join the matched ones, then smoothed smooth_steps times (default 10, smooth_alpha 0.2). Each vertex keeps max_influences (default 4) weights summing to one. source and target are JSON (render.skin_mesh.v1): vertices [[x, y, z]...], triangle faces [[i, j, k]...], and on the source groups {bone: [[vertex, weight]...]}, Blender's vertex groups; both meshes in the same place and scale (posed together). From Blender, write each with {"vertices": [list(v.co) for v in me.vertices], "faces": [list(t.vertices) for t in me.loop_triangles], "groups": {g.name: [[v.index, e.weight] for v in me.vertices for e in v.groups if e.group == g.index] for g in obj.vertex_groups}} after me.calc_loop_triangles(), so vertex indices are Blender's; apply out/weights.json's groups back with obj.vertex_groups.new(name=bone).add([i], w, 'REPLACE') and an Armature modifier. out/transfer.json measures it: matched, inpainted and smoothed counts, max_sum_error, negatives_clamped and max_edge_jump (the largest weight change across one edge; near 2 is a tear). A part of the target that touches the body nowhere keeps its closest weights and is counted (parts_without_match). Fails when no vertex matches (meshes apart or scaled differently). Best for fitting garments, armour and accessories to a character from human.build or rig.build before a cloth or animation pass. Not for building a rig (rig.build) or for a body whose weights are wrong: it copies what the source holds. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for clothes or props that bend with a rigged body. Not for rigging a new body: use rig.auto.

## Choice

- Best for: clothes or props that bend with a rigged body
- Not for: rigging a new body
- Instead: `rig.auto`
- Costs: cpu on cpu, start 45.0 s, 10 s per call (estimate)
- Limits: wall 900 s
- Evidence (best_for, row): ops.py OPS['mesh.skin_transfer'] guidance
- Evidence (costs, estimate): design estimate, not yet measured
- Evidence (limits, row): ops.py OPS['mesh.skin_transfer'] params and guidance
- Evidence (instead, row): ops.py OPS['rig.auto'] guidance
- Empty for want of evidence: model, practitioner_link, costs_measured

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row mesh.skin_transfer: writes out/weights.json
- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row mesh.skin_transfer: its guidance names Blender
- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row mesh.skin_transfer: its guidance names numpy
- uses [scipy](../tool/scipy.md) (`tool:scipy`): ops.py row mesh.skin_transfer: its guidance names scipy

## Linked from

- [robust-weight-transfer](../repo/sentfromspacevr--robust-weight-transfer.md) (`repo:sentfromspacevr/robust-weight-transfer`) implements this
- [render-box-rigged-character-and-motion-cycle](../skill/render-box-rigged-character-and-motion-cycle.md) (`skill:render-box-rigged-character-and-motion-cycle`) uses this
- [render-box-scene-with-people](../skill/render-box-scene-with-people.md) (`skill:render-box-scene-with-people`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Robust Skin Weights Transfer sample code](https://github.com/rin-23/RobustSkinWeightsTransferCode) · Reviewed 2026-12-14 · mesh.skin_transfer: sample code for the SIGGRAPH Asia 2023 method; MIT; libigl
  **Limit** · Inpainting can fail numerically on some meshes; small disconnected pieces are a suspected cause.
- [Error when running the inpaint function](https://github.com/rin-23/RobustSkinWeightsTransferCode/issues/2) · Reviewed 2026-12-14 · mesh.skin_transfer: numerical issue on own assets; disconnected pieces suspected
  **Limit** · Inpainting can fail numerically on some meshes; small disconnected pieces are a suspected cause.
- [module igl has no attribute](https://github.com/rin-23/RobustSkinWeightsTransferCode/issues/4) · Reviewed 2026-12-14 · mesh.skin_transfer: the script fails on newer libigl
  **Limit** · Inpainting can fail numerically on some meshes; small disconnected pieces are a suspected cause.
