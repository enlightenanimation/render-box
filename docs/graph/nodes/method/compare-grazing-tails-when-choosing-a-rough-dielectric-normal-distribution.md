# Compare grazing tails when choosing a rough dielectric normal distribution

Method · `method:compare-grazing-tails-when-choosing-a-rough-dielectric-normal-distribution`

Two microfacet models can produce a similar highlight center but differ markedly in falloff toward the shoulder.

- Source: docs/methods-3d-camera.md#compare-grazing-tails-when-choosing-a-rough-dielectric-normal-distribution
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-3d-camera.md#compare-grazing-tails-when-choosing-a-rough-dielectric-normal-distribution)

## Decide

Keep roughness input, index of refraction, geometry and exposure fixed. Inspect both equal-scale peak and off-peak response in a controlled angular sweep.

## Expected artifact

The cut gives a measurable peak width and tail amount for each candidate. Choose with both behaviors visible.

## Check

Light a smooth sphere and compare normalized line cuts across the chosen highlight. Include a grazing-angle sample.

## Provenance

[Pinned upstream reference](https://github.com/mitsuba-renderer/mitsuba3/blob/c174d23dd15e6761da0c4575788c1b90041301d0/src/bsdfs/roughdielectric.cpp#L40) · [Upstream terms](https://github.com/mitsuba-renderer/mitsuba3/blob/c174d23dd15e6761da0c4575788c1b90041301d0/LICENSE) (BSD-3-Clause).
