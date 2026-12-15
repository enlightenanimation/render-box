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

Object segmentation and separation with SAM 2.1 small: prompt by labels (Grounding DINO finds the boxes) or by a prompts JSON input ({"objects": [{"box": [x1,y1,x2,y2]} or {"points": [[x,y]], "point_labels": [1]}]}, or a box and points together for one object, in the picture's pixels; a point label is 1 to keep, 0 to leave out). For someone half hidden, send a box round all of them or a point on each part that shows: a label can bring back the head alone. Writes out/mask_NN.png and out/object_NN.png (the cut-out) per object, and out/objects.json. For several images or clips, open a session of this op (op_family = the op's name): it loads the models once and each session call names its own inputs and params; close it as soon as you are done, since a session bills each second it is held. The loaded scene, or the loaded models, stay warm on their machine after a call: the next call of the same scene or models from the same workspace starts there, skipping the load, and a call's items (a long frame range is split into items) go through it one after another, so each machine the call uses loads it once. It stays warm 60 seconds after a call; where the call's limits take keep_warm_s it sets that time, 0 to 900, 0 for none (each call then loads it again), and the latest any call asked for wins. A warm one is released first when every machine is taken and a job waits for one. The result's warm field says what was loaded, reused and kept until when. With keep_warm_s 0, nothing is kept warm and a call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 2 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for masks of named or prompted objects in a still. Not for tracking through a clip: use video.segment.

## Choice

- Best for: masks of named or prompted objects in a still
- Not for: tracking through a clip
- Instead: `video.segment`
- Costs: cpu on cpu, start 45.0 s, 12 s per image (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a ; wall 1200 s
- Model: SAM 2.1 small
- Evidence (best_for, row): ops.py OPS['image.segment'] guidance
- Evidence (costs, estimate): design estimate for Grounding DINO tiny plus SAM 2.1 small on 16 vCPU
- Evidence (limits, row): ops.py OPS['image.segment'] params and guidance
- Evidence (instead, row): ops.py OPS['video.segment'] guidance
- Empty for want of evidence: costs_measured, practitioner_link

## Links

- uses [boxes](../tool/boxes.md) (`tool:boxes`): ops.py row image.segment: its guidance names boxes
- uses [grounding-dino-tiny](../tool/grounding-dino-tiny.md) (`tool:grounding-dino-tiny`): ops.py row image.segment: its guidance names Grounding DINO
- uses [sam2.1-hiera-small](../tool/sam2-1-hiera-small.md) (`tool:sam2-1-hiera-small`): ops.py row image.segment: its guidance names SAM 2.1

## Linked from

- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this
- [render-box-detect-track-depth](../skill/render-box-detect-track-depth.md) (`skill:render-box-detect-track-depth`) uses this
- [render-box-key-art-poster-and-cover-still](../skill/render-box-key-art-poster-and-cover-still.md) (`skill:render-box-key-art-poster-and-cover-still`) uses this
- [render-box-real-to-sim-reconstruction](../skill/render-box-real-to-sim-reconstruction.md) (`skill:render-box-real-to-sim-reconstruction`) uses this
- [render-box-real-to-sim-reconstruction-and-scene-capture](../skill/render-box-real-to-sim-reconstruction-and-scene-capture.md) (`skill:render-box-real-to-sim-reconstruction-and-scene-capture`) uses this
- [render-box-real2sim](../skill/render-box-real2sim.md) (`skill:render-box-real2sim`) uses this
- [render-box-social-short-with-captions](../skill/render-box-social-short-with-captions.md) (`skill:render-box-social-short-with-captions`) uses this
- [render-studio-assets-matte](../skill/render-studio-assets-matte.md) (`skill:render-studio-assets-matte`) uses this
- [render-studio-grade-deliver](../skill/render-studio-grade-deliver.md) (`skill:render-studio-grade-deliver`) uses this
- [2D cut-out and rigged puppet](../style/2d-cut-out-and-rigged-puppet.md) (`style:2d-cut-out-and-rigged-puppet`) uses this
- [Infrared false-colour photo](../style/infrared-false-colour-photo.md) (`style:infrared-false-colour-photo`) uses this
- [Aerochrome colour](../style/infrared-false-colour-photo--aerochrome-colour.md) (`style:infrared-false-colour-photo/aerochrome-colour`) uses this
- [Limited palette and noir](../style/limited-palette-and-noir.md) (`style:limited-palette-and-noir`) uses this
- [Painted, watercolour and matte](../style/painted-watercolour-and-matte.md) (`style:painted-watercolour-and-matte`) uses this
- [Thermal and X-ray imaging](../style/thermal-and-x-ray-imaging.md) (`style:thermal-and-x-ray-imaging`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [SAM 2.1 Hiera Small checkpoint](https://huggingface.co/facebook/sam2.1-hiera-small) · Reviewed 2026-12-12 · image.segment uses SAM 2.1 Small on a still. Prompt objects accept boxes, positive or negative points, or both. The labels route gets boxes from Grounding DINO.
  **Limit** · max_objects ranges from 1 to 16. A box on only a visible fragment can yield a partial mask. This call has no temporal tracking.
- [Transformers SAM 2 prompt and mask interfaces](https://huggingface.co/docs/transformers/model_doc/sam2) · Reviewed 2026-12-12 · image.segment uses Sam2Processor and Sam2Model to turn supplied pixel coordinates into per-object masks and cutouts. point_labels use 1 for foreground and 0 for background.
  **Limit** · The upstream automatic mask generator is outside this operation. The caller supplies either labels or a prompts file.
- [SAM 2 promptable segmentation paper](https://arxiv.org/abs/2408.00714) · Reviewed 2026-12-12 · image.segment applies the paper’s promptable mask approach to single images. Separate foreground and background points can disambiguate the intended region.
  **Limit** · The release uses the later SAM 2.1 Small checkpoint. Video memory and paper benchmark results are outside the evidence for this still-image call.
