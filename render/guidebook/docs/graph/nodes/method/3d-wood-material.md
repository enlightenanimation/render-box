# Procedural wood as one MeshPhysicalMaterial from a single grain field

Method · `method:3d-wood-material`

Read one small mip-filtered periodic noise field at several stretches inside the fragment shader so rings, latewood, pores, fibres, rays and tool marks share one wandering grain feeding colour, roughness and relief, each fading by its own footprint.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-wood-material/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: end grain, growth rings, procedural wood, wood shader

## When to use

Boards, handles, carved panels or floors must look like real wood up close without image textures.

## Decide

Use procedural grain following the form; use image PBR sets only when a scanned species look is needed.

## Inputs

Board geometry, species colours, finish (oil, wax, lacquer).

## Method

Bake a periodic noise field as data (no colour space); sample it stretched along the board axis for rings, figure, pores, rays and checks; derive colour, roughness and bump together; fade fine bands by fwidth; add end grain on cut faces and finish-dependent clearcoat; rest parts on supports with contact shadows.

## Expected artifact

A procedural wood material.

## Check

Anchored 0-10 self-score per dimension on macro and grazing renders.

## Failure clue

Grain shimmer at grazing angles, sRGB applied to data fields, floating boards without arris or contact shadow.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-wood-material/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:3d-wood-material provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): read in mengto/skills at 6f5ed48224e2: agent-skills/3d/3d-wood-material/PROMPT.md names 'three'
