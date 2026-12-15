# Hue-shift shading one step at a time

Method · `method:hue-shift-shading-one-step-at-a-time`

Shade pixel art by rotating shadows toward blue/purple and highlights toward yellow/orange, one step at a time from a fixed light, on ramps of 3-5 colours that share dark steps across materials.

- Source: https://github.com/with-pebbly/aseprite-ai-artist/blob/cd1bd2fa812b7bd2bdfb02c90462d986a33745f8/skills/palette/SKILL.md
- First published 2026-09-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/with-pebbly/aseprite-ai-artist)
- Also called: PICO-8, hue shifting, palette ramps, pixel shading
- 'hue shifting' also names, in rank order: `method:shade-pixel-art-with-form-clusters-and-selective-outlines`

## When to use

Flat sprite needs volume, or a palette must be chosen, built or cleaned up.

## Decide

Never shade by darkening the same hue; pick palettes by named palette, era, existing project, else PICO-8.

## Inputs

Flat sprite with a correct silhouette; light direction.

## Method

Fix and state light direction; one shadow step on the side away from light, preview; one light step, preview; only then deep shadow, specular or reflected light; build ramps hue-shifted with a shared darkest step; repair sprawl by analysing off-palette colours and remapping.

## Expected artifact

Shaded sprite on a small coherent palette.

## Check

Preview reads as volume rather than stain; palette analysis shows no off-palette colours.

## Failure clue

Shadows follow the outline rather than the form; ninety near-identical browns.

## Provenance

github.com/with-pebbly/aseprite-ai-artist skills/shade, skills/palette

## Links

- part of [Aseprite AI Artist](../repo/with-pebbly--aseprite-ai-artist.md) (`repo:with-pebbly/aseprite-ai-artist`): method:hue-shift-shading-one-step-at-a-time provenance names 'with pebbly aseprite ai artist'
- uses [Aseprite](../tool/aseprite.md) (`tool:aseprite`): method:hue-shift-shading-one-step-at-a-time provenance names 'aseprite'
