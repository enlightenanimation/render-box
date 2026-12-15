# Build a motion showreel on a measured beat grid with one transformed motif

Method · `method:build-a-motion-showreel-on-a-measured-beat-grid-with-one-transformed-motif`

Make a 10-30 s brand reel as six or seven labelled craft chapters that each turn one brand motif into the next, cut on a measured beat grid, under a persistent HUD, ending on the motif in the lockup.

- Source: https://github.com/nateherkai/hyperframes-student-kit/blob/10511e5af86fc47756ea89803b397422e2d89284/.claude/skills/motion-showreel/SKILL.md
- First published 2026-04-18 (day; repository created on GitHub) · [source](https://api.github.com/repos/nateherkai/herk-edit-kit)
- Also called: brand reel, motion reel, showreel, sizzle reel
- 'motion reel' also names, in rank order: `skill:render-box-showreel-breakdown-and-tool-demo`
- 'showreel' also names, in rank order: `skill:render-box-showreel-breakdown-and-tool-demo`, `repo:revfactory/showreel`

## When to use

A short brand or capability reel cut to music must feel designed rather than a slideshow.

## Decide

Choose the brand's most reduced element as the motif; transitions transform objects rather than cut, except in a short climax flurry; reserve one colour for the flurry.

## Inputs

Brand marks and colours, a reference reel to measure, a music bed.

## Method

Measure the reference (contact sheets, per-frame luminance, audio RMS and onsets) to get tempo and cut positions. Lay chapters on the beat grid with a script that prints seconds and frames per cut. Give each chapter one craft label and one tool overlay, keep a HUD (marks, spec line, timecode, progress ruler, chapter label) driven by a pure function of time, flip value or saturation at each chapter change, place SFX on beats and premix the bed with them to a loudness target.

## Expected artifact

A reel composition, a beat sheet, and a mixed master.

## Check

Every hard cut within two frames of a grid line; luminance flips at chapter changes; mix at the loudness target.

## Failure clue

Cuts drift off the music because the grid came from a nominal BPM; chapters look alike so the reel reads as one long shot.

## Provenance

nateherkai/hyperframes-student-kit .claude/skills/motion-showreel/SKILL.md and references/reference-breakdown.md

## Links

- part of [Herk Edit Kit (hyperframes-student-kit)](../repo/nateherkai--hyperframes-student-kit.md) (`repo:nateherkai/hyperframes-student-kit`): method:build-a-motion-showreel-on-a-measured-beat-grid-with-one-transformed-motif provenance names 'nateherkai hyperframes student kit'
- uses [Splice generated music onto a cut grid from kick-band phase](splice-generated-music-onto-a-cut-grid-from-kick-band-phase.md) (`method:splice-generated-music-onto-a-cut-grid-from-kick-band-phase`): method:build-a-motion-showreel-on-a-measured-beat-grid-with-one-transformed-motif summary names 'beat grid'
- uses [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`): method:build-a-motion-showreel-on-a-measured-beat-grid-with-one-transformed-motif provenance names 'hyperframes'
