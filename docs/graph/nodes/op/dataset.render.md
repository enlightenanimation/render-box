# dataset.render

Render Box operation · `op:dataset.render`

Draws the pictures of a recorded dataset, from any simulator.

- Source: ops.py (OPS['dataset.render'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: dataset.render, 数据集逐帧渲染画面

## Guidance

Draws the pictures of a recorded dataset, from any simulator. params.record (a record .npz with states, as env.rollout record: states, demo.generate or dataset.read write it) with params.model (the package .zip or MJCF .xml): MuJoCo's renderer draws each state from camera_name (default the free camera) and out/record.npz is the record with images [episode, step, h, w, 3] beside it (images[e, t] shows the state after action t; padding stays black). params.points (points.npz: points [frame, point, 3], groups, radius; any particle, cloth, molecule, orbit or soft-body run) with params.camera (the labels.points camera): shaded discs nearest in front, out/images.npz and out/masks.npz (instance group or -1, depth), pixel for pixel with labels.points from the same camera. params.record with params.env (the render.sim_env.v1 .json of a vehicle, orbit, crowd, pour, scoop, cloth, soft-body or thermal adapter) and params.camera: the adapter puts each recorded state back and its bodies are drawn as points. params.field (field.npz: field [frame, rows, cols], heat, waves, concentration): one viridis scale fixed over the run. width (128), height (96), stride (1), episodes. Also out/sheet.png (up to 16 pictures) and out/report.json with output_hash. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for drawing a recorded dataset's pictures. Not for labelled sets from one model: use dataset.labels.

## Choice

- Best for: drawing a recorded dataset's pictures
- Not for: labelled sets from one model
- Instead: `dataset.labels`
- Costs: cpu on cpu, start 45.0 s, 20.0 s per call (estimate)
- Limits: png (up to 16 pictures) and out/report; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 1800 s
- Evidence (best_for, row): ops.py OPS['dataset.render'] guidance
- Evidence (costs, estimate): design estimate, not a live call: MuJoCo's offscreen renderer draws a small frame in a few milliseconds on a CPU; NumPy discs draw a few hundred points a frame
- Evidence (limits, row): ops.py OPS['dataset.render'] params and guidance
- Evidence (instead, row): ops.py OPS['dataset.labels'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row dataset.render: writes out/report.json
- uses [PNG](../format/png.md) (`format:png`): ops.py row dataset.render: writes out/sheet.png
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): ops.py row dataset.render: its guidance names mujoco

## Linked from

- [render-box-demonstration-generation](../skill/render-box-demonstration-generation.md) (`skill:render-box-demonstration-generation`) uses this
- [render-box-imitation-learning-from-demonstrations](../skill/render-box-imitation-learning-from-demonstrations.md) (`skill:render-box-imitation-learning-from-demonstrations`) uses this
- [render-box-synthetic-dataset-with-labels](../skill/render-box-synthetic-dataset-with-labels.md) (`skill:render-box-synthetic-dataset-with-labels`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [MuJoCo documentation, Python bindings: rendering (mujoco.Renderer)](https://mujoco.readthedocs.io/en/stable/python.html#rendering) · Reviewed 2026-12-14 · dataset.render sets each recorded state and draws it with MuJoCo's offscreen renderer.
  **Limit** · Draws the model's own materials and lights; no randomised textures or lens effects.
- [van der Walt and Smith (2015), A Better Default Colormap for Matplotlib (viridis)](https://bids.github.io/colormap/) · Reviewed 2026-12-14 · dataset.render maps fields through viridis, perceptually even and fixed over the run.
  **Limit** · Nine stops interpolated linearly, close to but not the full 256-entry table.
