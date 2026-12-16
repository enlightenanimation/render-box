# Hold a stereo depth-edge uncertainty band through cleaning

Method · `method:hold-a-stereo-depth-edge-uncertainty-band-through-cleaning`

Edge-aware filtering can make a smooth sample where only part of the matching window has coverage.

- Source: docs/methods-compositing-vfx.md#hold-a-stereo-depth-edge-uncertainty-band-through-cleaning
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-compositing-vfx.md#hold-a-stereo-depth-edge-uncertainty-band-through-cleaning)

## Decide

Keep matcher confidence and the chosen filter's discontinuity neighborhood alongside smoothed disparity. Fence uncertain pixels out of any depth-based edit until observed.

## Expected artifact

The boundary halo grows as expected. The far and near interior values agree between both versions and the uncertain border never occludes a composited badge as trusted depth.

## Check

Draw a near plane ending in front of a far plane. Run a narrow and wide edge-confidence band against the same clean left image and two disparities.

## Provenance

[Pinned upstream reference](https://github.com/opencv/opencv_contrib/blob/0a2b6ca6e8a1f8a40a6a6af0387635bb8e03c4e5/modules/ximgproc/include/opencv2/ximgproc/disparity_filter.hpp#L113) · [Upstream terms](https://github.com/opencv/opencv_contrib/blob/0a2b6ca6e8a1f8a40a6a6af0387635bb8e03c4e5/LICENSE) (Apache-2.0).
