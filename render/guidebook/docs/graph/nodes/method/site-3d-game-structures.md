# Placeable game structures whose footprint matches walkable space

Method · `method:site-3d-game-structures`

Fix camera, unit scale, character height and doorway clearance first; keep footprint, entrance, steps and connection points in one local frame transformed together; level floors on slopes with a plinth and snap walls to gate jambs.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/site-3d-game-structures/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: modular building kit, placeable structures, terrain fitting

## When to use

Houses, castles, walls and bridges placed in a 3D game.

## Decide

Start from one structure and one action that must work, like walking through a gate.

## Inputs

Structure model, terrain sampler.

## Method

Define footprint and connection points locally; apply placement transform to all; sample several ground points on slopes; level floor with plinth; give bridges surveyed endpoints and a continuous surface.

## Expected artifact

Placeable structures with walkable fit.

## Check

Villager walks through the gate; thresholds and step ends meet the ground.

## Failure clue

Visual and walkable footprints disagreeing, floors tilted on slopes.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/site-3d-game-structures/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:site-3d-game-structures provenance names 'mengto skills'
