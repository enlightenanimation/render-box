# Validate a judge metric against labelled examples

Method · `method:validate-a-judge-metric-against-labelled-examples`

Before using an LLM judge as a gate, run it over a dataset with human labels and measure agreement, so the judge itself is evaluated.

- Source: https://github.com/comet-ml/opik/blob/a9184e21cbfda8bf3e0e3f9a0bdc1c8c6fa979b6/apps/opik-documentation/documentation/docs/cookbook/evaluate_hallucination_metric.ipynb
- First published 2023-05-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/comet-ml/opik)
- Also called: judge the judge, metric validation

## When to use

A new judge metric (hallucination, moderation, quality) is about to gate outputs.

## Decide

Trust the judge only at the agreement level measured.

## Inputs

Labelled dataset, judge, threshold.

## Method

Load labelled items; run the judge as an experiment; compare judge verdicts to labels; report precision/recall or accuracy.

## Expected artifact

Agreement table for the judge.

## Check

Agreement above the chosen bar on a held-out labelled set.

## Failure clue

High agreement only on easy items; label leakage into the judge prompt.

## Provenance

comet-ml/opik @a9184e21 apps/opik-documentation/documentation/docs/cookbook/evaluate_hallucination_metric.ipynb, evaluate_moderation_metric.ipynb

## Links

- part of [Opik](../repo/comet-ml--opik.md) (`repo:comet-ml/opik`): method:validate-a-judge-metric-against-labelled-examples summary names 'llm judge'
