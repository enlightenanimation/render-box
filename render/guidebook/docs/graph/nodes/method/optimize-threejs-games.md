# Profile and optimise three.js games on a repeatable encounter

Method · `method:optimize-threejs-games`

Record a deterministic representative scene with device, viewport, quality, frame time, draw calls, triangles and textures, diagnose whether CPU or GPU limits, optimise, and re-run the same encounter checking behaviour too.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/optimize-threejs-games/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: draw calls, frame time, three.js performance
- 'draw calls' also names, in rank order: `method:budget-assets-per-target-platform`, `method:batch-repeated-threejs-meshes-into-instancedmesh-by-measured-draw-calls`, `method:hold-a-three-js-mobile-frame-budget-by-the-measured-limit`
- 'three js performance' also names, in rank order: `method:hold-a-three-js-mobile-frame-budget-by-the-measured-limit`

## When to use

Frame drops, draw-call or memory pressure in a WebGL game.

## Decide

Compare like with like; diagnose the limiting side before changing anything.

## Inputs

Deterministic encounter, metrics.

## Method

Fix the scene; record metrics; test CPU vs GPU hypotheses; apply targeted changes (instancing, budgets, adaptive quality); re-run.

## Expected artifact

Before/after metrics and patches.

## Check

Same encounter: frame time, visuals, collisions, memory, mobile controls all verified.

## Failure clue

Optimisations that change gameplay, comparisons across different scenes.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/optimize-threejs-games/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:optimize-threejs-games provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): read in mengto/skills at 6f5ed48224e2: agent-skills/game-development/optimize-threejs-games/SKILL.md names 'three'
