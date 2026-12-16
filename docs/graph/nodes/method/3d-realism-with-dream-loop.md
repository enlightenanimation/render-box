# Raise a three.js scene to a realism target with a scored loop

Method · `method:3d-realism-with-dream-loop`

Improve realism in rounds: a target picture per part, one part changed per round, frozen before captures served from a second port, deterministic headless captures, and a fresh blind judge scoring each part out of 10 against a numeric bar.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/mac-development/3d-realism-with-dream-loop/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: blind judge rounds, dream loop, realism scorecard
- 'dream loop' also names, in rank order: `repo:achimala/dream-loop`

## When to use

A real-time 3D scene must reach a stated quality bar (for example every view at least 8/10).

## Decide

Change one part per round; judge with fresh blind judges, never the agent that did the work; stop only when every judged view meets the bar.

## Inputs

The live scene, Dream Loop for target images, a capture script, a judge prompt template.

## Method

Make a target picture for each part; freeze the pre-round engine on a second port; capture before and after headlessly at fixed size and pixel ratio with fresh pages and state set via the public API after refinement converges; send pairs to a blind judge; record score, change and open faults per round.

## Expected artifact

A per-part round log (captures, judge prompt, one-line verdict) and a scene meeting the bar.

## Check

Every judged view scores at or above the bar from a judge who did not see the code.

## Failure clue

Scores rising while captures change size or timing; several parts changed in one round; judge reused across rounds.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/mac-development/3d-realism-with-dream-loop/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:3d-realism-with-dream-loop provenance names 'mengto skills'
- uses [dream-loop](../repo/achimala--dream-loop.md) (`repo:achimala/dream-loop`): method:3d-realism-with-dream-loop inputs names 'dream loop'

## Linked from

- [Per-part blind realism scorecard out of 10](../verifier/per-part-blind-realism-scorecard.md) (`verifier:per-part-blind-realism-scorecard`) verifies this
