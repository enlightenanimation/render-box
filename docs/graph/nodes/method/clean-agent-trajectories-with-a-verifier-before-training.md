# Clean agent trajectories with a verifier before training

Method · `method:clean-agent-trajectories-with-a-verifier-before-training`

Before saved agent steps become training data, a verifier model checks each trajectory and fine-grained rejection sampling drops steps that game the reward.

- Status: proposed
- Also called: rejection sampling, reward hacking, trajectory filtering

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

post:2043344463976870209 (Zhihu article on Anthropic reward-hacking mitigation)

## Linked from

- [Fine-tune a model from one YAML config and inspect its label masks](fine-tune-a-model-from-one-yaml-config-and-inspect-label-masks.md) (`method:fine-tune-a-model-from-one-yaml-config-and-inspect-label-masks`) uses this
- [Run a data-centric improvement loop as a disk-backed state machine](run-a-data-centric-improvement-loop-as-a-disk-state-machine.md) (`method:run-a-data-centric-improvement-loop-as-a-disk-state-machine`) alternative to this
