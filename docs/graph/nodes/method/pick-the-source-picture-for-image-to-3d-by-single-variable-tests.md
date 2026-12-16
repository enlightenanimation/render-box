# Pick the source picture for image-to-3D by single-variable tests

Method · `method:pick-the-source-picture-for-image-to-3d-by-single-variable-tests`

Prompt the 2D source so image-to-3D and rigging succeed: soft shaded 3D-render look rather than flat cel art, A-pose with arms 45 degrees down, empty hands, no loose capes, positive wording.

- Source: https://github.com/Bingeljell/image-to-3dlab/blob/019edc47351e8d0a5734517f1c286213456cfc9c/docs/prompt-guide.md
- First published 2026-08-02 (day; repository created on GitHub) · [source](https://api.github.com/repos/Bingeljell/image-to-3dlab)
- Also called: a-pose, image to 3d prompt, pixal3d prompt
- 'a pose' also names, in rank order: `method:character-turnaround-sheet`

## When to use

Generating a character picture that will be lifted to 3D, textured by pixel matching and rigged.

## Decide

Each rule was found by changing one thing on the same character and comparing results.

## Inputs

Character idea; target route (image-to-3D, rig).

## Method

1) Ask for a stylised 3D game render with soft even light. 2) Add A-pose wording (arms down about 45 degrees, hands open). 3) Keep hands empty; make weapons separately. 4) Avoid loose cloth if rigging. 5) Describe materials, not a scene; say what you want, not what you do not.

## Expected artifact

A clean single-character picture ready for image-to-3D.

## Check

Faces get paint on the right surface; fingers do not smear into claws.

## Failure clue

T-pose hands near the volume edge smearing outward; flat anime faces misaligned paint.

## Provenance

https://github.com/Bingeljell/image-to-3dlab/blob/019edc47351e8d0a5734517f1c286213456cfc9c/docs/prompt-guide.md ; https://github.com/Bingeljell/image-to-3dlab/blob/019edc47351e8d0a5734517f1c286213456cfc9c/image_to_3dlab/prompt_recipes.json

## Links

- alternative to [Write a 3D-ready subject prompt for image-to-3D](write-a-3d-ready-subject-prompt-for-image-to-3d.md) (`method:write-a-3d-ready-subject-prompt-for-image-to-3d`): adds single-variable tested rules for texturing and rigging
- part of [AssetFurnace (image-to-3dlab)](../repo/bingeljell--image-to-3dlab.md) (`repo:bingeljell/image-to-3dlab`): method:pick-the-source-picture-for-image-to-3d-by-single-variable-tests provenance names 'bingeljell image to 3dlab'
