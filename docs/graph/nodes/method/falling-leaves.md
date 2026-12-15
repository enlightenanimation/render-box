# Make falling leaves read as leaves

Method · `method:falling-leaves`

Drive each leaf by its own tumble so it shows a face, thins to an edge and opens again, with sideways slip derived from that tumble; instance quads in 3D (never point sprites) and recycle across the viewport.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/falling-leaves/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: falling leaves, leaf tumble

## When to use

Falling leaves must be recognisable, not generic motes.

## Decide

Build the tumble first; quads not sprites because sprites can never go edge-on.

## Inputs

Leaf textures, canvas 2D or instanced 3D, density targets.

## Method

Give each leaf spin and tilt; compute visible width from tumble; set slip proportional to the tumble phase; depth-layer by size and speed; recycle off-bottom leaves to the top and wrap x; compute count from density.

## Expected artifact

A falling-leaves layer in 2D or 3D.

## Check

Leaves visibly go edge-on and slip fastest when edge-on; no empty side under wind.

## Failure clue

Sprites that always face camera; uniform drift.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/falling-leaves/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:falling-leaves provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): read in mengto/skills at 6f5ed48224e2: agent-skills/web-design/falling-leaves/demo/index.html names 'three'
