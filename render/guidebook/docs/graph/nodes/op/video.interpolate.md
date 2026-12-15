# video.interpolate

Render Box operation · `op:video.interpolate`

Doubles or quadruples a clip's frame rate by drawing the frames between (FILM, Apache-2.0), on a GPU machine when one is free and on CPU, slowly, otherwise.

- Source: ops.py (OPS['video.interpolate'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · g4, l4
- Also called: frame interpolation, slow motion, video.interpolate, 视频插帧
- 'frame interpolation' also names, in rank order: `repo:monzikwastaken/framegen`

## Guidance

Doubles or quadruples a clip's frame rate by drawing the frames between (FILM, Apache-2.0), on a GPU machine when one is free and on CPU, slowly, otherwise. factor is 2 (default) or 4; the length and the sound stay. Writes out/interpolated.mp4 and out/report.json with flicker (brightness change between neighbouring frames, source against output, and steady true or false, each made frame read against its nearer source frame). For slow motion, then retime with ffmpeg.run. Cut at shot changes first: it would blend the two shots. Very fast motion and spinning wheels can smear. At most max_frames input frames (default 300). This image's default video is H.264 (x264) with AAC in MP4. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for doubling or quadrupling frame rate. Not for more pixels: use video.upscale.

## Choice

- Best for: doubling or quadrupling frame rate
- Not for: more pixels
- Instead: `video.upscale`
- Costs: cpu on g4, l4, start 45.0 s, 19.0 s per input_second (measured), 8 GiB VRAM
- Limits: At most max_frames input frames (default 300); wall 3600 s
- Model: FILM
- Evidence (best_for, row): ops.py OPS['video.interpolate'] guidance
- Evidence (costs, farm): live 12-01 on one L4 (with 3XL's 16 vCPU): 47 new 720p frames in 38 s on a machine just made
- Evidence (limits, row): ops.py OPS['video.interpolate'] params and guidance
- Evidence (instead, row): ops.py OPS['video.upscale'] guidance
- Empty for want of evidence: practitioner_link

## Linked from

- [ToonCrafter](../repo/doubiiu--tooncrafter.md) (`repo:doubiiu/tooncrafter`) alternative to this
- [render-box-broll-and-plates](../skill/render-box-broll-and-plates.md) (`skill:render-box-broll-and-plates`) uses this
- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this
- [render-box-explainer-film-of-a-simulation](../skill/render-box-explainer-film-of-a-simulation.md) (`skill:render-box-explainer-film-of-a-simulation`) uses this
- [render-box-shots-from-storyboard](../skill/render-box-shots-from-storyboard.md) (`skill:render-box-shots-from-storyboard`) uses this
- [render-box-simulation-study](../skill/render-box-simulation-study.md) (`skill:render-box-simulation-study`) uses this
- [render-pipeline-anime-studio](../skill/render-pipeline-anime-studio.md) (`skill:render-pipeline-anime-studio`) uses this
- [render-pipeline-cut-out-2d](../skill/render-pipeline-cut-out-2d.md) (`skill:render-pipeline-cut-out-2d`) uses this
- [render-pipeline-stop-motion](../skill/render-pipeline-stop-motion.md) (`skill:render-pipeline-stop-motion`) uses this
- [render-studio-grade-deliver](../skill/render-studio-grade-deliver.md) (`skill:render-studio-grade-deliver`) uses this
- [Footage with VFX](../style/footage-with-vfx.md) (`style:footage-with-vfx`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [FILM paper](https://arxiv.org/abs/2202.04901) · Reviewed 2026-12-12 · For video.interpolate, withhold true intermediate frames from high-frame-rate footage and score reconstruction at their timestamps.
  **Limit** · Inspect disocclusions, thin edges and shot boundaries separately. Averaging with unchanged input frames inflates apparent performance.
