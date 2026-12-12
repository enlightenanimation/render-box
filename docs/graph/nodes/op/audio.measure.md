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

Measures loudness (RMS dBFS, peak dBFS) and frequency-band energy over a time window [start_s, end_s] of any audio or video input (first audio stream) to out/audio_measure.json. start_s defaults to 0; end_s defaults to the full length (must exceed start_s). bands optionally lists up to 16 bands as 'name:low-high' or 'low-high' Hz strings (default: sub_bass:20-80, low:80-250, mid:250-2000, high:2000-8000, air:8000-20000). A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. It writes only reports and metrics, never world source; a report kept in a world belongs to the version it read. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row audio.measure: writes out/audio_measure.json

## Linked from

- [render-box-audio](../skill/render-box-audio.md) (`skill:render-box-audio`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [NumPy real-input Fourier transform](https://numpy.org/doc/stable/reference/generated/numpy.fft.rfft.html) · Reviewed 2026-12-12 · audio.measure computes sample peak and RMS on a mono 48 kHz window. It applies a Hann window before rfft and sums squared magnitudes in each frequency band. Check bin placement and band boundaries with known tones.
  **Limit** · The band definitions, RMS scaling and mono downmix are worker choices. These values do not measure integrated programme loudness or intersample peaks.
