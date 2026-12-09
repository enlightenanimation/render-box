# A/B trim hard-coded prompt words and audit prompt assumptions

Method · `method:ab-trim-hard-coded-prompt-words-and-audit-prompt-assumptions`

For every fixed word a pipeline adds to a generation prompt, run with and without it on the same inputs and keep it only if it changes results; audit steps that assume what a generation contains.

- Also called: fragile prompt audit, prompt ablation, prompt trim

## When to use

A production prompt builder has accumulated fixed phrases.

## Decide

Remove words that do not move results; never assume user text language or item colour.

## Inputs

Prompt builder, fixed test character, inputs.

## Method

List hard-coded tokens; run paired generations with and without each; compare; audit code paths for assumptions about generated content.

## Expected artifact

Trimmed builder and a results table.

## Check

Paired runs show no regression after trim.

## Failure clue

Removing a token that held chroma-key colour.

## Provenance

github.com/shilo/pixeldoll docs/research/2026-11-07-paperdoll-cycle

## Links

- part of [PixelDoll](../repo/shilo--pixeldoll.md) (`repo:shilo/pixeldoll`)
