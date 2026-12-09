# Make a grey blockout photoreal by a target image and UV back-projection

Method · `method:make-a-grey-blockout-photoreal-by-target-image-and-uv-backprojection`

Render a grey scene, generate a photoreal target of that view checked against the object-id mask, estimate albedo, roughness and normals, back-project them into UV textures, fit lights, and loop on measured error.

- Source: https://github.com/gokayfem/blockout-to-real/blob/main/skills/blockout-to-real/SKILL.md
- Licence: MIT
- Also called: blockout to real, greybox texturing, inverse rendering

## When to use

A blockout or LLM-built Blender scene should look real while staying editable.

## Decide

The target image never enters the scene as an image; only materials and ordinary lights do. Single camera, no glass or mirrors.

## Inputs

Scene file or primitive spec with a camera, a look description, object descriptions.

## Method

1) Make a case and grey render with g-buffers. 2) Build prompts at five conditioning levels from the case nouns and visibility. 3) Generate the target and check it against the id mask. 4) Estimate intrinsics. 5) Back-project into UV textures as Principled BSDF. 6) Fit lights from basis renders. 7) Loop on LPIPS and per-object error, apply reviewer edits; blind judge.

## Expected artifact

An editable .blend with PBR materials and fitted lights plus contact sheets.

## Check

LPIPS and per-object error of the re-render against the target fall; a blind judge prefers it.

## Failure clue

Target adds or moves objects; occluded objects pulled into view.

## Provenance

gokayfem/blockout-to-real skills/blockout-to-real/SKILL.md, scripts/b2r/target_prompts.py

## Links

- alternative to [Write a clay-bound V2V prompt per video model](clay-previs-to-photoreal-video-prompt.md) (`method:clay-previs-to-photoreal-video-prompt`): writes the look back into editable scene materials and lights instead of restyling a video
- part of [Blockout 2 Real](../repo/gokayfem--blockout-to-real.md) (`repo:gokayfem/blockout-to-real`)
- requires [blender](../tool/blender.md) (`tool:blender`)
- uses [LPIPS](../verifier/lpips.md) (`verifier:lpips`)
