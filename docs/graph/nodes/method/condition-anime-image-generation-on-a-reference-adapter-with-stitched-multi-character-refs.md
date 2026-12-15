# Condition anime image generation on a reference adapter, stitching refs for several characters

Method · `method:condition-anime-image-generation-on-a-reference-adapter-with-stitched-multi-character-refs`

Add one reference-adapter node after the model and LoRAs: the reference image gives who and much of how, the prompt gives pose, scene and framing; for two characters stitch references side by side and say who is left and right.

- Source: https://github.com/arcanima/comfyui-anima-ref-adapter/blob/f02d54dd34593b4d4ce27b38de2a996049aeac58/README.md
- First published 2026-10-27 (day; repository created on GitHub) · [source](https://api.github.com/repos/ArcAnima/ComfyUI-Anima-Ref-Adapter)
- Also called: anima ref adapter, character reference, ip adapter alternative, two characters
- 'character reference' also names, in rank order: `method:split-a-script-into-8-15s-storyboard-paragraphs-with-3s-video-prompt-lines`

## When to use

Keeping a character consistent across anime-style images without a character LoRA.

## Decide

Prompt only quality, count and scene tags; leave identity and outfit to the reference.

## Inputs

Reference image(s), base model, adapter weights, prompt.

## Method

Load base model, text encoder and VAE; insert the adapter after loaders with reference guidance about 4.5 and colour correction on; stop reference guidance early (about 0.6) to save time. For two characters, stitch both references horizontally, use a landscape canvas and describe left and right in the prompt. For speed use a turbo LoRA with few steps and guidance 1.

## Expected artifact

Generated images matching the reference identity in new scenes.

## Check

Compare held-out characters against references; check colour drift.

## Failure clue

Colour shift without correction; identity bleed between two stitched characters.

## Provenance

arcanima/comfyui-anima-ref-adapter workflows/*.json, docs/guide.en.md

## Links

- part of [ComfyUI-Anima-Ref-Adapter](../repo/arcanima--comfyui-anima-ref-adapter.md) (`repo:arcanima/comfyui-anima-ref-adapter`): method:condition-anime-image-generation-on-a-reference-adapter-with-stitched-multi-character-refs provenance names 'arcanima comfyui anima ref adapter'
- uses [ComfyUI](../tool/comfyui.md) (`tool:comfyui`): method:condition-anime-image-generation-on-a-reference-adapter-with-stitched-multi-character-refs provenance names 'comfyui'
