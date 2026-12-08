# Rewrite edit prompts into the model's training caption style

Method · `method:rewrite-edit-prompts-into-the-training-caption-style`

Before an image or video edit, have a language model rewrite the user's short instruction into the dense, structured, visually grounded captions the edit model was trained on.

- Source: https://github.com/nv-tlabs/ChronoEdit/blob/37b0da51d8a42928b23e84cc998bba200c246e57/docs/PROMPT_GUIDANCE.md
- Also called: caption distribution, chronoedit prompts, prompt enhancer

## When to use

An edit model trained on rich captions responds poorly to terse prompts.

## Decide

Match the training caption form; keep the requested change explicit.

## Inputs

Input image, short instruction, rewriter model.

## Method

Describe the input image; restate the edit as a detailed caption of the result; run the edit; compare.

## Expected artifact

Rewritten prompt and edit result.

## Check

Rewritten prompts give more faithful edits on a sample set.

## Failure clue

Rewriter adds changes the user did not ask for.

## Provenance

https://github.com/nv-tlabs/ChronoEdit/blob/37b0da51d8a42928b23e84cc998bba200c246e57/docs/PROMPT_GUIDANCE.md; https://github.com/nv-tlabs/ChronoEdit/blob/37b0da51d8a42928b23e84cc998bba200c246e57/scripts/prompt_enhancer.py

## Links

- part of [ChronoEdit](../repo/nv-tlabs--chronoedit.md) (`repo:nv-tlabs/chronoedit`)
