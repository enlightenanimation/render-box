# Make a pixel explosion sprite sheet and relight the background

Method · `method:make-a-pixel-explosion-sprite-sheet-and-relight-the-background`

Generate a fixed-camera pixel-art explosion as an animated GIF from a chat image model, cut it into a sprite sheet, then ask an image editor to relight the game background from a marked blast spot without moving any pixel.

- Source: https://github.com/kasperzackgames/chatgpt-pixel-effects
- Also called: game effect, pixel art VFX, relighting, sprite sheet

## When to use

A 2D game needs an explosion effect that lights its scene.

## Decide

Specify frame count, frame time, art-pixel size and a still camera; for relighting, keep composition and pixel grid identical and change only light.

## Inputs

Game background, blast location, target size.

## Method

Prompt for the GIF, split frames into a sheet with metadata, enlarge the background and mark the blast point, prompt a relit copy, downscale back to the grid.

## Expected artifact

Explosion sprite sheet plus a relit background frame.

## Check

Pixel-grid alignment after downscale; shapes unchanged between original and relit images.

## Failure clue

Moved shapes or soft pixels in the relit copy; camera drift across frames.

## Provenance

kasperzackgames/chatgpt-pixel-effects PROMPT.md, RELIGHT-PROMPT.md

## Links

- part of [chatgpt-pixel-effects](../repo/kasperzackgames--chatgpt-pixel-effects.md) (`repo:kasperzackgames/chatgpt-pixel-effects`)
- uses [GIF](../format/gif.md) (`format:gif`)
- uses [PNG](../format/png.md) (`format:png`)

## Linked from

- [Author pixel VFX as a JSON effect spec rendered to palette-locked sheets](author-pixel-vfx-as-a-json-effect-spec-rendered-to-palette-locked-sheets.md) (`method:author-pixel-vfx-as-a-json-effect-spec-rendered-to-palette-locked-sheets`) alternative to this
