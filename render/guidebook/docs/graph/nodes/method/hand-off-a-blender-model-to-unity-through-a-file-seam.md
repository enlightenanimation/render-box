# Hand off a Blender model to Unity through a file seam

Method · `method:hand-off-a-blender-model-to-unity-through-a-file-seam`

Move a model from Blender to Unity by exporting a file and importing it, choosing GLB when it has rig, animation, PBR, emission or transparency, baking procedural materials first and normalising size by measured bounds.

- Source: https://github.com/coplaydev/unity-mcp/blob/19b66ecef4ac3a9be22a7a62ea21accb975c39e7/.claude/skills/blender-to-unity/SKILL.md
- First published 2025-03-18 (day; repository created on GitHub) · [source](https://api.github.com/repos/CoplayDev/unity-mcp)
- Also called: Blender to Unity, FBX vs GLB

## When to use

A model built in Blender must appear in a Unity scene.

## Decide

GLB via glTFast for rich materials and animation; FBX for plain geometry or humanoid avatars; bake node materials to textures in either case.

## Inputs

Blender scene, Unity project with importers.

## Method

Export selection or scene to a temp path (glTF with active scene only); import; for FBX animation set a non-none rig mode; instantiate; measure world bounds and scale so the largest side equals the target size; screenshot.

## Expected artifact

Placed asset in the scene at the intended size.

## Check

Exported file non-empty; import reports asset path; screenshot shows model; bounds match target.

## Failure clue

Grey default materials from procedural nodes; zero animation clips; model 100x too large; wrong scene exported.

## Provenance

coplaydev/unity-mcp .claude/skills/blender-to-unity/SKILL.md; references/bridge-fidelity.md

## Links

- part of [unity-mcp](../repo/coplaydev--unity-mcp.md) (`repo:coplaydev/unity-mcp`): method:hand-off-a-blender-model-to-unity-through-a-file-seam provenance names 'coplaydev unity mcp'
- uses [FBX](../format/fbx.md) (`format:fbx`): method:hand-off-a-blender-model-to-unity-through-a-file-seam decision names 'fbx'
- uses [glTF binary (GLB)](../format/glb.md) (`format:glb`): method:hand-off-a-blender-model-to-unity-through-a-file-seam summary names 'glb'
- uses [blender](../tool/blender.md) (`tool:blender`): method:hand-off-a-blender-model-to-unity-through-a-file-seam summary names 'blender'
- uses [Unity](../tool/unity.md) (`tool:unity`): method:hand-off-a-blender-model-to-unity-through-a-file-seam summary names 'unity'
