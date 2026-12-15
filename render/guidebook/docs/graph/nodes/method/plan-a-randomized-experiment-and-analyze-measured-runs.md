# Plan a randomized experiment and analyze measured runs

Method · `method:plan-a-randomized-experiment-and-analyze-measured-runs`

Define factors, independent units and randomized allocation for a practical question, collect real measurements on a sheet, then analyze with uncertainty and plan confirmation runs.

- Source: https://github.com/autonomous-ai/openharness/blob/3a347819fc7c4cd2089b728e0cc3d3d3670b15a2/store/agents/lab-bench/AGENTS.md
- First published 2026-08-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/autonomous-ai/openharness)
- Also called: design of experiments, measurement analysis, randomization

## When to use

A practical choice should be decided by measurement.

## Decide

No synthetic responses; independent runs, randomized order.

## Inputs

Question, factors, levels, measurement method.

## Method

Write the plan; generate a randomized collection sheet; import measured CSV; estimate effects with uncertainty and diagnostics; propose a confirmation run.

## Expected artifact

Plan, sheet, report.

## Check

Diagnostics show no run-order drift; confirmation agrees.

## Failure clue

Pseudo-replication counted as independent runs.

## Provenance

github.com/autonomous-ai/openharness store/agents/lab-bench

## Links

- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`): method:plan-a-randomized-experiment-and-analyze-measured-runs provenance names 'autonomous ai openharness'
