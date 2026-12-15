# State the pixel cell size and sprite height when asking for pixel art

Method · `method:state-the-pixel-cell-size-and-sprite-height-when-asking-for-pixel-art`

Give the image model a guide already reduced to low-resolution pixels and say in the prompt how many picture pixels form one sprite pixel, where the grid starts and how tall the object is in sprite pixels.

- Source: https://github.com/sunghwan0112/spritecast/blob/5b39369b87b1ee58a6c4501a35e5414f2cb79f21/CHANGELOG.md
- First published 2026-11-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/Sunghwan0112/spritecast)
- Also called: pixel art prompt, pixel grid
- 'pixel grid' also names, in rank order: `method:recover-the-native-grid-of-generated-pixel-art`

## When to use

Pixel-art sprites from an image model come back off-grid or at the wrong scale.

## Decide

Declare the grid numerically in words alongside a pre-pixelated guide; the model keeps shapes and only repaints.

## Inputs

Pixelated guide render, cell size, sprite height, palette or style words.

## Method

Downsample the 3D guide to the target sprite grid and upscale by an integer cell; write the prompt naming cell size, grid origin and object height in sprite pixels; ask to keep shapes and only restyle; snap the result back to the grid and palette.

## Expected artifact

A pixel sprite on an exact grid at the requested height.

## Check

Re-detect the grid of the output; cell size and object height must match the prompt.

## Failure clue

Mixed cell sizes, anti-aliased edges, object height off by several pixels.

## Provenance

repo:sunghwan0112/spritecast examples/rattan_peacock_chair/turn-0/pixel/prompt.txt

## Links

- part of [spritecast](../repo/sunghwan0112--spritecast.md) (`repo:sunghwan0112/spritecast`): method:state-the-pixel-cell-size-and-sprite-height-when-asking-for-pixel-art provenance names 'sunghwan0112 spritecast'
