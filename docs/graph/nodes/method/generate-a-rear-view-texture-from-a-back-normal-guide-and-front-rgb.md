# Generate a rear-view texture from a back normal guide and a front photo

Method · `method:generate-a-rear-view-texture-from-a-back-normal-guide-and-front-rgb`

Image-edit prompt for texturing the unseen back of a reconstructed object: the back-camera normal render fixes every boundary and pixel coordinate, the front RGB gives materials only; a second pass corrects geometry drift and matches the reference's observed exposure.

- Source: https://github.com/supra-3d/supra-tex/blob/af4a0d0ea4f1ab647928b8f5aeefe72081a7c40a/supratex/backview/harness/prompts/backview_universal.txt
- First published 2026-10-14 (day; repository created on GitHub) · [source](https://api.github.com/repos/Supra-3D/SUPRA-Tex)
- Also called: back view texture, normal guided image edit, unseen side texturing

## When to use

Image-to-3D texturing needs plausible colour on the side the input photo never saw.

## Decide

Normals are geometry, not paint; exposure follows the reference as seen, not an idealised studio light.

## Inputs

Back-view normal image, front RGB, back mask and cameras for post-processing.

## Method

1) First pass with a fixed universal prompt naming input roles by order. 2) Inspect against the mask. 3) Refinement pass: keep scale and position, read underside correctly, match observed lightness, no auto-exposure. 4) Log exact prompt bytes per attempt; fail with a missing-capability record rather than substituting a model.

## Expected artifact

One registered rear RGB per case, ready to project onto the mesh.

## Check

Silhouette and internal edges align with the normal guide; lightness of matching materials equals the front reference.

## Failure clue

Generator copies the front silhouette, brightens dark materials, or paints normal colours as panels.

## Provenance

https://github.com/Supra-3D/SUPRA-Tex/tree/af4a0d0ea4f1ab647928b8f5aeefe72081a7c40a/supratex/backview/harness/prompts

## Links

- part of [SUPRA-Tex](../repo/supra-3d--supra-tex.md) (`repo:supra-3d/supra-tex`): method:generate-a-rear-view-texture-from-a-back-normal-guide-and-front-rgb provenance names 'supra 3d supra tex'
