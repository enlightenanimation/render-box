# Evaluate a GPU port against the strongest incumbent baseline

Method · `method:evaluate-a-gpu-port-against-the-strongest-incumbent-baseline`

Before recommending a GPU kernel rewrite, pass explicit gates (portability, host boundary, incumbent maturity, runtime obligations), get authorization, then measure the best existing in-project path, a prototype and an end-to-end benchmark; report evidence, not a verdict.

- Source: https://github.com/NVIDIA/skills/blob/27b6f9cdf524edaaabdd6a35a7eba42aecd76421/skills/warp-eval/SKILL.md
- First published 2026-02-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/NVIDIA/skills)
- Also called: GPU port benchmark, Warp evaluation, neutral adoption report
- 'warp evaluation' also names, in rank order: `method:evaluate-a-hot-path-for-a-gpu-rewrite-with-exact-gates`

## When to use

A hot loop (spatial queries, per-point mesh search) might run faster on the GPU.

## Decide

Predict no speedup from the prompt; abort at the first failed gate; otherwise benchmark end to end.

## Inputs

The narrow stage, its current baseline, deployment constraints.

## Method

Name the option being evaluated and that the result is evidence only. Check gates: required portability, an unwidenable host boundary, an already vendor-lowered dense op, a mature incumbent, forbidden runtime obligations. Ask before profiling, installing or using a GPU. Then measure the strongest in-project baseline, a prototype, and the whole stage end to end.

## Expected artifact

A report with gate outcomes and measured baseline versus prototype timings and memory.

## Check

Speed claims come only from measured runs on the same inputs.

## Failure clue

A speedup stated before any benchmark; comparison against a weak baseline.

## Provenance

NVIDIA/skills skills/warp-eval/evals @27b6f9c

## Links

- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`): method:evaluate-a-gpu-port-against-the-strongest-incumbent-baseline provenance names 'nvidia skills'
- uses [NVIDIA Warp](../tool/nvidia-warp.md) (`tool:nvidia-warp`): method:evaluate-a-gpu-port-against-the-strongest-incumbent-baseline provenance names 'warp'
