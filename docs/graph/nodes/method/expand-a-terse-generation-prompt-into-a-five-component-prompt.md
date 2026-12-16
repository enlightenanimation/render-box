# Expand a terse generation prompt into a five-component prompt

Method · `method:expand-a-terse-generation-prompt-into-a-five-component-prompt`

Rewrite a short image or video prompt into one self-contained prompt covering subject, action, setting, camera and lighting/style, optionally add domain vocabulary, strip low-signal quality boosters deterministically, and fall back to the original on any failure.

- Source: https://github.com/ffroliva/gflow-cli/blob/4e1821b303ce87f7408ff015fcd91421fb1e6816/docs/PROMPT_EXPANSION.md
- First published 2026-05-09 (day; repository created on GitHub) · [source](https://api.github.com/repos/ffroliva/gflow-cli)
- Also called: creative director, prompt expansion, prompt rewriter, veo prompt formula
- 'prompt expansion' also names, in rank order: `method:refine-short-video-prompts-into-structured-captions`, `model:lightx2v/minimax-h3-prompt-rewriter-qwen3.8-27b-ref2va`
- 'prompt rewriter' also names, in rank order: `method:rewrite-an-image-request-in-ordered-committed-steps`

## When to use

A user or agent gives a terse prompt for an image or video model.

## Decide

Expand with the five components; never let expansion failure block generation.

## Inputs

Terse prompt, optional domain preset, an OpenAI-compatible text endpoint.

## Method

Send the prompt with the formula instruction and domain vocabulary; post-process to remove booster words; preview the expansion before spending credits; on error return the original.

## Expected artifact

One vivid prompt string.

## Check

Preview diff shows all five components present and no booster keywords.

## Failure clue

Expanded prompt adds objects the user did not ask for, or a provider error drops the job.

## Provenance

https://github.com/ffroliva/gflow-cli docs/PROMPT_EXPANSION.md

## Links

- part of [gflow-cli](../repo/ffroliva--gflow-cli.md) (`repo:ffroliva/gflow-cli`): method:expand-a-terse-generation-prompt-into-a-five-component-prompt provenance names 'ffroliva gflow cli'
