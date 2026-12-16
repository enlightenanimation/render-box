# Build a 360-degree sprite turntable from one front view

Method · `method:build-a-360-sprite-turntable-from-one-front-view`

Make a clean front view with an image model, generate an orbit video around it, matte and refine 72 transparent frames, and show them in a viewer that maps drag angle to the nearest frame so edges stay sharp.

- Source: https://github.com/arekejoker/sprite-turntable/blob/d1b9f2844835fd11d1b10ea3c1972bb98485fab2/README.md
- First published 2026-11-27 (day; repository created on GitHub) · [source](https://api.github.com/repos/Arekejoker/sprite-turntable)
- Also called: 360 sprite, character spin, nearest frame viewer, orbit lora, turntable
- 'turntable' also names, in rank order: `skill:render-box-character-showcase-and-turnaround`, `method:build-bpy-scenes-headless-and-export-gltf-before-rendering`, `method:render-glb-previews-with-a-cpu-software-rasterizer`

## When to use

A 2D character needs to be rotatable in a browser without a 3D model.

## Decide

Sample 72 frames at even angles and pick the nearest frame rather than interpolating.

## Inputs

Character front image, orbit workflow, matte tools.

## Method

Generate the front view (recorded workflow and model list); generate the orbit clip; extract frames; matte with precomputed contours and refine edges; export 72 RGBA PNGs with frame 0 facing front; package a single offline HTML whose angle map picks frames.

## Expected artifact

72 transparent PNGs and a standalone viewer.

## Check

A full turn has no jump at the seam; background swap shows clean edges.

## Failure clue

Uneven angular sampling; halo from premultiplied alpha.

## Provenance

Arekejoker/sprite-turntable AGENTS.md, provenance/half/workflows/01-qwen-front.api.json

## Links

- part of [sprite-turntable](../repo/arekejoker--sprite-turntable.md) (`repo:arekejoker/sprite-turntable`): method:build-a-360-sprite-turntable-from-one-front-view provenance names 'arekejoker sprite turntable'
- uses [PNG](../format/png.md) (`format:png`): read in arekejoker/sprite-turntable at d1b9f2844835: AGENTS.md names 'png'
- uses [MiniMax-H3 360 Orbit LoRA](../model/pablodawson--minimax-h3-360-orbit-lora.md) (`model:pablodawson/minimax-h3-360-orbit-lora`): model:pablodawson/minimax-h3-360-orbit-lora locator names 'orbit lora'
- uses [ComfyUI](../tool/comfyui.md) (`tool:comfyui`): read in arekejoker/sprite-turntable at d1b9f2844835: AGENTS.md names 'comfyui'
