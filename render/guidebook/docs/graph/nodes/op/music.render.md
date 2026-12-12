# music.render

Render Box operation · `op:music.render`

Renders MIDI regions (music.midi's text) to audio: one stem per instrument, then the stems summed.

- Source: ops.py (OPS['music.render'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: electronic music, electronic music composition, mini music production, music production, music.render, orchestra, orchestra composition, orchestral arrangement, orchestral composition, orchestration, render stems, synth, synthesiser, synthesizer, virtual instrument, 合成器, 电子音乐, 管弦乐, 管弦乐编曲, 音乐制作

## Guidance

Renders MIDI regions (music.midi's text) to audio: one stem per instrument, then the stems summed. instrument gm:<program> plays General MIDI with FluidSynth (LGPL-2.1, its own program) and MuseScore General (MIT: audio made with it carries that soundfont's licence notice in its credits); sf:<input> plays a .sf2 or .sf3 input with FluidSynth at the region's program; sfz:<input> plays an SFZ input with sfizz (BSD-2), its samples sent as inputs at the paths the SFZ names; surge:<input>.surge.json plays Surge XT (GPL-3.0, its own program) from a patch you write as {params: {"scene/0/osc/0/type": 2, ...}}: paths through Surge's patch tree from the init patch, values in each parameter's own units and range (a bad path or value is refused by name); lib:<name> plays one of the image's open instruments with sfizz (CC0, from the Versilian Community Sample Library; an unknown name is refused with the list). Stems are dry: FluidSynth's reverb and chorus are off, and space is the mix's work. rate 48000 (default), 44100 or 96000; tail_s (default 2) of release after the last region; gain_db on the sum. Writes out/render.wav (32-bit float stereo), out/stems/<instrument>.wav, out/score.mid and out/report.json with each stem's engine, regions and sha256 and the compile report. At most 16 instruments a call. Check the render with sound.measure, and render twice and compare (its reference) when a result must be reproducible. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Its outputs are built from source a world keeps: rebuild them after the source changes, keep them under derived/ in a world, never merge or hand-edit them. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row music.render: writes out/report.json
- uses [MIDI](../format/midi.md) (`format:midi`): ops.py row music.render: writes out/score.mid
- uses [WAV audio](../format/wav.md) (`format:wav`): ops.py row music.render: writes out/render.wav
- uses [fluidsynth](../tool/fluidsynth.md) (`tool:fluidsynth`): ops.py row music.render: its guidance names FluidSynth
- uses [musescore-general-soundfont](../tool/musescore-general-soundfont.md) (`tool:musescore-general-soundfont`): ops.py row music.render: its guidance names MuseScore General

## Linked from

- [Generate game music from a typed score or composition definition](../method/generate-game-music-from-a-typed-score-or-composition-definition.md) (`method:generate-game-music-from-a-typed-score-or-composition-definition`) alternative to this
- [render-box-sound-synthesis](../skill/render-box-sound-synthesis.md) (`skill:render-box-sound-synthesis`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [FluidSynth 2.3.4 command-line source](https://github.com/FluidSynth/fluidsynth/blob/v2.3.4/src/fluidsynth.c) · Reviewed 2026-12-12 · music.render sends each GM or supplied SoundFont part to FluidSynth’s fast file renderer with chorus and reverb disabled. Inspect the dry stem against the score and the selected sound bank.
  **Limit** · The packaged FluidSynth runs as a separate program with GPL-linked components. Retain the MuseScore General credit when used and check rights for supplied sound banks. Verify the installed revision separately.
- [sfizz 1.2.3 offline SFZ renderer](https://github.com/sfztools/sfizz/blob/1.2.3/clients/sfizz_render.cpp) · Reviewed 2026-12-12 · music.render invokes sfizz_render for SFZ and library instruments. Check the MIDI, sample map, output rate, note overlap and audible tails against the requested part.
  **Limit** · The operation has no polyphony setting. Supply all referenced samples for a custom SFZ and verify their usage rights separately.
- [Surge XT Python bindings](https://github.com/surge-synthesizer/surge/blob/main/README.md#building-and-using-the-python-bindings) · Reviewed 2026-12-12 · music.render sends a patch and timed events to a separate Python driver for Surge XT instruments. The project describes the surgepy binding used to control the synth.
  **Limit** · Render Box runs the GPL-licensed Surge XT binding in a separate process. The upstream main branch can differ from the pinned 1.3.4 release. Verify the supplied patch and event timing.
