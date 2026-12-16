# Four-season states for one 3D scene without rebuilding it

Method · `method:3d-four-seasons`

Author spring, summer, fall and winter as coordinated changes to foliage, sun, sky, ground, snow and particles, blended in place while keeping camera and interactions.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-four-seasons/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: seasonal transition, seasons, weather states

## When to use

Seasonal controls on an outdoor or architectural 3D scene.

## Decide

Change several mutually consistent cues per season (foliage, light, atmosphere, motion) instead of one tint.

## Inputs

Inventory of trees, surfaces, lights, sky and weather.

## Method

Inventory deciduous and evergreen plants, exposed and sheltered surfaces; define a per-season table of foliage, light and motion; drive all with one blend parameter; keep camera state; let snow settle on exposed surfaces only.

## Expected artifact

A scene with four blendable season presets.

## Check

Capture all four from one camera: each recognisable without a label; switch rapidly mid-transition without pops.

## Failure clue

Seasons differing only by colour tint, snow on sheltered undersides, transitions that reset the camera.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-four-seasons/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:3d-four-seasons provenance names 'mengto skills'
