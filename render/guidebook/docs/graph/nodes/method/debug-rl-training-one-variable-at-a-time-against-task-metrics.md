# Debug RL training one variable at a time against task metrics

Method · `method:debug-rl-training-one-variable-at-a-time-against-task-metrics`

Record the exact run, classify the failing layer, reproduce at the smallest level, change one variable per run, and judge by task metrics and rollouts rather than reward.

- Source: https://github.com/isaac-sim/IsaacLab/blob/be13d848242455cd209316a9018a2d5e485bced7/skills/user/debug-rl-training/SKILL.md
- First published 2022-11-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/isaac-sim/IsaacLab)
- Also called: checkpoint mismatch, reward hacking, rl debugging
- 'reward hacking' also names, in rank order: `method:clean-agent-trajectories-with-a-verifier-before-training`

## When to use

Reward curves look wrong, a trained policy fails, or a checkpoint will not load.

## Decide

Classify the failure as environment, reward, reset, physics, runner or checkpoint before changing anything.

## Inputs

Task id, config, seed, backend, launch command, logs.

## Method

Confirm action/observation/reward/termination contracts; reproduce via import, reset/step, one iteration or playback; map each reward term to a task phase; compare saved and current dimensions for checkpoint issues; collect state traces for contact tasks; select checkpoints by task metrics.

## Expected artifact

A diagnosis and a next run that changes one variable.

## Check

Deterministic rollout or state trace confirms the behaviour change.

## Failure clue

Multi-variable runs read as conclusions; reward increases taken as proof.

## Provenance

isaac-sim/IsaacLab skills/user/debug-rl-training/SKILL.md

## Links

- part of [Isaac Lab](../repo/isaac-sim--isaaclab.md) (`repo:isaac-sim/isaaclab`): method:debug-rl-training-one-variable-at-a-time-against-task-metrics provenance names 'isaac sim isaaclab'
