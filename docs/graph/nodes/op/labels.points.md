# labels.points

Render Box operation · `op:labels.points`

Writes labels from positions, for any simulator.

- Source: ops.py (OPS['labels.points'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: labels.points, 关键点与三维框标注

## Guidance

Writes labels from positions, for any simulator. points is a points.npz (points [frame, point, 3] in metres, optional groups [point] and names [point]: particles, cloth vertices, soft-body nodes, crowd agents); or model (a MuJoCo .xml) with states (qpos [frame, nq], or env.rollout's states), whose sites (all, or those named in sites) are the points and whose bodies are the groups. camera is a .json {pos, look_at, up, fov_deg, width, height}. out/labels.json gives, a frame at a time, each point's pixel position, depth and visible (keypoints) and each group's oriented 3D box (eight corners in corner_order; from the body's geoms on a model, the points' spread otherwise) with the 2D box around its projection; out/tracks.txt is MOT format with the group's id in every frame; grid [x0, y0, x1, y1, cell] adds out/heightmap.npz (rays down on a model, the highest point a cell otherwise); particle_volume adds each group's volume. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for labels from simulated point positions. Not for pictures from a MuJoCo model: use dataset.labels.

## Choice

- Best for: labels from simulated point positions
- Not for: pictures from a MuJoCo model
- Instead: `dataset.labels`
- Costs: cpu on cpu, start 45.0 s, 5.0 s per call (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 1800 s
- Evidence (best_for, row): ops.py OPS['labels.points'] guidance
- Evidence (costs, estimate): design estimate, not a live call: projecting a few hundred points over a few thousand frames is NumPy arithmetic
- Evidence (limits, row): ops.py OPS['labels.points'] params and guidance
- Evidence (instead, row): ops.py OPS['dataset.labels'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row labels.points: writes out/labels.json
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): ops.py row labels.points: its guidance names mujoco

## Linked from

- [render-box-demonstration-generation](../skill/render-box-demonstration-generation.md) (`skill:render-box-demonstration-generation`) uses this
- [render-box-synthetic-dataset-with-labels](../skill/render-box-synthetic-dataset-with-labels.md) (`skill:render-box-synthetic-dataset-with-labels`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [MOTChallenge: data format](https://motchallenge.net/instructions/) · Reviewed 2026-12-14 · labels.points writes tracks.txt as frame, id, left, top, width, height, confidence and three unused fields, the group's id in every frame.
  **Limit** · Boxes are projected oriented 3D boxes, not drawn around visible pixels: occlusion is not tested.
