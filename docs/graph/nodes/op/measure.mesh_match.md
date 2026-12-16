# measure.mesh_match

Render Box operation · `op:measure.mesh_match`

Scores a 3D program's output against a reference shape: one reward for any program that makes a mesh (a cad.build model.stl, a Blender script's export, a sandbox.run writer).

- Source: ops.py (OPS['measure.mesh_match'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: measure.mesh_match, mesh similarity, shape comparison, 模型几何形状吻合检查, 网格形状比较

## Guidance

Scores a 3D program's output against a reference shape: one reward for any program that makes a mesh (a cad.build model.stl, a Blender script's export, a sandbox.run writer). candidate and reference are each .obj, .stl, .ply, .glb, .off (read as mesh.collision reads them; candidate_scale, default 1, scales the candidate first: 0.001 for millimetres against metres). align none (default: measured where it stands, as a part with real dimensions should be), centre (box centres together) or normalize (and the candidate's box diagonal made the reference's); nothing is rotated. Six views: a pinhole camera (30 degrees) on each side (front -Y, back +Y, left -X, right +X, top +Z, bottom -Z; Z up) framing both meshes alike, each mesh's silhouette at view_size pixels (default 256), and each view's silhouette IoU; out/views/<view>.png and the sheet out/views.png (three to a row in that order) show grey where both are, red where only the reference is (missing) and blue where only the candidate is (extra). Chamfer: samples (default 20,000) seeded area-weighted points a surface, the symmetric mean nearest distance as a share of the reference's box diagonal, its 95th percentile and the F-score at 1 per cent of the diagonal. Writes out/facts.json (render.mesh_match_facts.v1) and out/metrics.json (studio.report.v1): silhouette (the views' mean IoU at least min_iou, default 0.9) and chamfer (at most max_chamfer, default 0.01) are blockers, worst_view (every view at least min_iou) a warning; the score is the mean IoU and the Chamfer margin when both pass, else 0, and iou_mean and facts.chamfer.mean_rel stay beside it as graded values. The same meshes give the same numbers. Refusals as mesh.collision: MESH_UNREADABLE, MESH_EMPTY, MESH_NOT_FINITE, MESH_TOO_LARGE. The skill render-box-3d-code-eval runs the whole loop. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for a mesh against a reference shape. Not for printability: use measure.printability.

## Choice

- Best for: a mesh against a reference shape
- Not for: printability
- Instead: `measure.printability`
- Costs: cpu on cpu, start 45.0 s, 3 s per call (estimate)
- Limits: 9) and chamfer (at most max_chamfer, default 0; Refusals as mesh; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 600 s
- Evidence (best_for, row): ops.py OPS['measure.mesh_match'] guidance
- Evidence (costs, estimate): design estimate: two meshes read, six 256-pixel silhouettes each filled a triangle at a time by Pillow, and 20,000 samples a surface through SciPy's KD-tree; a 
- Evidence (limits, row): ops.py OPS['measure.mesh_match'] params and guidance
- Evidence (instead, row): ops.py OPS['measure.printability'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row measure.mesh_match: writes out/facts.json
- uses [PNG](../format/png.md) (`format:png`): ops.py row measure.mesh_match: writes out/views.png
- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row measure.mesh_match: its guidance names Blender

## Linked from

- [render-box-3d-code-eval](../skill/render-box-3d-code-eval.md) (`skill:render-box-3d-code-eval`) uses this
- [render-box-3d-game-ready-model-and-prop](../skill/render-box-3d-game-ready-model-and-prop.md) (`skill:render-box-3d-game-ready-model-and-prop`) uses this
- [render-box-3d-print-and-cad-part](../skill/render-box-3d-print-and-cad-part.md) (`skill:render-box-3d-print-and-cad-part`) uses this
- [render-box-benchmark-environments](../skill/render-box-benchmark-environments.md) (`skill:render-box-benchmark-environments`) uses this
- [render-box-benchmark-task-with-verifier](../skill/render-box-benchmark-task-with-verifier.md) (`skill:render-box-benchmark-task-with-verifier`) uses this
- [render-box-character-showcase-and-turnaround](../skill/render-box-character-showcase-and-turnaround.md) (`skill:render-box-character-showcase-and-turnaround`) uses this
- [render-box-geometry-clean-up-meshing-and-case-setup](../skill/render-box-geometry-clean-up-meshing-and-case-setup.md) (`skill:render-box-geometry-clean-up-meshing-and-case-setup`) uses this
- [render-box-real-to-sim-reconstruction](../skill/render-box-real-to-sim-reconstruction.md) (`skill:render-box-real-to-sim-reconstruction`) uses this
- [render-box-real-to-sim-reconstruction-and-scene-capture](../skill/render-box-real-to-sim-reconstruction-and-scene-capture.md) (`skill:render-box-real-to-sim-reconstruction-and-scene-capture`) uses this
- [Custom mechanism, actuator and home-built robot](../system/custom-mechanism-actuator-and-home-built-robot.md) (`system:custom-mechanism-actuator-and-home-built-robot`) uses this
- [Structures under load](../system/structures-under-load.md) (`system:structures-under-load`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [SciPy cKDTree nearest-neighbor queries](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.cKDTree.query.html) · Reviewed 2026-12-12 · measure.mesh_match averages unsquared nearest-neighbour distances in both directions on surface samples and normalizes by the reference diagonal. Record align, candidate_scale, samples and view_size together with max_chamfer and min_iou.
  **Limit** · Six silhouette views complement the distance. Alignment can conceal scale or translation errors and sampled surfaces cannot guarantee manifold topology.
