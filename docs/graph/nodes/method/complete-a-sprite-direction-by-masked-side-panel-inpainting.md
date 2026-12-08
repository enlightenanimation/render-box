# Complete a sprite direction by masked side-panel inpainting

Method · `method:complete-a-sprite-direction-by-masked-side-panel-inpainting`

Put a finished sprite view in one panel and a masked empty panel beside it, and prompt the model to draw the same character or mount in the new facing direction or pose, keeping palette, scale and camera.

- Also called: 8-direction sprite, mounted rider, pixel art inpainting, sprite rotation

## When to use

A pixel character or mount exists in one direction and others are needed.

## Decide

Describe exactly which parts are visible from the new direction; keep the incoming head and palette.

## Inputs

Reference sprite, target direction, camera angle.

## Method

Place reference left and mask right; prompt with direction word, visible anatomy, saddle and seat geometry, camera; for riders, inpaint legs around a fixed upper body; animate with a separate motion prompt.

## Expected artifact

Sprite views for each direction.

## Check

Scale and palette match the reference; seat and legs line up.

## Failure clue

Face drawn in a north (back) view, scale drift between directions.

## Provenance

github.com/shilo/pixeldoll docs/research/2026-11-25-owl-mount-pilot

## Links

- alternative to [Dress one fixed base body to build a consistent character sprite set](dress-a-fixed-base-body-for-a-sprite-set.md) (`method:dress-a-fixed-base-body-for-a-sprite-set`): direction completion by side-panel reference
- part of [PixelDoll](../repo/shilo--pixeldoll.md) (`repo:shilo/pixeldoll`)
