# Dress one fixed base body to build a consistent character sprite set

Method · `method:dress-a-fixed-base-body-for-a-sprite-set`

Keep a single unclothed base-body sprite (pose, size, outline) and have an image model or artist draw each character's outfit and hair over it, so every character shares proportions, anchor points and animation frames.

- Source: post:2126306627548852665
- Also called: base body template, character set from doll, paper doll sprites

## When to use

Several game characters must share one animation rig or frame set and look like one family.

## Decide

Fix the base body first and vary only overlay layers; do not generate each character from scratch.

## Inputs

One base-body sprite or frame sheet at native pixel size; a short description per character.

## Method

Lock canvas size and the base outline; prompt the image model with the base as reference and ask only for clothing, hair and colour on top; snap results to the native grid and palette; reuse the base's animation frames for each character.

## Expected artifact

A sprite sheet of N characters on identical canvases and anchors.

## Check

Diff each character's silhouette mask against the base: limbs, feet and head positions must coincide within one pixel; flip through frames to confirm no drift.

## Failure clue

Feet or head shift between characters, or outfits change body proportions, so shared animations misalign.

## Provenance

x.com post 2126306627548852665 (@benchmark_lb900, Gemini Carbon demo)

## Links

- uses [render-box-generators](../skill/render-box-generators.md) (`skill:render-box-generators`)

## Linked from

- [Make a painted head follow the cursor with a pose grid](build-a-cursor-following-head-from-a-pose-grid.md) (`method:build-a-cursor-following-head-from-a-pose-grid`) alternative to this
- [Complete a sprite direction by masked side-panel inpainting](complete-a-sprite-direction-by-masked-side-panel-inpainting.md) (`method:complete-a-sprite-direction-by-masked-side-panel-inpainting`) alternative to this
