# Generate architecture from a parametric part vocabulary

Method · `method:generate-architecture-from-a-parametric-part-vocabulary`

Build towers, pagodas, castles and domes in Three.js from a small set of parametric parts (tiers, hip roofs with flying eaves, spires) instead of mesh files, and film them assembling with a moving clipping plane.

- Source: https://github.com/mengto/skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/SCREENSHOTS.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: build animation, pagoda, procedural architecture threejs, procedural building
- 'build animation' also names, in rank order: `method:animate-3d-construction`

## When to use

A scene needs varied buildings that can animate their own construction.

## Decide

Write the vocabulary before any building; express roofs as a function of position along the eave; size detail to the surface it sits on.

## Inputs

Building parameters (plan, tiers, roof type), materials.

## Method

Define primitives for plans, walls, tiers and roof profiles. Compose a building from parameters. Animate assembly by raising one clipping plane through the model with scaffold cues. Check silhouettes from several angles.

## Expected artifact

Procedural buildings and an assembly animation.

## Check

Render varied parameter sets; no gaps where roofs meet walls; clipping reveals bottom-up cleanly.

## Failure clue

Detail overscaled on small faces, roofs detached on non-square plans.

## Provenance

mengto/skills agent-skills/web-design/threejs-towers/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:generate-architecture-from-a-parametric-part-vocabulary provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): method:generate-architecture-from-a-parametric-part-vocabulary summary names 'three'
