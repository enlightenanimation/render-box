# audio.measure

Render Box operation · `op:audio.measure`

Measures loudness (RMS dBFS, peak dBFS) and frequency-band energy over a time window [start_s, end_s] of any audio or video input (first audio stream) to out/audio_measure.json.

- Source: ops.py (OPS['audio.measure'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: audio metering, audio.measure, measure loudness, 响度测量

## Guidance

Measures loudness (RMS dBFS, peak dBFS) and frequency-band energy over a time window [start_s, end_s] of any audio or video input (first audio stream) to out/audio_measure.json. start_s defaults to 0; end_s defaults to the full length (must exceed start_s). bands optionally lists up to 16 bands as 'name:low-high' or 'low-high' Hz strings (default: sub_bass:20-80, low:80-250, mid:250-2000, high:2000-8000, air:8000-20000). It also writes spectrum: centroid_hz (where the energy sits: brightness), flatness (0 a pure tone, towards 1 noise) and rolloff_85_hz (85 % of the energy lies below it). A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for loudness and band energy over a time window. Not for pass/fail checks of a mix: use sound.measure.

## Choice

- Best for: loudness and band energy over a time window
- Not for: pass/fail checks of a mix
- Instead: `sound.measure`
- Costs: cpu on cpu, start 45.0 s, 1 s per input_second (estimate)
- Limits: bands optionally lists up to 16 bands as 'name; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 900 s
- Evidence (best_for, row): ops.py OPS['audio.measure'] guidance
- Evidence (costs, estimate): design estimate: FFmpeg decode + numpy FFT band energy and loudness on CPU
- Evidence (limits, row): ops.py OPS['audio.measure'] params and guidance
- Evidence (instead, row): ops.py OPS['sound.measure'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row audio.measure: writes out/audio_measure.json

## Linked from

- [render-box-audio](../skill/render-box-audio.md) (`skill:render-box-audio`) uses this
- [render-box-game-trailer-and-store-capsule](../skill/render-box-game-trailer-and-store-capsule.md) (`skill:render-box-game-trailer-and-store-capsule`) uses this
- [render-box-showreel-breakdown-and-tool-demo](../skill/render-box-showreel-breakdown-and-tool-demo.md) (`skill:render-box-showreel-breakdown-and-tool-demo`) uses this
- [render-box-social-short-with-captions](../skill/render-box-social-short-with-captions.md) (`skill:render-box-social-short-with-captions`) uses this
- [render-box-sound-synthesis](../skill/render-box-sound-synthesis.md) (`skill:render-box-sound-synthesis`) uses this
- [render-box-speech](../skill/render-box-speech.md) (`skill:render-box-speech`) uses this
- [render-box-title-and-logo-sting](../skill/render-box-title-and-logo-sting.md) (`skill:render-box-title-and-logo-sting`) uses this
- [render-pipeline-live-action-film](../skill/render-pipeline-live-action-film.md) (`skill:render-pipeline-live-action-film`) uses this
- [2D cut-out and rigged puppet](../style/2d-cut-out-and-rigged-puppet.md) (`style:2d-cut-out-and-rigged-puppet`) uses this
- [Swap-image avatar](../style/2d-cut-out-and-rigged-puppet--swap-image-avatar.md) (`style:2d-cut-out-and-rigged-puppet/swap-image-avatar`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [NumPy real-input Fourier transform](https://numpy.org/doc/stable/reference/generated/numpy.fft.rfft.html) · Reviewed 2026-12-12 · audio.measure computes sample peak and RMS on a mono 48 kHz window. It applies a Hann window before rfft and sums squared magnitudes in each frequency band. Check bin placement and band boundaries with known tones.
  **Limit** · The band definitions, RMS scaling and mono downmix are worker choices. These values do not measure integrated programme loudness or intersample peaks.
