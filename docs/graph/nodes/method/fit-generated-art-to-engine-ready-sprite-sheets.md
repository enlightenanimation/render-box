# Fit generated art to engine-ready sprite sheets

Method · `method:fit-generated-art-to-engine-ready-sprite-sheets`

Turn generated or hand-made art into exactly what an engine loads: cut out and trim, fit with nearest-neighbour to frame sizes, pixelate to a palette, assemble sheets or strips, make team-colour masks and seamless textures, or render a 3D model into sprites.

- Source: https://github.com/rehan-remade/universal-modder/blob/a34eae75732d7fd5e7810abde188063e72829525/.agents/skills/asset-pipeline/SKILL.md
- First published 2026-09-30 (day; repository created on GitHub) · [source](https://api.github.com/repos/rehan-remade/universal-modder)
- Also called: asset pipeline, game asset conversion, pixelate, sprite sheet, team colour mask
- 'asset pipeline' also names, in rank order: `method:build-hybrid-game-assets`
- 'sprite sheet' also names, in rank order: `skill:render-box-2d-sprite-tileset-and-ui-kit`, `method:deliver-gif-and-apng-with-shared-palette-and-decoded-output-checks`, `method:make-a-pixel-explosion-sprite-sheet-and-relight-the-background`, `repo:hoanglong256/spritefx`, `method:redraw-a-game-camera-3d-guide-into-a-true-size-sprite`

## When to use

Generated images must become game assets with exact frame sizes, palettes and formats.

## Decide

Use nearest-neighbour for pixel art, keep frame size fixed, and match the game's palette and mask conventions.

## Inputs

Source art, target frame size, palette, sheet layout.

## Method

Cut out the subject, trim to content, scale to the frame with nearest-neighbour, quantise to the palette, place frames on a grid, export masks and engine-specific containers, then load in the game.

## Expected artifact

Sprite sheets and textures in the engine's format.

## Check

Frame count and size match the engine's expectation; no stray anti-aliased pixels.

## Failure clue

Bilinear scaling blurring pixel art; off-by-one frame padding.

## Provenance

rehan-remade/universal-modder .agents/skills/asset-pipeline/SKILL.md

## Links

- part of [universal-modder](../repo/rehan-remade--universal-modder.md) (`repo:rehan-remade/universal-modder`): method:fit-generated-art-to-engine-ready-sprite-sheets provenance names 'rehan remade universal modder'
- uses [PNG](../format/png.md) (`format:png`): read in rehan-remade/universal-modder at a34eae75732d: .agents/skills/asset-pipeline/SKILL.md names 'png'
