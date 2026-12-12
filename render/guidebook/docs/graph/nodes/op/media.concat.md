# media.concat

Render Box operation · `op:media.concat`

Cuts and joins clips into one video, out/output.mp4: each clip is {input, in_s, out_s} (seconds; out_s absent runs to the clip's end), scaled only down and padded with black to width x height (default 1080x1920, even), optional fps, its...

- Source: ops.py (OPS['media.concat'])
- Status: offered
- State: files
- Operation version 2
- Eligible workers in preference order · cpu
- Also called: concatenate clips, media.concat, stitch footage, 拼接视频

## Guidance

Cuts and joins clips into one video, out/output.mp4: each clip is {input, in_s, out_s} (seconds; out_s absent runs to the clip's end), scaled only down and padded with black to width x height (default 1080x1920, even), optional fps, its audio made stereo (silence for a clip with none). A clip's caption and cta are drawn in white on a dark box near the bottom, the cta lowest and largest; a line feed starts a new line. crf defaults to 18 for H.264 and 32 for VP9; the sound is AAC at 44.1 kHz or Opus at 48 kHz, 96 kbit/s. This image's default video is H.264 (x264) with AAC in MP4. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. File in, file out, with no recipe in a world: a kept output is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Linked from

- [Stitch stills, dialogue, music and video into one sequence](../method/stitch-stills-dialogue-music-and-video-into-one-sequence.md) (`method:stitch-stills-dialogue-music-and-video-into-one-sequence`) alternative to this
- [render-studio-animatic](../skill/render-studio-animatic.md) (`skill:render-studio-animatic`) uses this
- [render-studio-frames-are-film](../skill/render-studio-frames-are-film.md) (`skill:render-studio-frames-are-film`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [FFmpeg concat filter](https://ffmpeg.org/ffmpeg-filters.html#concat) · Reviewed 2026-12-12 · media.concat combines ordered clip ranges on one canvas. Inspect the output cadence, audio sample rate and stereo layout.
  **Limit** · The worker can add silence for a clip with a known duration and no audio track. Converting sample rate and layout does not normalize loudness.
