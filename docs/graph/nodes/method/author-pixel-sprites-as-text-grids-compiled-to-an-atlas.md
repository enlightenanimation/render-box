# Author pixel sprites as text grids compiled to an atlas

Method · `method:author-pixel-sprites-as-text-grids-compiled-to-an-atlas`

Every sprite is a text file with one character per pixel and every colour from a palette file; a compiler builds a spritesheet atlas plus metadata (footprints, origins, spots, lights) and enlarged previews to check.

- Source: https://github.com/new-altitude/oddboro/blob/653d92456fc8970c562beaccd250a87470a3667e/packages/sprites/CLAUDE.md
- First published 2026-11-02 (day; repository created on GitHub) · [source](https://api.github.com/repos/New-Altitude/Oddboro)
- Also called: px sprites, sprites drawn by claude, text pixel art

## When to use

An agent must draw and edit pixel art directly, diffably and palette-locked.

## Decide

Text grid plus format contract and style guide instead of image generation.

## Inputs

Palette JSON, format contract, style guide.

## Method

1) Write .px grid per sprite and frame. 2) Compile to atlas PNG, atlas JSON and meta JSON. 3) Open enlarged previews. 4) Generate people from part libraries keyed by region.

## Expected artifact

Atlas PNG and JSON plus meta.

## Check

Compiler rejects off-palette characters; previews reviewed.

## Failure clue

Missing named sprites the room builder asks for; origin offsets wrong.

## Provenance

https://github.com/New-Altitude/Oddboro/blob/653d92456fc8970c562beaccd250a87470a3667e/packages/sprites/CLAUDE.md

## Links

- alternative to [Draw game art as text specs that scripts render and check](draw-game-art-as-text-specs-rendered-and-checked-by-scripts.md) (`method:draw-game-art-as-text-specs-rendered-and-checked-by-scripts`): one-character-per-pixel grids compiled to an atlas rather than JSON/SVG specs
- part of [Oddboro](../repo/new-altitude--oddboro.md) (`repo:new-altitude/oddboro`): method:author-pixel-sprites-as-text-grids-compiled-to-an-atlas provenance names 'new altitude oddboro'

## Linked from

- [Compile pixel-art worlds from measured tables, not drawn pixels](compile-pixel-art-worlds-from-measured-tables-not-drawn-pixels.md) (`method:compile-pixel-art-worlds-from-measured-tables-not-drawn-pixels`) alternative to this
- [Make pixel effects and sprites as JSON recipes baked to a palette](make-pixel-effects-and-sprites-as-json-recipes-baked-to-a-palette.md) (`method:make-pixel-effects-and-sprites-as-json-recipes-baked-to-a-palette`) alternative to this
