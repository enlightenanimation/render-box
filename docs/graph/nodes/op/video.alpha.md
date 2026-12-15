# video.alpha

Render Box operation · `op:video.alpha`

Writes a clip that keeps its alpha channel, for an overlay a page or an editor lays over other pictures.

- Source: ops.py (OPS['video.alpha'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: video.alpha, 透明通道视频

## Guidance

Writes a clip that keeps its alpha channel, for an overlay a page or an editor lays over other pictures. video is a source that already has alpha, or a fill that matte (a grey clip of the same size and length: white is solid) cuts out. container webm (default) is VP9 with alpha, which browsers play (crf default 30); mov is ProRes 4444, which editors read. Writes out/alpha.webm or out/alpha.mov with no sound. A source without alpha and no matte comes out fully solid: check a frame with video.frames first. This image's default video is H.264 (x264) with AAC in MP4. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for clips that keep an alpha channel for overlay. Not for finding the matte: use video.remove_background.

## Choice

- Best for: clips that keep an alpha channel for overlay
- Not for: finding the matte
- Instead: `video.remove_background`
- Costs: cpu on cpu, start 45.0 s, 2.0 s per input_second (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 3600 s
- Evidence (best_for, row): ops.py OPS['video.alpha'] guidance
- Evidence (costs, estimate): design estimate, not a live call: a VP9 encode with an alpha plane at 1080p
- Evidence (limits, row): ops.py OPS['video.alpha'] params and guidance
- Evidence (instead, row): ops.py OPS['video.remove_background'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Linked from

- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this
- [render-box-vfx-shot-on-footage](../skill/render-box-vfx-shot-on-footage.md) (`skill:render-box-vfx-shot-on-footage`) uses this
- [render-pipeline-vfx-shot](../skill/render-pipeline-vfx-shot.md) (`skill:render-pipeline-vfx-shot`) uses this
- [render-studio-grade-deliver](../skill/render-studio-grade-deliver.md) (`skill:render-studio-grade-deliver`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [FFmpeg alphamerge filter](https://ffmpeg.org/ffmpeg-filters.html#alphamerge) · Reviewed 2026-12-13 · video.alpha cuts a fill with a grey matte through alphamerge, then encodes VP9 with an alpha plane or ProRes 4444.
  **Limit** · The filter reads the matte's brightness only. A source with no alpha and no matte comes out solid, and players differ in whether they honour VP9 alpha.
