# Clean a plate with LTX-Video inpainting in ComfyUI

Method · `method:clean-a-plate-with-ltx-video-inpainting-in-comfyui`

Remove objects from a video plate by thresholding and growing a painted mask, inpainting with LTX-Video image-to-video in place, and compositing the result back over the untouched plate.

- Source: https://github.com/ainvfx/ainvfx-paintaplate/blob/63eb2b2484a2412bdbcb10656e3b52c2fe7ef500/web/workflows/clean.json
- First published 2026-10-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/AInVFX/ainvfx-paintaplate)
- Also called: LTXV inpaint, plate clean, video object removal

## When to use

A shot needs rigs, people or signs painted out across frames.

## Decide

Composite only the masked region back so unmasked pixels stay original.

## Inputs

Plate frames, painted mask, text prompt, LoRA.

## Method

Load plate in working colour space; scale; threshold and grow mask; preprocess for LTXV inpaint; condition with text; sample; decode tiled; composite inside mask over original.

## Expected artifact

Cleaned plate frames or movie.

## Check

Difference outside the mask is zero; scrub the masked area for flicker.

## Failure clue

Mask too tight leaving edges; colour shift from skipped colour-space conversion.

## Provenance

ainvfx/ainvfx-paintaplate web/workflows/clean.json, cleanup.json

## Links

- part of [ainvfx-paintaplate](../repo/ainvfx--ainvfx-paintaplate.md) (`repo:ainvfx/ainvfx-paintaplate`): method:clean-a-plate-with-ltx-video-inpainting-in-comfyui provenance names 'ainvfx ainvfx paintaplate'
- uses [LTX-Video](../repo/lightricks--ltx-video.md) (`repo:lightricks/ltx-video`): method:clean-a-plate-with-ltx-video-inpainting-in-comfyui summary names 'ltx video'
- uses [ComfyUI](../tool/comfyui.md) (`tool:comfyui`): read in ainvfx/ainvfx-paintaplate at 63eb2b2484a2: web/workflows/clean.json names 'comfy'
