# measure.xray

Render Box operation · `op:measure.xray`

How far a Blender scene sits from the filmed room, frame by frame and object by object (the AHa-3D X-ray, priority queue and frame proposer, adapted from KevinXu02/aha-3d, Apache-2.0).

- Source: ops.py (OPS['measure.xray'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: inspect occlusion, measure.xray, xray comparison, 透视比对

## Guidance

How far a Blender scene sits from the filmed room, frame by frame and object by object (the AHa-3D X-ray, priority queue and frame proposer, adapted from KevinXu02/aha-3d, Apache-2.0). world is real2sim.reconstruct's out/world/world.json, sent with the world's files under their folder (world/frames, world/depth, world/masks); passes is blender.render's out/passes.json (passes: true) with its depth and object-id files beside it. Each rendered frame pairs with the reference frame taken from the same camera (within 0.5 degree and 2 cm), at most 32, rendered at that frame's size; none paired, or a lens other than the world's, is XRAY_UNPAIRED. The residual is rendered depth minus filmed depth; where the film is nearer than the model by more than occlusion_m (0.05 m) the room hides the object and the pixel is left out. Writes out/xray/NNNN.png (the frame darkened, its Canny edges in white, the residual red where the model is nearer and blue where farther, full at residual_scale_m 0.10 m, each object's rendered outline thick and its filmed mask thin), out/queue.json (render.real2sim.queue.v1: objects worst first by error, the median absolute residual in residual_scale_m plus one minus the silhouette IoU, each with the top_k (3) frames that show it best, unoccluded and off the frame's edge) and out/metrics.json (studio.report.v1): blockers paired and depth_m (the median absolute residual over every object pixel, tolerance_m 0.05 m), a warning per object whose IoU is under min_iou (0.8). Fix the first object in the queue with real2sim.fit_pose or by hand, render again and X-ray again. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for a Blender scene against the filmed room. Not for 2D render likeness: use measure.visual.

## Choice

- Best for: a Blender scene against the filmed room
- Not for: 2D render likeness
- Instead: `measure.visual`
- Costs: cpu on cpu, start 45.0 s, 1.0 s per call (estimate)
- Limits: 5 degree and 2 cm), at most 32, rendered at that frame's size; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 600 s
- Evidence (best_for, row): ops.py OPS['measure.xray'] guidance
- Evidence (costs, estimate): estimate from a GCE n2-standard-8 bench, 10 Dec 2026: three 160x120 pairs in 0.7 s; not yet metered live
- Evidence (limits, row): ops.py OPS['measure.xray'] params and guidance
- Evidence (instead, row): ops.py OPS['measure.visual'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row measure.xray: writes out/queue.json
- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row measure.xray: its guidance names Blender

## Linked from

- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this
- [render-box-real-to-sim-reconstruction](../skill/render-box-real-to-sim-reconstruction.md) (`skill:render-box-real-to-sim-reconstruction`) uses this
- [render-box-real-to-sim-reconstruction-and-scene-capture](../skill/render-box-real-to-sim-reconstruction-and-scene-capture.md) (`skill:render-box-real-to-sim-reconstruction-and-scene-capture`) uses this
- [render-box-real2sim](../skill/render-box-real2sim.md) (`skill:render-box-real2sim`) uses this
- [render-box-vfx-shot-on-footage](../skill/render-box-vfx-shot-on-footage.md) (`skill:render-box-vfx-shot-on-footage`) uses this
- [Footage with VFX](../style/footage-with-vfx.md) (`style:footage-with-vfx`) uses this
- [Splat and scanned reality](../style/splat-and-scanned-reality.md) (`style:splat-and-scanned-reality`) uses this
- [Thermal and X-ray imaging](../style/thermal-and-x-ray-imaging.md) (`style:thermal-and-x-ray-imaging`) uses this
- [openexr](../tool/openexr.md) (`tool:openexr`) uses this
- [scikit-image](../tool/scikit-image.md) (`tool:scikit-image`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Xu et al. on AHa-3D scene feedback and refinement](https://arxiv.org/abs/2612.15487) · Reviewed 2026-12-12 · measure.xray pairs rendered passes with reference world cameras and ranks object discrepancies. Use tolerance_m, min_iou, occlusion_m and top_k to inspect high-error views.
  **Limit** · The local worker adapts the feedback logic to Render Box files. Camera mismatch or unseen surfaces limit the comparison. This is not an execution of the paper’s full benchmark.
