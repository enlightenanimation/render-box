# Probe reflection ray bias with a contact and a thin distant object

Method · `method:probe-reflection-ray-bias-with-a-contact-and-a-thin-distant-object`

A small ray start bias can show self-intersection. An overly large bias can skip near-contact detail.

- Source: docs/methods-lighting-shading.md#probe-reflection-ray-bias-with-a-contact-and-a-thin-distant-object
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-lighting-shading.md#probe-reflection-ray-bias-with-a-contact-and-a-thin-distant-object)

## Decide

Compare two known reflection features while adjusting only start bias. Choose the smallest stable setting that retains contact cues.

## Expected artifact

The selected bias clears self-hits without opening an incorrect gap at the card or losing the thin rod.

## Check

Reflect a card touching the floor and a thin rod nearby. Inspect three bias values on the same camera frame.

## Provenance

[Pinned upstream reference](https://github.com/stride3d/stride-docs/blob/1093e4487afb8c12bd24a004dac818fd3325109c/en/manual/graphics/post-effects/local-reflections.md#L105) · [Upstream terms](https://github.com/stride3d/stride-docs/blob/1093e4487afb8c12bd24a004dac818fd3325109c/LICENSE.md) (MIT).
