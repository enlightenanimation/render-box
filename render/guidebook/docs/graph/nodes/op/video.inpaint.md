# video.inpaint

Render Box operation · `op:video.inpaint`

Removes what a mask marks from a whole clip, with LaMa (Apache-2.0, the model image.inpaint runs on a still), on CPU.

- Source: ops.py (OPS['video.inpaint'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: video.inpaint, 视频去除物体

## Guidance

Removes what a mask marks from a whole clip, with LaMa (Apache-2.0, the model image.inpaint runs on a still), on CPU. video is the clip (one shot, at most max_frames frames, default 300, never more than 900: cut longer clips into shots). mask is a clip of the same size, white on what to remove on each frame (video.segment's out/mask_NN.mp4 follows an object through the shot), or one still mask held for the whole clip (a fixed logo, a sensor spot); it is grown by grow pixels (default 4). The hole is followed through the clip, cut with margin (default 0.5 of its size) so the model sees its surroundings, filled on every frame that has it, steadied over steady_frames neighbouring frames (default 3; 1 turns it off) and put back inside the grown hole only; the sound is the source's. Writes out/removed.mp4 and out/report.json: frames_changed, flicker (the change between neighbouring frames inside the cut against outside it, for the source and the output, and steady true or false), hole_px_max and outside_hole_max_abs_diff (0 means every pixel outside the grown hole is the source's, read before the encode). Limits: the fill is invented a frame at a time and steadied by averaging, not by following the background's motion, so a hole over moving or parallax background can swim: steady the shot first (video.stabilize) or use a clean plate; the model draws 512 pixels across the cut, so a hole over about 250 pixels wide looks soft; a shadow or reflection the mask leaves out stays. If steady is false raise steady_frames, and look at the clip in motion either way. Fails on an empty mask or a mask of another size. Built and tested with a stand-in model only: no real clip has run, and its speed is unmeasured. This image's default video is H.264 (x264) with AAC in MP4. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 2 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for removing a masked object through a clip. Not for a single still: use image.inpaint.

## Choice

- Best for: removing a masked object through a clip
- Not for: a single still
- Instead: `image.inpaint`
- Costs: cpu on cpu, start 45.0 s, 75.0 s per input_second (estimate)
- Limits: video is the clip (one shot, at most max_frames frames, default 300, never more than 900; each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a ; wall 3600 s
- Model: LaMa
- Evidence (best_for, row): ops.py OPS['video.inpaint'] guidance
- Evidence (costs, estimate): design estimate, not a live call: one LaMa fill for every frame that has a hole; the only timed figure is the still's, 15 s for one 720p picture with the model'
- Evidence (limits, row): ops.py OPS['video.inpaint'] params and guidance
- Evidence (instead, row): ops.py OPS['image.inpaint'] guidance
- Empty for want of evidence: costs_measured, practitioner_link

## Linked from

- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this
- [render-box-vfx-shot-on-footage](../skill/render-box-vfx-shot-on-footage.md) (`skill:render-box-vfx-shot-on-footage`) uses this
- [render-pipeline-stop-motion](../skill/render-pipeline-stop-motion.md) (`skill:render-pipeline-stop-motion`) uses this
- [render-pipeline-vfx-shot](../skill/render-pipeline-vfx-shot.md) (`skill:render-pipeline-vfx-shot`) uses this
- [render-studio-plate-matchmove](../skill/render-studio-plate-matchmove.md) (`skill:render-studio-plate-matchmove`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [LaMa paper](https://arxiv.org/abs/2109.07161) · Reviewed 2026-12-12 · For video.inpaint, the same model fills each frame's hole; hide a known background behind a moving mask and compare the fill and its change between frames.
  **Limit** · The paper treats single images. It says nothing about steadiness over time: a fill invented a frame at a time can change between frames.
- [Carve LaMa FP32 ONNX model file and SHA-256](https://huggingface.co/Carve/LaMa-ONNX/blob/main/lama_fp32.onnx) · Reviewed 2026-12-12 · video.inpaint reads the same pinned FP32 ONNX file image.inpaint reads, on a 512 pixel cut that follows the hole, and reports flicker inside the cut against outside it.
  **Limit** · The file is the still model. video.inpaint adds no learned motion: it averages neighbouring fills at the same picture position, so a hole over moving background can swim.
