# Combat animation standard with per-frame arm tests and blind critics

Method · `method:game-dev-combat-animation`

Design attack keys from upper-arm, forearm and blade intents, test every frame on the real skinned mesh for stretched, locked or twisted arms, check from every player camera, then judge with two blind critics and a blind A/B against the last release.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-combat/game-dev-combat-animation/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: arm wrist check, attack animation, blind A/B, combat animation
- 'attack animation' also names, in rank order: `skill:render-box-rigged-character-and-motion-cycle`, `method:time-pixel-sprite-actions-with-anticipation-strike-recovery-keys`

## When to use

Building or fixing melee, bow, spell or monster attack animations.

## Decide

Trust per-frame numeric tests on the skinned mesh before critics; critics judge full-resolution frames.

## Inputs

Rig, move list, release history, camera set.

## Method

Write numbered rules; author keys from limb intents; run per-frame tests for arm length, wrist bend and hand pose; render contact sheets from front and in-game cameras; run two blind critics (5 criteria x 0-2, lower counts) and a blind A/B against the previous release.

## Expected artifact

Fixed animation clips, test logs and judge results.

## Check

Per-frame tests pass; A/B wins over last release; critic scores per criterion.

## Failure clue

Wrong bone-local axes, critics misled by thumbnails, frozen straight-armed follow-through.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-combat/game-dev-combat-animation/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:game-dev-combat-animation provenance names 'mengto skills'

## Linked from

- [Blind A/B against the last release](../verifier/blind-ab-against-last-release.md) (`verifier:blind-ab-against-last-release`) verifies this
- [Fixed-standard critic for attack animation sheets](../verifier/fixed-standard-attack-animation-critic.md) (`verifier:fixed-standard-attack-animation-critic`) verifies this
