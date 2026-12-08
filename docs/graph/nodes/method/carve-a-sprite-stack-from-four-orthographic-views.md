# Carve a sprite stack from four orthographic views

Method · `method:carve-a-sprite-stack-from-four-orthographic-views`

Make rotatable fake-3D pixel art: draw top, side, front and back views at one scale, carve a visual hull into horizontal slices, then render the slices rotated, squashed for pitch and lifted one pixel each.

- Source: https://github.com/danielwh2/sprite-stacking
- Also called: fake 3d pixel art, sprite stacking, visual hull

## When to use

A game or video needs a pixel object visible from any angle without 3D models.

## Decide

Slice count and size from the closest shot, not the file size; split articulated parts into sub-stacks with hinges.

## Inputs

A 1x4 view sheet on white, or a slice strip or voxel layers.

## Method

Gate the view sheet (order, scale, gaps); carve slices by intersecting the views; check the strip; render a turntable at integer scale in the target engine's existing renderer.

## Expected artifact

A slice strip PNG and a rendered turntable.

## Check

Check script validates the strip; the turntable is looked at before shipping.

## Failure clue

Upscaling a small stack for HD (wobble and stepping); adding a second render pipeline.

## Provenance

danielwh2/sprite-stacking skills/sprite-stacking/SKILL.md, tests/check.py

## Links

- part of [sprite-stacking](../repo/danielwh2--sprite-stacking.md) (`repo:danielwh2/sprite-stacking`)
- requires [godot](../tool/godot.md) (`tool:godot`)
- uses [PNG](../format/png.md) (`format:png`)
