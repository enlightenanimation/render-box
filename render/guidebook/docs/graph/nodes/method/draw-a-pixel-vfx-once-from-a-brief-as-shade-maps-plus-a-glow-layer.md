# Draw a pixel VFX once from a brief as shade maps plus a glow layer

Method · `method:draw-a-pixel-vfx-once-from-a-brief-as-shade-maps-plus-a-glow-layer`

Make a pixel-art effect as a small program: ask only open brief knobs, research the subject, write a six-line brief, draw the peak frame first then the rest as palette-index shade maps with a separate additive light layer, fix only failing checks, deliver a sheet, JSON, gif and preview, and suggest upgrades instead of looping.

- Source: https://github.com/baenv/beanfx/blob/b5b98c6255dcc04c361815e1b6b5070bd44500e5/plugins/beanfx/skills/beanfx/SKILL.md
- First published 2026-10-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/baenv/beanfx)
- Also called: beanfx, pixel vfx sprite sheet, shade map glow layer
- 'beanfx' also names, in rank order: `repo:baenv/beanfx`

## When to use

A game or video needs a pixel-art effect from words or a reference image.

## Decide

No house style: size, palette, view, density and style come from the brief; never start an upgrade loop unasked.

## Inputs

Description or image, brief knob answers.

## Method

Build the tool; ask open knobs; research; write the brief; scaffold a draft; draw the peak frame, look once, draw the other frames; run checks and fix only exits and missing or clipped parts; export.

## Expected artifact

Sprite sheet with JSON metadata, strips, gif, HTML preview, 3 to 5 upgrade suggestions.

## Check

Kit gate checks exit 0; every part visible at 1x.

## Failure clue

Extra polish rounds consuming the owner's time; glow baked into the base colours.

## Provenance

baenv/beanfx plugins/beanfx/skills/beanfx/SKILL.md

## Links

- alternative to [Draft, render, look and refine a code-drawn pixel effect](draft-render-look-refine-a-code-drawn-pixel-effect.md) (`method:draft-render-look-refine-a-code-drawn-pixel-effect`): one pass with fail-only fixes and suggested upgrades rather than an open look-refine loop
- part of [beanfx](../repo/baenv--beanfx.md) (`repo:baenv/beanfx`): method:draw-a-pixel-vfx-once-from-a-brief-as-shade-maps-plus-a-glow-layer provenance names 'baenv beanfx'

## Linked from

- [beanfx plugin eval cases](../verifier/beanfx-plugin-eval-cases.md) (`verifier:beanfx-plugin-eval-cases`) verifies this
