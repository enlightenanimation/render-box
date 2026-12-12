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

Text-prompted object detection with Grounding DINO tiny: labels are short phrases ("a red car"); writes out/detections.json (boxes in pixels, scores, labels) and out/annotated.png. For several images or clips, open a session of this op (op_family = the op's name): it loads the models once and each session call names its own inputs and params; close it as soon as you are done, since a session bills each second it is held. The loaded scene, or the loaded models, stay warm on their machine after a call: the next call of the same scene or models from the same workspace starts there, skipping the load, and a call's items (a long frame range is split into items) go through it one after another, so each machine the call uses loads it once. It stays warm 60 seconds after a call; where the call's limits take keep_warm_s it sets that time, 0 to 900, 0 for none (each call then loads it again), and the latest any call asked for wins. A warm one is released first when every machine is taken and a job waits for one. The result's warm field says what was loaded, reused and kept until when. With keep_warm_s 0, nothing is kept warm and a call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 2 seats, so send many files or variants as one call with items, or as calls started together. State: reads. It writes only reports and metrics, never world source; a report kept in a world belongs to the version it read. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [grounding-dino-tiny](../tool/grounding-dino-tiny.md) (`tool:grounding-dino-tiny`): ops.py row image.detect: its guidance names Grounding DINO

## Linked from

- [WeVisOne-VL](../model/tencent--wevisone-vl-4b.md) (`model:tencent/wevisone-vl-4b`) alternative to this
- [render-box-detect-track-depth](../skill/render-box-detect-track-depth.md) (`skill:render-box-detect-track-depth`) uses this
- [render-box-vision-measure](../skill/render-box-vision-measure.md) (`skill:render-box-vision-measure`) uses this
- [render-studio-look-dev](../skill/render-studio-look-dev.md) (`skill:render-studio-look-dev`) uses this
- [render-studio-storyboard](../skill/render-studio-storyboard.md) (`skill:render-studio-storyboard`) uses this
