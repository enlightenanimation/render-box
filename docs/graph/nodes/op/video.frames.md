# video.frames

Render Box operation · `op:video.frames`

Samples frames from a video: every_s seconds, count frames spread evenly, or one frame at each second in times, in the order given (at most 120), as out/frame_NNNN.<png|jpeg>, optionally scaled to width; sheet adds out/sheet.<format>, a...

- Source: ops.py (OPS['video.frames'])
- Status: offered
- State: files
- Operation version 2
- Eligible workers in preference order · cpu
- Also called: extract frames, frame sampling, video.frames, 提取视频帧, 视频抽帧

## Guidance

Samples frames from a video: every_s seconds, count frames spread evenly, or one frame at each second in times, in the order given (at most 120), as out/frame_NNNN.<png|jpeg>, optionally scaled to width; sheet adds out/sheet.<format>, a contact sheet of them in columns. A time at or past the video's end fails the call by name. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. File in, file out, with no recipe in a world: a kept output is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Linked from

- [Direct a code-built motion film by beats and gate it on measured frames](../method/direct-code-motion-film-with-frame-measured-gates.md) (`method:direct-code-motion-film-with-frame-measured-gates`) uses this
- [Replace a banned object with the wanted camera move](../method/replace-a-banned-object-with-the-wanted-camera-move.md) (`method:replace-a-banned-object-with-the-wanted-camera-move`) uses this
- [render-box-manim](../skill/render-box-manim.md) (`skill:render-box-manim`) uses this
- [render-box-read-text](../skill/render-box-read-text.md) (`skill:render-box-read-text`) uses this
- [render-box-timefunc](../skill/render-box-timefunc.md) (`skill:render-box-timefunc`) uses this
- [render-box-vision-measure](../skill/render-box-vision-measure.md) (`skill:render-box-vision-measure`) uses this
- [render-studio-animatic](../skill/render-studio-animatic.md) (`skill:render-studio-animatic`) uses this
- [render-studio-edit](../skill/render-studio-edit.md) (`skill:render-studio-edit`) uses this
- [render-studio-frames-are-film](../skill/render-studio-frames-are-film.md) (`skill:render-studio-frames-are-film`) uses this
- [render-studio-grade-deliver](../skill/render-studio-grade-deliver.md) (`skill:render-studio-grade-deliver`) uses this
- [render-studio-shots](../skill/render-studio-shots.md) (`skill:render-studio-shots`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [FFmpeg sampling and seeking](https://ffmpeg.org/ffmpeg.html#Main-options) · Reviewed 2026-12-12 · video.frames — Choose explicit source times, an interval or an evenly distributed count. Use a sheet to compare framing.
  **Limit** · A sparse sheet cannot prove continuity or exact boundaries. Decode the relevant interval if a cut matters.
