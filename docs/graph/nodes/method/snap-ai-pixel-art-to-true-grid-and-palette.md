# Snap generated pixel art to its true grid and palette

Method · `method:snap-ai-pixel-art-to-true-grid-and-palette`

Generated pixel art has uneven pixel sizes and stray colours; detect the true pixel pitch, resample one value per cell, and map to a strict palette before using it as an asset.

- Source: https://github.com/KennethJAllen/proper-pixel-art/blob/acc40ed0169366b2f26b58a05a7062e24e716a81/proper_pixel_art/image.py
- First published 2024-09-27 (day; repository created on GitHub) · [source](https://api.github.com/repos/KennethJAllen/proper-pixel-art)
- Also called: downscale to native pixels, fix ai pixel art, pixel snapper
- 'fix ai pixel art' also names, in rank order: `repo:hugo-dz/spritefusion-pixel-snapper`
- 'pixel snapper' also names, in rank order: `repo:hugo-dz/spritefusion-pixel-snapper`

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

## Linked from

- [Sprite Fusion Pixel Snapper](../repo/hugo-dz--spritefusion-pixel-snapper.md) (`repo:hugo-dz/spritefusion-pixel-snapper`) implements this
- [Proper Pixel Art](../repo/kennethjallen--proper-pixel-art.md) (`repo:kennethjallen/proper-pixel-art`) implements this
- [Pixel-art grid recovery benchmark (xbench)](../verifier/pixel-art-grid-recovery-benchmark.md) (`verifier:pixel-art-grid-recovery-benchmark`) verifies this
