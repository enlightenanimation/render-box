# Model a playable car fleet procedurally on one measured chassis

Method · `method:model-procedural-3d-cars`

Fit body panels, arches, glazing, lamps and cockpit from front, side and rear references on a measured chassis per car, with tyre envelopes, one shared steering value and matching-lens comparisons.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/model-procedural-3d-cars/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: car fleet, procedural car, vehicle modelling

## When to use

A fleet of distinct drivable cars modelled directly in code.

## Decide

Distinguish cars by wheelbase, overhangs and roofline before paint.

## Inputs

Front, side, rear references; dimensions.

## Method

Set hard dimensions; build silhouette; add tyres with sidewall and shoulder, caliper on the upright; seat glass with gasket and pillars; recess lamps with housings; drive vehicle, uprights, dashboard wheel and hands from one damped steering value.

## Expected artifact

Car models with LODs.

## Check

Compare front, rear and profile with matching lens and wheel angle; review wet approach and oncoming pass.

## Failure clue

Tyres clipping arches at full lock, flat glued-on lamps.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/model-procedural-3d-cars/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:model-procedural-3d-cars provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): read in mengto/skills at 6f5ed48224e2: agent-skills/game-development/model-procedural-3d-cars/SKILL.md names 'three'
