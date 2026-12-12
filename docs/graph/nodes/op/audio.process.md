# audio.process

Render Box operation · `op:audio.process`

Audio from any audio or video input: resample (SoX resampler), channels, trim (start, duration), EBU R128 loudness to a LUFS target, bit depth, format.

- Source: ops.py (OPS['audio.process'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: audio processing, audio.process, edit audio, 音频处理

## Guidance

Audio from any audio or video input: resample (SoX resampler), channels, trim (start, duration), EBU R128 loudness to a LUFS target, bit depth, format. One output, out/audio.<format>. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. File in, file out, with no recipe in a world: a kept output is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Linked from

- [render-box-audio](../skill/render-box-audio.md) (`skill:render-box-audio`) uses this
- [render-box-sound-synthesis](../skill/render-box-sound-synthesis.md) (`skill:render-box-sound-synthesis`) uses this
- [render-box-speech](../skill/render-box-speech.md) (`skill:render-box-speech`) uses this
- [render-box-speech-recognition-detail](../skill/render-box-speech-recognition-detail.md) (`skill:render-box-speech-recognition-detail`) uses this
- [render-studio-mix](../skill/render-studio-mix.md) (`skill:render-studio-mix`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [FFmpeg loudnorm filter](https://ffmpeg.org/ffmpeg-filters.html#loudnorm) · Reviewed 2026-12-12 · audio.process uses loudnorm when a loudness target is requested, with a true-peak target of −1.5 dBTP and loudness range of 11 LU. Measure the encoded output against the requested integrated loudness.
  **Limit** · The worker issues one filter pass. The documented two-pass workflow and an independently verified broadcast result are separate matters.
- [FFmpeg resampler options](https://ffmpeg.org/ffmpeg-resampler.html) · Reviewed 2026-12-12 · audio.process selects the SoX resampler through aresample when setting a sample rate. Verify the actual rate, channel count, length and format after trimming and conversion.
  **Limit** · SoX resampling depends on the FFmpeg build. The worker sets 48 kHz after loudness processing when no rate was specified.
