# sound.resample

Render Box operation · `op:sound.resample`

The electronic-music resampling loop on one bounce (a music.render or sound.patch output, or any audio): trim [start_s, end_s]; varispeed it as a sampler does, pitch and time together, by rate (2 is an octave up and half as long) or...

- Source: ops.py (OPS['sound.resample'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: pitch shifting, resampling, sample bank, sample chopping, sample slicing, sampler, sampling, sound.resample, time stretching, 切片采样, 采样

## Guidance

The electronic-music resampling loop on one bounce (a music.render or sound.patch output, or any audio): trim [start_s, end_s]; varispeed it as a sampler does, pitch and time together, by rate (2 is an octave up and half as long) or semitones; stretch its time alone (FFmpeg's atempo, 2 is twice as long); reverse; gain_db. Then slice it: transients (default; spectral flux, sensitivity 1.5, higher finds fewer), grid (every grid_beats at bpm) or none. Each cut moves to the nearest zero crossing within 2 ms and each slice fades out over its last 2 ms, so slices play without clicks. Writes out/resampled.wav, out/slices/000.wav on (at most slices_max, default 64), out/instrument.sfz (slice k on key root_key + k, default 36, one-shot) and out/slices.json: the steps, the expected and actual length (duration_error_ms) and each slice's times, key and sha256. Send instrument.sfz with its slices to music.render as sfz:<path> to play the chops from a region. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for sampler-style varispeed and chops. Not for synthesis: use sound.patch.

## Choice

- Best for: sampler-style varispeed and chops
- Not for: synthesis
- Instead: `sound.patch`
- Costs: cpu on cpu, start 45.0 s, 0.1 s per input_second (estimate)
- Limits: wav on (at most slices_max, default 64), out/instrument; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 900 s
- Evidence (best_for, row): ops.py OPS['sound.resample'] guidance
- Evidence (costs, estimate): design estimate: FFmpeg's resampler and a numpy spectral-flux pass
- Evidence (limits, row): ops.py OPS['sound.resample'] params and guidance
- Evidence (instead, row): ops.py OPS['sound.patch'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row sound.resample: writes out/slices.json
- uses [WAV audio](../format/wav.md) (`format:wav`): ops.py row sound.resample: writes out/resampled.wav
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): ops.py row sound.resample: its guidance names ffmpeg

## Linked from

- [render-box-sound-synthesis](../skill/render-box-sound-synthesis.md) (`skill:render-box-sound-synthesis`) uses this
- [render-box-speech](../skill/render-box-speech.md) (`skill:render-box-speech`) uses this
- [render-box-title-and-logo-sting](../skill/render-box-title-and-logo-sting.md) (`skill:render-box-title-and-logo-sting`) uses this
- [Anime](../style/anime.md) (`style:anime`) uses this
- [Glitch, CRT and Y2K screen](../style/glitch-crt-and-y2k-screen.md) (`style:glitch-crt-and-y2k-screen`) uses this
- [Isometric and miniature](../style/isometric-and-miniature.md) (`style:isometric-and-miniature`) uses this
- [Low poly, voxel and PS1 retro](../style/low-poly-voxel-and-ps1-retro.md) (`style:low-poly-voxel-and-ps1-retro`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [FFmpeg asetrate filter](https://ffmpeg.org/ffmpeg-filters.html#asetrate) · Reviewed 2026-12-12 · For sound.resample, independently check the varispeed relation between playback rate, pitch and duration using a known tone.
  **Limit** · Time stretching can preserve pitch by design. Keep that mode separate and check aliasing and drum transients beyond tone frequency.
