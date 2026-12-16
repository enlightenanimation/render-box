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

Tracks objects through a video with SAM 2.1 small: prompt one frame (default 0) by labels or a prompts JSON as image.segment (a label can bring back only the head of someone half hidden, where a box round all of them, or a point on each part that shows, brings back the rest; the numbers are the clip's own pixels at any size); writes out/mask_NN.mp4 (white keeps) and out/cutout_NN.webm (VP9 with alpha) per object and out/objects.json, at most 1280 px on the long side. At most max_frames frames from the start (default 120, at most 240); a CPU machine took about 2.4 s a frame for two objects at 720p and an L4 about 0.9 s, so trim long clips first. For several images or clips, open a session of this op (op_family = the op's name): it loads the models once and each session call names its own inputs and params; close it as soon as you are done, since a session bills each second it is held. This image's default video is H.264 (x264) with AAC in MP4. The loaded scene, or the loaded models, stay warm on their machine after a call: the next call of the same scene or models from the same workspace starts there, skipping the load, and a call's items (a long frame range is split into items) go through it one after another, so each machine the call uses loads it once. It stays warm 60 seconds after a call; where the call's limits take keep_warm_s it sets that time, 0 to 900, 0 for none (each call then loads it again), and the latest any call asked for wins. A warm one is released first when every machine is taken and a job waits for one. The result's warm field says what was loaded, reused and kept until when. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for tracking prompted objects through a clip. Not for a single still: use image.segment.

## Choice

- Best for: tracking prompted objects through a clip
- Not for: a single still
- Instead: `image.segment`
- Costs: cpu on g4, l4, cpu, start 45.0 s, 2.4 s per frame (measured), 6 GiB VRAM
- Limits: json, at most 1280 px on the long side; At most max_frames frames from the start (default 120, at most 240); wall 3600 s
- Model: SAM 2.1 small
- Evidence (best_for, row): ops.py OPS['video.segment'] guidance
- Evidence (costs, farm): live 12-01 on 3XL's 16 vCPU (a t2d-standard-16): 96 frames of 720p, two objects, about 233 s after a 14 s load; an L4 took 83 s for the same 96 frames
- Evidence (limits, row): ops.py OPS['video.segment'] params and guidance
- Evidence (instead, row): ops.py OPS['image.segment'] guidance
- Empty for want of evidence: practitioner_link

## Links

- uses [sam2.1-hiera-small](../tool/sam2-1-hiera-small.md) (`tool:sam2-1-hiera-small`): ops.py row video.segment: its guidance names SAM 2.1

## Linked from

