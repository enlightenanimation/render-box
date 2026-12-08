# Rebuild a grey blockout to match a generated photo target

Method · `method:rebuild-a-grey-blockout-to-match-a-generated-photo-target`

Turn a grey Blender layout into a finished scene by generating a photo target, projecting estimated surface maps into each object's UVs and fitting light strengths to the target.

- Also called: blockout to real, look-dev from target image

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

repo:gokayfem/blockout-to-real; post:2120512426047373694

## Links

- uses [MoGe-3](../model/moge-3.md) (`model:moge-3`)
- uses [Nano Banana 2](../model/nano-banana-2.md) (`model:nano-banana-2`)
- uses [Marigold](../model/prs-eth--marigold.md) (`model:prs-eth/marigold`)
- uses [blender](../tool/blender.md) (`tool:blender`)
- verifies [LPIPS](../verifier/lpips.md) (`verifier:lpips`)

## Linked from

- [Blockout 2 Real](../repo/gokayfem--blockout-to-real.md) (`repo:gokayfem/blockout-to-real`) implements this
