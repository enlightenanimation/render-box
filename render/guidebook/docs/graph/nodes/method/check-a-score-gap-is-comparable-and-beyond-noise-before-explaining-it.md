# Check a score gap is comparable and beyond noise before explaining it

Method · `method:check-a-score-gap-is-comparable-and-beyond-noise-before-explaining-it`

Before diagnosing why one run scores differently, confirm both numbers measure the same tasks, settings, code and failure accounting, and that the gap exceeds run-to-run noise; then read the rollouts behind task flips.

- Source: https://github.com/NVIDIA/skills/blob/27b6f9cdf524edaaabdd6a35a7eba42aecd76421/skills/nemo-gym-analyzing-results/SKILL.md
- Licence: Apache-2.0
- First published 2026-02-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/NVIDIA/skills)
- Also called: confidence interval eval, eval noise, is the improvement real

## When to use

Comparing two eval runs, a run and a published number, or before and after a change.

## Decide

Not comparable -> stop and fix the comparison; comparable but within noise -> no claim; beyond noise -> explain via task-level evidence.

## Inputs

two result sets with per-task outcomes and run settings

## Method

Diff tasks, settings and failed-rollout accounting; compute a confidence interval from repeats; list task flips; read failing rollouts and tie each finding to a task.

## Expected artifact

verdict on reality of the gap plus task-level failure notes

## Check

Interval excludes zero and runs are comparable.

## Failure clue

Explaining a gap that came from a different task set or ordinary noise.

## Provenance

https://github.com/NVIDIA/skills@27b6f9cdf524 skills/nemo-gym-analyzing-results/SKILL.md

## Links

- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`): method:check-a-score-gap-is-comparable-and-beyond-noise-before-explaining-it provenance names 'nvidia skills'
- requires [Apache-2.0](../licence/apache-2.0.md) (`licence:apache-2.0`): licence field: Apache-2.0
