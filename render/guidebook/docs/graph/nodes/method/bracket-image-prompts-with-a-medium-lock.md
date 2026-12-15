# Bracket image prompts with a leading medium clause and a closing lock

Method · `method:bracket-image-prompts-with-a-medium-lock`

Open the prompt with the art medium, forbid the drifts it tends toward, and end with a one-line restatement that it must stay in that medium; with reference images, list them in weighted order.

- Source: https://github.com/eren23/openflipbook/blob/862a75b51ade76aa66c3c2e89700bd5534ff5173/docs/research/08-camera-prompting.md
- First published 2026-04-23 (day; repository created on GitHub) · [source](https://api.github.com/repos/eren23/openflipbook)
- Also called: medium clause, prompt bracketing, style lock

## When to use

Generated or edited images drift into photoreal or 3D looks when the subject invites it.

## Decide

State the medium first and last as must and must-not clauses rather than only in the middle.

## Inputs

Medium description, subject text, optional ordered reference images.

## Method

1. Begin with the medium clause. 2. Describe the subject. 3. Add explicit prohibitions. 4. End with the lock line. 5. For edits, order references by role so the first carries most weight.

## Expected artifact

An image that keeps the medium across fresh generation and edits.

## Check

A style judge on a batch scores medium adherence above the unbracketed baseline.

## Failure clue

Lock works on fresh images but not edits: the reference preamble order is wrong.

## Provenance

eren23/openflipbook docs/research/02-prompting.md

## Links

- part of [openflipbook](../repo/eren23--openflipbook.md) (`repo:eren23/openflipbook`): method:bracket-image-prompts-with-a-medium-lock provenance names 'eren23 openflipbook'
- uses [image.edit](../op/image.edit.md) (`op:image.edit`): read in eren23/openflipbook at 862a75b51ade: docs/research/01-model-bakeoff.md names 'image edit'
