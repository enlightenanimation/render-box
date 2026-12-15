# Rewrite short prompts with an LLM before generation

Method · `method:rewrite-short-prompts-with-an-llm-before-generation`

Expand a short user prompt into the long, detailed caption style the image or video model was trained on, with a language model and a fixed system prompt, before generation.

- Source: https://github.com/nv-tlabs/unirelight/blob/27d86df8e45d3ded6a6bab074edc83410cdf50b3/cosmos_predict1/diffusion/prompt_upsampler/text2world_prompt_upsampler_inference.py
- First published 2026-03-15 (day; repository created on GitHub) · [source](https://api.github.com/repos/nv-tlabs/UniRelight)
- Also called: caption upsampling, prompt enhancer, prompt upsampler
- 'caption upsampling' also names, in rank order: `method:refine-short-video-prompts-into-structured-captions`
- 'prompt enhancer' also names, in rank order: `method:expand-short-requests-with-the-model-family-enhancer-prompt`, `method:rewrite-an-image-request-in-ordered-committed-steps`, `method:rewrite-edit-prompts-into-the-training-caption-style`
- 'prompt upsampler' also names, in rank order: `method:expand-short-requests-with-the-model-family-enhancer-prompt`, `method:rewrite-a-request-into-a-model-family-image-prompt-template`

## When to use

A diffusion model gives weak results from terse prompts.

## Decide

Keep the user's subject and constraints; add only description in the training caption style; low temperature.

## Inputs

Short prompt, optional image for edits.

## Method

Send prompt with the rewrite system prompt (or a fine-tuned upsampler) to the LLM; clean formatting markers; pass the long caption to the generator.

## Expected artifact

Long caption and generated output.

## Check

Rewritten prompt keeps every user noun; output adherence improves on paired tests.

## Failure clue

Rewriter inventing subjects or changing text to be rendered.

## Provenance

github.com/QwenLM/Qwen-Image src/examples/tools/prompt_utils*.py; nv-tlabs/UniRelight cosmos prompt_upsampler

## Links

- part of [UniRelight](../repo/nv-tlabs--unirelight.md) (`repo:nv-tlabs/unirelight`): method:rewrite-short-prompts-with-an-llm-before-generation provenance names 'nv tlabs unirelight'
- part of [Qwen-Image](../repo/qwenlm--qwen-image.md) (`repo:qwenlm/qwen-image`): method:rewrite-short-prompts-with-an-llm-before-generation provenance names 'qwenlm qwen image'
