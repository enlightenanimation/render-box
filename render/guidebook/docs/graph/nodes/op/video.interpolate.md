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

Doubles or quadruples a clip's frame rate by drawing the frames between (FILM, Apache-2.0), on a GPU machine when one is free and on CPU, slowly, otherwise. factor is 2 (default) or 4; the length and the sound stay. Writes out/interpolated.mp4 and out/report.json. For slow motion, then retime with ffmpeg.run. Cut at shot changes first: it would blend the two shots. Very fast motion and spinning wheels can smear. At most max_frames input frames (default 300). This image's default video is H.264 (x264) with AAC in MP4. State: files. File in, file out, with no recipe in a world: a kept output is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Linked from

- [ToonCrafter](../repo/doubiiu--tooncrafter.md) (`repo:doubiiu/tooncrafter`) alternative to this
- [render-studio-grade-deliver](../skill/render-studio-grade-deliver.md) (`skill:render-studio-grade-deliver`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [FILM paper](https://arxiv.org/abs/2202.04901) · Reviewed 2026-12-12 · For video.interpolate, withhold true intermediate frames from high-frame-rate footage and score reconstruction at their timestamps.
  **Limit** · Inspect disocclusions, thin edges and shot boundaries separately. Averaging with unchanged input frames inflates apparent performance.
