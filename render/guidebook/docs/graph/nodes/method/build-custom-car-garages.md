# In-game car garage with real-time customisation and save round trip

Method · `method:build-custom-car-garages`

Fit wheel and accessory sockets per car once, model paint as base plus clearcoat with filtered flake, preview under garage lighting and save builds so driving loads the same configuration.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-custom-car-garages/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: car customisation, garage, paint finish

## When to use

Per-car paint, wheels and accessories in a driving game.

## Decide

Ship the full round trip (enter, change, apply, drive, reload) before adding options.

## Inputs

Car models with measured axle track and tyre radii, part catalogue.

## Method

Record sockets and dimensions; fit parts per car; build paint finishes (solid, metallic, satin); light the bay; persist builds; load them in the driving scene.

## Expected artifact

A garage scene with saved builds.

## Check

Round trip returns the same build after reload; wheels sit in arches.

## Failure clue

Wheels misaligned per car, build lost on reload.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-custom-car-garages/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:build-custom-car-garages provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): read in mengto/skills at 6f5ed48224e2: agent-skills/game-development/build-custom-car-garages/SKILL.md names 'three'
