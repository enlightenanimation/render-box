# Gate fog returns by round-trip path

Method · `method:gate-fog-returns-by-round-trip-path`

A pulse measured back at its source has traveled to the scattering point and back.

- Source: docs/methods-compositing-vfx.md#gate-fog-returns-by-round-trip-path
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-compositing-vfx.md#gate-fog-returns-by-round-trip-path)

## Decide

Keep scene depth as one-way ray distance. For a colocated emitter and sensor, use twice that distance when comparing a return to a gate expressed in path-length units. Gate the target return and fog contributions with the same convention.

## Expected artifact

The targets peak at 4 and 8 respectively. On the far ray a peak at 4 exposes the one-way error. Check the saved intensity sweep before attributing a displaced feature to fog density.

## Check

Place unobstructed targets at distances 2 and 4 on separate rays. Sweep a narrow gate through path lengths 4 and 8 with geometry, density and exposure held fixed. Repeat with one-way distances incorrectly used in the gate.

## Failure clue

Repeat with one-way distances incorrectly used in the gate. On the far ray a peak at 4 exposes the one-way error.

## Provenance

[Pinned range-gated fog study](https://github.com/gokayfem/glsl-studies/blob/eedc89ba80088e3037cd4b8c739bc658a9e850db/volumes/lib/23_range_gated_fog.glsl#L4-L24) · [Upstream license](https://github.com/gokayfem/glsl-studies/blob/eedc89ba80088e3037cd4b8c739bc658a9e850db/LICENSE) (MIT).
