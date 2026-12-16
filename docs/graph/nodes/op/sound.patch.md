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

Runs a Pure Data vanilla patch (BSD-3, its own program) in batch mode, faster than real time and with no sound card, for synthesis as text: oscillators, envelopes, noise, granular and FM voices. patch is the .pd input. Before its first tick the patch receives [r render-out] (the file to write, out/patch.wav), [r render-seconds] (seconds, default 10), [r render-rate] (rate, default 48000) and, when score names a .mid input, [r render-midi] (its path, for [seq]). The patch must send "; pd dsp 1", write the file with [writesf~] (open, start, then stop after the length) and end the run with [; pd quit(; one that never quits runs to the wall. Writes out/patch.wav and out/report.json (rate, seconds, channels, sha256). Pd vanilla only: no externals. A patch that uses [random] gives the same sound each run; one that reads [realtime] does not, so this op is never answered from the cache. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for Pure Data synthesis patches in batch. Not for sampler loops: use sound.resample.

## Choice

- Best for: Pure Data synthesis patches in batch
- Not for: sampler loops
- Instead: `sound.resample`
- Costs: cpu on cpu, start 45.0 s, 0.2 s per output_second (estimate)
- Limits: wall 1800 s
- Evidence (best_for, row): ops.py OPS['sound.patch'] guidance
- Evidence (costs, estimate): design estimate: Pd in batch mode runs faster than real time
- Evidence (limits, row): ops.py OPS['sound.patch'] params and guidance
- Evidence (instead, row): ops.py OPS['sound.resample'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row sound.patch: writes out/report.json
- uses [WAV audio](../format/wav.md) (`format:wav`): ops.py row sound.patch: writes out/patch.wav
- uses [pd](../tool/pd.md) (`tool:pd`): ops.py row sound.patch: its guidance names pd

## Linked from

- [Csound](../repo/csound--csound.md) (`repo:csound/csound`) uses this
- [SuperCollider scsynth non-realtime + Supriya](../repo/supercollider--supercollider.md) (`repo:supercollider/supercollider`) uses this
- [render-box-cinematic-short](../skill/render-box-cinematic-short.md) (`skill:render-box-cinematic-short`) uses this
- [render-box-environment-and-diorama](../skill/render-box-environment-and-diorama.md) (`skill:render-box-environment-and-diorama`) uses this
- [render-box-sound-synthesis](../skill/render-box-sound-synthesis.md) (`skill:render-box-sound-synthesis`) uses this
- [Abstract 3D motion design](../style/abstract-3d-motion-design.md) (`style:abstract-3d-motion-design`) uses this
- [Analog film and archive](../style/analog-film-and-archive.md) (`style:analog-film-and-archive`) uses this
- [Anime](../style/anime.md) (`style:anime`) uses this
- [Dither, halftone, ASCII and 1-bit](../style/dither-halftone-ascii-and-1-bit.md) (`style:dither-halftone-ascii-and-1-bit`) uses this
- [Glass and liquid gloss](../style/glass-and-liquid-gloss.md) (`style:glass-and-liquid-gloss`) uses this
- [Glitch, CRT and Y2K screen](../style/glitch-crt-and-y2k-screen.md) (`style:glitch-crt-and-y2k-screen`) uses this
- [Hand-drawn sketch and doodle](../style/hand-drawn-sketch-and-doodle.md) (`style:hand-drawn-sketch-and-doodle`) uses this
- [Pixel art](../style/pixel-art.md) (`style:pixel-art`) uses this
- [Plotter and geometric line art](../style/plotter-and-geometric-line-art.md) (`style:plotter-and-geometric-line-art`) uses this
- [Retro 80s and 90s broadcast](../style/retro-80s-and-90s-broadcast.md) (`style:retro-80s-and-90s-broadcast`) uses this
- [Sci-fi and hard surface](../style/sci-fi-and-hard-surface.md) (`style:sci-fi-and-hard-surface`) uses this
- [Shader and generative](../style/shader-and-generative.md) (`style:shader-and-generative`) uses this
- [Splat and scanned reality](../style/splat-and-scanned-reality.md) (`style:splat-and-scanned-reality`) uses this
- [Toon and cel](../style/toon-and-cel.md) (`style:toon-and-cel`) uses this
- [Vector display wireframe](../style/vector-display-wireframe.md) (`style:vector-display-wireframe`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Pure Data vanilla writesf~ reference patch](https://github.com/pure-data/pure-data/blob/master/doc/5.reference/writesf~-help.pd) · Reviewed 2026-12-12 · sound.patch runs a Pure Data patch in batch mode. The reference shows how writesf~ opens and records a stream. Check the resulting file’s channel count, sample rate and duration.
  **Limit** · Render Box supplies its own path, rate and duration messages. The patch must start DSP, stop recording and quit. The upstream example cannot validate an arbitrary patch.
