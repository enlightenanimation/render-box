# media.evidence

Render Box operation · `op:media.evidence`

Reads one video or audio source for analysis with the distribution FFmpeg: out/probe.json (ffprobe), out/cuts.json (the printed source times of every decoded frame, of the first frame of each second, of each scene change over 0.25 and...

- Source: ops.py (OPS['media.evidence'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: black frame detection, media.evidence, video evidence, 黑帧检测

## Guidance

Reads one video or audio source for analysis with the distribution FFmpeg: out/probe.json (ffprobe), out/cuts.json (the printed source times of every decoded frame, of the first frame of each second, of each scene change over 0.25 and of each dense window's quarter-seconds), out/measure.json (each consecutive pair's difference, the texture of each stored frame, a 96 px grey thumbnail a second), out/frames.tar (each stored frame as a JPEG inside 768 px) and out/audio/ (24 kHz mono WAV windows and audio.json). start and end bound the window (seconds); dense lists [from, to] seconds from start to read four times a second; mode audio reads only the sound, mode dense only the dense windows. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 2 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for reading a source's frames, cuts and sound for analysis. Not for stream facts only: use media.probe.

## Choice

- Best for: reading a source's frames, cuts and sound for analysis
- Not for: stream facts only
- Instead: `media.probe`
- Costs: cpu on cpu, start 45.0 s, 0.5 s per input_second (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a ; wall 1800 s
- Evidence (best_for, row): ops.py OPS['media.evidence'] guidance
- Evidence (costs, estimate): design estimate: one 1080p decode with four branches on 16 vCPU and a Pillow measurement of each stored frame
- Evidence (limits, row): ops.py OPS['media.evidence'] params and guidance
- Evidence (instead, row): ops.py OPS['media.probe'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): ops.py row media.evidence: its guidance names ffmpeg

## Linked from

- [render-box-audio](../skill/render-box-audio.md) (`skill:render-box-audio`) uses this
- [render-box-game-trailer-and-store-capsule](../skill/render-box-game-trailer-and-store-capsule.md) (`skill:render-box-game-trailer-and-store-capsule`) uses this
- [render-box-identity](../skill/render-box-identity.md) (`skill:render-box-identity`) uses this
- [render-box-showreel-breakdown-and-tool-demo](../skill/render-box-showreel-breakdown-and-tool-demo.md) (`skill:render-box-showreel-breakdown-and-tool-demo`) uses this
- [render-box-talking-presenter](../skill/render-box-talking-presenter.md) (`skill:render-box-talking-presenter`) uses this
- [render-pipeline-archviz](../skill/render-pipeline-archviz.md) (`skill:render-pipeline-archviz`) uses this
- [render-pipeline-commercial](../skill/render-pipeline-commercial.md) (`skill:render-pipeline-commercial`) uses this
- [render-pipeline-documentary-explainer](../skill/render-pipeline-documentary-explainer.md) (`skill:render-pipeline-documentary-explainer`) uses this
- [render-pipeline-led-wall-virtual-production](../skill/render-pipeline-led-wall-virtual-production.md) (`skill:render-pipeline-led-wall-virtual-production`) uses this
- [render-pipeline-motion-graphics](../skill/render-pipeline-motion-graphics.md) (`skill:render-pipeline-motion-graphics`) uses this
- [render-pipeline-music-video](../skill/render-pipeline-music-video.md) (`skill:render-pipeline-music-video`) uses this
- [render-pipeline-vfx-shot](../skill/render-pipeline-vfx-shot.md) (`skill:render-pipeline-vfx-shot`) uses this
- [render-studio](../skill/render-studio.md) (`skill:render-studio`) uses this
- [render-studio-brief](../skill/render-studio-brief.md) (`skill:render-studio-brief`) uses this
- [render-studio-review](../skill/render-studio-review.md) (`skill:render-studio-review`) uses this
- [render-studio-virtual-production](../skill/render-studio-virtual-production.md) (`skill:render-studio-virtual-production`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [FFmpeg blackframe filter](https://ffmpeg.org/ffmpeg-filters.html#blackframe) · Reviewed 2026-12-12 · media.evidence uses the FFmpeg blackframe filter on frame differences. Preserve source timestamps and inspect dense windows near questionable cuts.
  **Limit** · The standard open Docker image lacks this GPL filter. Check the active engine before use. Sampled frames and mono audio windows can miss defects.
