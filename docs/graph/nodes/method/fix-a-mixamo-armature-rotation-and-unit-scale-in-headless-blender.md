# Fix a Mixamo armature rotation and unit scale in headless Blender

Method · `method:fix-a-mixamo-armature-rotation-and-unit-scale-in-headless-blender`

Normalize a Mixamo character in one headless Blender script: zero the 90 degree armature X rotation, turn the 0.01/100 scale pair into 1 on armature and mesh, apply, and ground the rest pose at z=0.

- Source: https://github.com/julian-adv/openmmo/blob/9a16506ea5479fc0ca5bf3b51b06383ab5f55d29/.claude/skills/blender-fix-armature-scale/SKILL.md
- First published 2025-08-09 (day; repository created on GitHub) · [source](https://api.github.com/repos/Julian-adv/OpenMMO)
- Also called: armature transform, mixamo scale fix

## When to use

A Mixamo FBX imports rotated or with centimetre scale.

## Decide

Fix transforms before animation retargeting or export.

## Inputs

The imported character .blend or FBX.

## Method

1) Read armature and mesh transforms. 2) Zero the 90 degree X rotation keeping the visual pose. 3) Apply scale to 1. 4) Ground the rest pose. 5) Save and re-export.

## Expected artifact

A character with identity transforms standing on the floor.

## Check

Transforms read identity; foot bones at z=0; an animation plays at the same size.

## Failure clue

Animations play at 100x or lying down.

## Provenance

julian-adv/openmmo .claude/skills/blender-fix-armature-scale/SKILL.md

## Links

- part of [OpenMMO](../repo/julian-adv--openmmo.md) (`repo:julian-adv/openmmo`): method:fix-a-mixamo-armature-rotation-and-unit-scale-in-headless-blender provenance names 'julian adv openmmo'
- uses [blender](../tool/blender.md) (`tool:blender`): method:fix-a-mixamo-armature-rotation-and-unit-scale-in-headless-blender summary names 'blender'
