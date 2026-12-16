# Phrase same-place new-view edits as a description of the target view

Method · `method:view-transform-edits-describe-the-target-view`

On image-edit models, bind the source image to its subject, then describe what the new view sees (for example what the arrow sees) rather than issuing camera-motion commands, adjusting anchor-first versus transform-first order per model family.

- Source: https://github.com/eren23/openflipbook/blob/862a75b51ade76aa66c3c2e89700bd5534ff5173/docs/research/10-view-transform-prompting.md
- First published 2026-04-23 (day; repository created on GitHub) · [source](https://api.github.com/repos/eren23/openflipbook)
- Also called: map to street view, same place new camera, view transform prompt

## When to use

An edit endpoint must show the same place from another viewpoint while keeping its identity.

## Decide

Describe the target state anchored to the source; choose phrasing order per model family.

## Inputs

Source image, target viewpoint marker or description, model family.

## Method

1. Open by naming the source and its subject. 2. Describe the target view content. 3. Keep everything else unchanged. 4. Test anchor-first and transform-first orders on the model.

## Expected artifact

A new view preserving the place’s landmarks.

## Check

A place-identity judge compares landmarks between source and result.

## Failure clue

Model only zooms in: the prompt gave a camera command without describing the new view.

## Provenance

eren23/openflipbook docs/research/10-view-transform-prompting.md

## Links

- part of [openflipbook](../repo/eren23--openflipbook.md) (`repo:eren23/openflipbook`): method:view-transform-edits-describe-the-target-view provenance names 'eren23 openflipbook'
- uses [image.edit](../op/image.edit.md) (`op:image.edit`): method:view-transform-edits-describe-the-target-view summary names 'image edit'
