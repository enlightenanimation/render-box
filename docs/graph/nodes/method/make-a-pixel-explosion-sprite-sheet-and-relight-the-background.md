# Make a pixel explosion sprite sheet and relight the background

Method · `method:make-a-pixel-explosion-sprite-sheet-and-relight-the-background`

Generate a fixed-camera pixel-art explosion as an animated GIF from a chat image model, cut it into a sprite sheet, then ask an image editor to relight the game background from a marked blast spot without moving any pixel.

- Source: https://github.com/kasperzackgames/chatgpt-pixel-effects/blob/fafc131a74cfe1bdf5e37a1d6332006234424963/README.md
- First published 2026-11-09 (day; repository created on GitHub) · [source](https://api.github.com/repos/kasperzackgames/chatgpt-pixel-effects)
- Also called: game effect, pixel art VFX, relighting, sprite sheet
- 'game effect' also names, in rank order: `skill:render-box-game-vfx-and-particle-effect`
- 'sprite sheet' also names, in rank order: `skill:render-box-2d-sprite-tileset-and-ui-kit`, `method:deliver-gif-and-apng-with-shared-palette-and-decoded-output-checks`, `repo:hoanglong256/spritefx`, `method:fit-generated-art-to-engine-ready-sprite-sheets`, `method:redraw-a-game-camera-3d-guide-into-a-true-size-sprite`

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

- part of [chatgpt-pixel-effects](../repo/kasperzackgames--chatgpt-pixel-effects.md) (`repo:kasperzackgames/chatgpt-pixel-effects`): method:make-a-pixel-explosion-sprite-sheet-and-relight-the-background provenance names 'kasperzackgames chatgpt pixel effects'
- uses [GIF](../format/gif.md) (`format:gif`): method:make-a-pixel-explosion-sprite-sheet-and-relight-the-background summary names 'animated gif'
- uses [PNG](../format/png.md) (`format:png`): read in kasperzackgames/chatgpt-pixel-effects at fafc131a74cf: README.md names 'png'

## Linked from

- [Author pixel VFX as a JSON effect spec rendered to palette-locked sheets](author-pixel-vfx-as-a-json-effect-spec-rendered-to-palette-locked-sheets.md) (`method:author-pixel-vfx-as-a-json-effect-spec-rendered-to-palette-locked-sheets`) alternative to this
