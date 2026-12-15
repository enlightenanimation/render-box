# Rebuild a grey blockout to match a generated photo target

Method · `method:rebuild-a-grey-blockout-to-match-a-generated-photo-target`

Turn a grey Blender layout into a finished scene by generating a photo target, projecting estimated surface maps into each object's UVs and fitting light strengths to the target.

- Source: https://github.com/gokayfem/blockout-to-real/blob/ac82c32b00b56d6221a08796176cd8036694e123/README.md
- First published 2026-11-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/gokayfem/blockout-to-real)
- Also called: blockout to real, look-dev from target image
- 'blockout to real' also names, in rank order: `method:make-a-grey-blockout-photoreal-by-target-image-and-uv-backprojection`, `repo:gokayfem/blockout-to-real`

## When to use

A layout is blocked out in grey and needs materials and lighting without hand texturing.

## Decide

Make the look a measurable target image and fit to it, instead of describing materials in words.

## Inputs

Grey blockout render and scene; an image model for the photo target; depth/normal estimators; Cycles.

## Method

Render the blockout; restyle it to a photo target; estimate albedo, normals and depth; project maps into each object's UVs; optimise light strengths in Cycles against the target.

## Expected artifact

A PBR-textured, lit Cycles render of the same layout.

## Check

LPIPS between render and target falls (reported 0.463 blockout to 0.136 detailed).

## Failure clue

Projected textures stretch on faces unseen from the target camera; lights fitted to compensate for wrong albedo.

## Provenance

repo:gokayfem/blockout-to-real; saved reference

## Links

- uses [blender](../tool/blender.md) (`tool:blender`): method:rebuild-a-grey-blockout-to-match-a-generated-photo-target summary names 'blender'
- verifies [LPIPS](../verifier/lpips.md) (`verifier:lpips`): method:rebuild-a-grey-blockout-to-match-a-generated-photo-target check names 'lpips'

## Linked from

- [Blockout 2 Real](../repo/gokayfem--blockout-to-real.md) (`repo:gokayfem/blockout-to-real`) implements this
