# Label image roles in multi-image edit prompts

Method · `method:label-image-roles-in-multi-image-edit-prompts`

When an edit uses several images, name each one's role (edit target and sole authority for geometry, palette or lighting reference only, style reference only) and list what to preserve and what not to copy.

- Source: https://github.com/julian-adv/openmmo/blob/c3ef8b4c163437315e144c67138a77e9f07f42b8/doc/assets/linnea-portrait-prompt.txt
- First published 2025-08-09 (day; repository created on GitHub) · [source](https://api.github.com/repos/Julian-adv/OpenMMO)
- Also called: edit target vs style reference, image roles, time-of-day edit

## When to use

Concept iterations, time-of-day or weather variants, and targeted geometry edits with an image model.

## Decide

One image owns geometry; others contribute only the named attribute.

## Inputs

Approved concept, reference images, the requested change.

## Method

Start with use case and asset type; state each image's role; list preserved items concretely (framing, camera, contours, prop positions, exactly one test figure); state the single primary edit; list forbidden carry-overs from references (old shapes, textures, text, watermark); give canvas and logical pixel viewport for pixel art.

## Expected artifact

Variant image registered to the approved composition.

## Check

Overlay variant on the target: contours and props align; only the named attribute changed.

## Failure clue

Reference composition leaks into the edit; extra characters appear; old micro-texture returns.

## Provenance

github.com/winkidney/pixel-art-water-vfx-demo designs/*/prompt*.txt

## Links

- part of [OpenMMO](../repo/julian-adv--openmmo.md) (`repo:julian-adv/openmmo`): graph-locators.json: definition read in julian-adv/openmmo at c3ef8b4c163437315e144c67138a77e9f07f42b8, doc/assets/linnea-portrait-prompt.txt
- part of [pixel-art-water-vfx-demo](../repo/winkidney--pixel-art-water-vfx-demo.md) (`repo:winkidney/pixel-art-water-vfx-demo`): method:label-image-roles-in-multi-image-edit-prompts provenance names 'winkidney pixel art water vfx demo'

## Linked from

- [Generate a product image set with identity anchors and a fidelity lock](generate-a-product-image-set-with-identity-anchors-and-a-fidelity-lock.md) (`method:generate-a-product-image-set-with-identity-anchors-and-a-fidelity-lock`) uses this
