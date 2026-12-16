# Microbenchmark a GPU kernel correctness-first with isolated timing

Method · `method:microbenchmark-a-gpu-kernel-correctness-first-with-isolated-timing`

Check a kernel's output against a reference with explicit tolerances before timing it, time only the op with device-side timers, inspect generated code, and sanity-check results against speed-of-light bounds.

- Source: https://github.com/vllm-project/vllm/blob/04e567badea97c485316d8a1bfd97fea0138419c/.agents/skills/kernel-microbenchmark/SKILL.md
- First published 2023-02-09 (day; repository created on GitHub) · [source](https://api.github.com/repos/vllm-project/vllm)
- Also called: cupti timing, kernel speedup check, triton kernel benchmark

## When to use

Measuring or comparing one GPU kernel, validating a claimed speedup, or explaining a noisy benchmark.

## Decide

Correctness before speed; isolated repro when the harness is noisy; a result faster than the hardware bound is a bug.

## Inputs

the kernel, a reference implementation, representative shapes and dtypes

## Method

Build an isolated benchmark. Compare outputs to the reference with stated tolerances. Exclude allocation, compilation and data generation from timing; warm up; time with device timers (CUPTI) over many runs. Inspect generated code (Triton IR or SASS) when results surprise. Compute bytes and FLOPs to check the speed-of-light bound; test representative shapes, not one.

## Expected artifact

a timing table per shape with correctness status and bound ratio

## Check

outputs within tolerance; timings stable across repeats; achieved bandwidth or FLOPs below the hardware limit

## Failure clue

a speedup that vanishes on other shapes; timings including compile time; above-peak bandwidth

## Provenance

vllm-project/vllm@04e567bade .agents/skills/kernel-microbenchmark/SKILL.md; vllm-project/vllm@04e567bade .agents/skills/triton-kernel-writing/SKILL.md; vllm-project/vllm@04e567bade .agents/skills/kernel-microbenchmark/benchmarks/

## Links

- part of [vLLM](../repo/vllm-project--vllm.md) (`repo:vllm-project/vllm`): method:microbenchmark-a-gpu-kernel-correctness-first-with-isolated-timing provenance names 'vllm project vllm'
