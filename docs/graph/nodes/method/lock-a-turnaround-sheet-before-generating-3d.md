# Lock a turnaround sheet before 3D or video generation

Method · `method:lock-a-turnaround-sheet-before-generating-3d`

Generate aligned front, side and back views (or a four-quadrant sheet) first and fix proportions in 2D; then feed the sheet to image-to-3D or first/last-frame video so the back view and scale do not drift.

- Source: no primary locator meeting the rule for this node type has been verified
- First published: unknown (no locator is recorded for it)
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

saved reference; project:blender-skills-local-h3-study

## Linked from

- [Generate a hard-surface reference kit: turnaround first, then edited detail sheets](generate-a-hard-surface-reference-kit-turnaround-first-then-edited-detail-sheets.md) (`method:generate-a-hard-surface-reference-kit-turnaround-first-then-edited-detail-sheets`) alternative to this
- [Blender skills plus local H3 study](../project/blender-skills-local-h3-study.md) (`project:blender-skills-local-h3-study`) implements this
