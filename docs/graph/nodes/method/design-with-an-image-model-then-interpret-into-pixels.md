# Design with an image model, then interpret into pixels

Method · `method:design-with-an-image-model-then-interpret-into-pixels`

Let an image model own the design (concept sheet or storyboard); read it into a written pixel spec and import it panel by panel as a reference layer; never downscale the concept into the pixels.

- Source: https://github.com/with-pebbly/aseprite-ai-artist/blob/cd1bd2fa812b7bd2bdfb02c90462d986a33745f8/skills/concept/SKILL.md
- First published 2026-09-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/with-pebbly/aseprite-ai-artist)
- Also called: PixelSpec, concept sheet, reference layer, storyboard to sprite
- 'pixelspec' also names, in rank order: `method:draw-game-art-as-text-specs-rendered-and-checked-by-scripts`

## When to use

Drawing a new character, prop, scene or animation from words only.

## Decide

Split invention (image model) from pixel interpretation (agent with rules).

## Inputs

Art spec, a ready-to-paste prompt for an image model, or user-supplied reference art.

## Method

Write an art spec and a prompt; offer the user to generate a sheet or continue without; when art arrives, write a PixelSpec (landmarks, boxes, palette mapping, deviations at this size); import panels one per frame on a reference layer; draw over it; compare each frame with its panel.

## Expected artifact

Pixel art matching a decided design, with a hidden reference layer.

## Check

Per-frame compare against the imported panel; no anti-aliased colours from a downscale.

## Failure clue

Downscaled concept used as the pixels gives anti-aliased mush; design invented ad hoc per frame.

## Provenance

github.com/with-pebbly/aseprite-ai-artist skills/concept

## Links

- part of [Aseprite AI Artist](../repo/with-pebbly--aseprite-ai-artist.md) (`repo:with-pebbly/aseprite-ai-artist`): method:design-with-an-image-model-then-interpret-into-pixels provenance names 'with pebbly aseprite ai artist'
- uses [Aseprite](../tool/aseprite.md) (`tool:aseprite`): method:design-with-an-image-model-then-interpret-into-pixels provenance names 'aseprite'

## Linked from

- [Draw pixel art through a palette-locked tool surface instead of text-to-image](draw-bead-pattern-pixel-art-through-palette-locked-batched-ops.md) (`method:draw-bead-pattern-pixel-art-through-palette-locked-batched-ops`) alternative to this
- [Pixelate a reference, then rig and animate with a check per step](pixelate-a-reference-then-rig-and-animate-with-a-check-per-step.md) (`method:pixelate-a-reference-then-rig-and-animate-with-a-check-per-step`) alternative to this