- [Track mattes from VLM-named objects with SAM3](../method/track-mattes-from-vlm-named-objects-with-sam3.md) (`method:track-mattes-from-vlm-named-objects-with-sam3`) alternative to this
- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this
- [render-box-detect-track-depth](../skill/render-box-detect-track-depth.md) (`skill:render-box-detect-track-depth`) uses this
- [render-box-identity](../skill/render-box-identity.md) (`skill:render-box-identity`) uses this
- [render-box-real-to-sim-reconstruction](../skill/render-box-real-to-sim-reconstruction.md) (`skill:render-box-real-to-sim-reconstruction`) uses this
- [render-box-real-to-sim-reconstruction-and-scene-capture](../skill/render-box-real-to-sim-reconstruction-and-scene-capture.md) (`skill:render-box-real-to-sim-reconstruction-and-scene-capture`) uses this
- [render-box-real2sim](../skill/render-box-real2sim.md) (`skill:render-box-real2sim`) uses this
- [render-box-scene-with-people](../skill/render-box-scene-with-people.md) (`skill:render-box-scene-with-people`) uses this
- [render-box-screen-or-sign-replacement](../skill/render-box-screen-or-sign-replacement.md) (`skill:render-box-screen-or-sign-replacement`) uses this
- [render-box-social-short-with-captions](../skill/render-box-social-short-with-captions.md) (`skill:render-box-social-short-with-captions`) uses this
- [render-box-vfx-shot-on-footage](../skill/render-box-vfx-shot-on-footage.md) (`skill:render-box-vfx-shot-on-footage`) uses this
- [render-box-vision-measure](../skill/render-box-vision-measure.md) (`skill:render-box-vision-measure`) uses this
- [render-pipeline-led-wall-virtual-production](../skill/render-pipeline-led-wall-virtual-production.md) (`skill:render-pipeline-led-wall-virtual-production`) uses this
- [render-pipeline-stop-motion](../skill/render-pipeline-stop-motion.md) (`skill:render-pipeline-stop-motion`) uses this
- [render-pipeline-vfx-shot](../skill/render-pipeline-vfx-shot.md) (`skill:render-pipeline-vfx-shot`) uses this
- [render-studio-grade-deliver](../skill/render-studio-grade-deliver.md) (`skill:render-studio-grade-deliver`) uses this
- [render-studio-plate-matchmove](../skill/render-studio-plate-matchmove.md) (`skill:render-studio-plate-matchmove`) uses this
- [render-studio-virtual-production](../skill/render-studio-virtual-production.md) (`skill:render-studio-virtual-production`) uses this
- [Constructivist poster](../style/constructivist-poster.md) (`style:constructivist-poster`) uses this
- [Photomontage cut-out](../style/constructivist-poster--photomontage-cutout.md) (`style:constructivist-poster/photomontage-cutout`) uses this
- [Footage with VFX](../style/footage-with-vfx.md) (`style:footage-with-vfx`) uses this
- [Clean-up and removal](../style/footage-with-vfx--clean-up-and-removal.md) (`style:footage-with-vfx/clean-up-and-removal`) uses this
- [Green screen into a 3D set](../style/footage-with-vfx--green-screen-into-a-3d-set.md) (`style:footage-with-vfx/green-screen-into-a-3d-set`) uses this
- [Sky replacement](../style/footage-with-vfx--sky-replacement.md) (`style:footage-with-vfx/sky-replacement`) uses this
- [Hand-drawn sketch and doodle](../style/hand-drawn-sketch-and-doodle.md) (`style:hand-drawn-sketch-and-doodle`) uses this
- [Infrared false-colour photo](../style/infrared-false-colour-photo.md) (`style:infrared-false-colour-photo`) uses this
- [Dreamy infrared portrait](../style/infrared-false-colour-photo--dreamy-infrared-portrait.md) (`style:infrared-false-colour-photo/dreamy-infrared-portrait`) uses this
- [Limited palette and noir](../style/limited-palette-and-noir.md) (`style:limited-palette-and-noir`) uses this
- [Paper, collage, clay and stop-motion](../style/paper-collage-clay-and-stop-motion.md) (`style:paper-collage-clay-and-stop-motion`) uses this
- [Pen-and-ink and engraving](../style/pen-and-ink-and-engraving.md) (`style:pen-and-ink-and-engraving`) uses this
- [Thermal and X-ray imaging](../style/thermal-and-x-ray-imaging.md) (`style:thermal-and-x-ray-imaging`) uses this
- [Toon and cel](../style/toon-and-cel.md) (`style:toon-and-cel`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [SAM 2 video segmentation](https://arxiv.org/html/2408.00714v2) · Reviewed 2026-12-12 · video.segment — Memory attention conditions later predictions on earlier masks and prompted frames. Choose a representative frame and inspect propagation when the subject disappears or crosses another object.
  **Limit** · The paper describes SAM 2. The worker targets SAM 2.1 Small and takes labels or a prompts file for one frame. The upstream interactive editor is separate.
- [SAM 2.1 checkpoints and video predictor](https://github.com/facebookresearch/sam2) · Reviewed 2026-12-12 · video.segment — The upstream project supplies the 2.1 checkpoints and a video predictor. Confirm the local Small model name, prompt schema and frame bounds.
  **Limit** · Check the available model and eligible machine types before estimating latency. The contract allows CPU and GPU workers, with up to eight objects and 240 frames.
