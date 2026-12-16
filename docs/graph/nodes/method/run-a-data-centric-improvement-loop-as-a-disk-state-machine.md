# Run a data-centric improvement loop as a disk-backed state machine

Method · `method:run-a-data-centric-improvement-loop-as-a-disk-state-machine`

Evaluate a model against a frozen metric contract, find root causes of misses, synthesize or mine data for them, retrain, and repeat, with every parameter's source and the run state on disk.

- Source: https://github.com/NVIDIA/skills/blob/27b6f9cdf524edaaabdd6a35a7eba42aecd76421/skills/tao-run-deft-aoi/SKILL.md
- Licence: Apache-2.0
- First published 2026-02-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/NVIDIA/skills)
- Also called: data centric ai, deft loop, synthetic data loop

## When to use

A vision model misses a business metric and more targeted data is the lever.

## Decide

User-given values win; the approved metric contract decides evaluation, checkpoint choice and completion.

## Inputs

dataset, model, metric contract, GPU budget

## Method

Pre-flight summary showing each parameter's source; initialize immutable run state; baseline evaluate; root-cause the failures with image evidence; generate synthetic samples and mine similar real ones; retrain; re-evaluate; re-read state after any interruption before continuing.

## Expected artifact

per-iteration models, data deltas, metric history

## Check

Metric meets the contract target on frozen test data.

## Failure clue

Defaults silently replacing user values; state re-initialized on resume.

## Provenance

https://github.com/NVIDIA/skills@27b6f9cdf524 skills/tao-run-deft-aoi/SKILL.md

## Links

- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`): method:run-a-data-centric-improvement-loop-as-a-disk-state-machine provenance names 'nvidia skills'
- requires [Apache-2.0](../licence/apache-2.0.md) (`licence:apache-2.0`): licence field: Apache-2.0
