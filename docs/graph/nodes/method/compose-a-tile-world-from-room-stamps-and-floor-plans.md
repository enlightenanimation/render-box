# Compose a tile world from room stamps and floor plans

Method · `method:compose-a-tile-world-from-room-stamps-and-floor-plans`

Rooms are reusable character-map stamps with props; a floor plan places stamps and carves halls; a composer outputs cells, a paint-order draw list, spots, area-clipped lights and a walkable grid.

- Source: https://github.com/new-altitude/oddboro/blob/653d92456fc8970c562beaccd250a87470a3667e/packages/world/CLAUDE.md
- First published 2026-11-02 (day; repository created on GitHub) · [source](https://api.github.com/repos/New-Altitude/Oddboro)
- Also called: floor plan composer, room stamps, tile world generation

## When to use

A 2D top-down world must be authored as data and furnished automatically.

## Decide

Props describe their own clearance and sides; lights stay in the area they shine in.

## Inputs

Room templates, plan JSON, grounds template.

## Method

1) Write stamps. 2) Place them in a plan with halls. 3) Compose cells, draws, lights, walk grid. 4) Furnish from prop tags.

## Expected artifact

Composed world data for the renderer.

## Check

Compose throws on props off grounds; walk grid connects every entrance.

## Failure clue

Light leaking through walls; unreachable rooms.

## Provenance

https://github.com/New-Altitude/Oddboro/blob/653d92456fc8970c562beaccd250a87470a3667e/packages/world/CLAUDE.md

## Links

- part of [Oddboro](../repo/new-altitude--oddboro.md) (`repo:new-altitude/oddboro`): method:compose-a-tile-world-from-room-stamps-and-floor-plans provenance names 'new altitude oddboro'
