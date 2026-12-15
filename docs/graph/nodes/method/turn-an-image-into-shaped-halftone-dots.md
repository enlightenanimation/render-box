# Turn an image into shaped halftone dots

Method · `method:turn-an-image-into-shaped-halftone-dots`

Scale the image down, sample luminance on a grid, size each dot by gamma-adjusted darkness up to a maximum radius, and draw a chosen shape (circle, square, star, custom image) per cell.

- Source: https://github.com/gridaco/grida/blob/fb79534ce451bb954a3dcc30d11eae1cc7a2bc44/editor/app/(tools)/tools/halftone/AGENTS.md
- First published 2021-02-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/gridaco/grida)
- Also called: dot pattern, halftone, screen print effect
- 'dot pattern' also names, in rank order: `style:dither-halftone-ascii-and-1-bit`
- 'halftone' also names, in rank order: `style:dither-halftone-ascii-and-1-bit`, `op:image.dither`, `method:illustration-halftone-line`

## When to use

A halftone look is needed from any image.

## Decide

Grid spacing for detail, max radius for darkness range, gamma for tone curve; shape by style.

## Inputs

Image, grid size, max radius, gamma, shape.

## Method

Downscale to at most about 1024 px; read luminance per grid cell; map to radius with gamma; draw the shape centred in the cell; export.

## Expected artifact

A halftone raster or vector image.

## Check

Dark areas give large dots, light areas small or none.

## Failure clue

Without gamma the midtones collapse.

## Provenance

https://github.com/gridaco/grida/blob/fb79534ce451bb954a3dcc30d11eae1cc7a2bc44/editor/app/(tools)/tools/halftone/AGENTS.md

## Links

- part of [grida](../repo/gridaco--grida.md) (`repo:gridaco/grida`): method:turn-an-image-into-shaped-halftone-dots provenance names 'gridaco grida'
