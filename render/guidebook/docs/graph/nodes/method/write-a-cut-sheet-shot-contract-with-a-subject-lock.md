# Write a cut-sheet shot contract with a subject lock

Method · `method:write-a-cut-sheet-shot-contract-with-a-subject-lock`

For a short cut-driven film handed to a coding model or text-to-video generator: one contract line of countable numbers, a marker list that locks the subject, then one row per cut with one new event each.

- Source: https://github.com/rlaope/oh-my-hermes/blob/e81ff2fc33afcd0282de64d82258d94419424f71/.claude/agent-skills/omh-show-reel/references/cut-sheet.md
- First published 2026-06-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/rlaope/oh-my-hermes)
- Also called: cut sheet, shot list prompt, subject lock, text-to-video shot contract
- 'shot list prompt' also names, in rank order: `method:write-a-timed-action-script-v2v-prompt-when-the-reference-only-guides`

## When to use

A teaser, title sequence or reveal of 30 s or less built from written shots, or a remake of a supplied reference video in another subject.

## Decide

Use only when the brief asks for cuts; a one-scene promo keeps one scene; never for explainers.

## Inputs

Aspect, duration, cut count, fps, graphic-vs-action share, an 'A x B' style, 4-6 named colours, reference art of the subject.

## Method

Open with one sentence of acceptance numbers; list 3-8 observable subject markers plus a never-redesign clause, repeated in every chunk if the prompt is split; write 'CUT NN | start-end - ground; focal event; graphic device; exit transition' rows with sound alongside; measure reference timing; run numbered FIX rounds.

## Expected artifact

A cut table that a builder or generator follows and QA can count.

## Check

Count cuts and durations in the output, check palette against the named colours, check every marker survives each cut.

## Failure clue

Rows needing 'and then' twice; subject drifting across cuts because markers were adjectives or art was missing.

## Provenance

rlaope/oh-my-hermes .claude/agent-skills/omh-show-reel/references/cut-sheet.md

## Links

- part of [showreel (revfactory)](../repo/revfactory--showreel.md) (`repo:revfactory/showreel`): read in rlaope/oh-my-hermes at e81ff2fc33af: .claude/agent-skills/omh-show-reel/references/cut-sheet.md names 'showreel'
- part of [oh-my-hermes](../repo/rlaope--oh-my-hermes.md) (`repo:rlaope/oh-my-hermes`): method:write-a-cut-sheet-shot-contract-with-a-subject-lock provenance names 'rlaope oh my hermes'
