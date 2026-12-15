# Turn a picture into a Minecraft-style cuboid model

Method · `method:turn-a-picture-into-a-minecraft-style-cuboid-model`

Model an object from one picture by hand as code: 20 to 110 flat cuboids at one texel per unit, round parts as a few chamfered tiers, angled parts as one rotated box, and detail painted into textures, exported as GLB with renders.

- Source: https://github.com/codepawl/creator-generalist/blob/8d0e48ff552a804745e40123d19e9b540df8f40e/plugins/3d-generalist/skills/build-minecraft-model-from-image/SKILL.md
- First published 2026-11-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/codepawl/creator-generalist)
- Also called: block model from image, cuboid model, minecraft style model

## When to use

A photo or drawing of an object should become a blocky game-style 3D model, not a fine voxel grid.

## Decide

No image-to-3D model, heightmap or extrusion; detail goes in paint, not more boxes.

## Inputs

source picture, palette from the picture

## Method

Look at the full picture first and name real parts versus shadow, reflection and background. Read it with the block reader (grid and crop, optional background clearing). Write boxes per real part at 16 to 40 units tall; round things 2 to 5 chamfered tiers; paint eyes, labels and seams at one texel per unit with 3 to 5 ramp steps per material. Export GLB and render views.

## Expected artifact

a GLB with pixel textures, a viewer page and renders

## Check

box count in range; uniform texel size; renders read as the source object

## Failure clue

shadows modelled as parts; staircase of tiny cubes for round shapes

## Provenance

codepawl/creator-generalist@8d0e48ff55 plugins/3d-generalist/skills/build-minecraft-model-from-image/SKILL.md; codepawl/creator-generalist@8d0e48ff55 plugins/3d-generalist/skills/build-minecraft-model-from-image/examples/

## Links

- part of [creator-generalist](../repo/codepawl--creator-generalist.md) (`repo:codepawl/creator-generalist`): method:turn-a-picture-into-a-minecraft-style-cuboid-model provenance names 'codepawl creator generalist'
- uses [glTF binary (GLB)](../format/glb.md) (`format:glb`): method:turn-a-picture-into-a-minecraft-style-cuboid-model summary names 'glb'
