# Ship ComfyUI workflows as templated app plugins

Method · `method:ship-comfyui-workflows-as-templated-app-plugins`

Package each image task (text-to-image, image-to-image, inpaint with crop-and-stitch plus differential diffusion, ESRGAN, redraw or SeedVR2 upscale, LoRA and slider training, comic pages) as a ComfyUI API workflow with placeholder slots that a desktop app fills and runs.

- Source: https://github.com/7err4/fumika/blob/6e2af6398d110a951ea8a10557ef08809fe77597/src-tauri/resources/plugins/image-studio/workflows/inpaint.json
- First published 2026-10-21 (day; repository created on GitHub) · [source](https://api.github.com/repos/7err4/fumika)
- Also called: comfyui templates, inpaint crop stitch, lora trainer workflow, upscale workflow

## When to use

An app must expose several diffusion tasks without users wiring graphs.

## Decide

One small graph per task; inpaint crops around the mask, samples, and stitches back; upscale by model, redraw or video upscaler per need.

## Inputs

Model files, LoRA stack, prompt, source and mask.

## Method

Write each workflow in API format with slot tokens; fill slots from the app; queue to a local ComfyUI; collect saved images; keep trainers as single-node graphs with epoch test graphs.

## Expected artifact

Workflow JSON per task and generated images.

## Check

Each template runs after slot filling and saves its output.

## Failure clue

Unfilled slot tokens or missing custom nodes stop the graph.

## Provenance

https://github.com/7err4/fumika/blob/6e2af6398d110a951ea8a10557ef08809fe77597/src-tauri/resources/plugins/image-studio/workflows/inpaint.json; https://github.com/7err4/fumika/blob/6e2af6398d110a951ea8a10557ef08809fe77597/src-tauri/resources/plugins/image-studio/workflows/t2i.json

## Links

- part of [Fumika](../repo/7err4--fumika.md) (`repo:7err4/fumika`): method:ship-comfyui-workflows-as-templated-app-plugins provenance names '7err4 fumika'
- uses [ComfyUI](../tool/comfyui.md) (`tool:comfyui`): method:ship-comfyui-workflows-as-templated-app-plugins summary names 'comfyui'
