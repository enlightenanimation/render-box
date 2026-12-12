# video.segment

Render Box operation · `op:video.segment`

Tracks objects through a video with SAM 2.1 small: prompt one frame (default 0) by labels or a prompts JSON as image.segment (a label can bring back only the head of someone half hidden, where a box round all of them, or a point on each...

- Source: ops.py (OPS['video.segment'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · g4, l4, cpu
- Also called: track a mask, video rotoscoping, video.segment, 视频分割, 跟踪遮罩

## Guidance

Tracks objects through a video with SAM 2.1 small: prompt one frame (default 0) by labels or a prompts JSON as image.segment (a label can bring back only the head of someone half hidden, where a box round all of them, or a point on each part that shows, brings back the rest; the numbers are the clip's own pixels at any size); writes out/mask_NN.mp4 (white keeps) and out/cutout_NN.webm (VP9 with alpha) per object and out/objects.json, at most 1280 px on the long side. At most max_frames frames from the start (default 120, at most 240); a CPU machine took about 2.4 s a frame for two objects at 720p and an L4 about 0.9 s, so trim long clips first. For several images or clips, open a session of this op (op_family = the op's name): it loads the models once and each session call names its own inputs and params; close it as soon as you are done, since a session bills each second it is held. This image's default video is H.264 (x264) with AAC in MP4. The loaded scene, or the loaded models, stay warm on their machine after a call: the next call of the same scene or models from the same workspace starts there, skipping the load, and a call's items (a long frame range is split into items) go through it one after another, so each machine the call uses loads it once. It stays warm 60 seconds after a call; where the call's limits take keep_warm_s it sets that time, 0 to 900, 0 for none (each call then loads it again), and the latest any call asked for wins. A warm one is released first when every machine is taken and a job waits for one. The result's warm field says what was loaded, reused and kept until when. State: files. File in, file out, with no recipe in a world: a kept output is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [sam2.1-hiera-small](../tool/sam2-1-hiera-small.md) (`tool:sam2-1-hiera-small`): ops.py row video.segment: its guidance names SAM 2.1

## Linked from

- [Track mattes from VLM-named objects with SAM3](../method/track-mattes-from-vlm-named-objects-with-sam3.md) (`method:track-mattes-from-vlm-named-objects-with-sam3`) alternative to this
- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this
- [render-box-detect-track-depth](../skill/render-box-detect-track-depth.md) (`skill:render-box-detect-track-depth`) uses this
- [render-box-identity](../skill/render-box-identity.md) (`skill:render-box-identity`) uses this
- [render-box-real2sim](../skill/render-box-real2sim.md) (`skill:render-box-real2sim`) uses this
- [render-box-vision-measure](../skill/render-box-vision-measure.md) (`skill:render-box-vision-measure`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [SAM 2 video segmentation](https://arxiv.org/html/2408.00714v2) · Reviewed 2026-12-12 · video.segment — Memory attention conditions later predictions on earlier masks and prompted frames. Choose a representative frame and inspect propagation when the subject disappears or crosses another object.
  **Limit** · The paper describes SAM 2. The worker targets SAM 2.1 Small and takes labels or a prompts file for one frame. The upstream interactive editor is separate.
- [SAM 2.1 checkpoints and video predictor](https://github.com/facebookresearch/sam2) · Reviewed 2026-12-12 · video.segment — The upstream project supplies the 2.1 checkpoints and a video predictor. Confirm the local Small model name, prompt schema and frame bounds.
  **Limit** · Check the available model and eligible machine types before estimating latency. The contract allows CPU and GPU workers, with up to eight objects and 240 frames.
