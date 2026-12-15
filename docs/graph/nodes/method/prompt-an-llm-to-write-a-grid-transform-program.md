# Prompt a model to write a grid transform program

Method · `method:prompt-an-llm-to-write-a-grid-transform-program`

Give training input/output grids with shapes and ask for one Python transform(grid) function; run it on training pairs and score exact match and overlap before trusting it on test inputs.

- Source: https://github.com/comet-ml/opik/blob/a9184e21cbfda8bf3e0e3f9a0bdc1c8c6fa979b6/sdks/opik_optimizer/scripts/arc_agi/prompts/system_prompt.md
- First published 2023-05-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/comet-ml/opik)
- Also called: ARC-AGI program synthesis, transform function prompt
- 'arc agi program synthesis' also names, in rank order: `method:solve-grid-tasks-by-writing-transform-code-with-per-example-feedback`

## When to use

A visual rule must be learned from a few input/output pairs.

## Decide

Ask for an executable program rather than a predicted output grid.

## Inputs

Training pairs, grid shapes, test inputs.

## Method

System prompt: identify objects and relations, hypothesise a rule consistent with all examples, write code; user prompt lists examples and shapes and demands one code block; execute on training inputs; feed mismatches back.

## Expected artifact

A transform function and its outputs on test inputs.

## Check

All training pairs reproduce exactly; label IoU and mismatch counts on failures.

## Failure clue

Rule fits one example only; shape errors; palette swaps.

## Provenance

comet-ml/opik @a9184e21 sdks/opik_optimizer/scripts/arc_agi/prompts/system_prompt.md, user_prompt.md

## Links

- part of [Opik](../repo/comet-ml--opik.md) (`repo:comet-ml/opik`): method:prompt-an-llm-to-write-a-grid-transform-program provenance names 'comet ml opik'
- uses [python](../tool/python.md) (`tool:python`): method:prompt-an-llm-to-write-a-grid-transform-program summary names 'python'

## Linked from

- [ARC grid exact match and label IoU](../verifier/arc-grid-exact-match-and-label-iou.md) (`verifier:arc-grid-exact-match-and-label-iou`) verifies this
