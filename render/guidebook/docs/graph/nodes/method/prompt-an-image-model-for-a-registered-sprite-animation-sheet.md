# Prompt an image model for a registered sprite animation sheet

Method · `method:prompt-an-image-model-for-a-registered-sprite-animation-sheet`

Ask an image model for one production sprite sheet, not concept art: exact grid of equal cells, fixed pivot and body size per cell, transparent padding, fixed overhead camera, identity copied from an approved reference, small in-between motion and a seamless loop; expand frame density from the approved sheet.

- Source: https://github.com/SihanXU/openworld/blob/0863ec8c3a718ab29ded4096a391c555f3d38a88/docs/alberic-art-v5-prompts.json
- First published 2026-09-30 (day; repository created on GitHub) · [source](https://api.github.com/repos/SihanXU/openworld)
- Also called: identity preserve sprite, pixel art animation sheet, sprite sheet prompt, top down rpg sprite

## When to use

A game needs animated character or boss sprites from an image model that keep identity and register frame to frame.

## Decide

Separate identity anchor, body sheet and effects passes; state the camera and projection explicitly; grow frames per action in versions (12 to 32 poses) from the approved previous sheet.

## Inputs

Approved costume/identity reference; previous sheet; action list; facing.

## Method

Write one prompt per sheet: use case and asset type (sheet, not poster); inputs labelled by role; exact grid (e.g. 8x4 for 32 poses, numbered rows); equal square cells, no margin; pivot at a fixed cell point and constant body size; at least ~12% transparent padding; palette and costume details to keep; camera angle; small coherent in-betweens, loop except death; no floors or duplicate frames. Keep prompts and versions in a JSON log.

## Expected artifact

A transparent sprite sheet ready to slice into frames.

## Check

Slice cells and measure the alpha bounding box centre and height per frame; flag duplicates by image hash; view as a flipbook.

## Failure clue

Character slides or rescales between cells; camera drifts to eye level; frames repeat.

## Provenance

https://github.com/SihanXU/openworld/blob/0863ec8c3a718ab29ded4096a391c555f3d38a88/docs/alberic-art-v5-prompts.json

## Links

- alternative to [Animate a sprite character as one image-to-video clip per action from one master](animate-a-sprite-character-one-i2v-clip-per-action-from-one-master.md) (`method:animate-a-sprite-character-one-i2v-clip-per-action-from-one-master`): still image model grid instead of video clips
- part of [OpenWorld RPG](../repo/sihanxu--openworld.md) (`repo:sihanxu/openworld`): method:prompt-an-image-model-for-a-registered-sprite-animation-sheet provenance names 'sihanxu openworld'
