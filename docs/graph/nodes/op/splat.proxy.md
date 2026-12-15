# splat.proxy

Render Box operation · `op:splat.proxy`

Builds the stand-in geometry a splat scene or a filmed plate needs: points is a splat set or video.camera_solve's out/points.ply (its world is +Z up).

- Source: ops.py (OPS['splat.proxy'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: splat.proxy, 高斯泼溅代理网格

## Guidance

Builds the stand-in geometry a splat scene or a filmed plate needs: points is a splat set or video.camera_solve's out/points.ply (its world is +Z up). Fits the ground plane facing up (RANSAC, then a least-squares refit) and a height field of cells x cells (default 32) over it, each cell the 90th percentile height of its points, smoothed. Writes out/proxy.obj, out/proxy.json (plane, ground_share, cells_filled; fails when under 10% of the points lie on the ground) and out/proxy.py, blender.render's script: it imports the mesh as a shadow catcher, so CG casts shadows on a splat floor, and with plate (the plate's file name among the render's inputs) adds a copy carrying the plate projected from camera (default solve_camera, else the scene camera), hidden from the camera but seen by glass and liquid that refract it. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for ground and proxy geometry for splats or plates. Not for training splats: use splat.train.

## Choice

- Best for: ground and proxy geometry for splats or plates
- Not for: training splats
- Instead: `splat.train`
- Costs: cpu on cpu, start 45.0 s, 3 s per call (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 600 s
- Evidence (best_for, row): ops.py OPS['splat.proxy'] guidance
- Evidence (costs, estimate): design estimate, not a live call: a RANSAC plane and a grid over the points
- Evidence (limits, row): ops.py OPS['splat.proxy'] params and guidance
- Evidence (instead, row): ops.py OPS['splat.train'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Linked from

- [render-box-3d-assets](../skill/render-box-3d-assets.md) (`skill:render-box-3d-assets`) uses this
- [render-pipeline-vfx-shot](../skill/render-pipeline-vfx-shot.md) (`skill:render-pipeline-vfx-shot`) uses this
- [Splat and scanned reality](../style/splat-and-scanned-reality.md) (`style:splat-and-scanned-reality`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Random Sample Consensus (Fischler and Bolles, 1981)](https://doi.org/10.1145/358669.358692) · Reviewed 2026-12-14 · splat.proxy finds the ground plane among the scene's points with RANSAC before fitting the height field.
  **Limit** · One plane and a height field: overhangs, walls and thin objects are not modelled, so shadows fall only on the floor and on mounds.
