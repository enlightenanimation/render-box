# Rewrite a request into a model-family image prompt template

Method · `method:rewrite-a-request-into-a-model-family-image-prompt-template`

Keep one plain-text instruction template per target model family (tag lists, dense prose, photographic shot list, edit instruction, transparent asset) and rewrite the user request with one model call.

- Source: https://github.com/scumble-app/scumble/blob/7a4ec6c333fdc77feaa4eafb802e5dbe1e2a6b08/CHANGELOG.md
- First published 2026-09-07 (day; repository created on GitHub) · [source](https://api.github.com/repos/scumble-app/scumble)
- Also called: edit instruction prompt, prompt rewrite, prompt upsampler, sdxl tags
- 'prompt upsampler' also names, in rank order: `method:expand-short-requests-with-the-model-family-enhancer-prompt`, `method:rewrite-short-prompts-with-an-llm-before-generation`

## When to use

The same user request must drive image models with different prompt conventions.

## Decide

Choose the template by model family: tags for tag-trained models, ordered prose for modern text encoders, verb-first short instruction for edit models.

## Inputs

User request, target model family, reference tokens.

## Method

Select the template; one call with that instruction; keep every named subject, colour, material and number exactly; keep reference tokens; respect word ranges and the section order of the template.

## Expected artifact

One rewritten prompt in the model family's format.

## Check

All named entities and numbers present; length within the template range.

## Failure clue

Mood words added to edit instructions; dropped colours; weights or negative prompts in tag mode.

## Provenance

scumble-app/scumble docs/PROMPTS.md, prompts/*.md, recipes/licenses/flux3_klein_upsampler_prompts

## Links

- part of [scumble](../repo/scumble-app--scumble.md) (`repo:scumble-app/scumble`): method:rewrite-a-request-into-a-model-family-image-prompt-template provenance names 'scumble app scumble'
