# Compare reflection mip blur only on the roughness witness

Method · `method:compare-reflection-mip-blur-only-on-the-roughness-witness`

A noisy or incomplete reflection and a deliberately blurred rough reflection can look similar at one scale.

- Source: docs/methods-lighting-shading.md#compare-reflection-mip-blur-only-on-the-roughness-witness
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-lighting-shading.md#compare-reflection-mip-blur-only-on-the-roughness-witness)

## Decide

Stage a mirror patch and a rough patch receiving the same structured reflected light. Compare the color-buffer mip route on both.

## Expected artifact

The rough patch loses high-frequency contrast as intended. The mirror stays readable, and support does not vanish during the check.

## Check

Use a two-stripe reflected placard and measure stripe contrast in the mirror and rough patches.

## Provenance

[Pinned upstream reference](https://github.com/stride3d/stride-docs/blob/1093e4487afb8c12bd24a004dac818fd3325109c/en/manual/graphics/post-effects/local-reflections.md#L142) · [Upstream terms](https://github.com/stride3d/stride-docs/blob/1093e4487afb8c12bd24a004dac818fd3325109c/LICENSE.md) (MIT).
