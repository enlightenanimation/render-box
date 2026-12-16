# Texture a mesh from ordered cameras with per-view prompts

Method · `method:texture-a-mesh-from-ordered-cameras-with-per-view-prompts`

In Blender, place several cameras around a mesh, give each a view-specific phrase appended to the shared prompt, generate in a set camera order through ComfyUI and project each result onto the mesh, archiving the exact submitted workflow.

- Source: https://github.com/sakalond/stablegen/blob/68f2d165fdcdead669d322a86e6dc39887381354/README.md
- First published 2025-05-15 (day; repository created on GitHub) · [source](https://api.github.com/repos/sakalond/StableGen)
- Also called: multi view texture projection blender, per camera prompt, stablegen
- 'stablegen' also names, in rank order: `repo:sakalond/stablegen`

## When to use

A 3D model needs an AI-generated texture consistent across views.

## Decide

Order cameras so the most important view generates first and later views inpaint around it; keep view wording per camera.

## Inputs

Mesh, cameras, shared prompt, per-view phrases.

## Method

Add cameras; write per-view phrases (front view, close-up on face); set generation order; generate and project per view; save the submitted workflow per run.

## Expected artifact

Projected textures baked on the mesh and archived workflows.

## Check

Seams and coverage checked from each camera and an unseen angle.

## Failure clue

Views contradict each other because view phrases conflict with the shared prompt.

## Provenance

sakalond/stablegen stablegen/cameras/prompts.py, util/prompt_archive.py

## Links

- part of [StableGen](../repo/sakalond--stablegen.md) (`repo:sakalond/stablegen`): method:texture-a-mesh-from-ordered-cameras-with-per-view-prompts provenance names 'sakalond stablegen'
- uses [blender](../tool/blender.md) (`tool:blender`): method:texture-a-mesh-from-ordered-cameras-with-per-view-prompts summary names 'blender'
- uses [ComfyUI](../tool/comfyui.md) (`tool:comfyui`): method:texture-a-mesh-from-ordered-cameras-with-per-view-prompts summary names 'comfyui'
