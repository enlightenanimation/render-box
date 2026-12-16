# Trace a Pareto frontier with repeated single-objective solves

Method · `method:trace-a-pareto-frontier-with-repeated-single-objective-solves`

When objectives conflict with no agreed weighting, sweep weights or bound one objective while optimizing the other, collect the non-dominated points and show the trade-off curve.

- Source: https://github.com/NVIDIA/skills/blob/27b6f9cdf524edaaabdd6a35a7eba42aecd76421/skills/cuopt-multi-objective-exploration/SKILL.md
- Licence: Apache-2.0
- First published 2026-02-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/NVIDIA/skills)
- Also called: multi objective, pareto, trade-off curve

## When to use

Two or more objectives pull against each other (cost vs quality, speed vs fidelity).

## Decide

Weighted sum for convex fronts; epsilon-constraint to reach non-convex parts.

## Inputs

model, objectives, ranges

## Method

Solve each objective alone for anchors; sweep weights or epsilon bounds between anchors; drop dominated points; densify where the curve bends; present options with their trade-off.

## Expected artifact

frontier table and plot

## Check

No reported point dominated by another; anchors included.

## Failure clue

Gaps in the front from weighted sums on a non-convex problem.

## Provenance

https://github.com/NVIDIA/skills@27b6f9cdf524 skills/cuopt-multi-objective-exploration/SKILL.md

## Links

- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`): method:trace-a-pareto-frontier-with-repeated-single-objective-solves provenance names 'nvidia skills'
- requires [Apache-2.0](../licence/apache-2.0.md) (`licence:apache-2.0`): licence field: Apache-2.0
