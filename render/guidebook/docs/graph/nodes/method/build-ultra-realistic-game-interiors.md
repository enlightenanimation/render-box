# Photoreal walkable interiors judged from the player eye while moving

Method · `method:build-ultra-realistic-game-interiors`

Pick one doorway view with a light, its lit patch, a grounded object and a room beyond; strafe two steps to expose flat backdrops, floating props, sliding reflections and camera-painted fog; work shape to surface to air and score the running build.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-ultra-realistic-game-interiors/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: first person realism, game interiors, photoreal room

## When to use

First-person interiors that lose realism when the camera moves.

## Decide

Judge from motion, not stills.

## Inputs

Interior scene, reference frames.

## Method

Choose the test doorway; strafe to find problems; bevel light-catching edges; vary finish where touched; add deposits; place light from sources; capture view, strafe and action; score composition, lighting, materials and detail.

## Expected artifact

A refined interior and scored captures.

## Check

Score composition /3, lighting /3, materials /3, detail /1 on view, strafe and action captures against references.

## Failure clue

Reflections sliding on walls, props floating, fog stuck to the camera.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-ultra-realistic-game-interiors/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:build-ultra-realistic-game-interiors provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): read in mengto/skills at 6f5ed48224e2: agent-skills/game-development/build-ultra-realistic-game-interiors/references/prompts-and-review.md names 'three'
