# Shade pixel art with form clusters and selective outlines

Method · `method:shade-pixel-art-with-form-clusters-and-selective-outlines`

Draw at the native grid, block a silhouette, shade with connected light/mid/shadow clusters from one light direction using hue-shifted ramps, and colour the outline by light side instead of a uniform black ring.

- Source: https://github.com/tolgrim-arch/pixelai-tools/blob/a7d04dde88a670976a82caa29f38b5df34bcbe4d/AGENTS.md
- First published 2026-11-14 (day; repository created on GitHub) · [source](https://api.github.com/repos/Tolgrim-arch/PixelAI-Tools)
- Also called: cluster shading, hue shifting, pixel art shading, pixelbot craft, selective outline, selout
- 'hue shifting' also names, in rank order: `method:hue-shift-shading-one-step-at-a-time`

## When to use

An agent writes a sprite, building, tile or item as pixel art and it looks flat, noisy or pillow-shaded.

## Decide

Use lineless interiors with a 1px external outline by default; lighten the lit outline and darken the shadow side; dither only deliberately; keep binary alpha unless glass or smoke needs translucency.

## Inputs

Subject brief; native size (16/32/64...); palette; light direction; style preset.

## Method

Work at the final native size with whole-pixel coordinates and a locked canvas. Block the silhouette flat. Give top, bevel and side planes different values and group light, midtone and shadow into connected clusters (no concentric rings or parallel bands). Use hue-shifted ramps shared across the asset. Ink the outline per side and place a few opaque intermediate pixels where a lit edge turns into shadow. Remove purposeless isolated pixels. Inspect at 1x on light and dark backgrounds and at integer zoom.

## Expected artifact

A native-resolution PNG (and sheet or GIF) with its source spec embedded or saved beside it.

## Check

At 1x the subject reads without its name; no isolated stray pixels; no abrupt light-to-dark outline jump; palette within the declared ramp.

## Failure clue

Pillow shading in rings; black outline everywhere; noise pixels; blurred or scaled-up art instead of native pixels.

## Provenance

Tolgrim-arch/PixelAI-Tools AGENTS.md, SKILL.md, skills/pixelai-*/SKILL.md, samples/estudio-* @a7d04dde

## Links

- part of [pixelai-tools](../repo/tolgrim-arch--pixelai-tools.md) (`repo:tolgrim-arch/pixelai-tools`): method:shade-pixel-art-with-form-clusters-and-selective-outlines provenance names 'tolgrim arch pixelai tools'
- uses [PNG](../format/png.md) (`format:png`): method:shade-pixel-art-with-form-clusters-and-selective-outlines expected_artifact names 'png'
