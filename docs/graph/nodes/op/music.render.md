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

Renders MIDI regions (music.midi's text) to audio: one stem per instrument, then the stems summed. instrument gm:<program> plays General MIDI with FluidSynth (LGPL-2.1, its own program) and MuseScore General (MIT: audio made with it carries that soundfont's licence notice in its credits); sf:<input> plays a .sf2 or .sf3 input with FluidSynth at the region's program; sfz:<input> plays an SFZ input with sfizz (BSD-2), its samples sent as inputs at the paths the SFZ names; surge:<input>.surge.json plays Surge XT (GPL-3.0, its own program) from a patch you write as {params: {"scene/0/osc/0/type": 2, ...}}: paths through Surge's patch tree from the init patch, values in each parameter's own units and range (a bad path or value is refused by name); lib:<name> plays one of the image's open instruments with sfizz (CC0, from the Versilian Community Sample Library; an unknown name is refused with the list). Stems are dry: FluidSynth's reverb and chorus are off, and space is the mix's work. rate 48000 (default), 44100 or 96000; tail_s (default 2) of release after the last region; gain_db on the sum. Writes out/render.wav (32-bit float stereo), out/stems/<instrument>.wav, out/score.mid and out/report.json with each stem's engine, regions and sha256 and the compile report. At most 16 instruments a call. Check the render with sound.measure, and render twice and compare (its reference) when a result must be reproducible. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for MIDI regions rendered to stems. Not for tempo from an edit: use score.from_cuts.

## Choice

