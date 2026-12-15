# Splice generated music onto a cut grid from kick-band phase

Method · `method:splice-generated-music-onto-a-cut-grid-from-kick-band-phase`

Measure a music take's true beat period by onset autocorrelation and a fold sweep, take the downbeat phase from the kick band only, then splice chosen bars onto the edit's grid with ffmpeg.

- Source: https://github.com/nateherkai/hyperframes-student-kit/blob/10511e5af86fc47756ea89803b397422e2d89284/.claude/skills/motion-showreel/scripts/music-grid.mjs
- First published 2026-04-18 (day; repository created on GitHub) · [source](https://api.github.com/repos/nateherkai/herk-edit-kit)
- Also called: BPM drift, beat grid, kick phase, music splice
- 'beat grid' also names, in rank order: `op:music.beats`

## When to use

A generated or stock music take must line up with cuts already planned on a beat grid.

## Decide

Trust a measured period near the target BPM, not the nominal one; phase from a lowpassed kick band, not the full band.

## Inputs

Music take, target BPM, the cut grid, the segments to keep.

## Method

Compute an onset envelope, autocorrelate near the target tempo and refine the period by folding onsets over candidate periods. Lowpass around 120 Hz to fold the kick and get the phase; print both phases to catch off-beat locking. Print per-bar RMS, low-band level and onset density to find intro, riser, drop and break. Cut the chosen bar ranges, crossfade them onto the grid, and fade the tail.

## Expected artifact

A music bed whose downbeats land on the cut grid.

## Check

Overlay onsets of the spliced bed on the grid; hits within a frame of grid lines.

## Failure clue

Every splice half a beat late (hi-hat lock); tempo creep across a long bed (nominal BPM used).

## Provenance

nateherkai/hyperframes-student-kit .claude/skills/motion-showreel/scripts/music-grid.mjs and splice-music.mjs

## Links

- alternative to [Cut clips on detected beats with editor beat markers](cut-clips-on-detected-beats-with-editor-beat-markers.md) (`method:cut-clips-on-detected-beats-with-editor-beat-markers`): fits the music to a fixed cut grid instead of cutting clips on detected beats
- part of [Herk Edit Kit (hyperframes-student-kit)](../repo/nateherkai--hyperframes-student-kit.md) (`repo:nateherkai/hyperframes-student-kit`): method:splice-generated-music-onto-a-cut-grid-from-kick-band-phase provenance names 'nateherkai hyperframes student kit'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): method:splice-generated-music-onto-a-cut-grid-from-kick-band-phase summary names 'ffmpeg'

## Linked from

- [Build a motion showreel on a measured beat grid with one transformed motif](build-a-motion-showreel-on-a-measured-beat-grid-with-one-transformed-motif.md) (`method:build-a-motion-showreel-on-a-measured-beat-grid-with-one-transformed-motif`) uses this
