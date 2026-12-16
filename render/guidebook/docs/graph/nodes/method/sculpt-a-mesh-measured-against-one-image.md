# Sculpt a mesh measured against one image

Method · `method:sculpt-a-mesh-measured-against-one-image`

From one image, estimate mask, metric depth, focal length and normals; generate views of the unseen sides and keep only views that agree; carve a visual hull; then run recorded fit passes against every silhouette, normal map and the photo depth in Blender.

- Source: https://github.com/gokayfem/image-to-sculpt/blob/0fc2e072d9dd7023e0827630adf498ff605cfc16/skills/image-to-sculpt/SKILL.md
- First published 2026-11-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/gokayfem/image-to-sculpt)
- Also called: fit passes, image to sculpt, single image 3d, visual hull
- 'image to sculpt' also names, in rank order: `repo:gokayfem/image-to-sculpt`
- 'single image 3d' also names, in rank order: `repo:gokayfem/image-to-sculpt`
- 'visual hull' also names, in rank order: `method:carve-a-sprite-stack-from-four-orthographic-views`

## When to use

A watertight sculpt is wanted from a single image of a character, toy or product.

## Decide

The image owns what its camera sees; generated views fill the rest only after cross-agreement.

## Inputs

One image, generated side views, Blender.

## Method

Make front maps; register and screen generated views around the circle; build the visual hull; fit repeatedly with symmetry, focus regions, gap cuts and smoothing; check against acceptance thresholds; replay the record in Blender.

## Expected artifact

Watertight mesh, Blender replay, acceptance report.

## Check

Silhouette and normal errors under the acceptance limits in every view.

## Failure clue

Generated views that disagree get carved in and dent the hull.

## Provenance

https://github.com/gokayfem/image-to-sculpt/blob/0fc2e072d9dd7023e0827630adf498ff605cfc16/skills/image-to-sculpt/SKILL.md; https://github.com/gokayfem/image-to-sculpt/blob/0fc2e072d9dd7023e0827630adf498ff605cfc16/adapters/universal-system-prompt.md; https://github.com/gokayfem/image-to-sculpt/blob/0fc2e072d9dd7023e0827630adf498ff605cfc16/AGENTS.md

## Links

- part of [image-to-sculpt](../repo/gokayfem--image-to-sculpt.md) (`repo:gokayfem/image-to-sculpt`): method:sculpt-a-mesh-measured-against-one-image provenance names 'gokayfem image to sculpt'
- uses [blender](../tool/blender.md) (`tool:blender`): method:sculpt-a-mesh-measured-against-one-image summary names 'blender'
