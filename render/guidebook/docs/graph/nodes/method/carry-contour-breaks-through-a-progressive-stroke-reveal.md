# Carry contour breaks through a progressive stroke reveal

Method · `method:carry-contour-breaks-through-a-progressive-stroke-reveal`

A multi-contour mark contains pen-lift discontinuities that can be lost when revealing by one running distance.

- Source: docs/methods-typography-layout.md#carry-contour-breaks-through-a-progressive-stroke-reveal
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-typography-layout.md#carry-contour-breaks-through-a-progressive-stroke-reveal)

## Decide

Build a cumulative visible length from per-contour lengths and keep the move between contours undrawn.

## Expected artifact

No diagonal ink appears between strokes and the first segment of each contour begins at the correct point.

## Check

Reveal a logo made of two strokes with a large spatial gap. Inspect one frame before and after the reveal advances to the second contour.

## Provenance

[Pinned upstream reference](https://github.com/google/skia/blob/e8d9441f43455aff87f1b6e3b6367fa7c18400a0/include/core/SkPathMeasure.h#L69) · [Upstream terms](https://github.com/google/skia/blob/e8d9441f43455aff87f1b6e3b6367fa7c18400a0/LICENSE) (BSD-3-Clause).
