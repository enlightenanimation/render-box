# Produce native-ratio game cover art with logo safe zones

Method · `method:produce-native-ratio-game-cover-art-with-safe-zones`

Make storefront-grade game template covers at the card's native ratio with an embedded title logo in a calibrated safe zone and the core mechanic shown mid-action, then QA a contact sheet.

- Source: https://github.com/nexu-io/opengame/tree/main/.agents/skills/opengame-template-cover
- Licence: Apache-2.0
- Also called: box art, cover.webp, game cover, key art

## When to use

A game catalogue card looks like stock art or a cropped screenshot.

## Decide

Generate at the card's own aspect (3:4 portrait or 16:9 landscape), never crop across; keep the English logo in a fixed safe band and localise the UI title separately.

## Inputs

Template id, orientation, core mechanic, genre material language.

## Method

Audit targets and metadata; generate cover art at the native ratio showing the mechanic below the title; inspect every image; export WebP at the target size; build a labelled contact sheet across covers; verify sizes and safe zones before commit or upload.

## Expected artifact

cover.webp per template (900x1200 or 1280x720).

## Check

Contact sheet: title readable in the safe band, mechanic legible, no letterbox clipping.

## Failure clue

Title-less illustration; zoomed UI screenshot; a 16:9 cover on a portrait card.

## Provenance

nexu-io/opengame .agents/skills/opengame-template-cover/SKILL.md

## Links

- part of [opengame](../repo/nexu-io--opengame.md) (`repo:nexu-io/opengame`)
- verifies [PNG](../format/png.md) (`format:png`)
