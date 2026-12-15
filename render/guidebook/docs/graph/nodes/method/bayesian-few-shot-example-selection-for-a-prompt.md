# Bayesian few-shot example selection for a prompt

Method · `method:bayesian-few-shot-example-selection-for-a-prompt`

Turn a prompt into a template with a few-shot placeholder and an example format, then search which dataset examples and how many to insert with Bayesian optimisation against the metric.

- Source: https://github.com/comet-ml/opik/blob/a9184e21cbfda8bf3e0e3f9a0bdc1c8c6fa979b6/sdks/opik_optimizer/src/opik_optimizer/algorithms/few_shot_bayesian_optimizer/prompts.py
- First published 2023-05-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/comet-ml/opik)
- Also called: example selection, few-shot optimizer

## When to use

A task benefits from demonstrations and the dataset has candidate examples.

## Decide

Choose examples by measured score, not by hand.

## Inputs

Prompt, dataset, metric, trial budget.

## Method

Have a model insert a placeholder and an example template into the prompt; run Bayesian trials choosing example count and indices; score each filled prompt; keep the best.

## Expected artifact

Prompt with a fixed best set of examples.

## Check

Best trial beats zero-shot on held-out data.

## Failure clue

Examples leaking test answers; gains only on training rows.

## Provenance

comet-ml/opik @a9184e21 sdks/opik_optimizer/src/opik_optimizer/algorithms/few_shot_bayesian_optimizer/prompts.py

## Links

- part of [Opik](../repo/comet-ml--opik.md) (`repo:comet-ml/opik`): method:bayesian-few-shot-example-selection-for-a-prompt provenance names 'comet ml opik'
