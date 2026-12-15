# Distinguish pixel axis depth from ray distance

Method · `method:distinguish-pixel-axis-depth-from-ray-distance`

Select the correct distance measure when reading a rendered pixel as geometry.

- Source: docs/methods-compositing-vfx.md#distinguish-pixel-axis-depth-from-ray-distance
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-compositing-vfx.md#distinguish-pixel-axis-depth-from-ray-distance)

## Decide

Declare whether a depth image stores camera-axis distance or the length of each viewing ray. Use the calibrated pixel direction when converting between them.

## Expected artifact

The axial samples both read 3. Ray distances are 3 and 3.75. Save camera settings and source depth values and check whether the actual reader’s units match the assumed convention.

## Check

Use a front-facing plane at axial depth 3. Choose a center ray and an off-axis ray with unit-direction forward component 0.8. Compare showing the measured values directly with converting to true ray range. Measure: Read one center and one calibrated off-axis sample from a surveyed front-facing plane. Compare both with the plane depth and the off-axis value times ray cosine. Control: Use the same camera projection, depth decode, units and plane pose for both samples. Inputs: Bind camera calibration, depth file and encoding, surveyed plane and sampled pixel positions. Hold: Retain the raw depth field and camera metadata. Recover the off-axis ray angle and a measured plane reference. | Outcome | Pattern | Next step | | --- | --- | --- | | `axis-depth` | The center and off-axis values both equal the depth along the camera axis within tolerance. | Label the field as axis depth and keep that convention on export. | | `ray-distance` | The off-axis value is larger and multiplying it by ray cosine recovers the same plane depth. | Label the original ray distance. Save any converted axis-depth field separately. |

## Provenance

[mmatl/pyrender at pinned source](https://github.com/mmatl/pyrender/blob/a59963ef890891656fd17c90e12d663233dcaa99/pyrender/renderer.py) · [Terms](https://github.com/mmatl/pyrender/blob/a59963ef890891656fd17c90e12d663233dcaa99/LICENSE) (MIT).
