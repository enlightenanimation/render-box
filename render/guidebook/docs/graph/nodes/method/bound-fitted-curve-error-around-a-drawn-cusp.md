# Bound fitted curve error around a drawn cusp

Method · `method:bound-fitted-curve-error-around-a-drawn-cusp`

A low overall outline error can still round off one deliberate sharp decision in a drawing.

- Source: docs/methods-geometry-mesh.md#bound-fitted-curve-error-around-a-drawn-cusp
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-geometry-mesh.md#bound-fitted-curve-error-around-a-drawn-cusp)

## Decide

Locate specified cusps before fitting and treat each side as its own span. Compare maximum deviation near the corner as well as aggregate fit.

## Expected artifact

Both candidates may pass a global distance average. The chosen one retains the intended two one-sided tangents and bounds the local deviation.

## Check

Fit a rounded arc with one angular join using one global tolerance and using a split at the join.

## Provenance

[Pinned upstream reference](https://github.com/linebender/kurbo/blob/f978aa9e1e5c47804fb7bce0b3fa9ec665cca8fc/kurbo/src/fit.rs#L97) · [Upstream terms](https://github.com/linebender/kurbo/blob/f978aa9e1e5c47804fb7bce0b3fa9ec665cca8fc/LICENSE-MIT) · [Alternative upstream terms](https://github.com/linebender/kurbo/blob/f978aa9e1e5c47804fb7bce0b3fa9ec665cca8fc/LICENSE-APACHE) (Apache-2.0 OR MIT).
