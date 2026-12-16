# World-space survey scan pulse over an existing scene

Method · `method:3d-survey-scan`

A replayable expanding pulse from a world origin that traces mesh edges in cyan and sweeps surfaces, with radius bounded by scene extent and temporary cages retired afterwards.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-survey-scan/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: edge scan, scanner effect, survey pulse

## When to use

A scanner reveal over architecture, terrain or water while play continues.

## Decide

Anchor at a captured world origin; range radius from below zero to the farthest bound plus trail width.

## Inputs

Scene, origin, participating meshes.

## Method

Capture origin on fire; update matrices and measure farthest bound; animate radius about four seconds; parent edge cages to moving objects; transform batched geometry into one frame; restore materials on end or cancel; give a reduced-motion path.

## Expected artifact

A scan effect module.

## Check

Orbit during a paused pulse: edge and surface bands meet at the same points on rotated children and long beams.

## Failure clue

Bands misaligned on moving or rotated parts, leftover cages after the pulse.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-survey-scan/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:3d-survey-scan provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): read in mengto/skills at 6f5ed48224e2: agent-skills/3d/3d-survey-scan/demo/index.html names 'three'
