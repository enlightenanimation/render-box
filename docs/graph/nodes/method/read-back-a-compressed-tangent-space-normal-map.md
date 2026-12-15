# Read back a compressed tangent-space normal map

Method · `method:read-back-a-compressed-tangent-space-normal-map`

Use this when a material hand-off stores two normal components and the direction of its relief must survive decoding.

- Source: docs/methods-lighting-shading.md#read-back-a-compressed-tangent-space-normal-map
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-lighting-shading.md#read-back-a-compressed-tangent-space-normal-map)

## Decide

Record the tangent basis convention, channel order and sample type before conversion. Keep the uncompressed linear vector field as the editable reference. For BC5_UNORM, decode the stored channels as signed X and Y using `2v - 1`, then reconstruct Z as `sqrt(max(0, 1 - X² - Y²))`. Count samples where quantization pushes X² + Y² above one and normalize the reconstructed vectors. Use the convention of the receiving renderer when deciding whether to invert Y.

## Expected artifact

Save the source and delivered maps, decoded normals, convention, tool version and per-swatch angular errors. Lookup and reconstruction can be checked using plain Python. Claim codec or renderer interoperability only after decoding the actual delivered texture in the named reader. If that reader is unavailable, hand off the editable uncompressed reference and mark the delivery round-trip pending.

## Check

Author three block-aligned swatches with normals `(0, 0, 1)`, `(0, 0.6, 0.8)` and `(0, -0.6, 0.8)`. Round-trip them through the target encoder and reader. Sample inside each swatch away from filtering boundaries. Calculate the angle from the clamped dot product of reference and decoded unit normals. Set a tolerance before the test and repeat with an intentional Y inversion. Under one grazing light pointing toward positive tangent Y, the two slopes should swap brightness in the inverted control.

## Failure clue

Under one grazing light pointing toward positive tangent Y, the two slopes should swap brightness in the inverted control. Save the source and delivered maps, decoded normals, convention, tool version and per-swatch angular errors.

## Provenance

[DirectXTex format and normal options](https://github.com/microsoft/DirectXTex/blob/368b2d89c2278fd59bec49b04abb1159183ce1ab/skills/texture-converter/reference/options.md) · [MIT notice](https://github.com/microsoft/DirectXTex/blob/368b2d89c2278fd59bec49b04abb1159183ce1ab/LICENSE)
