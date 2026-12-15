# Train a small model on a constrained planning task with GRPO rule rewards

Method · `method:train-a-small-model-on-a-constrained-planning-task-with-grpo-rule-rewards`

Fine-tune a small language model with GRPO on generated problems, using code rewards for output format, rule compliance and an optimisation score, with reasoning in think tags and the answer in its own tags.

- Source: https://github.com/anakin87/qwen-scheduler-grpo/blob/a7efdb897bd8f942c78aa75d5f172684a29a6add/README.md
- First published 2025-04-15 (day; repository created on GitHub) · [source](https://api.github.com/repos/anakin87/qwen-scheduler-grpo)
- Also called: GRPO, event scheduler model, reinforcement learning with verifiable rewards
- 'grpo' also names, in rank order: `method:fine-tune-a-model-from-one-yaml-config-and-inspect-label-masks`

## When to use

A task has checkable answers (schedules, layouts, timelines) and a small model should learn it without labelled reasoning.

## Decide

Use verifiable rewards only; separate format reward from correctness so the model learns the shape first.

## Inputs

Problem generator, reward functions, base model, TRL or similar trainer.

## Method

Write a system prompt fixing the think and answer tags. Generate problems with constraints. Reward: valid format, no overlaps or rule violations, then the objective (for example total weighted priority). Train with GRPO, sampling several completions per prompt; evaluate on held-out problems against the base model.

## Expected artifact

A fine-tuned model and eval scores.

## Check

Held-out score versus base; reward curves per component.

## Failure clue

Reward hacking by emitting empty valid schedules; format reward dominating.

## Provenance

anakin87/qwen-scheduler-grpo train_grpo.ipynb and prompts.txt

## Links

- part of [qwen-scheduler-grpo](../repo/anakin87--qwen-scheduler-grpo.md) (`repo:anakin87/qwen-scheduler-grpo`): method:train-a-small-model-on-a-constrained-planning-task-with-grpo-rule-rewards provenance names 'anakin87 qwen scheduler grpo'
- uses [Qwen](../model/qwen.md) (`model:qwen`): method:train-a-small-model-on-a-constrained-planning-task-with-grpo-rule-rewards provenance names 'qwen'
