# Choose the fill rule for a nested vector emblem

Method · `method:choose-the-fill-rule-for-a-nested-vector-emblem`

Two identical outlines can encode different interiors under parity and winding rules.

- Source: docs/methods-typography-layout.md#choose-the-fill-rule-for-a-nested-vector-emblem
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-typography-layout.md#choose-the-fill-rule-for-a-nested-vector-emblem)

## Decide

Declare the intended fill rule with the original path. Check intended voids and filled regions after tessellation or SVG export.

## Expected artifact

Parity preserves the inner void in both orientations. Nonzero winding fills the center for equal winding and leaves a hole for opposite winding. Keep the path and rule together.

## Check

Draw nested closed contours with the same winding and prepare a second version that reverses the inner contour. Inspect center and ring patches under both rules.

## Provenance

[nical/lyon pinned source](https://github.com/nical/lyon/blob/2b484f04b017caaba7a3a6c00f523bc5237330a2/crates/tessellation/src/fill.rs) · [Rights](https://github.com/nical/lyon/blob/2b484f04b017caaba7a3a6c00f523bc5237330a2/LICENSE-MIT) (MIT option)
