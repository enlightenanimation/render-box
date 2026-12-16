# Wall-aware fog of war with a shared perception system

Method · `method:implement-fog-of-war`

Let deterministic CPU perception own ranges, line of sight and visibility; encode angular visible distances into a fixed lookup texture; render soft wall-aware fog with one full-screen shader; gameplay never reads fog pixels.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/codex/implement-fog-of-war/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: fog of war, line of sight, visibility mask

## When to use

Orthographic or isometric action games needing visibility masks and hidden-enemy rules.

## Decide

Separate perception truth from presentation.

## Inputs

Obstacle geometry, player and enemy vision ranges, ray budget.

## Method

Cast a budgeted ray fan against obstacles on the CPU; write distances per angle to a 1D texture; shade fog radially from it with softening; feed perception results to targeting; handle menus and lifecycle; write deterministic tests.

## Expected artifact

A fog-of-war system with tests.

## Check

Deterministic perception tests; no spoke or seam artefacts; hidden enemies untargetable.

## Failure clue

Spokes from too few rays, gameplay reading fog colour, seams at angle wrap.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/codex/implement-fog-of-war/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:implement-fog-of-war provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): read in mengto/skills at 6f5ed48224e2: agent-skills/codex/implement-fog-of-war/SKILL.md names 'three'
