# Repeat sampling with n and k for stable scores

Method · `method:repeat-sampling-with-n-and-k-for-stable-scores`

Declare how many independent predictions each sample gets (n) and which pass@k levels to report (k), make inference actually produce n outputs, and use an evaluator that understands both.

- Also called: G-Pass, multi-run average, pass@k, repeated evaluation

## When to use

Scores move between runs (sampling temperature, small datasets) or a pass@k metric is wanted.

## Decide

Set n and k in the dataset config; make the model return n sequences or repeat each sample n times; never assume n alone triggers resampling.

## Inputs

Dataset config, model generation settings, an n/k-aware evaluator.

## Method

Add n (repeats) and k (pass@k levels) to the dataset entry. Produce n predictions per sample through num_return_sequences or a dataset-level repeat. Score each run, average across runs (label the metric as an n-run average), and compute cross-run metrics such as pass@k and consistency grouped by sample.

## Expected artifact

Per-run scores, their mean and spread, and pass@k.

## Check

Check the prediction file holds n entries per sample before trusting the metric.

## Failure clue

Metric labelled multi-run but each sample has one prediction; an accuracy evaluator silently averages when pass@k was intended.

## Provenance

open-compass/opencompass docs/en/evaluation/repeated_evaluation.md

## Links

- part of [OpenCompass](../repo/open-compass--opencompass.md) (`repo:open-compass/opencompass`)
- uses [Execute generated code against hidden tests](../verifier/execute-generated-code-against-hidden-tests.md) (`verifier:execute-generated-code-against-hidden-tests`)
