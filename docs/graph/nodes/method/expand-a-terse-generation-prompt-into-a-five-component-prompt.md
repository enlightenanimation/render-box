# Expand a terse generation prompt into a five-component prompt

Method · `method:expand-a-terse-generation-prompt-into-a-five-component-prompt`

Rewrite a short image or video prompt into one self-contained prompt covering subject, action, setting, camera and lighting/style, optionally add domain vocabulary, strip low-signal quality boosters deterministically, and fall back to the original on any failure.

- Also called: creative director, prompt expansion, prompt rewriter, veo prompt formula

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

- part of [gflow-cli](../repo/ffroliva--gflow-cli.md) (`repo:ffroliva/gflow-cli`)
