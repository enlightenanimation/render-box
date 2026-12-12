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

Reads one video or audio source for analysis with the distribution FFmpeg: out/probe.json (ffprobe), out/cuts.json (the printed source times of every decoded frame, of the first frame of each second, of each scene change over 0.25 and of each dense window's quarter-seconds), out/measure.json (each consecutive pair's difference, the texture of each stored frame, a 96 px grey thumbnail a second), out/frames.tar (each stored frame as a JPEG inside 768 px) and out/audio/ (24 kHz mono WAV windows and audio.json). start and end bound the window (seconds); dense lists [from, to] seconds from start to read four times a second; mode audio reads only the sound, mode dense only the dense windows. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 2 seats, so send many files or variants as one call with items, or as calls started together. State: reads. It writes only reports and metrics, never world source; a report kept in a world belongs to the version it read. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): ops.py row media.evidence: its guidance names ffmpeg

## Linked from

- [render-box-audio](../skill/render-box-audio.md) (`skill:render-box-audio`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [FFmpeg blackframe filter](https://ffmpeg.org/ffmpeg-filters.html#blackframe) · Reviewed 2026-12-12 · media.evidence uses the FFmpeg blackframe filter on frame differences. Preserve source timestamps and inspect dense windows near questionable cuts.
  **Limit** · The standard open Docker image lacks this GPL filter. Check the active engine before use. Sampled frames and mono audio windows can miss defects.
