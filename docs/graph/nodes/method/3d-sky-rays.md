# Occlusion-aware screen-space sun shafts

Method · `method:3d-sky-rays`

Crepuscular rays from a sky mask radially blurred toward the projected sun, shaped by roofs and foliage, with controlled foreground spill and measured cost.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-sky-rays/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: crepuscular rays, god rays, sun shafts

## When to use

Sunlight through trees or roofs in an air scene.

## Decide

Use a dedicated sky mask by default; reuse scene alpha only when every pass preserves its meaning.

## Inputs

Linear HDR scene colour, sky/occluder mask, sun direction.

## Method

Render a mask (sky white, occluders black, matching foliage cutouts); project the sun; radial-blur the mask toward it at reduced resolution; composite before tone mapping with limited spill; skip when contribution is zero; resize and dispose targets.

## Expected artifact

A ray post-process pass.

## Check

Rays move consistently with occluders as the camera moves; measure incremental frame cost.

## Failure clue

Rays through solid walls, foliage cutouts missing from the mask, rays when sun is behind the camera.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-sky-rays/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:3d-sky-rays provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): read in mengto/skills at 6f5ed48224e2: agent-skills/3d/3d-sky-rays/SKILL.md names 'three'
