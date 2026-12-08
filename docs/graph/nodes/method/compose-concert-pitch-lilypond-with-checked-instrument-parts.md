# Compose concert-pitch LilyPond with checked instrument parts

Method · `method:compose-concert-pitch-lilypond-with-checked-instrument-parts`

Keep music variables at concert pitch in LilyPond, record ensemble and player limits, render full score, transposed parts and practice audio, and check ranges.

- Also called: instrument parts, lilypond, score, transposition

## When to use

A person wants playable sheet music from an idea.

## Decide

Write at concert pitch; let parts transpose.

## Inputs

Brief, ensemble, player limits.

## Method

Capture ensemble.json; write score.ly variables; render with the script; check each part against instrument range and limits; produce score, parts, practice tracks.

## Expected artifact

score PDF, part PDFs, MIDI/audio, score.html.

## Check

No note outside a player's declared range; parts transpose correctly.

## Failure clue

Out-of-range notes, parts written in written pitch twice.

## Provenance

github.com/autonomous-ai/openharness store/agents/score

## Links

- implements [LilyPond source](../format/lilypond.md) (`format:lilypond`)
- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`)
- requires [LilyPond](../tool/lilypond.md) (`tool:lilypond`)
