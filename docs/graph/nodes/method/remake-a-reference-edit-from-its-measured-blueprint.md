# Remake a reference edit from its measured blueprint

Method · `method:remake-a-reference-edit-from-its-measured-blueprint`

Measure a liked reel's cuts, per-shot energy, beats, BPM, loudness curve and drop, then rebuild the same structure with new footage, landing the hero shot on the drop.

- Source: https://github.com/ronak-create/fablecut/blob/4b8570074cc90f46316016120f11b6cf2d157944/CLAUDE.md
- First published 2026-07-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/ronak-create/FableCut)
- Also called: beat sync edit, edit blueprint, make it like this video, remake reel
- 'beat sync edit' also names, in rank order: `method:cut-clips-on-detected-beats-with-editor-beat-markers`

## When to use

Someone says make it like this video.

## Decide

Copy only what is measurable; match footage to each shot's energy (calm under about 40, motion over about 70).

## Inputs

Reference video, user's footage, optional licensed music.

## Method

Analyse the reference; copy canvas size and fps; put beats into markers; lay music from 0; place one clip per shot at the same start and duration with an in-point where something happens; land the hero on the drop with a ramp, impact frame or whip; adjust the cut threshold if cuts are missed or camera motion reads as cuts.

## Expected artifact

An edit whose cut grid matches the reference.

## Check

Cut times align with the reference shots; hero shot starts at the drop.

## Failure clue

Dead footage inside a short shot window; music clip shorter than the edit.

## Provenance

ronak-create/fablecut skills/remake-reel/SKILL.md

## Links

- part of [FableCut](../repo/ronak-create--fablecut.md) (`repo:ronak-create/fablecut`): method:remake-a-reference-edit-from-its-measured-blueprint provenance names 'ronak create fablecut'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): read in ronak-create/fablecut at 4b8570074cc9: skills/remake-reel/SKILL.md names 'ffmpeg'
- verifies [MP4](../format/mp4.md) (`format:mp4`): read in ronak-create/fablecut at 4b8570074cc9: skills/remake-reel/SKILL.md names 'mp4'
