# Recover the native grid of generated pixel art

Method · `method:recover-the-native-grid-of-generated-pixel-art`

Generated pixel art is drawn off-grid; estimate the true cell grid from several candidates, then collapse each cell to one pixel and snap to a palette.

- Source: https://github.com/jenissimo/unfake.js/blob/663686899e8394dfda25efd7f2a947f008c6f676/README.md
- First published 2025-07-21 (day; repository created on GitHub) · [source](https://api.github.com/repos/jenissimo/unfake.js)
- Also called: clean pixel art, downscale pixel art, pixel grid
- 'clean pixel art' also names, in rank order: `op:image.pixel_clean`
- 'pixel grid' also names, in rank order: `method:state-the-pixel-cell-size-and-sprite-height-when-asking-for-pixel-art`

## When to use

A model or upscaler produced pixel art whose cells are uneven, blurred or semi-transparent.

## Decide

Choose among complete candidate grids (origin plus possibly fractional cell width) rather than guessing one cell width.

## Inputs

The generated image; optional target palette.

## Method

Propose several grids from edge periodicity; score each whole grid by within-cell colour variance; keep the winner; take one colour per cell; binarize semi-transparent alpha; snap to a palette.

## Expected artifact

A small sprite at native resolution, one pixel per cell, with a fixed palette.

## Check

Upscale the result by the recovered cell size with nearest-neighbour and diff against the input; residual stays low and edges align.

## Failure clue

Doubled or half-width pixels along one axis, or colour bleeding at cell borders.

## Provenance

repo:rhinoc/xprite-pixelate; https://outtascope.com/writing/pixel-art-restoration/; saved reference

## Links

- cites [xprite-pixelate](../repo/rhinoc--xprite-pixelate.md) (`repo:rhinoc/xprite-pixelate`): method:recover-the-native-grid-of-generated-pixel-art provenance names 'rhinoc xprite pixelate'
- part of [unfake.js](../repo/jenissimo--unfake.js.md) (`repo:jenissimo/unfake.js`): graph-locators.json: definition read in jenissimo/unfake.js at 663686899e8394dfda25efd7f2a947f008c6f676, README.md
