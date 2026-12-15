# Choose asset representation per game need in a hybrid pipeline

Method · `method:build-hybrid-game-assets`

Classify each asset (hero character, prop, architecture, UI media, sprite, VFX) and choose imported mesh, procedural geometry, generated reference art or 2D media accordingly, instead of forcing everything through image-to-3D; verify in the game camera.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-hybrid-game-assets/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: asset pipeline, image to 3d choice, procedural vs imported
- 'asset pipeline' also names, in rank order: `method:fit-generated-art-to-engine-ready-sprite-sheets`

## When to use

Planning assets for a three.js or web game.

## Decide

Rigged imported meshes for complex characters; procedural geometry for variants and architecture; 2D for UI.

## Inputs

Asset list, budgets, licences.

## Method

Classify each asset by need; pick representation from the table; produce; integrate; measure draw calls and triangles; check at real camera distance.

## Expected artifact

A classified asset plan and integrated assets.

## Check

In-game check of readability, contact, animation, mobile view and performance numbers.

## Failure clue

Blobby image-to-3D props, unverified licences.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-hybrid-game-assets/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:build-hybrid-game-assets provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): method:build-hybrid-game-assets trigger names 'three'
