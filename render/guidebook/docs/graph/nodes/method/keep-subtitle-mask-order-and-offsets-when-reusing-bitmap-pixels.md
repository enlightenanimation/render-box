# Keep subtitle mask order and offsets when reusing bitmap pixels

Method · `method:keep-subtitle-mask-order-and-offsets-when-reusing-bitmap-pixels`

A position-only update can reuse subtitle masks, while a content update needs new masks.

- Source: docs/methods-compositing-vfx.md#keep-subtitle-mask-order-and-offsets-when-reusing-bitmap-pixels
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-compositing-vfx.md#keep-subtitle-mask-order-and-offsets-when-reusing-bitmap-pixels)

## Decide

Use the renderer’s change flag to distinguish placement from content. Apply the current offsets and return order to cached or newly rendered masks. Restrict each row to visible width and advance by its stride.

## Expected artifact

The first move reuses mask bytes and clears the old location. The content change updates the mask bytes. The shared patch agrees with source-over in return order, and exclusive patches include no padding.

## Check

Use overlapping fill and outline masks with row padding. Move the same ordered masks, then change one mask. Compare stale offsets, reversed order and reading padding as pixels.

## Failure clue

Compare stale offsets, reversed order and reading padding as pixels.

## Provenance

[libass/libass at pinned source](https://github.com/libass/libass/blob/841c52561c39df6767e3948efa8e5307efb11f1f/libass/ass.h) · [Terms](https://github.com/libass/libass/blob/841c52561c39df6767e3948efa8e5307efb11f1f/COPYING) (ISC for the cited files).
