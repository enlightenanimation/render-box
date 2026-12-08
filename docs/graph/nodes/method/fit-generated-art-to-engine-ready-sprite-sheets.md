# Fit generated art to engine-ready sprite sheets

Method · `method:fit-generated-art-to-engine-ready-sprite-sheets`

Turn generated or hand-made art into exactly what an engine loads: cut out and trim, fit with nearest-neighbour to frame sizes, pixelate to a palette, assemble sheets or strips, make team-colour masks and seamless textures, or render a 3D model into sprites.

- Also called: asset pipeline, game asset conversion, pixelate, sprite sheet, team colour mask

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

- part of [universal-modder](../repo/rehan-remade--universal-modder.md) (`repo:rehan-remade/universal-modder`)
- uses [PNG](../format/png.md) (`format:png`)
