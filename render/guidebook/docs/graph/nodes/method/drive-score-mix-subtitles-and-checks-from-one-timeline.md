# Drive score, mix, subtitles and checks from one timeline file

Method · `method:drive-score-mix-subtitles-and-checks-from-one-timeline`

Keep sections, tempo, beats and hit points in one timeline module exported to JSON; picture, score, mixer, subtitles and cue checks all read the same numbers.

- Source: https://github.com/lemomo-ai/lemo-opuscar/blob/439b98af08b04400f8fd8a8dd19cd773c0c96532/DIRECTOR.md
- First published 2026-09-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/lemomo-ai/lemo-opuscar)
- Also called: cue map, music grid first, single timeline

## When to use

A film where cuts, actions and subtitles must land on musical beats.

## Decide

Write the cue map before animating and lock picture to the music grid, not the other way round.

## Inputs

Sections with start time, bpm and beat count; named hits as section plus beat.

## Method

Define SECS and HIT in timeline.js; export timeline.json; picture code positions every key action from it; score generator places accents from it; mixer reads EV; a cue-check script compares each visual hit with its music cue.

## Expected artifact

timeline.json shared by every stage; cue report near 0 ms per hit.

## Check

Cue check lists every hit with its offset; aim for 0 ms.

## Failure clue

Hits hard-coded in seconds in several files drift apart after one tempo change.

## Provenance

github.com/lemomo-ai/lemo-opuscar @439b98af (AGENTS.md, DIRECTOR.md, TECHNIQUE.md, styles/*/demo) TECHNIQUE.md section 3, styles/*/demo/tools/cuecheck.py

## Links

- part of [lemo-opuscar](../repo/lemomo-ai--lemo-opuscar.md) (`repo:lemomo-ai/lemo-opuscar`): method:drive-score-mix-subtitles-and-checks-from-one-timeline provenance names 'lemomo ai lemo opuscar'

## Linked from

- [Score cue to picture hit offset check](../verifier/score-cue-to-picture-hit-offset.md) (`verifier:score-cue-to-picture-hit-offset`) verifies this
