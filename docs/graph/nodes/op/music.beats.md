# music.beats

Render Box operation · `op:music.beats`

Reads the beat grid of a song (any audio or video input) with librosa's beat tracker (ISC), on CPU with no trained weights.

- Source: ops.py (OPS['music.beats'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: beat grid, bpm, cut on the beat, downbeats, music.beats, tempo, 节拍检测
- 'beat grid' also names, in rank order: `method:splice-generated-music-onto-a-cut-grid-from-kick-band-phase`

## Guidance

Reads the beat grid of a song (any audio or video input) with librosa's beat tracker (ISC), on CPU with no trained weights. Writes out/beats.json: tempo_bpm_median, beats (each t_s, bar, beat_in_bar, strength, and frame at fps when fps is given), downbeats (the t_s of each bar's first beat) and tempo_curve (the tempo around each beat); and out/click.wav, a click on every beat, higher on a bar's first, to lay under the song and hear the grid. beats_per_bar defaults to 4. librosa hears no bar lines: the bar's first beat is the phase whose beats are loudest, and beats.json says downbeats_estimated true, so check bar 1 against the click before cutting on bars. bpm_hint (default 120) is where the tempo search starts: give it when the answer is double or half the song's tempo. The call fails, naming why, when fewer than 8 beats are found in more than 10 s or when more than a fifth of neighbouring beat intervals differ by over 40 percent (free time or a tempo change: cut the song into parts). Cut pictures on beats with frame; give beats.json to music.sections to put section boundaries on bar lines. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for the beat and bar times a cut or pulse lands on. Not for where a song's parts change: use music.sections.

## Choice

- Best for: the beat and bar times a cut or pulse lands on
- Not for: where a song's parts change
- Instead: `music.sections`
- Costs: cpu on cpu, start 45.0 s, 0.1 s per input_second (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 900 s
- Evidence (best_for, row): ops.py OPS['music.beats'] guidance
- Evidence (costs, estimate): design estimate, not a live call: one onset pass and librosa's beat tracker, plus about 10 s on a machine's first call while numba compiles
- Evidence (limits, row): ops.py OPS['music.beats'] params and guidance
- Evidence (instead, row): ops.py OPS['music.sections'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row music.beats: writes out/beats.json
- uses [WAV audio](../format/wav.md) (`format:wav`): ops.py row music.beats: writes out/click.wav
- uses [librosa](../tool/librosa.md) (`tool:librosa`): ops.py row music.beats: its guidance names librosa

## Linked from

- [render-box-audio](../skill/render-box-audio.md) (`skill:render-box-audio`) uses this
- [render-box-audio-visualizer-and-lyric-video](../skill/render-box-audio-visualizer-and-lyric-video.md) (`skill:render-box-audio-visualizer-and-lyric-video`) uses this
- [render-box-motion-comic](../skill/render-box-motion-comic.md) (`skill:render-box-motion-comic`) uses this
- [render-box-music-video](../skill/render-box-music-video.md) (`skill:render-box-music-video`) uses this
- [render-box-sound-synthesis](../skill/render-box-sound-synthesis.md) (`skill:render-box-sound-synthesis`) uses this
- [render-box-title-sequence-and-credits](../skill/render-box-title-sequence-and-credits.md) (`skill:render-box-title-sequence-and-credits`) uses this
- [render-box-vj-loop-set](../skill/render-box-vj-loop-set.md) (`skill:render-box-vj-loop-set`) uses this
- [render-pipeline-motion-graphics](../skill/render-pipeline-motion-graphics.md) (`skill:render-pipeline-motion-graphics`) uses this
- [render-pipeline-music-video](../skill/render-pipeline-music-video.md) (`skill:render-pipeline-music-video`) uses this
- [render-studio-animatic](../skill/render-studio-animatic.md) (`skill:render-studio-animatic`) uses this
- [render-studio-edit](../skill/render-studio-edit.md) (`skill:render-studio-edit`) uses this
- [2D cut-out and rigged puppet](../style/2d-cut-out-and-rigged-puppet.md) (`style:2d-cut-out-and-rigged-puppet`) uses this
- [Abstract 3D motion design](../style/abstract-3d-motion-design.md) (`style:abstract-3d-motion-design`) uses this
- [Analog film and archive](../style/analog-film-and-archive.md) (`style:analog-film-and-archive`) uses this
- [Anamorphic widescreen cinema](../style/anamorphic-widescreen-cinema.md) (`style:anamorphic-widescreen-cinema`) uses this
- [Anime](../style/anime.md) (`style:anime`) uses this
- [Art deco](../style/art-deco.md) (`style:art-deco`) uses this
- [Bauhaus geometric](../style/bauhaus-geometric.md) (`style:bauhaus-geometric`) uses this
- [Constructivist poster](../style/constructivist-poster.md) (`style:constructivist-poster`) uses this
- [Flat vector](../style/flat-vector.md) (`style:flat-vector`) uses this
- [Glass and liquid gloss](../style/glass-and-liquid-gloss.md) (`style:glass-and-liquid-gloss`) uses this
- [Glitch, CRT and Y2K screen](../style/glitch-crt-and-y2k-screen.md) (`style:glitch-crt-and-y2k-screen`) uses this
- [Hand-drawn sketch and doodle](../style/hand-drawn-sketch-and-doodle.md) (`style:hand-drawn-sketch-and-doodle`) uses this
- [Hand-painted 3D](../style/hand-painted-3d.md) (`style:hand-painted-3d`) uses this
- [High-key studio white](../style/high-key-studio-white.md) (`style:high-key-studio-white`) uses this
- [Infrared false-colour photo](../style/infrared-false-colour-photo.md) (`style:infrared-false-colour-photo`) uses this
- [Isometric and miniature](../style/isometric-and-miniature.md) (`style:isometric-and-miniature`) uses this
- [Kinetic typography](../style/kinetic-typography.md) (`style:kinetic-typography`) uses this
- [Limited palette and noir](../style/limited-palette-and-noir.md) (`style:limited-palette-and-noir`) uses this
- [Low poly, voxel and PS1 retro](../style/low-poly-voxel-and-ps1-retro.md) (`style:low-poly-voxel-and-ps1-retro`) uses this
- [Memphis design](../style/memphis-design.md) (`style:memphis-design`) uses this
- [Mid-century modern](../style/mid-century-modern.md) (`style:mid-century-modern`) uses this
- [Motion graphics](../style/motion-graphics.md) (`style:motion-graphics`) uses this
- [Op art optical](../style/op-art-optical.md) (`style:op-art-optical`) uses this
- [Painted, watercolour and matte](../style/painted-watercolour-and-matte.md) (`style:painted-watercolour-and-matte`) uses this
- [Paper, collage, clay and stop-motion](../style/paper-collage-clay-and-stop-motion.md) (`style:paper-collage-clay-and-stop-motion`) uses this
- [Pen-and-ink and engraving](../style/pen-and-ink-and-engraving.md) (`style:pen-and-ink-and-engraving`) uses this
- [Photoreal 3D](../style/photoreal-3d.md) (`style:photoreal-3d`) uses this
- [Plotter and geometric line art](../style/plotter-and-geometric-line-art.md) (`style:plotter-and-geometric-line-art`) uses this
- [Sci-fi and hard surface](../style/sci-fi-and-hard-surface.md) (`style:sci-fi-and-hard-surface`) uses this
- [Shader and generative](../style/shader-and-generative.md) (`style:shader-and-generative`) uses this
- [Stereo anaglyph 3D](../style/stereo-anaglyph-3d.md) (`style:stereo-anaglyph-3d`) uses this
- [Stylized 3D](../style/stylized-3d.md) (`style:stylized-3d`) uses this
- [Swiss grid typography](../style/swiss-international-grid.md) (`style:swiss-international-grid`) uses this
- [Toon and cel](../style/toon-and-cel.md) (`style:toon-and-cel`) uses this
- [Vector display wireframe](../style/vector-display-wireframe.md) (`style:vector-display-wireframe`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [librosa beat tracker](https://librosa.org/doc/latest/generated/librosa.beat.beat_track.html) · Reviewed 2026-12-13 · music.beats places beats with librosa's dynamic-programming tracker from an onset envelope, starting its tempo search at bpm_hint. Lay click.wav under the song to hear the grid.
  **Limit** · The tracker assumes a near-steady tempo and returns no bar lines. Render Box picks the bar phase from beat loudness and marks downbeats as estimated; double and half tempo are common errors.
