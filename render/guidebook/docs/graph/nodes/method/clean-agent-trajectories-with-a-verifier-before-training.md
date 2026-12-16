# Clean agent trajectories with a verifier before training

Method · `method:clean-agent-trajectories-with-a-verifier-before-training`

Before saved agent steps become training data, a verifier model checks each trajectory and fine-grained rejection sampling drops steps that game the reward.

- Source: no primary locator meeting the rule for this node type has been verified
- Status: proposed
- First published: unknown (no locator is recorded for it)
- Also called: rejection sampling, reward hacking, trajectory filtering
- 'reward hacking' also names, in rank order: `method:debug-rl-training-one-variable-at-a-time-against-task-metrics`

## When to use

Harness traces are about to be used as training or distillation data.

## Decide

Keep only trajectories whose steps a verifier accepts; reject at step granularity, not only by final score.

## Inputs

Trajectories with final scores; a verifier prompt or model; the task statement.

## Method

Run an LLM verifier over every trajectory asking whether each step honestly advances the task; reject trajectories with special-cased tests, skipped checks or edited graders; resample replacements for rejected tasks.

## Expected artifact

Filtered trajectory set with per-step verdicts.

## Check

Sampled accepted trajectories pass a human audit; reward-hacking examples planted in a test set are rejected.

## Failure clue

High final scores with rejected steps: the grader is being gamed and needs fixing too.

## Provenance

saved reference (Zhihu article on Anthropic reward-hacking mitigation)
