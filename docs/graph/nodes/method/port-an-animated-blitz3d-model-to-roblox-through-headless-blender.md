# Port an animated Blitz3D model to Roblox through headless Blender

Method · `method:port-an-animated-blitz3d-model-to-roblox-through-headless-blender`

Dump a .b3d model's skeleton, skin weights and keyframes to JSON, rebuild the skinned rig in headless Blender with the space conversion stated, export FBX, write keyframes as a Luau module, and render frames to compare with the original.

- Source: https://github.com/rehan-remade/universal-modder/blob/a34eae75732d7fd5e7810abde188063e72829525/.claude/skills/blitz3d-decomp/references/b3d-to-roblox.md
- First published 2026-09-30 (day; repository created on GitHub) · [source](https://api.github.com/repos/rehan-remade/universal-modder)
- Also called: b3d, blitz3d, decompile game port, roblox rig, viewmodel port

## When to use

An old Blitz3D game's animated asset or behaviour must run in another engine with exact timing.

## Decide

Convert coordinate spaces explicitly and verify against known bone positions and tick rates from the original runtime.

## Inputs

Decompiled .bb source, .b3d model, textures.

## Method

Dump node tree, meshes, weights and keys; build and skin in Blender headless; export FBX scaled for Roblox; emit keyframe data module; reproduce runtime semantics (fixed tick, Animate, CurveValue, Euler order); render frames from the viewmodel camera.

## Expected artifact

FBX rig, Luau keyframe module, comparison renders.

## Check

Bone positions and fire rate match the original to the tick; screen centre alignment within a few pixels.

## Failure clue

Left/right-handed flip forgotten; Euler order mismatch twisting bones.

## Provenance

rehan-remade/universal-modder .claude/skills/blitz3d-decomp/

## Links

- part of [universal-modder](../repo/rehan-remade--universal-modder.md) (`repo:rehan-remade/universal-modder`): method:port-an-animated-blitz3d-model-to-roblox-through-headless-blender provenance names 'rehan remade universal modder'
- requires [blender](../tool/blender.md) (`tool:blender`): method:port-an-animated-blitz3d-model-to-roblox-through-headless-blender method names 'blender'
- uses [FBX](../format/fbx.md) (`format:fbx`): method:port-an-animated-blitz3d-model-to-roblox-through-headless-blender summary names 'fbx'
