# Clean generated image surfaces with edge-aware smoothing

Method · `method:clean-generated-image-surfaces-with-edge-aware-smoothing`

Remove the speckle and noisy micro-texture of generated illustrations with a structure-aligned edge-aware filter plus line restoration, optionally after a prompt-driven background flatten.

- Source: https://github.com/criel2019/gpt-image-clean/blob/a6763f4fbc49238d138ef3376ce943f0c4e4f49e/skills/gpt-image-clean/SKILL.md
- First published 2026-12-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/criel2019/gpt-image-clean)
- Also called: denoise ai image, edge aware filter, flatten background, image clean

## When to use

A generated image looks glittery, over-detailed or noisy.

## Decide

Use the raster filter for surface noise; use an image edit with a fixed detail-level clause only when the background itself must be simplified.

## Inputs

Source PNG, optional built-in image edit tool.

## Method

Keep the source; run the filter with default length, range and line strength; change them only on visual evidence; for flatten, edit with the required clause and scene facts, then filter; compare at actual size and check dimensions and alpha.

## Expected artifact

Clean PNG with unchanged size and alpha.

## Check

Actual-size comparison shows intended detail kept and no boundary artifacts.

## Failure clue

Halos at transparent edges; softened intentional detail.

## Provenance

criel2019/gpt-image-clean skills/gpt-image-clean/SKILL.md and references/prompt-templates.md

## Links

- part of [GPT Image Clean](../repo/criel2019--gpt-image-clean.md) (`repo:criel2019/gpt-image-clean`): method:clean-generated-image-surfaces-with-edge-aware-smoothing provenance names 'criel2019 gpt image clean'
- verifies [PNG](../format/png.md) (`format:png`): method:clean-generated-image-surfaces-with-edge-aware-smoothing inputs names 'png'
