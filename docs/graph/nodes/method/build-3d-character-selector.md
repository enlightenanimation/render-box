# Generate an original 3D cast and a full-body character selector

Method · `method:build-3d-character-selector`

Create characters from identity and full-body references, keep a high master and a budgeted browser GLB, and build a selection screen that frames the full body beside measured controls with token-guarded asynchronous swaps.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-3d-character-selector/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: GLB characters, character select, roster screen

## When to use

Character generation, a casting room, wardrobe or playable roster.

## Decide

Start from approved models when they exist.

## Inputs

Identity and full-body references, approved models.

## Method

Generate or import characters; inspect face, hands, boots; make budgeted browser copies; fit figure into free viewport space; on swap increment a request token and keep the current figure until the new one decodes.

## Expected artifact

Textured GLBs and a selector screen.

## Check

Rapid roster switching never shows a stale or wrong character; budgets measured.

## Failure clue

Race conditions showing the wrong character, figure cropped by controls.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-3d-character-selector/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:build-3d-character-selector provenance names 'mengto skills'
