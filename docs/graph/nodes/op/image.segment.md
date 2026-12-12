# image.segment

Render Box operation · `op:image.segment`

Object segmentation and separation with SAM 2.1 small: prompt by labels (Grounding DINO finds the boxes) or by a prompts JSON input ({"objects": [{"box": [x1,y1,x2,y2]} or {"points": [[x,y]], "point_labels": [1]}]}, or a box and points...

- Source: ops.py (OPS['image.segment'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: image.segment, object mask, still segmentation, 图像分割

## Guidance

Object segmentation and separation with SAM 2.1 small: prompt by labels (Grounding DINO finds the boxes) or by a prompts JSON input ({"objects": [{"box": [x1,y1,x2,y2]} or {"points": [[x,y]], "point_labels": [1]}]}, or a box and points together for one object, in the picture's pixels; a point label is 1 to keep, 0 to leave out). For someone half hidden, send a box round all of them or a point on each part that shows: a label can bring back the head alone. Writes out/mask_NN.png and out/object_NN.png (the cut-out) per object, and out/objects.json. For several images or clips, open a session of this op (op_family = the op's name): it loads the models once and each session call names its own inputs and params; close it as soon as you are done, since a session bills each second it is held. The loaded scene, or the loaded models, stay warm on their machine after a call: the next call of the same scene or models from the same workspace starts there, skipping the load, and a call's items (a long frame range is split into items) go through it one after another, so each machine the call uses loads it once. It stays warm 60 seconds after a call; where the call's limits take keep_warm_s it sets that time, 0 to 900, 0 for none (each call then loads it again), and the latest any call asked for wins. A warm one is released first when every machine is taken and a job waits for one. The result's warm field says what was loaded, reused and kept until when. With keep_warm_s 0, nothing is kept warm and a call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 2 seats, so send many files or variants as one call with items, or as calls started together. State: files. File in, file out, with no recipe in a world: a kept output is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [grounding-dino-tiny](../tool/grounding-dino-tiny.md) (`tool:grounding-dino-tiny`): ops.py row image.segment: its guidance names Grounding DINO
- uses [sam2.1-hiera-small](../tool/sam2-1-hiera-small.md) (`tool:sam2-1-hiera-small`): ops.py row image.segment: its guidance names SAM 2.1

## Linked from

- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this
- [render-box-detect-track-depth](../skill/render-box-detect-track-depth.md) (`skill:render-box-detect-track-depth`) uses this
- [render-box-real2sim](../skill/render-box-real2sim.md) (`skill:render-box-real2sim`) uses this
- [render-studio-assets-matte](../skill/render-studio-assets-matte.md) (`skill:render-studio-assets-matte`) uses this
