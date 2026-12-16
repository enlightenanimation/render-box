# Gate performance with fresh-process samples and reviewed budgets

Method · `method:gate-performance-with-fresh-process-samples-and-reviewed-budgets`

Benchmark each user path in fresh child processes on synthetic fixed inputs, record every sample with CPU time and peak memory, compare medians to reviewed budget constants, and rerun a failed phase once end to end.

- Source: https://github.com/deepseek-ai/deepseek-harness/blob/da0d9842537f4ce472691d53ad9467eaa5a0b0a8/benchmarks/AGENTS.md
- First published 2026-08-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/deepseek-ai/deepseek-harness)
- Also called: benchmark gate, perf regression ci, performance budget

## When to use

A harness, renderer or agent loop needs a CI gate against speed or memory regressions on shared runners.

## Decide

One directory per measured user path; budgets are committed constants with explicit headroom, never environment overrides.

## Inputs

Production entry points, synthetic workloads built from reviewed constants, a reference-machine profile.

## Method

Build workers first; run each sample in a new child with a private temp root; bound and await every child and clean up on failure. Record wall time with CPU time over the same interval, and peak RSS. Report raw samples, machine and runtime versions, and which statistic a budget uses. Apply CI time scale only to time, not memory or ratios. On failure rerun the whole phase once.

## Expected artifact

A report page of samples and verdicts per endpoint.

## Check

Median (or stated statistic) under the reviewed budget in both attempts; a real regression fails twice.

## Failure clue

Flaky verdicts: samples shared a process or overlapped a build; budgets passing everywhere: environment variable overrode them or the case measured a copied algorithm instead of the product path.

## Provenance

https://github.com/deepseek-ai/deepseek-harness/blob/da0d9842537f4ce472691d53ad9467eaa5a0b0a8/benchmarks/AGENTS.md https://github.com/deepseek-ai/deepseek-harness/blob/da0d9842537f4ce472691d53ad9467eaa5a0b0a8/benchmarks/agent-continuation/README.md

## Links

- part of [DeepSeek Harness](../repo/deepseek-ai--deepseek-harness.md) (`repo:deepseek-ai/deepseek-harness`): method:gate-performance-with-fresh-process-samples-and-reviewed-budgets provenance names 'deepseek ai deepseek harness'
