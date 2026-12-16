# Check adjacent camera turns for angular velocity jumps

Method · `method:check-adjacent-camera-turns-for-angular-velocity-jumps`

Interpolating each orientation span independently can snap angular speed where two spans meet.

- Source: docs/methods-3d-camera.md#check-adjacent-camera-turns-for-angular-velocity-jumps
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-3d-camera.md#check-adjacent-camera-turns-for-angular-velocity-jumps)

## Decide

Use a rotation curve with neighboring-key tangents when the shot needs continuous angular velocity. Keep an explicit snap for intentional accents.

## Expected artifact

Both hit the exact poses. Inspect small angular steps immediately on either side of the middle key and verify the authored continuity policy.

## Check

Key a camera at 0°, 10° and 60° at one-second intervals and compare segment-wise interpolation with a tangent-continuous candidate.

## Provenance

[Pinned upstream reference](https://github.com/microsoft/DirectXMath/blob/df93130cf34b844ade7edd47998ed57884369176/Inc/DirectXMathMisc.inl#L399) · [Upstream terms](https://github.com/microsoft/DirectXMath/blob/df93130cf34b844ade7edd47998ed57884369176/LICENSE) (MIT).
