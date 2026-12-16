# Painterly ultra-realism for walkable three.js environments

Method · `method:3d-kasumidera-ultra-realism`

Art-direct a walkable scene that reads painterly from afar (light, colour, silhouette) and real up close (joinery, rafters, materials at 200% zoom), with a shot-failure table telling what to fix first.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-kasumidera-ultra-realism/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: Kasumidera, environment art direction, painterly realism

## When to use

A walkable game or web environment that must hold up at both distance and player height.

## Decide

Get painterly read from arrangement of light and silhouettes; get realism from walk-around structure.

## Inputs

Route (entrance to destination), reference frames, director and generation prompts.

## Method

Block the route with simple shapes; set the light and colour story per vista; model structural detail visible from the path (rafter tails, pegs, tile lips); test each vista against a table of failure symptoms with the first fix and where to check from.

## Expected artifact

A walkable three.js environment and frame set.

## Check

Inspect six named frames (gate, eave light, bridge, cliff, cloud, journal) each against its own test, including 200% zoom.

## Failure clue

Roofs solid from the front but hollow from below, scenery flat at distance.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-kasumidera-ultra-realism/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:3d-kasumidera-ultra-realism provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): method:3d-kasumidera-ultra-realism expected_artifact names 'three'
