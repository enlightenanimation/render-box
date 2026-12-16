# Align quaternion signs before interpolating a pose

Method · `method:align-quaternion-signs-before-interpolating-a-pose`

Two keys can encode the same orientation with opposite quaternion signs.

- Source: docs/methods-3d-camera.md#align-quaternion-signs-before-interpolating-a-pose
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-3d-camera.md#align-quaternion-signs-before-interpolating-a-pose)

## Decide

For channels meant to take the short route, pick a consistent quaternion hemisphere before interpolating. Preserve intentional multi-turn motion with its own authored representation.

## Expected artifact

The aligned midpoint has unit norm and represents the same pose. The direct average has norm zero. Check the trajectory and original key equivalence after reopening.

## Check

Key a joint with [1,0,0,0] followed by [−1,0,0,0] in scalar-first order. Compare averaging directly with aligning the second key’s sign before normalized interpolation.

## Provenance

[UPC-ViRVIG/pymotion at pinned source](https://github.com/UPC-ViRVIG/pymotion/blob/483abfefbc138e63c606cae5a87693bddaf1700e/pymotion/rotations/quat.py) · [Terms](https://github.com/UPC-ViRVIG/pymotion/blob/483abfefbc138e63c606cae5a87693bddaf1700e/LICENSE) (MIT with preserved per-file notices).
