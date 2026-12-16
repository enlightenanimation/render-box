# Expand short requests with the model family's own enhancer prompt

Method · `method:expand-short-requests-with-the-model-family-enhancer-prompt`

Before generation, rewrite a user's short request with the system prompt the model's makers pair with it, frozen verbatim, so the caption matches the model's training style.

- Source: https://github.com/invoke-ai/invokeai/blob/254193564d7f51809c57b3a46e512a1a39f08d07/invokeai/backend/flux3/prompt_upsampler.py
- First published 2022-08-17 (day; repository created on GitHub) · [source](https://api.github.com/repos/invoke-ai/InvokeAI)
- Also called: capstyle, expand prompt, prompt enhancer, prompt upsampler
- 'prompt enhancer' also names, in rank order: `method:rewrite-an-image-request-in-ordered-committed-steps`, `method:rewrite-short-prompts-with-an-llm-before-generation`, `method:rewrite-edit-prompts-into-the-training-caption-style`
- 'prompt upsampler' also names, in rank order: `method:rewrite-short-prompts-with-an-llm-before-generation`, `method:rewrite-a-request-into-a-model-family-image-prompt-template`

## When to use

A text-to-image or text-to-video model was trained on long captions but users type short requests.

## Decide

Use the vendor's enhancer prompt and enhancer model for that family (for example LTX-2.5 with a small Gemma, FLUX.3 with its VLM upsampler); copy the text and freeze it so a library upgrade cannot change it.

## Inputs

Short request; optional reference images or layout boxes; the family's system prompt and token cap.

## Method

Run one greedy generation with the frozen system prompt and a bounded token budget, keep every element the user stated, output only the caption.

## Expected artifact

One caption in the style the generator expects.

## Check

Every element of the request appears in the caption; length within the measured range; no headings or markup.

## Failure clue

Enhancer adds facts that contradict the request; caption style differs from training captions.

## Provenance

invoke-ai/invokeai migrations seeding LTX-2.5, FLUX.3 and MOSS-Image system prompts; backend/flux3/prompt_upsampler.py

## Links

- part of [invokeai](../repo/invoke-ai--invokeai.md) (`repo:invoke-ai/invokeai`): method:expand-short-requests-with-the-model-family-enhancer-prompt provenance names 'invoke ai invokeai'
- uses [MOSS Image](../model/moss-image.md) (`model:moss-image`): method:expand-short-requests-with-the-model-family-enhancer-prompt provenance names 'moss image'
