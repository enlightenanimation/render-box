# Export Blender assets with verified engine presets

Method · `method:export-blender-assets-with-engine-presets`

Export to Roblox, Unity, Unreal, Godot/web or USD through per-engine presets that fix scale, axes, smoothing, tangents, leaf bones, clips and compression.

- Source: https://github.com/el4cteo/blender-skills/blob/6a3a46fe136f07a00f27ac961d6cb3762057e7a0/skills/blender-export-pipelines/SKILL.md
- Licence: MIT
- First published 2026-10-14 (day; repository created on GitHub) · [source](https://api.github.com/repos/EL4CTEO/blender-skills)
- Also called: blender export, fbx unity, glb godot, roblox export, unreal fbx

## When to use

A Blender asset must arrive correct in a named engine.

## Decide

Choose the preset by engine and asset type (static, skeletal, cage, LOD); for web pick GLB with meshopt or Draco and WebP textures.

## Inputs

Asset passing QA, target engine.

## Method

Apply transforms; pick the engine preset; batch-export; re-import or validate the file and check scale, axis and clip count.

## Expected artifact

Engine-ready FBX, GLB or USD files.

## Check

Re-imported asset matches size and facing; animation clip count matches.

## Failure clue

Leaf bones or wrong axis giving a rotated or 100x scaled import.

## Provenance

el4cteo/blender-skills skills/blender-export-pipelines/SKILL.md

## Links

- part of [blender-skills (EL4CTEO)](../repo/el4cteo--blender-skills.md) (`repo:el4cteo/blender-skills`): method:export-blender-assets-with-engine-presets provenance names 'el4cteo blender skills'
- requires [MIT](../licence/mit.md) (`licence:mit`): licence field: MIT
- uses [blender](../tool/blender.md) (`tool:blender`): method:export-blender-assets-with-engine-presets trigger names 'blender'
- verifies [FBX](../format/fbx.md) (`format:fbx`): method:export-blender-assets-with-engine-presets expected_artifact names 'fbx'
- verifies [glTF binary (GLB)](../format/glb.md) (`format:glb`): method:export-blender-assets-with-engine-presets decision names 'glb'
- verifies [USD](../format/usd.md) (`format:usd`): method:export-blender-assets-with-engine-presets summary names 'usd'
