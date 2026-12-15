# Evaluate a hot path for a GPU kernel rewrite with exact gates

Method · `method:evaluate-a-hot-path-for-a-gpu-rewrite-with-exact-gates`

Treat a rewrite as a hypothesis: gate on correctness against an oracle, measure latency, throughput and memory with profilers, deliver independent diffs and raw results, and recommend nothing.

- Source: https://github.com/NVIDIA/skills/blob/27b6f9cdf524edaaabdd6a35a7eba42aecd76421/skills/warp-eval/SKILL.md
- Licence: Apache-2.0
- First published 2026-02-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/NVIDIA/skills)
- Also called: should we port to gpu, warp evaluation
- 'warp evaluation' also names, in rank order: `method:evaluate-a-gpu-port-against-the-strongest-incumbent-baseline`

## When to use

Someone asks whether a slow loop or spatial query should move to a GPU framework.

## Decide

Default objectives are latency, throughput and memory; other benefits count only if named.

## Inputs

the hot path, its contract, workloads

## Method

Confirm the incumbent is correct or stop; write candidate solutions as separate diffs; benchmark on real workloads; take memory from profiler evidence; report facts in an evaluation folder without touching production code.

## Expected artifact

evaluation report, diffs, drivers, raw results

## Check

Correctness gate passes before any speed number is reported.

## Failure clue

Predicting savings from source shape; comparing against a buggy incumbent.

## Provenance

https://github.com/NVIDIA/skills@27b6f9cdf524 skills/warp-eval/SKILL.md

## Links

- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`): method:evaluate-a-hot-path-for-a-gpu-rewrite-with-exact-gates provenance names 'nvidia skills'
- requires [Apache-2.0](../licence/apache-2.0.md) (`licence:apache-2.0`): licence field: Apache-2.0
- uses [NVIDIA Warp](../tool/nvidia-warp.md) (`tool:nvidia-warp`): method:evaluate-a-hot-path-for-a-gpu-rewrite-with-exact-gates provenance names 'warp'
