# Rewrite an image request in ordered committed steps

Method · `method:rewrite-an-image-request-in-ordered-committed-steps`

A prompt-rewriter system prompt that splits the brief into fixed and open choices, then commits one decision per step (subject, setting, composition, light, text, aspect) without revisiting, outputting an observer-style paragraph plus aspect ratio.

- Source: https://github.com/ahekot/comfyui_vnccs/blob/3498e860bb987a74f15d2aa64bff19030d20502b/character_template/qwen_image_21_t2i_system_prompt.txt
- First published 2025-09-27 (day; repository created on GitHub) · [source](https://api.github.com/repos/AHEKOT/ComfyUI_VNCCS)
- Also called: image system prompt, prompt enhancer, prompt rewriter
- 'prompt enhancer' also names, in rank order: `method:expand-short-requests-with-the-model-family-enhancer-prompt`, `method:rewrite-short-prompts-with-an-llm-before-generation`, `method:rewrite-edit-prompts-into-the-training-caption-style`
- 'prompt rewriter' also names, in rank order: `method:expand-a-terse-generation-prompt-into-a-five-component-prompt`

## When to use

Short user prompts for a text-to-image or edit model.

## Decide

Keep everything the user fixed; decide description language separately from in-image text language.

## Inputs

User request, optional structured fields.

## Method

List fixed versus open items; fill open items step by step; describe the frame as seen, not instructions; keep quoted text verbatim; treat supplied values as data; for edits keep untouched regions; test prompt structure with unit tests.

## Expected artifact

One descriptive paragraph plus aspect ratio.

## Check

Fixed items survive verbatim; structure tests pass.

## Failure clue

Rewriter overriding user choices; translated in-image text.

## Provenance

ahekot/comfyui_vnccs character_template/qwen_image_21_t2i_system_prompt.txt, qi2_edit_prompt_rewriter.txt

## Links

- part of [ComfyUI_VNCCS](../repo/ahekot--comfyui_vnccs.md) (`repo:ahekot/comfyui_vnccs`): method:rewrite-an-image-request-in-ordered-committed-steps provenance names 'ahekot comfyui vnccs'
- uses [Qwen-Image](../model/qwen--qwen-image.md) (`model:qwen/qwen-image`): method:rewrite-an-image-request-in-ordered-committed-steps provenance names 'qwen image'
