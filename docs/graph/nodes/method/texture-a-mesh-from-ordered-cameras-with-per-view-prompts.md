# Texture a mesh from ordered cameras with per-view prompts

Method · `method:texture-a-mesh-from-ordered-cameras-with-per-view-prompts`

In Blender, place several cameras around a mesh, give each a view-specific phrase appended to the shared prompt, generate in a set camera order through ComfyUI and project each result onto the mesh, archiving the exact submitted workflow.

- Source: https://github.com/sakalond/stablegen
- Also called: multi view texture projection blender, per camera prompt, stablegen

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

- part of [StableGen](../repo/sakalond--stablegen.md) (`repo:sakalond/stablegen`)
- requires [blender](../tool/blender.md) (`tool:blender`)
- requires [ComfyUI](../tool/comfyui.md) (`tool:comfyui`)
- uses [Export ComfyUI history as replayable API prompts](export-comfyui-history-as-replayable-api-prompts.md) (`method:export-comfyui-history-as-replayable-api-prompts`)
