# Test playable web games with a journey matrix and real browser evidence

Method · `method:test-playable-web-games`

Map the player journey and device variants into a matrix, prefer deterministic fixtures for logic, and add short real playthroughs for controls, saves, accessibility and console and performance smoke.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/test-playable-web-games/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: game QA, playthrough testing, test matrix
- 'game qa' also names, in rank order: `verifier:browser-game-invariants-visual-and-fps-suite`

## When to use

Gameplay QA, regression or release verification for a browser game.

## Decide

A green build is not gameplay proof.

## Inputs

Game, journey steps, device variants.

## Method

Write the matrix (launch to completion, plus keyboard, touch portrait, touch landscape, reduced motion); build deterministic tests; run short real playthroughs per variant; capture evidence.

## Expected artifact

Test matrix results and evidence.

## Check

Each matrix cell has a deterministic test or recorded playthrough.

## Failure clue

Only unit tests, missing mobile or save paths.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/test-playable-web-games/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:test-playable-web-games provenance names 'mengto skills'

## Linked from

- [Playable game journey matrix](../verifier/playable-game-journey-matrix.md) (`verifier:playable-game-journey-matrix`) verifies this
