# Block a sprite silhouette as a text grid before detail

Method · `method:block-a-sprite-silhouette-as-a-text-grid-before-detail`

Draw a sprite in the order that catches mistakes cheaply: one flat-colour silhouette written as a character-per-pixel grid, check it, then shade, outline and verify.

- Source: https://github.com/with-pebbly/aseprite-ai-artist/blob/cd1bd2fa812b7bd2bdfb02c90462d986a33745f8/skills/draw/SKILL.md
- First published 2026-09-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/with-pebbly/aseprite-ai-artist)
- Also called: ascii sprite, silhouette first, text grid pixel art

## When to use

An agent draws pixel art through tool calls rather than by hand.

## Decide

Write small sprites (up to about 32x32) as text grids so the whole shape is visible while writing.

## Inputs

Brief, palette, optional PixelSpec and subject templates.

## Method

Read real layer names and palette first; block the silhouette in one flat colour in a single grid call on the base layer; preview and fix the silhouette; then shading, outline and review; edit pixels by editing the ascii read-back, not coordinates.

## Expected artifact

A sprite whose silhouette reads before any detail.

## Check

Preview at 1x: the subject is identifiable from the flat silhouette alone.

## Failure clue

Detail added before the form is right; shapes built from stacked ellipses that add up wrong.

## Provenance

github.com/with-pebbly/aseprite-ai-artist skills/draw

## Links

- part of [Aseprite AI Artist](../repo/with-pebbly--aseprite-ai-artist.md) (`repo:with-pebbly/aseprite-ai-artist`): method:block-a-sprite-silhouette-as-a-text-grid-before-detail provenance names 'with pebbly aseprite ai artist'
- uses [Aseprite](../tool/aseprite.md) (`tool:aseprite`): method:block-a-sprite-silhouette-as-a-text-grid-before-detail provenance names 'aseprite'
