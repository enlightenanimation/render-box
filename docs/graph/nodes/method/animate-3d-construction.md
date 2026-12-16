# Animate game construction that ends in the exact playable state

Method · `method:animate-3d-construction`

Stage assembly by supporting pieces from the gameplay camera, pick the reveal method from the asset (named part groups, scaffolding or staged reveals), and make the last frame identical to the playable model.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/animate-3d-construction/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: build animation, construction timelapse, placeable structure
- 'build animation' also names, in rank order: `method:generate-architecture-from-a-parametric-part-vocabulary`

## When to use

Placing structures or upgrades in a 3D game with a build sequence.

## Decide

Group by assembly stage when parts are named; otherwise use clipping or staged reveals.

## Inputs

Structure model, gameplay camera.

## Method

Order pieces by support; animate groups in local frames; show scaffolding if useful; end exactly at the final transforms.

## Expected artifact

A build animation per structure.

## Check

Pause at 25%, 50% and one frame before end: no floating sections or intersections; final frame equals the normal model.

## Failure clue

Roofs floating before walls, a pop at completion.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/animate-3d-construction/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:animate-3d-construction provenance names 'mengto skills'
