# Write narration sized to a target duration

Method · `method:write-narration-sized-to-a-target-duration`

Write spoken narration for an animated video at a target length using a per-language word rate, one concrete idea per paragraph for the animator.

- Source: https://github.com/erhanmeydan/kilnframe/blob/73678b69a24b003370a42dbbd9953d5814d20064/packages/core/prompts/story.md
- First published 2026-10-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/erhanmeydan/kilnframe)
- Also called: narration script, voiceover length, words per second

## When to use

A brief must become a voiceover for an animated explainer.

## Decide

Spoken style with short sentences; stay within about 10% of the word count implied by duration and language rate.

## Inputs

Brief, target duration, language.

## Method

Compute target words from duration times the narrator rate, write paragraphs of two to four sentences each giving an object, number, process or contrast to show.

## Expected artifact

Narration text sized to the duration.

## Check

Word count within tolerance; TTS duration close to target.

## Failure clue

Written-language sentences; abstract paragraphs with nothing to show.

## Provenance

erhanmeydan/kilnframe packages/core/prompts/story.md

## Links

- part of [Kilnframe](../repo/erhanmeydan--kilnframe.md) (`repo:erhanmeydan/kilnframe`): method:write-narration-sized-to-a-target-duration provenance names 'erhanmeydan kilnframe'
