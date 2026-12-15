# Decide what earns an on-screen graphic in speech-led video

Method · `method:decide-what-earns-an-on-screen-graphic-in-speech-led-video`

For talking-head edits, add a graphic only for hard content speech carries badly, quote it verbatim, keep one idea per graphic and reveal each item on the beat where it is spoken.

- Source: https://github.com/pireel/pireel/blob/51fb48795c671411a9210b1c5b26038550270e54/packages/studio-engine/src/prompts/presets/general.ts
- First published 2026-07-20 (day; repository created on GitHub) · [source](https://api.github.com/repos/pireel/pireel)
- Also called: b-roll decision, editorial rules, spoken beat reveal, talking head graphics

## When to use

Planning overlays for a speech-led or general video with a word-timed transcript.

## Decide

Return no graphic for connective lines, restatements or repeats of a neighbour; otherwise one idea, taken verbatim.

## Inputs

Word-aligned transcript; neighbouring graphics; scene design; duration.

## Method

Ask whether the moment holds a figure, comparison, list, name or verdict; if not, answer none. Copy numbers and names exactly as said. Keep it readable in one or two seconds. With timed beats, hide each item until the word that first mentions it; without, reveal sequences one by one at speaking pace. Vary treatment from neighbours only when fit is equal. Execute named moves (handoff, anchor, build, setup and payoff, chapter) as stated.

## Expected artifact

A per-moment decision: none, or one graphic with beat-timed reveals.

## Check

Diff on-screen numbers against the transcript; check reveal times equal word times; count graphics shown at time zero in final state (should be none).

## Failure clue

Subtitles mistaken for graphics, rounded or invented figures, full final state visible on the first frame.

## Provenance

pireel/pireel packages/studio-engine/src/prompts/presets/{spoken.ts,general.ts}

## Links

- part of [pireel](../repo/pireel--pireel.md) (`repo:pireel/pireel`): method:decide-what-earns-an-on-screen-graphic-in-speech-led-video provenance names 'pireel pireel'
