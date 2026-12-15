# Render pixel art for model inspection at integer zoom with burned coordinates

Method · `method:render-pixel-art-for-model-inspection-at-integer-zoom-with-burned-coordinates`

Model vision sees re-encoded, resized JPEG-like images; render sprites at nearest-neighbour integer zoom (about 8-40x), with guides at least 2 px and coordinate labels burned in, so the model can name and fix single pixels.

- Source: https://github.com/sirlichdevcraft/pixelhand/blob/e14af5884bd1a7ceaac33f8725c1a25dcd2cfbdb/docs/archive/01-architecture.md
- First published 2026-10-19 (day; repository created on GitHub) · [source](https://api.github.com/repos/SirLichDevCraft/PixelHand)
- Also called: inspection render, labelled grid render, pixel art vision loop

## When to use

An LLM authors or reviews pixel art by looking at renders.

## Decide

Never show 1x or bilinear renders; pick zoom from sprite size to land near 400-900 px; labels are never the only addressing channel.

## Inputs

Sprite pixels; target region.

## Method

Upscale by an integer factor with nearest neighbour; draw thick grid separators; burn coordinates; use a disambiguated label font at large scale; render, judge, run a numeric audit, fix, repeat.

## Expected artifact

Inspection PNGs with coordinates.

## Check

Model can address a planted orphan pixel exactly in a labelled render.

## Failure clue

Chroma smearing across 1 px edges; misread cells when coordinates are missing.

## Provenance

sirlichdevcraft/pixelhand docs/archive/04-vision-loop.md

## Links

- part of [PixelHand](../repo/sirlichdevcraft--pixelhand.md) (`repo:sirlichdevcraft/pixelhand`): method:render-pixel-art-for-model-inspection-at-integer-zoom-with-burned-coordinates provenance names 'sirlichdevcraft pixelhand'
