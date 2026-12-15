# Chain autotiling terrain tilesets pair by pair

Method · `method:chain-autotiling-terrain-tilesets-pair-by-pair`

For terrains a > b > c, make one Wang tileset per touching pair in order; each set takes the previous set's upper base tile id as its lower base and repeats that terrain's words exactly.

- Source: https://github.com/lexingel/pixellab-game-art/blob/8b407e9cee6e3c8c7d8e5d89edde74cc18acd23f/claude-code/pga-tiles/SKILL.md
- First published 2026-10-14 (day; repository created on GitHub) · [source](https://api.github.com/repos/lexingel/pixellab-game-art)
- Also called: autotile, terrain tileset chain, wang tiles
- 'autotile' also names, in rank order: `skill:render-box-2d-sprite-tileset-and-ui-kit`, `method:build-a-lineless-16-tile-wang-autotile-and-check-atlas-seams`
- 'wang tiles' also names, in rank order: `method:build-a-lineless-16-tile-wang-autotile-and-check-atlas-seams`

## When to use

A top-down map needs several terrains that blend at shared edges.

## Decide

One set per pair that actually touches; skip pairs that never meet.

## Inputs

Ordered terrain list; tile size; transition size; edge amplitude.

## Method

1) Submit set a>b. 2) Read its base tile ids. 3) Submit b>c with lower base = a>b's upper id and identical words for b. 4) Repeat down the chain. 5) Download sheets and corner metadata for the engine.

## Expected artifact

Tileset sheets with corner metadata that autotile together.

## Check

Lay the shared terrain from two sets side by side: no seam or colour step.

## Failure clue

Rewording the shared terrain between sets, which breaks the match.

## Provenance

https://github.com/lexingel/pixellab-game-art/blob/8b407e9cee6e3c8c7d8e5d89edde74cc18acd23f/claude-code/pga-tiles/SKILL.md

## Links

- part of [pixellab-game-art](../repo/lexingel--pixellab-game-art.md) (`repo:lexingel/pixellab-game-art`): method:chain-autotiling-terrain-tilesets-pair-by-pair provenance names 'lexingel pixellab game art'
