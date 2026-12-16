# Port bpy scripts across the Blender 5 API breaks

Method · `method:port-bpy-scripts-across-the-blender-5-api-breaks`

Field notes for scripts that fail on Blender 5.x: geometry-node modifier inputs, layered actions, always-on material nodes, EEVEE identifiers, hair BSDF outputs, node lookup by type, negative CLI values, Metal-only Cycles.

- Source: https://github.com/majidmanzarpour/blender-game-skills/blob/f5a1a73aad4a75911185df76dcafd60b1a506c6d/README.md
- First published 2026-09-24 (day; repository created on GitHub) · [source](https://api.github.com/repos/majidmanzarpour/blender-game-skills)
- Also called: blender 5 migration, bpy api changes, eevee next

## When to use

A bpy script written for 4.x fails or slows on Blender 5.x.

## Decide

Branch on bpy.app.version where the API moved; look nodes up by type not display name.

## Inputs

The failing script and Blender version.

## Method

Set geometry-node inputs through the modifier's properties by socket identifier; walk layers, strips and channelbags for fcurves; guard use_nodes; try both EEVEE identifiers; give hair two material outputs (EEVEE and Cycles targets); pass negative argparse values as --arg=-x; on Apple Silicon enable only the Metal device; use persistent data for camera-only animation.

## Expected artifact

A script that runs on both 4.x and 5.x.

## Check

Run headless on the target version; compare render times with and without the CPU device.

## Failure clue

'id properties not supported' errors; action.fcurves AttributeError; translated node names missing.

## Provenance

https://github.com/majidmanzarpour/blender-game-skills (blender-image-to-3d/references/blender-5-notes.md)

## Links

- part of [blender-game-skills](../repo/majidmanzarpour--blender-game-skills.md) (`repo:majidmanzarpour/blender-game-skills`): method:port-bpy-scripts-across-the-blender-5-api-breaks provenance names 'majidmanzarpour blender game skills'
- requires [blender](../tool/blender.md) (`tool:blender`): method:port-bpy-scripts-across-the-blender-5-api-breaks inputs names 'blender'
