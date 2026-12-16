# Run an autonomous experiment loop against a frozen benchmark script

Method · `method:run-an-autonomous-experiment-loop-against-a-frozen-benchmark-script`

Let an agent optimise code unattended: commit one benchmark entrypoint that prints named metrics, keep it fixed within a segment, run experiments, and keep or discard each change by the metric against a recorded baseline.

- Source: https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/coding-agent/src/autoresearch/prompt.md
- First published 2025-12-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/can1357/oh-my-pi)
- Also called: experiment loop, hill climbing
- 'hill climbing' also names, in rank order: `method:hill-climb-kernels-behind-a-parity-gate`

## When to use

A measurable target (speed, size, score) can be improved by many small code experiments.

## Decide

Freeze the benchmark per segment; start a new segment (new baseline) only deliberately; decide keep/discard by the printed metric only.

## Inputs

A goal, a benchmark script printing METRIC name=value lines, a baseline commit.

## Method

Phase 1 writes and commits the benchmark script. The loop then: propose one change, run the benchmark, parse metric lines, compare with baseline and best, keep and commit on a win, revert otherwise, note the result. Never edit the benchmark mid-segment; reopen a segment to change it.

## Expected artifact

A log of experiments with metrics and a branch holding only winning changes.

## Check

Re-run the benchmark on the final commit and on the baseline to confirm the win.

## Failure clue

Benchmark edited mid-run so results are incomparable; noise mistaken for wins.

## Provenance

https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/coding-agent/src/autoresearch/prompt.md

## Links

- part of [oh-my-pi](../repo/can1357--oh-my-pi.md) (`repo:can1357/oh-my-pi`): method:run-an-autonomous-experiment-loop-against-a-frozen-benchmark-script provenance names 'can1357 oh my pi'
