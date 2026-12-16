# Filter RL rollout groups by score before the policy update

Method · `method:filter-rl-rollout-groups-by-score-before-the-policy-update`

In multi-turn agent RL, keep only a subset of rollout groups (top-p by softmax mass, top-k fraction, absolute k, or min-p of the best) and rescale the loss so aggressive filtering stays stable.

- Source: https://github.com/zihanwang314/ragen/blob/9d021fc782a4a9e8e047f13c1cd706b32f16d8f2/docs/guide_filtering_and_loss_scaling.md
- First published 2025-01-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/mll-lab-nu/RAGEN)
- Also called: StarPO, agent RL, rollout filtering

## When to use

Agent RL training on environments (puzzles, web, code) is unstable or wastes updates on uninformative groups.

## Decide

Pick the filter strategy and value per run; always keep at least one group; adjust loss scaling for the kept fraction.

## Inputs

Rollout groups with scores, filter strategy and value, GRPO/PPO trainer.

## Method

Score each group; convert to probabilities or rank; select groups by the strategy; drop the rest; scale the loss for the kept fraction; log kept ratio; test the filter with unit tests on known score sets.

## Expected artifact

A filtered training batch and a stable reward curve.

## Check

Unit tests on synthetic scores return the expected groups; kept ratio logged per step.

## Failure clue

Collapse when filtering keeps too few groups, loss magnitude jumps when the kept ratio changes.

## Provenance

repo:zihanwang314/ragen docs/guide_filtering_and_loss_scaling.md, tests/test_rollout_filter.py

## Links

- part of [RAGEN](../repo/zihanwang314--ragen.md) (`repo:zihanwang314/ragen`): method:filter-rl-rollout-groups-by-score-before-the-policy-update provenance names 'zihanwang314 ragen'
