# Plan music cues from a transcript timeline

Method · `method:plan-music-cues-from-a-transcript-timeline`

Decide where a video needs music and score it as sections that share one sound world but differ in mood, energy and tempo.

- Source: https://github.com/erhanmeydan/kilnframe/blob/73678b69a24b003370a42dbbd9953d5814d20064/README.md
- First published 2026-10-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/erhanmeydan/kilnframe)
- Also called: composition plan, music cue plan, score plan

## When to use

A narrated or story video needs a soundtrack timed to its content.

## Decide

Music only where it adds narrative value (silence and no-music are valid); one instrument family and harmony for the whole piece.

## Inputs

Transcript with word times or the locked timeline and duration; creative direction; editor wishes.

## Method

Split by topic or dramatic turn into sections with start and end seconds, mood, energy, tempo, a generation prompt and a transition; keep the shared world sentence in every section.

## Expected artifact

A JSON cue plan a music model or library can render per section.

## Check

Sections fit the real duration; transitions land on section boundaries; listen for a consistent palette.

## Failure clue

Wall-to-wall music; instrument changes between sections; durations from guesses instead of the real timeline.

## Provenance

erhanmeydan/kilnframe prompts/music-plan.md; saturndec/waoowaoo creative-skills/music-direction/SKILL.md

## Links

- part of [Kilnframe](../repo/erhanmeydan--kilnframe.md) (`repo:erhanmeydan/kilnframe`): method:plan-music-cues-from-a-transcript-timeline provenance names 'erhanmeydan kilnframe'
- part of [waoowaoo](../repo/saturndec--waoowaoo.md) (`repo:saturndec/waoowaoo`): method:plan-music-cues-from-a-transcript-timeline provenance names 'saturndec waoowaoo'
