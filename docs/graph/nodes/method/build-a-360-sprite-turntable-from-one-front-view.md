# Build a 360-degree sprite turntable from one front view

Method · `method:build-a-360-sprite-turntable-from-one-front-view`

Make a clean front view with an image model, generate an orbit video around it, matte and refine 72 transparent frames, and show them in a viewer that maps drag angle to the nearest frame so edges stay sharp.

- Also called: 360 sprite, character spin, nearest frame viewer, orbit lora, turntable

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

- part of [sprite-turntable](../repo/arekejoker--sprite-turntable.md) (`repo:arekejoker/sprite-turntable`)
- uses [PNG](../format/png.md) (`format:png`)
- uses [MiniMax-H3 360 Orbit LoRA](../model/pablodawson--minimax-h3-360-orbit-lora.md) (`model:pablodawson/minimax-h3-360-orbit-lora`)
- uses [ComfyUI](../tool/comfyui.md) (`tool:comfyui`)
