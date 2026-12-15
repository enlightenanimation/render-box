# Normalize a generated GLB item against measured existing assets

Method · `method:normalize-a-generated-glb-item-against-measured-existing-assets`

Bring a generated model into a game: measure world-space bounding boxes of existing assets to choose its scale, set the origin at bottom centre, strip stray emissive, shrink textures, export GLB, render a transparent icon and record provenance.

- Source: https://github.com/julian-adv/openmmo/blob/9a16506ea5479fc0ca5bf3b51b06383ab5f55d29/.claude/skills/blender-item-asset/SKILL.md
- First published 2025-08-09 (day; repository created on GitHub) · [source](https://api.github.com/repos/Julian-adv/OpenMMO)
- Also called: asset scale, item asset pipeline, meshy glb import

## When to use

A text- or image-to-3D model must sit beside hand-made game assets.

## Decide

Fetch generated models as GLB, not OBJ, so metallic-roughness and normal maps survive; pick scale by comparison, never by guess.

## Inputs

GLB/FBX from the generator, the asset category, reference assets.

## Method

1) Measure reference GLBs. 2) Import headless, apply scale. 3) Origin to bottom centre. 4) Remove generator emissive. 5) Downsize textures and export GLB. 6) Render a 128 px transparent icon. 7) Log source, licence, size and date.

## Expected artifact

Game-ready GLB, icon PNG and an asset-log entry.

## Check

Re-measure the exported GLB against the chosen reference size; view the icon at UI size.

## Failure clue

Asset loads tiny or huge; metal parts look flat because an OBJ lost PBR maps.

## Provenance

julian-adv/openmmo .claude/skills/blender-item-asset/SKILL.md and measure_glb.py

## Links

- part of [OpenMMO](../repo/julian-adv--openmmo.md) (`repo:julian-adv/openmmo`): method:normalize-a-generated-glb-item-against-measured-existing-assets provenance names 'julian adv openmmo'
- uses [blender](../tool/blender.md) (`tool:blender`): method:normalize-a-generated-glb-item-against-measured-existing-assets provenance names 'blender'
- verifies [glTF binary (GLB)](../format/glb.md) (`format:glb`): method:normalize-a-generated-glb-item-against-measured-existing-assets summary names 'glb'
