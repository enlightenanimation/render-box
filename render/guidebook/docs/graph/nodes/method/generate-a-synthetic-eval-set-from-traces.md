# Generate a synthetic eval set from traces

Method · `method:generate-a-synthetic-eval-set-from-traces`

Build question/answer eval items synthetically from logged traces or source text, import them as a dataset, then optimise and score prompts on it.

- Source: https://github.com/comet-ml/opik/blob/a9184e21cbfda8bf3e0e3f9a0bdc1c8c6fa979b6/apps/opik-documentation/documentation/docs/cookbook/gretel_opik_integration_cookbook.ipynb
- First published 2023-05-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/comet-ml/opik)
- Also called: synthetic eval data

## When to use

There is no labelled eval set but there are traces or documents.

## Decide

Generate diverse items, keep them separate from training items.

## Inputs

Traces or source text, generator model.

## Method

Generate Q&A pairs from traces; dedupe; split; import as dataset; run optimiser on train, report on held-out.

## Expected artifact

An eval dataset and an optimised prompt.

## Check

Spot-check generated answers; held-out score.

## Failure clue

Items that restate the trace verbatim; generator and judge sharing blind spots.

## Provenance

comet-ml/opik @a9184e21 sdks/opik_optimizer/notebooks/OpikSyntheticDataOptimizer.ipynb

## Links

- part of [Opik](../repo/comet-ml--opik.md) (`repo:comet-ml/opik`): method:generate-a-synthetic-eval-set-from-traces provenance names 'comet ml opik'
