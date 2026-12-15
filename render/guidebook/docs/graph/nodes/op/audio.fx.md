# audio.fx

Render Box operation · `op:audio.fx`

Audio effects and voice clean-up on one audio or video input, as FFmpeg filters in a fixed order: highpass_hz and lowpass_hz (cut rumble and hiss), denoise_db (steady noise taken down by that many dB), gate_db (silence below that...

- Source: ops.py (OPS['audio.fx'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: audio.fx, 音频效果处理

## Guidance

Audio effects and voice clean-up on one audio or video input, as FFmpeg filters in a fixed order: highpass_hz and lowpass_hz (cut rumble and hiss), denoise_db (steady noise taken down by that many dB), gate_db (silence below that level), deess (0 to 1, tames s sounds), one equaliser band (eq_hz with eq_gain_db, eq_q default 1), a compressor (compress_threshold_db with compress_ratio), tempo (0.5 to 2, pitch kept), one echo (echo_delay_ms with echo_decay), gain_db, and limit_db (a ceiling, last). Name at least one. Writes out/fx.wav at 24 bit (or out/fx.flac), the input's rate and channels kept. It measures nothing: read the result with audio.measure, and set the delivery loudness afterwards with audio.process. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for fixed-order FFmpeg voice effects and clean-up. Not for loudness to a target only: use audio.loudness.

## Choice

- Best for: fixed-order FFmpeg voice effects and clean-up
- Not for: loudness to a target only
- Instead: `audio.loudness`
- Costs: cpu on cpu, start 45.0 s, 0.05 s per input_second (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 1800 s
- Evidence (best_for, row): ops.py OPS['audio.fx'] guidance
- Evidence (costs, estimate): design estimate, not a live call: FFmpeg audio filters run many times faster than real time
- Evidence (limits, row): ops.py OPS['audio.fx'] params and guidance
- Evidence (instead, row): ops.py OPS['audio.loudness'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): ops.py row audio.fx: its guidance names ffmpeg

## Linked from

- [render-box-audio](../skill/render-box-audio.md) (`skill:render-box-audio`) uses this
- [render-box-speech](../skill/render-box-speech.md) (`skill:render-box-speech`) uses this
- [Analog film and archive](../style/analog-film-and-archive.md) (`style:analog-film-and-archive`) uses this
- [Security camera footage](../style/security-camera-footage.md) (`style:security-camera-footage`) uses this
- [Thermal and X-ray imaging](../style/thermal-and-x-ray-imaging.md) (`style:thermal-and-x-ray-imaging`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [FFmpeg deesser filter](https://ffmpeg.org/ffmpeg-filters.html#deesser) · Reviewed 2026-12-13 · audio.fx tames s sounds with deesser when deess is set, in a fixed place in its chain after the gate and before the equaliser band.
  **Limit** · The filter attenuates a band by a set intensity. It does not measure whether sibilance remains; listen to the result or measure the 4 to 9 kHz band before and after.
- [FFmpeg acompressor filter](https://ffmpeg.org/ffmpeg-filters.html#acompressor) · Reviewed 2026-12-13 · audio.fx compresses with acompressor from compress_threshold_db and compress_ratio, before tempo, echo, gain and the closing limiter.
  **Limit** · A threshold and ratio alone leave attack, release and make-up gain at the filter's defaults. The compressed level is not a loudness target; use audio.process for one.
