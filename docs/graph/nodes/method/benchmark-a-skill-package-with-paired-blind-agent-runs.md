# Benchmark a skill package with paired blind agent runs

Method · `method:benchmark-a-skill-package-with-paired-blind-agent-runs`

Test a skill package by giving fresh agents one fixed task and one masked package each, under fixed budgets and a command recorder, then have a reviewer who did not generate check hashes, run the automatic evaluator and score images blind.

- Source: https://github.com/chenamel/deterministic-pixel-art/blob/7c63ebca06b279531918d04fa8c5e64609d163a6/benchmarks/PROTOCOL.md
- First published 2026-10-20 (day; repository created on GitHub) · [source](https://api.github.com/repos/Chenamel/deterministic-pixel-art)
- Also called: independent acceptance review, paired agent benchmark, skill package audit

## When to use

Comparing two versions of an agent skill that produces visual assets.

## Decide

Budgets (candidates, fix rounds, minutes, tool calls) are fixed before the run and never changed to suit results; unknown model versions or token counts stay unknown.

## Inputs

Task inputs with checksums, masked package zips, runner, fixed task table.

## Method

One task and one package per fresh session; verify checksums; record environment and every command; reviewer verifies hashes, runs the evaluator, then judges direction, state, silhouette and off-target pixel changes as improved/same/worse/unknown.

## Expected artifact

Run records, automatic result JSON and a visual review record.

## Check

Paired runs complete under budget; reviewer independence recorded.

## Failure clue

Agents reading other packages or old reports; reviewers regenerating images instead of judging the submitted ones.

## Provenance

chenamel/deterministic-pixel-art benchmarks/PROTOCOL.md and benchmarks/prompts

## Links

- alternative to [Skill with/without lift measurement](../verifier/skill-with-without-lift.md) (`verifier:skill-with-without-lift`): compares package versions on fixed creative/edit tasks with an independent visual reviewer
- part of [deterministic-pixel-art](../repo/chenamel--deterministic-pixel-art.md) (`repo:chenamel/deterministic-pixel-art`): method:benchmark-a-skill-package-with-paired-blind-agent-runs provenance names 'chenamel deterministic pixel art'

## Linked from

- [Blind five-dimension rubric for agent-built models](../verifier/blind-five-dimension-rubric-for-agent-built-models.md) (`verifier:blind-five-dimension-rubric-for-agent-built-models`) alternative to this
