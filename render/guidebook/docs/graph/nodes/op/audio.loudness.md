# audio.loudness

Render Box operation · `op:audio.loudness`

Two-pass EBU R128 loudness: the first pass measures the whole file, the second applies one linear gain from those measurements, so the level lands on target without the pumping a single pass can add.

- Source: ops.py (OPS['audio.loudness'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: audio.loudness, 响度标准化

## Guidance

Two-pass EBU R128 loudness: the first pass measures the whole file, the second applies one linear gain from those measurements, so the level lands on target without the pumping a single pass can add. target in LUFS (default -16), true_peak in dBTP (default -1.5), range_lu (default 11). Writes out/loudness.wav at 24 bit (or .flac) at sample_rate (default 48000) and out/loudness.json: the measured input, the output loudness and peak, and normalization (linear, or dynamic when the peak limit forced it). format mp4 is the delivery: give it the final video, and its own audio track, in the layout it is delivered in, is measured and set, the picture copied untouched, out/loudness.mp4 with AAC 320k; delivered in the json is that file measured again with its channel count. audio.process stays the one-pass route with format changes. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for two-pass EBU R128 level to a LUFS target. Not for resampling or trimming: use audio.process.

## Choice

- Best for: two-pass EBU R128 level to a LUFS target
- Not for: resampling or trimming
- Instead: `audio.process`
- Costs: cpu on cpu, start 45.0 s, 0.1 s per input_second (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 1800 s
- Evidence (best_for, row): ops.py OPS['audio.loudness'] guidance
- Evidence (costs, estimate): design estimate, not a live call: two FFmpeg passes over the audio
- Evidence (limits, row): ops.py OPS['audio.loudness'] params and guidance
- Evidence (instead, row): ops.py OPS['audio.process'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row audio.loudness: writes out/loudness.json

## Linked from

- [render-box-audio](../skill/render-box-audio.md) (`skill:render-box-audio`) uses this
- [render-box-hosted-voice-music-and-effects](../skill/render-box-hosted-voice-music-and-effects.md) (`skill:render-box-hosted-voice-music-and-effects`) uses this
- [render-pipeline-commercial](../skill/render-pipeline-commercial.md) (`skill:render-pipeline-commercial`) uses this
- [render-pipeline-documentary-explainer](../skill/render-pipeline-documentary-explainer.md) (`skill:render-pipeline-documentary-explainer`) uses this
- [render-pipeline-motion-graphics](../skill/render-pipeline-motion-graphics.md) (`skill:render-pipeline-motion-graphics`) uses this
- [render-studio](../skill/render-studio.md) (`skill:render-studio`) uses this
- [render-studio-mix](../skill/render-studio-mix.md) (`skill:render-studio-mix`) uses this
- [render-studio-voice](../skill/render-studio-voice.md) (`skill:render-studio-voice`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [FFmpeg loudnorm filter](https://ffmpeg.org/ffmpeg-filters.html#loudnorm) · Reviewed 2026-12-13 · audio.loudness runs loudnorm twice: the first pass measures integrated loudness, range and true peak for the whole file, and the second applies one linear gain from those measurements.
  **Limit** · The filter falls back to dynamic gain when the target cannot be met linearly. Read out/loudness.json to learn which was applied; the target says nothing about how the mix sounds.
