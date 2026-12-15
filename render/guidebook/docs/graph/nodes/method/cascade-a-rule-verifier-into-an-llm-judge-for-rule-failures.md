# Cascade a rule verifier into an LLM judge for rule failures

Method · `method:cascade-a-rule-verifier-into-an-llm-judge-for-rule-failures`

Score every sample with a cheap deterministic check first and send only the rule-rejected samples to an LLM judge, so the judge rescues form mismatches at a cost proportional to rule failures.

- Source: https://github.com/open-compass/opencompass/blob/1c373835e256ad7e8ae88018ec44de166eb55569/docs/en/evaluation/cascade_evaluator.md
- First published 2023-06-15 (day; repository created on GitHub) · [source](https://api.github.com/repos/open-compass/opencompass)
- Also called: CascadeEvaluator, rule then LLM judge, two-stage grading

## When to use

A rule check (regex, exact match, symbolic equivalence, unit test) is reliable when it passes but misses correct answers in unusual form.

## Decide

Cascade mode (judge only rule failures, score can only rise, cheapest) for routine runs; parallel mode (judge everything, correct if either says so) only when the rule may also be wrong in the other direction.

## Inputs

Predictions, references, a rule evaluator with its post-processor, a judge prompt that can see question, reference and prediction.

## Method

Post-process and score each sample with the rule evaluator and record the rule result. Collect samples the rule marked incorrect, build a subset with question, prediction and reference columns, and run the judge on that subset only. Final correct = rule correct or (rule incorrect and judge correct). Report the rule-only accuracy and the cascade accuracy side by side, and route answer types (numbers and intervals to the math rule, text and choices to the judge) when a dataset mixes them.

## Expected artifact

Per-sample records of rule verdict and judge verdict plus both accuracies.

## Check

The gap between rule-only and cascade accuracy, and a manual read of judge-rescued samples.

## Failure clue

Large rescued share means the extraction rule or answer format instruction is broken; judge rescuing obviously wrong answers means the judge prompt is too lenient.

## Provenance

open-compass/opencompass docs/en/evaluation/cascade_evaluator.md; configs/datasets/aime2024/aime2024_cascade_eval_rawprompt_gen_2f2c96.py

## Links

- part of [OpenCompass](../repo/open-compass--opencompass.md) (`repo:open-compass/opencompass`): method:cascade-a-rule-verifier-into-an-llm-judge-for-rule-failures provenance names 'open compass opencompass'
- uses [Grade a free-form answer against a reference with an A/B LLM judge](grade-a-free-form-answer-against-a-reference-with-an-ab-llm-judge.md) (`method:grade-a-free-form-answer-against-a-reference-with-an-ab-llm-judge`): read in open-compass/opencompass at 1c373835e256: docs/en/evaluation/cascade_evaluator.md names 'grader template'
- uses [math-verify symbolic answer check](../verifier/math-verify-symbolic-answer-equivalence.md) (`verifier:math-verify-symbolic-answer-equivalence`): read in open-compass/opencompass at 1c373835e256: docs/en/evaluation/cascade_evaluator.md names 'mathverifyevaluator'

## Linked from

- [math-verify symbolic answer check](../verifier/math-verify-symbolic-answer-equivalence.md) (`verifier:math-verify-symbolic-answer-equivalence`) verifies this
