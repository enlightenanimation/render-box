# Rewrite short prompts with an LLM before generation

Method · `method:rewrite-short-prompts-with-an-llm-before-generation`

Expand a short user prompt into the long, detailed caption style the image or video model was trained on, with a language model and a fixed system prompt, before generation.

- Also called: caption upsampling, prompt enhancer, prompt upsampler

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

- part of [UniRelight](../repo/nv-tlabs--unirelight.md) (`repo:nv-tlabs/unirelight`)
- part of [Qwen-Image](../repo/qwenlm--qwen-image.md) (`repo:qwenlm/qwen-image`)
