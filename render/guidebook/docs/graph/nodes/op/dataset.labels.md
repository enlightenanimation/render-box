# dataset.labels

Render Box operation · `op:dataset.labels`

Writes a labelled picture set from one MuJoCo model (MJCF .xml, its meshes as further inputs), for training a detector, a segmenter or a pose estimator.

- Source: ops.py (OPS['dataset.labels'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: dataset.labels, 标注图片数据集

## Guidance

Writes a labelled picture set from one MuJoCo model (MJCF .xml, its meshes as further inputs), for training a detector, a segmenter or a pose estimator. A picture is one state seen by one of the model's named cameras (cameras, default all, at most 8) at size ([width, height], default 320 x 240, at most 640 x 480). The states are a recipe drawn here: scatter [x min, y min, x max, y max, z] drops every free body at a uniform place in that box with a uniform turn about the vertical, settle_steps (default 500) of physics settle it, and count scenes (default 8) are made from seed, scene i from seed and i alone. Or they come from trace, out/rows.npz of physics.run: take samples (default) is count evenly spaced samples of row, take rows the last sample of each of the first count rows. With neither, the model's initial state. The labelled objects are the bodies named in objects, else every body on a free joint, each with everything attached below it; parts true makes every body below them its own object, which is part segmentation. Labels are computed, not drawn: one ray a pixel through MuJoCo's ray caster gives the object and the depth at every pixel, and a second pass an object alone gives its whole outline, so each object has its visible mask, visible and whole boxes, visible share, and its pose in the camera's frame; an object under min_pixels (default 4) visible pixels is listed but not annotated. Hinge and slide joints of an object are labelled with their axis, anchor, value and range. out/dataset.zip holds images/ (colour, MuJoCo's renderer; rgb false leaves them out), masks/ (16-bit object numbers), depth/ (16-bit millimetres) and labels.json, and the forms asked (forms, default all): coco.json (boxes and run-length masks), labels/ with data.yaml (YOLO boxes) and bop/000000/ (a BOP scene: rgb, depth, mask_visib, scene_camera.json, scene_gt.json, scene_gt_info.json, poses in millimetres; the object's frame is its body frame, and no models folder is written). out/recipe.json records the recipe, the model's hash and labels_hash, which covers labels, masks and depth and is the same on every machine; the colour pictures are the machine's renderer's. Geoms in groups 3 to 5 are not drawn and not labelled. Up to 1,024 pictures and 64 objects a call. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 2 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for labelled pictures from one MuJoCo model. Not for drawing a recorded dataset: use dataset.render.

## Choice

- Best for: labelled pictures from one MuJoCo model
- Not for: drawing a recorded dataset
- Instead: `dataset.render`
- Costs: cpu on cpu, start 45.0 s, 20.0 s per call (estimate)
- Limits: A picture is one state seen by one of the model's named cameras (cameras, default all, at most 8) at size ([width, height], default 320 x 24; Up to 1,024 pictures and 64 objects a call; each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a ; wall 1800 s
- Evidence (best_for, row): ops.py OPS['dataset.labels'] guidance
- Evidence (costs, estimate): design estimate, not a live call: one ray a pixel and one more pass an object, at 320 x 240 with four objects about 0.4 M rays a picture, and 64 pictures are ta
- Evidence (limits, row): ops.py OPS['dataset.labels'] params and guidance
- Evidence (instead, row): ops.py OPS['dataset.render'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row dataset.labels: writes out/labels.json
- uses [boxes](../tool/boxes.md) (`tool:boxes`): ops.py row dataset.labels: its guidance names boxes
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): ops.py row dataset.labels: its guidance names mujoco

## Linked from

- [render-box-sensor-simulation](../skill/render-box-sensor-simulation.md) (`skill:render-box-sensor-simulation`) uses this
- [render-box-synthetic-dataset-with-labels](../skill/render-box-synthetic-dataset-with-labels.md) (`skill:render-box-synthetic-dataset-with-labels`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [COCO: data format](https://cocodataset.org/#format-data) · Reviewed 2026-12-14 · dataset.labels writes coco.json with images, categories and annotations that carry a box, an area and a run-length mask.
  **Limit** · Masks are written as uncompressed run-length counts, which the reference reader accepts; no polygon form, keypoints or captions are written, and no reference reader has loaded a set made here.
- [BOP toolkit: format of the BOP datasets](https://github.com/thodan/bop_toolkit/blob/master/docs/bop_datasets_format.md) · Reviewed 2026-12-14 · dataset.labels writes a BOP scene: rgb, depth, mask_visib, scene_camera.json, scene_gt.json and scene_gt_info.json, with poses in millimetres in the OpenCV camera frame.
  **Limit** · The scene folder carries no models folder and no models_info.json: the object's frame is its MuJoCo body frame, so the BOP toolkit's pose-error functions need the meshes added by the caller.
