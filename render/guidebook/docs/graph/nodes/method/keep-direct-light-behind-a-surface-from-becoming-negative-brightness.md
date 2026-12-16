# Keep direct light behind a surface from becoming negative brightness

Method · `method:keep-direct-light-behind-a-surface-from-becoming-negative-brightness`

A signed incidence cosine describes orientation and becomes negative on the back side. Direct incident power on one face is nonnegative.

- Source: docs/methods-lighting-shading.md#keep-direct-light-behind-a-surface-from-becoming-negative-brightness
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-lighting-shading.md#keep-direct-light-behind-a-surface-from-becoming-negative-brightness)

## Decide

Retain signed orientation as geometry and clamp only the one-sided direct beam. Keep diffuse sky input separate.

## Expected artifact

The front direct term reaches zero on the back side. The signed geometry still shows the flip and diffuse light persists according to its own model.

## Check

Turn a panel from 55° to 110° incidence with the same direct beam and a fixed authored diffuse amount.

## Failure clue

The signed geometry still shows the flip and diffuse light persists according to its own model.

## Provenance

[Pinned upstream reference](https://github.com/pvlib/pvlib-python/blob/35f601ff86eb0ccb102e06e38600c5e6c6a8678d/pvlib/irradiance.py#L248) · [Upstream terms](https://github.com/pvlib/pvlib-python/blob/35f601ff86eb0ccb102e06e38600c5e6c6a8678d/LICENSE) (BSD-3-Clause).
