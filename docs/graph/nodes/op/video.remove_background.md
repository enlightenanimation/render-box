# video.remove_background

Render Box operation · `op:video.remove_background`

Background removal through a whole clip with rembg (the models image.remove_background runs on a still), on CPU.

- Source: ops.py (OPS['video.remove_background'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: video.remove_background, 整段视频抠背景

## Guidance

Background removal through a whole clip with rembg (the models image.remove_background runs on a still), on CPU. video is one shot of at most max_frames frames (default 300, never more than 900). The matte is drawn on every frame and steadied by the median of steady_frames neighbouring mattes (default 3; 1 turns it off), so an edge that blinks for one frame is dropped. Writes out/matte.mp4 (grey, white is the subject), out/cutout.mp4 (the subject over flat green, with the source's sound) and out/report.json: frames, model and flicker (the matte's change between neighbouring frames near its edge, drawn a frame at a time against the output, and steady). For a clip that keeps its alpha give the source and out/matte.mp4 to video.alpha. Limits: no temporal matting model, so fine hair can still shimmer, and a fast edge lags up to steady_frames//2 frames. One still: image.remove_background. This image's default video is H.264 (x264) with AAC in MP4. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 2 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for background removal through a clip. Not for soft hair edges: use video.matte_refine.

## Choice

- Best for: background removal through a clip
- Not for: soft hair edges
- Instead: `video.matte_refine`
- Costs: cpu on cpu, start 45.0 s, 250.0 s per input_second (estimate)
- Limits: video is one shot of at most max_frames frames (default 300, never more than 900); no temporal matting model, so fine hair can still shimmer, and a fast edge lags up to steady_frames//2 frames; each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a ; wall 3600 s
- Model: BiRefNet general
- Evidence (best_for, row): ops.py OPS['video.remove_background'] guidance
- Evidence (costs, estimate): design estimate, not a live call: image.remove_background's 10 s design figure for BiRefNet general on one picture, once a frame at 25 frames a second; lite and
- Evidence (limits, row): ops.py OPS['video.remove_background'] params and guidance
- Evidence (instead, row): ops.py OPS['video.matte_refine'] guidance
- Empty for want of evidence: costs_measured, practitioner_link

## Links

- uses [rembg](../tool/rembg.md) (`tool:rembg`): ops.py row video.remove_background: its guidance names rembg

## Linked from

- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this
- [render-pipeline-vfx-shot](../skill/render-pipeline-vfx-shot.md) (`skill:render-pipeline-vfx-shot`) uses this
- [render-studio-plate-matchmove](../skill/render-studio-plate-matchmove.md) (`skill:render-studio-plate-matchmove`) uses this
- [High-key studio white](../style/high-key-studio-white.md) (`style:high-key-studio-white`) uses this
- [High-key portrait](../style/high-key-studio-white--high-key-portrait.md) (`style:high-key-studio-white/high-key-portrait`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [BiRefNet paper](https://arxiv.org/abs/2401.03407) · Reviewed 2026-12-12 · For video.remove_background, the same checkpoint draws each frame's matte; keep the model, resize policy and steady_frames in any baseline and read the matte's change between frames near its edge.
  **Limit** · The paper scores single images. It says nothing about steadiness over time: video.remove_background steadies the per-frame matte by a per-pixel median, not a learned temporal model.
- [MODNet paper](https://arxiv.org/abs/2011.11961) · Reviewed 2026-12-12 · For video.remove_background, MODNet's paper is a reference for temporal matting stability: compare the steadied matte's flicker against a matting method that uses neighbouring frames.
  **Limit** · MODNet is not a model setting of this operation; it is a comparison, not what runs.
