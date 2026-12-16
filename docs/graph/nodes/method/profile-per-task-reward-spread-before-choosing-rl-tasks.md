# Profile per-task reward spread before choosing RL tasks

Method · `method:profile-per-task-reward-spread-before-choosing-rl-tasks`

From saved eval rollouts, profile each task's mean and spread of reward across repeats, account for missing or masked rollouts, and pick training tasks with signal rather than quoting a headline pass rate.

- Source: https://github.com/NVIDIA/skills/blob/27b6f9cdf524edaaabdd6a35a7eba42aecd76421/skills/nemo-gym-reward-profiling/SKILL.md
- First published 2026-02-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/NVIDIA/skills)
- Also called: NeMo Gym, RL task selection, reward profiling, rollout repeats

## When to use

Choosing which environment tasks to train on from a (possibly partial) evaluation run.

## Decide

Prefer tasks with variance across repeats; never quote a pass rate from a run that masked or lost rollouts.

## Inputs

Rollout files with repeats, per-repeat metrics, the profile output.

## Method

Run the profiler on the saved rollouts. Check missing counts and masked rollouts before trusting completion lines. Compare tasks with the same mean by spread; treat single-rollout tasks as unknown; add repeats for hard tasks.

## Expected artifact

A task list with reward mean, spread and repeat counts, plus the caveats on missing data.

## Check

Cross-check profile counts with the raw rollout file.

## Failure clue

Completion line says 100% while rollouts were masked; one-rollout tasks ranked as certain.

## Provenance

NVIDIA/skills skills/nemo-gym-reward-profiling/evals/EVAL.md @27b6f9c

## Links

- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`): method:profile-per-task-reward-spread-before-choosing-rl-tasks provenance names 'nvidia skills'
