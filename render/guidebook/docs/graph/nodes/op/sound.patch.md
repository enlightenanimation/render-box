# sound.patch

Render Box operation · `op:sound.patch`

Runs a Pure Data vanilla patch (BSD-3, its own program) in batch mode, faster than real time and with no sound card, for synthesis as text: oscillators, envelopes, noise, granular and FM voices.

- Source: ops.py (OPS['sound.patch'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: Pure Data synthesis, build a synthesizer, modular synthesis, sound.patch, synth patch, 模块化合成

## Guidance

Runs a Pure Data vanilla patch (BSD-3, its own program) in batch mode, faster than real time and with no sound card, for synthesis as text: oscillators, envelopes, noise, granular and FM voices. patch is the .pd input. Before its first tick the patch receives [r render-out] (the file to write, out/patch.wav), [r render-seconds] (seconds, default 10), [r render-rate] (rate, default 48000) and, when score names a .mid input, [r render-midi] (its path, for [seq]). The patch must send "; pd dsp 1", write the file with [writesf~] (open, start, then stop after the length) and end the run with [; pd quit(; one that never quits runs to the wall. Writes out/patch.wav and out/report.json (rate, seconds, channels, sha256). Pd vanilla only: no externals. A patch that uses [random] gives the same sound each run; one that reads [realtime] does not, so this op is never answered from the cache. State: world derived. Its outputs are built from source a world keeps: rebuild them after the source changes, keep them under derived/ in a world, never merge or hand-edit them.

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row sound.patch: writes out/report.json
- uses [WAV audio](../format/wav.md) (`format:wav`): ops.py row sound.patch: writes out/patch.wav
- uses [pd](../tool/pd.md) (`tool:pd`): ops.py row sound.patch: its guidance names pd

## Linked from

- [render-box-cinematic-short](../skill/render-box-cinematic-short.md) (`skill:render-box-cinematic-short`) uses this
- [render-box-sound-synthesis](../skill/render-box-sound-synthesis.md) (`skill:render-box-sound-synthesis`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Pure Data vanilla writesf~ reference patch](https://github.com/pure-data/pure-data/blob/master/doc/5.reference/writesf~-help.pd) · Reviewed 2026-12-12 · sound.patch runs a Pure Data patch in batch mode. The reference shows how writesf~ opens and records a stream. Check the resulting file’s channel count, sample rate and duration.
  **Limit** · Render Box supplies its own path, rate and duration messages. The patch must start DSP, stop recording and quit. The upstream example cannot validate an arbitrary patch.
