# Schedule prompt edits across diffusion steps

Method · `method:schedule-prompt-edits-across-diffusion-steps`

Change parts of a diffusion prompt at chosen fractions of the sampling steps with bracket syntax, so early steps set layout and later steps set detail.

- Source: https://github.com/philz1337x/clarity-upscaler/blob/cfbdb842c6c839c8e97741722b8cf9a4b7662d98/modules/prompt_parser.py
- First published 2024-03-15 (day; repository created on GitHub) · [source](https://api.github.com/repos/philz1337x/clarity-upscaler)
- Also called: prompt editing, prompt scheduling a1111

## When to use

Composition is right with one wording and texture with another.

## Decide

Switch wording at a step fraction rather than averaging prompts.

## Inputs

Prompt with [from:to:when] segments, step count.

## Method

Parse the bracket grammar; convert each fraction to a step; build a schedule of full prompt strings per step range; encode each and switch conditioning at the boundaries.

## Expected artifact

Per-step prompt schedule.

## Check

Print the expanded schedule and confirm boundaries; compare images with and without the edit.

## Failure clue

Edit has no effect because the fraction lands after the structure is fixed.

## Provenance

repo:philz1337x/clarity-upscaler modules/prompt_parser.py

## Links

- part of [Clarity Upscaler](../repo/philz1337x--clarity-upscaler.md) (`repo:philz1337x/clarity-upscaler`): method:schedule-prompt-edits-across-diffusion-steps provenance names 'philz1337x clarity upscaler'
