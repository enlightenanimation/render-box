# image.detect

Render Box operation · `op:image.detect`

Text-prompted object detection with Grounding DINO tiny: labels are short phrases ("a red car"); writes out/detections.json (boxes in pixels, scores, labels) and out/annotated.png.

- Source: ops.py (OPS['image.detect'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: find objects, image.detect, object detection, 目标检测

## Guidance

Text-prompted object detection with Grounding DINO tiny: labels are short phrases ("a red car"); writes out/detections.json (boxes in pixels, scores, labels) and out/annotated.png. For several images or clips, open a session of this op (op_family = the op's name): it loads the models once and each session call names its own inputs and params; close it as soon as you are done, since a session bills each second it is held. The loaded scene, or the loaded models, stay warm on their machine after a call: the next call of the same scene or models from the same workspace starts there, skipping the load, and a call's items (a long frame range is split into items) go through it one after another, so each machine the call uses loads it once. It stays warm 60 seconds after a call; where the call's limits take keep_warm_s it sets that time, 0 to 900, 0 for none (each call then loads it again), and the latest any call asked for wins. A warm one is released first when every machine is taken and a job waits for one. The result's warm field says what was loaded, reused and kept until when. With keep_warm_s 0, nothing is kept warm and a call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 2 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for text-prompted boxes in a picture. Not for pixel masks: use image.segment.

## Choice

- Best for: text-prompted boxes in a picture
- Not for: pixel masks
- Instead: `image.segment`
- Costs: cpu on cpu, start 45.0 s, 6 s per image (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a ; wall 900 s
- Model: Grounding DINO tiny
- Evidence (best_for, row): ops.py OPS['image.detect'] guidance
- Evidence (costs, estimate): design estimate for Grounding DINO tiny on 16 vCPU
- Evidence (limits, row): ops.py OPS['image.detect'] params and guidance
- Evidence (instead, row): ops.py OPS['image.segment'] guidance
- Empty for want of evidence: costs_measured, practitioner_link

## Links

- uses [boxes](../tool/boxes.md) (`tool:boxes`): ops.py row image.detect: its guidance names boxes
- uses [grounding-dino-tiny](../tool/grounding-dino-tiny.md) (`tool:grounding-dino-tiny`): ops.py row image.detect: its guidance names Grounding DINO

## Linked from

- [WeVisOne-VL](../model/tencent--wevisone-vl-4b.md) (`model:tencent/wevisone-vl-4b`) alternative to this
- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this
- [render-box-detect-track-depth](../skill/render-box-detect-track-depth.md) (`skill:render-box-detect-track-depth`) uses this
- [render-box-key-art-poster-and-cover-still](../skill/render-box-key-art-poster-and-cover-still.md) (`skill:render-box-key-art-poster-and-cover-still`) uses this
- [render-box-social-short-with-captions](../skill/render-box-social-short-with-captions.md) (`skill:render-box-social-short-with-captions`) uses this
- [render-box-templated-batch-video](../skill/render-box-templated-batch-video.md) (`skill:render-box-templated-batch-video`) uses this
- [render-box-vision-measure](../skill/render-box-vision-measure.md) (`skill:render-box-vision-measure`) uses this
- [render-studio-look-dev](../skill/render-studio-look-dev.md) (`skill:render-studio-look-dev`) uses this
- [render-studio-storyboard](../skill/render-studio-storyboard.md) (`skill:render-studio-storyboard`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Grounding DINO Tiny checkpoint](https://huggingface.co/IDEA-Research/grounding-dino-tiny) · Reviewed 2026-12-12 · image.detect runs Grounding DINO Tiny on a still with short label phrases. The worker returns ranked pixel boxes, labels and scores in detections.json plus an annotated PNG.
  **Limit** · The checkpoint identifies a detector. A box can contain background, and a query may yield no boxes.
- [Transformers grounded object detection postprocessing](https://huggingface.co/docs/transformers/model_doc/grounding-dino) · Reviewed 2026-12-12 · image.detect passes box_threshold and text_threshold to grounded postprocessing, defaulting to 0.35 and 0.25. The supplied target size restores source-pixel coordinates.
  **Limit** · These are detection and phrase thresholds. They do not calibrate the chance that a detected object is correct.
- [Grounding DINO open-set detection paper](https://arxiv.org/abs/2303.05499) · Reviewed 2026-12-12 · image.detect uses language-conditioned object localization. The paper explains the link between image regions and text that supports querying with short phrases.
  **Limit** · Published detection results depend on checkpoint, labels and benchmark. They do not measure the Tiny wrapper on a caller’s still.
