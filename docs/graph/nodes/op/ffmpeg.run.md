# ffmpeg.run

Render Box operation · `op:ffmpeg.run`

Raw ffmpeg arguments on the CPU, behind an allowlist of options, codecs, filters and formats (no GPL encoder or filter); inputs are the call's, outputs go under out/. A drawtext that names no font file draws in DejaVu Sans Bold; for...

- Source: ops.py (OPS['ffmpeg.run'])
- Status: offered
- State: files
- Operation version 2
- Eligible workers in preference order · cpu
- Also called: FFmpeg command, ffmpeg, filter graph, 音视频命令
- 'ffmpeg' also names, in rank order: `tool:ffmpeg`

## Guidance

Raw ffmpeg arguments on the CPU, behind an allowlist of options, codecs, filters and formats (no GPL encoder or filter); inputs are the call's, outputs go under out/. A drawtext that names no font file draws in DejaVu Sans Bold; for another face send its font file as an input and name it in fontfile. Prefer media.transcode, video.frames or audio.process. To compare encodes, send one call with items, one args each, so each runs on its own machine at once. Encoders here include libsvtav1, libopenh264, libopus, aac, libwebp. For H.264 (x264), HEVC and VP9 use media.transcode. State: files. File in, file out, with no recipe in a world: a kept output is taken whole, never merged.

## Links

- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): ops.py row ffmpeg.run: its guidance names ffmpeg

## Linked from

- [ffmpeg-skill](../repo/kajisho5--ffmpeg-skill.md) (`repo:kajisho5/ffmpeg-skill`) alternative to this
- [render-box](../skill/render-box.md) (`skill:render-box`) uses this
- [render-box-audio](../skill/render-box-audio.md) (`skill:render-box-audio`) uses this
- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
- [render-box-cinematic-short](../skill/render-box-cinematic-short.md) (`skill:render-box-cinematic-short`) uses this
- [render-box-generators](../skill/render-box-generators.md) (`skill:render-box-generators`) uses this
- [render-box-glsl](../skill/render-box-glsl.md) (`skill:render-box-glsl`) uses this
- [render-box-join-subtitles-package](../skill/render-box-join-subtitles-package.md) (`skill:render-box-join-subtitles-package`) uses this
- [render-box-lottie-thorvg](../skill/render-box-lottie-thorvg.md) (`skill:render-box-lottie-thorvg`) uses this
- [render-box-manim](../skill/render-box-manim.md) (`skill:render-box-manim`) uses this
- [render-box-studio](../skill/render-box-studio.md) (`skill:render-box-studio`) uses this
- [render-box-timefunc](../skill/render-box-timefunc.md) (`skill:render-box-timefunc`) uses this
- [render-studio-edit](../skill/render-studio-edit.md) (`skill:render-studio-edit`) uses this
- [render-studio-frames-are-film](../skill/render-studio-frames-are-film.md) (`skill:render-studio-frames-are-film`) uses this
- [render-studio-grade-deliver](../skill/render-studio-grade-deliver.md) (`skill:render-studio-grade-deliver`) uses this
- [render-studio-mix](../skill/render-studio-mix.md) (`skill:render-studio-mix`) uses this
- [render-studio-previs](../skill/render-studio-previs.md) (`skill:render-studio-previs`) uses this
- [render-studio-score-sound](../skill/render-studio-score-sound.md) (`skill:render-studio-score-sound`) uses this
- [render-studio-shots](../skill/render-studio-shots.md) (`skill:render-studio-shots`) uses this
- [render-studio-voice](../skill/render-studio-voice.md) (`skill:render-studio-voice`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [FFmpeg trim filters](https://ffmpeg.org/ffmpeg-filters.html#trim) · Reviewed 2026-12-12 · For ffmpeg.run, specify the video and audio cut boundaries and the shared presentation timestamp origin.
  **Limit** · trim and atrim preserve timestamps. If rebasing is needed, preserve the intended inter-stream offset and verify the decoded flash and click on one clock.
- [ffprobe reference](https://ffmpeg.org/ffprobe.html) · Reviewed 2026-12-12 · For ffmpeg.run, inspect the finished file separately with ffprobe. Compare stream time bases and per-frame timestamps against the expected timeline when investigating gaps.
  **Limit** · Metadata cannot reveal which samples contain the click. Compare against the audible signal and visible flash.
