# Align each caption line within a common two-line region

Method · `method:align-each-caption-line-within-a-common-two-line-region`

A caption block can have aligned overall placement while its shorter and longer lines use a separate relative alignment rule.

- Source: docs/methods-audio-video.md#align-each-caption-line-within-a-common-two-line-region
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-audio-video.md#align-each-caption-line-within-a-common-two-line-region)

## Decide

Carry region alignment and each line's alignment within the multi-line block. Measure line starts before changing the region.

## Expected artifact

The region's outer placement stays fixed. Short and long line origins move as the declared row rule predicts.

## Check

Place unequal two-line text in a right-bound region and compare two inner row-alignment settings at fixed region position.

## Provenance

[Pinned upstream reference](https://github.com/sandflow/imscJS/blob/dc5fc77c8616f1d63c29e3bab68ef23f1020f274/src/main/js/styles.js#L1178) · [Upstream terms](https://github.com/sandflow/imscJS/blob/dc5fc77c8616f1d63c29e3bab68ef23f1020f274/LICENSE#L1) (BSD-2-Clause source header and repository notice).
