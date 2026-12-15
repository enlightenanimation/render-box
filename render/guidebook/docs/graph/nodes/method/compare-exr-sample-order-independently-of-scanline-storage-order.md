# Compare EXR sample order independently of scanline storage order

Method · `method:compare-exr-sample-order-independently-of-scanline-storage-order`

Scanline write order can favor an access pattern without changing image coordinates or vertical orientation.

- Source: docs/methods-audio-video.md#compare-exr-sample-order-independently-of-scanline-storage-order
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-audio-video.md#compare-exr-sample-order-independently-of-scanline-storage-order)

## Decide

Index by stored scanline y and the data window. Keep file traversal direction separate from any visual flip applied later.

## Expected artifact

The same y coordinates hold the horizon and its reflection. A sequential-row decoder exposes a reversed result on one variant.

## Check

Write a colored horizon above its reflection in increasing-y and decreasing-y variants. Decode both into the same coordinate frame.

## Provenance

[Pinned upstream reference](https://github.com/AcademySoftwareFoundation/OpenEXR/blob/56ad82230525d0e47ba4e89ac1ec9864359c620f/website/TechnicalIntroduction.rst#L387) · [Upstream terms](https://github.com/AcademySoftwareFoundation/OpenEXR/blob/56ad82230525d0e47ba4e89ac1ec9864359c620f/LICENSE.md) (BSD-3-Clause).

## Links

- uses [openexr](../tool/openexr.md) (`tool:openexr`): docs/methods-audio-video.md#compare-exr-sample-order-independently-of-scanline-storage-order names openexr
