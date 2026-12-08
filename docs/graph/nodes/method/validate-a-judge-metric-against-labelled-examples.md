# Validate a judge metric against labelled examples

Method · `method:validate-a-judge-metric-against-labelled-examples`

Before using an LLM judge as a gate, run it over a dataset with human labels and measure agreement, so the judge itself is evaluated.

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

- alternative to [Probe a VLM judge with meaning-preserving shifts](probe-a-vlm-judge-with-meaning-preserving-shifts.md) (`method:probe-a-vlm-judge-with-meaning-preserving-shifts`): measures agreement with labels rather than stability under perturbation
- part of [Opik](../repo/comet-ml--opik.md) (`repo:comet-ml/opik`)

## Linked from

- [Build an autorater from trajectory-grounded criteria](build-an-autorater-from-trajectory-grounded-criteria.md) (`method:build-an-autorater-from-trajectory-grounded-criteria`) alternative to this
- [CAD task acceptance predicates calibrated on seeded wrong variants](../verifier/cad-task-acceptance-predicates-calibrated-on-seeded-wrong-variants.md) (`verifier:cad-task-acceptance-predicates-calibrated-on-seeded-wrong-variants`) uses this
