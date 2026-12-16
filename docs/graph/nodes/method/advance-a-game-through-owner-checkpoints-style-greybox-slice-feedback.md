# Advance a game through owner checkpoints: style, greybox, slice, feedback

Method · `method:advance-a-game-through-owner-checkpoints-style-greybox-slice-feedback`

Build a game in gated stages where the owner approves mock-up stills of the style, then a two-minute greybox, then a replayable slice, recording each verdict verbatim; feedback rounds compare play of a named reference game first.

- Source: https://github.com/hkuds/game-anything/blob/a53cb0a3939c64a8fc17550e84899c29829fb58f/harness/skills/game-anything/SKILL.md
- First published 2026-12-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/HKUDS/Game-Anything)
- Also called: game production gates, greybox, owner checkpoint, style approval, vertical slice
- 'vertical slice' also names, in rank order: `method:build-isometric-arpg`

## When to use

An agent builds a game for a person who must steer it without reading code.

## Decide

Freeze the person's words as requirements; stop at each checkpoint and record approve or revise with their note; leave verdicts pending until they actually play.

## Inputs

Kickoff answers (verbatim), chosen reference game and genre template, style pack.

## Method

Interview with one recommended default per question; map each answer to a checkable requirement. Show title, world, main action and UI mock-ups per platform and locale; record the verdict. Start from a template, keep a working action-feedback-result-retry loop, and greybox to about two minutes. Finish a replayable slice; give a playable link; have the owner play the reference then the candidate and grade it; run two or three fix rounds with build ids.

## Expected artifact

Checkpoint records with owner words, stills, builds per revision.

## Check

Every requirement maps to evidence; each checkpoint has a recorded verdict; a newcomer reaches a result within the first minute.

## Failure clue

Assumed choices not marked as assumed; acceptance recorded before the owner played.

## Provenance

HKUDS/Game-Anything harness/skills/game-anything/SKILL.md, ga-start/SKILL.md, ga-production/SKILL.md

## Links

- part of [Game-Anything](../repo/hkuds--game-anything.md) (`repo:hkuds/game-anything`): method:advance-a-game-through-owner-checkpoints-style-greybox-slice-feedback provenance names 'hkuds game anything'
- uses [Gate game design documents with genre-weighted section and data contracts](gate-game-design-documents-with-genre-weighted-section-and-data-contracts.md) (`method:gate-game-design-documents-with-genre-weighted-section-and-data-contracts`): read in hkuds/game-anything at a53cb0a3939c: README.md names 'spec check'

## Linked from

- [Game-Anything harness A/B evaluation](../verifier/game-anything-harness-ab-eval.md) (`verifier:game-anything-harness-ab-eval`) verifies this
