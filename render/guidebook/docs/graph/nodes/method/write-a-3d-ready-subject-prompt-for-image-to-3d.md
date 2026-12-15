# Write a 3D-ready subject prompt for image-to-3D

Method · `method:write-a-3d-ready-subject-prompt-for-image-to-3d`

Prompt the source image in fixed slots so the later image-to-3D step gets one clean subject: subject, proportions, outfit and materials, pose, camera, lighting, style, clean-up, background; then make a turnaround sheet for multiview reconstruction.

- Source: https://github.com/pixelartistry/pixelartistry-pixal3d-multiview/blob/130b99e44c15e92a9934b53f955eac8e14626831/README.md
- First published 2026-09-29 (day; repository created on GitHub) · [source](https://api.github.com/repos/pixelartistry/PixelArtistry-Pixal3D-Multiview)
- Also called: 3d ready prompt, multiview prompt, pixal3d, turnaround sheet
- 'pixal3d' also names, in rank order: `model:tencentarc/pixal3d`, `repo:tencentarc/pixal3d`
- 'turnaround sheet' also names, in rank order: `style:anime/model-sheet-and-line-art`, `method:generate-a-hard-surface-reference-kit-turnaround-first-then-edited-detail-sheets`, `method:character-turnaround-sheet`

## When to use

Generating a character or prop image that will be reconstructed into a mesh.

## Decide

One subject only; body-attached gear allowed, hand-held or floating props not; even lighting and plain background.

## Inputs

Subject idea, style, fixed seed and sampler settings.

## Method

Fill each slot; generate the front image; edit it into a turnaround sheet of consistent views; feed views to the multiview 3D workflow.

## Expected artifact

Clean front image, turnaround sheet, mesh.

## Check

Views agree in proportions; mesh shows no fused second subject.

## Failure clue

Two subjects fusing into one mesh; dramatic lighting baked into textures.

## Provenance

pixelartistry/pixelartistry-pixal3d-multiview prompts/prompt_formula.md, character.md, prop_jetpack.md

## Links

- part of [PixelArtistry-Pixal3D-Multiview](../repo/pixelartistry--pixelartistry-pixal3d-multiview.md) (`repo:pixelartistry/pixelartistry-pixal3d-multiview`): method:write-a-3d-ready-subject-prompt-for-image-to-3d provenance names 'pixelartistry pixelartistry pixal3d multiview'
- uses [Pixal3D](../model/tencentarc--pixal3d.md) (`model:tencentarc/pixal3d`): method:write-a-3d-ready-subject-prompt-for-image-to-3d provenance names 'pixal3d'
- uses [ComfyUI](../tool/comfyui.md) (`tool:comfyui`): read in pixelartistry/pixelartistry-pixal3d-multiview at 130b99e44c15: workflows/PixelArtistry_Qwen2.1_Turnaround_to_Pixal3D_Multiview.json names 'comfyui'

## Linked from

- [Pick the source picture for image-to-3D by single-variable tests](pick-the-source-picture-for-image-to-3d-by-single-variable-tests.md) (`method:pick-the-source-picture-for-image-to-3d-by-single-variable-tests`) alternative to this