- Best for: MIDI regions rendered to stems
- Not for: tempo from an edit
- Instead: `score.from_cuts`
- Costs: cpu on cpu, start 45.0 s, 0.5 s per output_second (estimate)
- Limits: paths through Surge's patch tree from the init patch, values in each parameter's own units and range (a bad path or value is refused by name; an unknown name is refused with the list); At most 16 instruments a call; wall 1800 s
- Evidence (best_for, row): ops.py OPS['music.render'] guidance
- Evidence (costs, estimate): design estimate: sfizz and FluidSynth render many times faster than real time on one core
- Evidence (limits, row): ops.py OPS['music.render'] params and guidance
- Evidence (instead, row): ops.py OPS['score.from_cuts'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row music.render: writes out/report.json
- uses [MIDI](../format/midi.md) (`format:midi`): ops.py row music.render: writes out/score.mid
- uses [WAV audio](../format/wav.md) (`format:wav`): ops.py row music.render: writes out/render.wav
- uses [fluidsynth](../tool/fluidsynth.md) (`tool:fluidsynth`): ops.py row music.render: its guidance names FluidSynth
- uses [musescore-general-soundfont](../tool/musescore-general-soundfont.md) (`tool:musescore-general-soundfont`): ops.py row music.render: its guidance names MuseScore General

## Linked from

- [Generate game music from a typed score or composition definition](../method/generate-game-music-from-a-typed-score-or-composition-definition.md) (`method:generate-game-music-from-a-typed-score-or-composition-definition`) alternative to this
- [DawDreamer](../repo/dbraun--dawdreamer.md) (`repo:dbraun/dawdreamer`) uses this
- [Virtuosity Drums and sfzinstruments CC0 kits](../repo/sfzinstruments--virtuosity_drums.md) (`repo:sfzinstruments/virtuosity_drums`) uses this
- [sfizz-render](../repo/sfztools--sfizz.md) (`repo:sfztools/sfizz`) uses this
- [VCSL instruments](../repo/sgossner--vcsl.md) (`repo:sgossner/vcsl`) uses this
- [render-box-audio-visualizer-and-lyric-video](../skill/render-box-audio-visualizer-and-lyric-video.md) (`skill:render-box-audio-visualizer-and-lyric-video`) uses this
- [render-box-channel-and-broadcast-package](../skill/render-box-channel-and-broadcast-package.md) (`skill:render-box-channel-and-broadcast-package`) uses this
- [render-box-explainer](../skill/render-box-explainer.md) (`skill:render-box-explainer`) uses this
- [render-box-game-trailer-and-store-capsule](../skill/render-box-game-trailer-and-store-capsule.md) (`skill:render-box-game-trailer-and-store-capsule`) uses this
- [render-box-music-video](../skill/render-box-music-video.md) (`skill:render-box-music-video`) uses this
- [render-box-product-ad](../skill/render-box-product-ad.md) (`skill:render-box-product-ad`) uses this
- [render-box-short-film](../skill/render-box-short-film.md) (`skill:render-box-short-film`) uses this
- [render-box-showreel-breakdown-and-tool-demo](../skill/render-box-showreel-breakdown-and-tool-demo.md) (`skill:render-box-showreel-breakdown-and-tool-demo`) uses this
- [render-box-social-short-with-captions](../skill/render-box-social-short-with-captions.md) (`skill:render-box-social-short-with-captions`) uses this
- [render-box-sound-synthesis](../skill/render-box-sound-synthesis.md) (`skill:render-box-sound-synthesis`) uses this
- [render-box-title-and-logo-sting](../skill/render-box-title-and-logo-sting.md) (`skill:render-box-title-and-logo-sting`) uses this
- [render-pipeline-product-viz](../skill/render-pipeline-product-viz.md) (`skill:render-pipeline-product-viz`) uses this
- [2D cut-out and rigged puppet](../style/2d-cut-out-and-rigged-puppet.md) (`style:2d-cut-out-and-rigged-puppet`) uses this
- [Anamorphic widescreen cinema](../style/anamorphic-widescreen-cinema.md) (`style:anamorphic-widescreen-cinema`) uses this
- [Anime](../style/anime.md) (`style:anime`) uses this
- [Art Nouveau and Deco poster](../style/art-nouveau-and-deco-poster.md) (`style:art-nouveau-and-deco-poster`) uses this
- [Comic book and Ben-Day](../style/comic-book-and-ben-day.md) (`style:comic-book-and-ben-day`) uses this
- [Crayon and oil pastel](../style/crayon-and-oil-pastel.md) (`style:crayon-and-oil-pastel`) uses this
- [Flat vector](../style/flat-vector.md) (`style:flat-vector`) uses this
- [Glass and liquid gloss](../style/glass-and-liquid-gloss.md) (`style:glass-and-liquid-gloss`) uses this
- [Hand-drawn sketch and doodle](../style/hand-drawn-sketch-and-doodle.md) (`style:hand-drawn-sketch-and-doodle`) uses this
- [Hand-painted 3D](../style/hand-painted-3d.md) (`style:hand-painted-3d`) uses this
- [High-key studio white](../style/high-key-studio-white.md) (`style:high-key-studio-white`) uses this
- [Illuminated manuscript and gold leaf](../style/illuminated-manuscript-and-gold-leaf.md) (`style:illuminated-manuscript-and-gold-leaf`) uses this
- [Infrared false-colour photo](../style/infrared-false-colour-photo.md) (`style:infrared-false-colour-photo`) uses this
- [Isometric and miniature](../style/isometric-and-miniature.md) (`style:isometric-and-miniature`) uses this
- [Limited palette and noir](../style/limited-palette-and-noir.md) (`style:limited-palette-and-noir`) uses this
- [Low poly, voxel and PS1 retro](../style/low-poly-voxel-and-ps1-retro.md) (`style:low-poly-voxel-and-ps1-retro`) uses this
- [Mid-century modern cartoon](../style/mid-century-modern-cartoon.md) (`style:mid-century-modern-cartoon`) uses this
- [Motion graphics](../style/motion-graphics.md) (`style:motion-graphics`) uses this
- [Neon night and light trails](../style/neon-night-and-light-trails.md) (`style:neon-night-and-light-trails`) uses this
- [Painted, watercolour and matte](../style/painted-watercolour-and-matte.md) (`style:painted-watercolour-and-matte`) uses this
- [Paper, collage, clay and stop-motion](../style/paper-collage-clay-and-stop-motion.md) (`style:paper-collage-clay-and-stop-motion`) uses this
- [Pen-and-ink and engraving](../style/pen-and-ink-and-engraving.md) (`style:pen-and-ink-and-engraving`) uses this
- [Photoreal 3D](../style/photoreal-3d.md) (`style:photoreal-3d`) uses this
- [Retro 80s and 90s broadcast](../style/retro-80s-and-90s-broadcast.md) (`style:retro-80s-and-90s-broadcast`) uses this
- [Sci-fi and hard surface](../style/sci-fi-and-hard-surface.md) (`style:sci-fi-and-hard-surface`) uses this
- [Shader and generative](../style/shader-and-generative.md) (`style:shader-and-generative`) uses this
- [Stained glass and mosaic](../style/stained-glass-and-mosaic.md) (`style:stained-glass-and-mosaic`) uses this
- [Stencil and spray paint](../style/stencil-and-spray-paint.md) (`style:stencil-and-spray-paint`) uses this
- [Stereo anaglyph 3D](../style/stereo-anaglyph-3d.md) (`style:stereo-anaglyph-3d`) uses this
- [Stylized 3D](../style/stylized-3d.md) (`style:stylized-3d`) uses this
- [Toon and cel](../style/toon-and-cel.md) (`style:toon-and-cel`) uses this
- [Ukiyo-e and Japanese woodblock](../style/ukiyo-e-and-japanese-woodblock.md) (`style:ukiyo-e-and-japanese-woodblock`) uses this
- [Vector display wireframe](../style/vector-display-wireframe.md) (`style:vector-display-wireframe`) uses this
- [Oscilloscope music](../style/vector-display-wireframe--oscilloscope-music.md) (`style:vector-display-wireframe/oscilloscope-music`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [FluidSynth 2.3.4 command-line source](https://github.com/FluidSynth/fluidsynth/blob/v2.3.4/src/fluidsynth.c) · Reviewed 2026-12-12 · music.render sends each GM or supplied SoundFont part to FluidSynth’s fast file renderer with chorus and reverb disabled. Inspect the dry stem against the score and the selected sound bank.
  **Limit** · The packaged FluidSynth runs as a separate program with GPL-linked components. Retain the MuseScore General credit when used and check rights for supplied sound banks. Verify the installed revision separately.
- [sfizz 1.2.3 offline SFZ renderer](https://github.com/sfztools/sfizz/blob/1.2.3/clients/sfizz_render.cpp) · Reviewed 2026-12-12 · music.render invokes sfizz_render for SFZ and library instruments. Check the MIDI, sample map, output rate, note overlap and audible tails against the requested part.
  **Limit** · The operation has no polyphony setting. Supply all referenced samples for a custom SFZ and verify their usage rights separately.
- [Surge XT Python bindings](https://github.com/surge-synthesizer/surge/blob/main/README.md#building-and-using-the-python-bindings) · Reviewed 2026-12-12 · music.render sends a patch and timed events to a separate Python driver for Surge XT instruments. The project describes the surgepy binding used to control the synth.
  **Limit** · Render Box runs the GPL-licensed Surge XT binding in a separate process. The upstream main branch can differ from the pinned 1.3.4 release. Verify the supplied patch and event timing.
