# Snap generated pixel art to its true grid and palette

Method · `method:snap-ai-pixel-art-to-true-grid-and-palette`

Generated pixel art has uneven pixel sizes and stray colours; detect the true pixel pitch, resample one value per cell, and map to a strict palette before using it as an asset.

- Also called: downscale to native pixels, fix ai pixel art, pixel snapper

## When to use

An image model produced pixel-style art for sprites or tiles.

## Decide

Clean in post to the native grid instead of re-prompting.

## Inputs

Generated image, palette (given or extracted).

## Method

1. Estimate grid pitch and offset from edge periodicity. 2. Take the dominant colour per cell. 3. Quantise to the palette. 4. Output at native resolution; upscale by integer factor for display.

## Expected artifact

Native-resolution sprite with palette-only colours.

## Check

Re-upscaling by the found pitch reproduces the input closely; colour count equals palette size or less.

## Failure clue

Doubled or half-width pixels: pitch estimate wrong, try the dominant periodicity.

## Provenance

repo:kennethjallen/proper-pixel-art; repo:hugo-dz/spritefusion-pixel-snapper

## Links

- uses [pillow](../tool/pillow.md) (`tool:pillow`)

## Linked from

- [State the pixel cell size and sprite height when asking for pixel art](state-the-pixel-cell-size-and-sprite-height-when-asking-for-pixel-art.md) (`method:state-the-pixel-cell-size-and-sprite-height-when-asking-for-pixel-art`) uses this
- [Sprite Fusion Pixel Snapper](../repo/hugo-dz--spritefusion-pixel-snapper.md) (`repo:hugo-dz/spritefusion-pixel-snapper`) implements this
- [Proper Pixel Art](../repo/kennethjallen--proper-pixel-art.md) (`repo:kennethjallen/proper-pixel-art`) implements this
- [Pixel-art grid recovery benchmark (xbench)](../verifier/pixel-art-grid-recovery-benchmark.md) (`verifier:pixel-art-grid-recovery-benchmark`) verifies this
