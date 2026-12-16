# Clean speech only for the defects a review names

Method · `method:clean-speech-only-for-defects-a-review-names`

Run a review that names noise, hum, sibilance, clipping or room echo, then fix only those on dialogue clips with adjustable live effects, at moderate strength so word onsets survive; never run voice enhancement on music or effects.

- Source: https://github.com/iterative-computer/powermove/blob/4c7377b659cadc9714f53b977c3a0462cb612615/apps/native/crates/agents/skills/sound-cleanup/SKILL.md
- First published 2026-08-21 (day; repository created on GitHub) · [source](https://api.github.com/repos/iterative-computer/powermove)
- Also called: de-ess, dehum, denoise dialogue, dereverb, voice cleanup
- 'dereverb' also names, in rank order: `repo:fgnt/nara_wpe`

## When to use

Recorded speech has hiss, hum, a busy or echoey room, harsh esses or pops.

## Decide

Fix what the review names, not everything; tag clip roles so fixes hit only dialogue; raise strength only while the noise still distracts.

## Inputs

Mix with clip roles (dialogue, music, effects); review report.

## Method

Mark each clip role. Apply voice enhancement at a default amount to voices with noise; add dereverb only on echoey rooms (it costs words on dry ones); use a voice chain preset (enhance, rumble cut, expander, de-esser, limiter) where it fits; add mains-hum removal at the right frequency; re-run the review.

## Expected artifact

Clear, close dialogue with quiet pauses and all words intact.

## Check

Re-run the review: named defects gone, no new clipping; listen to word onsets after strong noise reduction.

## Failure clue

Pauses dead silent and consonants thinned from enhancement at maximum; music damaged by a voice-only process.

## Provenance

https://github.com/iterative-computer/powermove/blob/4c7377b659cadc9714f53b977c3a0462cb612615/apps/native/crates/agents/skills/sound-cleanup/SKILL.md

## Links

- part of [Powermove](../repo/iterative-computer--powermove.md) (`repo:iterative-computer/powermove`): method:clean-speech-only-for-defects-a-review-names provenance names 'iterative computer powermove'
