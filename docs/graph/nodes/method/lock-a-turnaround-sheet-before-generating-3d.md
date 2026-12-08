# Lock a turnaround sheet before 3D or video generation

Method · `method:lock-a-turnaround-sheet-before-generating-3d`

Generate aligned front, side and back views (or a four-quadrant sheet) first and fix proportions in 2D; then feed the sheet to image-to-3D or first/last-frame video so the back view and scale do not drift.

- Also called: four quadrant reference, three view sheet, turnaround first

## When to use

A character or prop will be turned into a 3D mesh or a rotating video.

## Decide

Fix structure in 2D views before spending on 3D or video generation.

## Inputs

Concept image; image model able to produce aligned views.

## Method

1. Generate aligned orthographic views at the same scale. 2. Check heights and landmarks align across views. 3. Feed views to image-to-3D or as pinned quadrants in a video request. 4. Retopologise and bake.

## Expected artifact

Mesh or turntable consistent with all views.

## Check

Landmark heights match across views within a tolerance; rendered back view matches the sheet.

## Failure clue

Back of the model invented or scaled differently: the views were not aligned.

## Provenance

post:2129523752644100415; project:blender-skills-local-h3-study

## Links

- uses [Nano Banana](../model/nano-banana.md) (`model:nano-banana`)
- uses [Tripo H3.1](../model/tripo-h3-1.md) (`model:tripo-h3-1`)

## Linked from

- [Generate a hard-surface reference kit: turnaround first, then edited detail sheets](generate-a-hard-surface-reference-kit-turnaround-first-then-edited-detail-sheets.md) (`method:generate-a-hard-surface-reference-kit-turnaround-first-then-edited-detail-sheets`) alternative to this
- [Generate reference anchors: character sheet, empty scene plate, white prop still](generate-reference-anchors-character-sheet-empty-scene-plate-white-prop-still.md) (`method:generate-reference-anchors-character-sheet-empty-scene-plate-white-prop-still`) uses this
- [FLUX.2 klein 4B sprite-sheet LoRA](../model/fal--flux-2-klein-4b-spritesheet-lora.md) (`model:fal/flux-2-klein-4b-spritesheet-lora`) implements this
- [Blender skills plus local H3 study](../project/blender-skills-local-h3-study.md) (`project:blender-skills-local-h3-study`) implements this
