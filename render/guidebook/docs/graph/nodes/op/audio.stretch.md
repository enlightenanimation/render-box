# audio.stretch

Render Box operation · `op:audio.stretch`

Changes a sound's length without changing its pitch, or its pitch without changing its length, with Signalsmith Stretch (frequency-domain, through python-stretch).

- Source: ops.py (OPS['audio.stretch'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: audio.stretch, pitch shift, time stretch, 音频变速变调
- 'pitch shift' also names, in rank order: `repo:signalsmith-audio/signalsmith-stretch`
- 'time stretch' also names, in rank order: `repo:signalsmith-audio/signalsmith-stretch`

## Guidance

Changes a sound's length without changing its pitch, or its pitch without changing its length, with Signalsmith Stretch (frequency-domain, through python-stretch). audio is any audio or video file of at most an hour; its first audio stream is read at its own rate and channels. duration_ratio is the output's length over the input's (0.25 to 4: 1.25 makes it 25 percent longer); semitones transposes (-24 to 24, fractions allowed); name at least one. Writes out/stretch.wav at 24 bit and out/stretch.json with what was measured: both durations and their ratio, and, where the sound has one clear dominant frequency, that frequency before and after and the shift in semitones (null for noise or dense mixes). Formants move with the pitch, so a voice shifted more than about 4 semitones sounds smaller or larger. Best for fitting music or a voice line to a cut or a dub slot, and key changes of a track. Not for small speed-ups inside an effect chain: use audio.fx tempo; not for trims, rate or loudness: use audio.process. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. Best for changing a sound's length or pitch on its own. Not for changing a voice's identity: use audio.voice_convert.

## Choice

- Best for: changing a sound's length or pitch on its own
- Not for: changing a voice's identity
- Instead: `audio.voice_convert`
- Costs: cpu on cpu, start 45.0 s, 0.1 s per input_second (estimate)
- Limits: wall 1800 s
- Evidence (best_for, row): ops.py OPS['audio.stretch'] guidance
- Evidence (costs, estimate): design estimate, not yet measured
- Evidence (limits, row): ops.py OPS['audio.stretch'] params and guidance
- Evidence (instead, row): ops.py OPS['audio.voice_convert'] guidance
- Empty for want of evidence: model, practitioner_link, costs_measured

## Links

- uses [python-stretch](../tool/python-stretch.md) (`tool:python-stretch`): ops.py row audio.stretch: its guidance names python-stretch

## Linked from

- [render-box-music-video](../skill/render-box-music-video.md) (`skill:render-box-music-video`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Signalsmith Stretch README](https://github.com/Signalsmith-Audio/signalsmith-stretch) · Reviewed 2026-12-14 · audio.stretch: MIT polyphonic pitch and time library; multiple octaves of pitch; time-stretch best between 0.75x and 1.5x
  **Limit** · Time-stretching sounds best for changes between 0.75x and 1.5x; pitch-shifting handles multiple octaves.
- [The Design of Signalsmith Stretch](https://signalsmith-audio.co.uk/writing/2023/stretch-design/) · Reviewed 2026-12-14 · audio.stretch: frequency-domain design; disrupting phase relationships blurs timing or detunes
  **Limit** · Time-stretching sounds best for changes between 0.75x and 1.5x; pitch-shifting handles multiple octaves.
- [Transposed partials land sharp](https://github.com/Signalsmith-Audio/signalsmith-stretch/issues/31) · Reviewed 2026-12-14 · audio.stretch: a user measured sharp transposed partials in vocal pitch correction, confirmed by a second user
  **Limit** · Time-stretching sounds best for changes between 0.75x and 1.5x; pitch-shifting handles multiple octaves.
