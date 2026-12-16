# Guided and interactive 3D virtual tours

Method · `method:3d-virtual-tour`

Tours with explicit camera owners per mode (guided route sampler, room destination, bounded inspect orbit), smooth handoffs between modes, floor-plan navigation and progressive loading.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-virtual-tour/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: floor plan navigation, virtual tour, walkthrough
- 'virtual tour' also names, in rank order: `skill:render-box-architecture-and-interior-walkthrough`

## When to use

Architectural, real-estate, museum or showroom walkthroughs.

## Decide

Choose only needed modes and assign one camera owner each; hand off smoothly.

## Inputs

Scene with floors, doors, rooms; route stops.

## Method

Inspect coordinate system and scale; author route and room poses; implement mode table; blend camera between owners; label rooms and keep floor plan synced; load destination assets progressively.

## Expected artifact

A navigable tour app.

## Check

Desktop and portrait layouts, console errors, initial and destination loading, interaction frame time.

## Failure clue

Two controllers fighting over the camera, labels out of sync with location.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-virtual-tour/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:3d-virtual-tour provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): read in mengto/skills at 6f5ed48224e2: agent-skills/3d/3d-virtual-tour/SKILL.md names 'three'
