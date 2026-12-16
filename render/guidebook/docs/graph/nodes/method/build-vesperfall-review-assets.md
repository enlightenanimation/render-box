# Card-plus-inspector asset review pairs with provenance

Method · `method:build-vesperfall-review-assets`

For each catalog asset, pair a transparent card PNG with an isolated live model inspector, choosing the actual runtime source first and recording provenance, grounding and tests without confusing catalog media and future contracts.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-vesperfall-review-assets/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: asset catalog, asset provenance, review pair
- 'asset catalog' also names, in rank order: `repo:digitalhobbit/assetcat`

## When to use

Adding characters, enemies, props or equipment to a game asset catalog.

## Decide

Prefer the shipped FBX/GLB; reconstruct from image only when none exists.

## Inputs

Shipped PNG, FBX, GLB, factories.

## Method

Inventory real files and missing paths; build the card and inspector route; ground the model; record provenance; test.

## Expected artifact

A catalog entry with card and inspector.

## Check

Build, lint, tests; browser check: card has one transparent image and no canvas, inspector one canvas, grounding correct on desktop and mobile.

## Failure clue

Catalog showing models that are not the runtime source.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-vesperfall-review-assets/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:build-vesperfall-review-assets provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): read in mengto/skills at 6f5ed48224e2: agent-skills/game-development/build-vesperfall-review-assets/SKILL.md names 'three'
