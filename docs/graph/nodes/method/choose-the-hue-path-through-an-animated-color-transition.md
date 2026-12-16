# Choose the hue path through an animated color transition

Method · `method:choose-the-hue-path-through-an-animated-color-transition`

Choose the direction a changing hue takes around the color wheel.

- Source: docs/methods-color-image.md#choose-the-hue-path-through-an-animated-color-transition
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-color-image.md#choose-the-hue-path-through-an-animated-color-transition)

## Decide

In a motion graphic, treat endpoints and the interpolation space as separate authored decisions. When the hue crosses its wrap point, specify whether the transition should take the short path or visibly travel around the longer arc.

## Expected artifact

Save original colors, interpolation settings and sample frames. Render both endpoints and a midpoint at the same level and verify the motion’s intended hue route. If the color library is absent, check the angular arithmetic and retain original color-space labels.

## Check

Choose two nonneutral colors at 350° and 10° in a cylindrical color space. Compare a shortest-hue path with a simple numeric average and a deliberate longer route. Confirm the shortest midpoint lies near red and the direct numeric average lies near the opposite hue.

## Provenance

[Pinned Color.js interpolation source](https://github.com/color-js/color.js/blob/173312108cb16bc3b868471d444ce8f5491a603f/src/interpolation.js) · [MIT notice](https://github.com/color-js/color.js/blob/173312108cb16bc3b868471d444ce8f5491a603f/LICENSE) · [Color.js hue route options](https://colorjs.io/docs/interpolation)
