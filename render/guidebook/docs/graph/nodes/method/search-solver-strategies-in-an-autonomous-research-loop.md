# Search solver strategies for one problem family in an autonomous research loop

Method · `method:search-solver-strategies-in-an-autonomous-research-loop`

Given development instances, per-instance time limits, a total budget and fixed hardware, iterate reformulations, settings and custom heuristics, keeping a log and the best strategy by measured gap.

- Source: https://github.com/NVIDIA/skills/blob/27b6f9cdf524edaaabdd6a35a7eba42aecd76421/skills/cuopt-mip-algorithm-discovery/SKILL.md
- Licence: Apache-2.0
- First published 2026-02-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/NVIDIA/skills)
- Also called: algorithm discovery loop

## When to use

Many optimization instances share one model with different data and solution quality matters.

## Decide

Change one idea per experiment; compare only under the same time limit and hardware.

## Inputs

instance set, time limit, total budget, GPU and CPU allocation, primary metric

## Method

Baseline every instance; propose a hypothesis; implement; run on all dev instances; record metric and gap; keep or discard; repeat until budget ends; validate the winner on held instances.

## Expected artifact

best strategy code plus experiment log

## Check

Winner beats baseline on held-out instances.

## Failure clue

Overfitting to one instance; comparing runs with different hardware or time limits.

## Provenance

https://github.com/NVIDIA/skills@27b6f9cdf524 skills/cuopt-mip-algorithm-discovery/SKILL.md

## Links

- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`): method:search-solver-strategies-in-an-autonomous-research-loop provenance names 'nvidia skills'
- requires [Apache-2.0](../licence/apache-2.0.md) (`licence:apache-2.0`): licence field: Apache-2.0
