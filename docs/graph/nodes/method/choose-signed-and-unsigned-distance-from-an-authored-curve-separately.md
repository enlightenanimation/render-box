# Choose signed and unsigned distance from an authored curve separately

Method · `method:choose-signed-and-unsigned-distance-from-an-authored-curve-separately`

Distance magnitudes alone do not tell a viewer which side of an oriented curve a region lies on.

- Source: docs/methods-geometry-mesh.md#choose-signed-and-unsigned-distance-from-an-authored-curve-separately
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-geometry-mesh.md#choose-signed-and-unsigned-distance-from-an-authored-curve-separately)

## Decide

Save the curve direction and declare where the sign is required. Draw unsigned distance when the two sides have the same meaning or the orientation is undefined.

## Expected artifact

Both unsigned magnitudes stay the same. The sign assignment flips when the curve orientation reverses. The figure should keep zero on the curve and name the sign convention.

## Check

Draw bands next to a directed straight segment on a triangulated plane. Swap its endpoints and compare samples equally spaced on opposite sides, away from the ends.

## Failure clue

The sign assignment flips when the curve orientation reverses.

## Provenance

[nmwsharp/geometry-central at pinned source](https://github.com/nmwsharp/geometry-central/blob/d30963c14a74365a5de5501fcf1d231e9152e235/src/surface/signed_heat_method.cpp) · [Terms](https://github.com/nmwsharp/geometry-central/blob/d30963c14a74365a5de5501fcf1d231e9152e235/LICENSE) (MIT).
