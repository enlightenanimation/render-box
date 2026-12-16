# Allow spatial padding for an on-object filter

Method · `method:allow-spatial-padding-for-an-on-object-filter`

Give a glow or blur enough buffer space to extend outside the source shape.

- Source: docs/methods-color-image.md#allow-spatial-padding-for-an-on-object-filter
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-color-image.md#allow-spatial-padding-for-an-on-object-filter)

## Decide

Budget enough compositing space around an isolated shape for its glow or blur. Keep the visual geometry and filter radius editable independently of the temporary filter buffer and any intended scene clipping.

## Expected artifact

Sample the falloff just outside the original shape from several directions. The padded render should keep the intended nonzero fringe without a rectangular cut inside the scene. Check that padding leaves the mark center and declared final bounds unchanged.

## Check

Draw a compact bright mark well inside a larger scene. Compare a buffer tightly clipped to the mark geometry with a padded buffer at the same effect radius. Keep the final scene crop fixed.

## Failure clue

Compare a buffer tightly clipped to the mark geometry with a padded buffer at the same effect radius.

## Provenance

[pixijs/pixijs at pinned source](https://github.com/pixijs/pixijs/blob/5e6694b9b23ba16d0449d3a7a2ff053d8ed9aaa5/src/filters/Filter.ts) · [Terms](https://github.com/pixijs/pixijs/blob/5e6694b9b23ba16d0449d3a7a2ff053d8ed9aaa5/LICENSE) (MIT).
