# Audit a histogram-blind edit with a shuffled plate

Method · `method:audit-a-histogram-blind-edit-with-a-shuffled-plate`

A luminance histogram cannot distinguish frames with the same counts arranged in different ways.

- Source: docs/methods-color-image.md#audit-a-histogram-blind-edit-with-a-shuffled-plate
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-color-image.md#audit-a-histogram-blind-edit-with-a-shuffled-plate)

## Decide

Choose the edit detector by intended transition and include a spatially sensitive contrast when composition matters.

## Expected artifact

The histogram remains the same and spatial difference is large. The cut receives a documented witness even if its histogram detector yields zero.

## Check

Swap bright and dark sides of a split poster instantly while holding their covered areas equal. Compare histogram correlation with location-matched difference.

## Failure clue

Compare histogram correlation with location-matched difference. The histogram remains the same and spatial difference is large.

## Provenance

[Pinned upstream reference](https://github.com/Breakthrough/PySceneDetect/blob/ef237135a10d0a9573094f218176ff5a792611b8/scenedetect/detectors/histogram_detector.py#L63) · [Upstream terms](https://github.com/Breakthrough/PySceneDetect/blob/ef237135a10d0a9573094f218176ff5a792611b8/LICENSE) (BSD-3-Clause).

## Links

- uses [scenedetect](../tool/scenedetect.md) (`tool:scenedetect`): docs/methods-color-image.md#audit-a-histogram-blind-edit-with-a-shuffled-plate names PySceneDetect
