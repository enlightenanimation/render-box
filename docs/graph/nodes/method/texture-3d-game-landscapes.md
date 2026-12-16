# Texture landscapes from physical reasons at three detail scales

Method · `method:texture-3d-game-landscapes`

Derive each terrain surface from a physical cause (height above water for wet banks, slope for rock, traffic for paths, exposure for snow) sampled in the same coordinates as gameplay, at town, walking and close scales.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/texture-3d-game-landscapes/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: biome blending, splat map, terrain texturing

## When to use

Repeating terrain tiles, painted-looking biome edges or shader terrain drifting from gameplay terrain.

## Decide

Use the same terrain coordinates for shading, movement, water and placement.

## Inputs

Height field, waterline, path network.

## Method

Compute masks from height, slope, traffic and exposure; lay large patches at town scale; break tiling at walking scale; add close detail; blend transitions physically.

## Expected artifact

A terrain material.

## Check

Orbit a shoreline at low sun, then zoom out: no tile outlines, sparkling gravel or grass on steep rock.

## Failure clue

Grass on cliffs, visible repetition at distance.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/texture-3d-game-landscapes/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:texture-3d-game-landscapes provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): read in mengto/skills at 6f5ed48224e2: agent-skills/game-development/texture-3d-game-landscapes/SKILL.md names 'three'
