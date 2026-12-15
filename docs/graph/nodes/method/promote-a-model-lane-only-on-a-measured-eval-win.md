# Promote a model lane only on a measured eval win

Method · `method:promote-a-model-lane-only-on-a-measured-eval-win`

Add a new model or provider behind a flag, run it on a committed task set beside the incumbent, and route traffic to it only for tasks where it measurably wins within latency limits.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/prompts/archive/874-grok-startups-04-imagine-reference-image-lane.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: eval-gated rollout, model routing by eval

## When to use

A new model claims to be better for one step of a pipeline.

## Decide

Decide per task by evidence, including latency; ship opt-in when quality wins but latency fails.

## Inputs

Fixed eval set per task, graders or judge, incumbent baseline.

## Method

Freeze the task set; run baseline and candidate; score with graders and a judge; check latency percentiles; set a per-task route flag to the winner; commit the report beside the data.

## Expected artifact

Eval report and per-task routing flags.

## Check

Rerun the eval after a change and confirm the same winner.

## Failure clue

A model swapped in on reputation regresses a task nobody measured.

## Provenance

repo:nirholas/three.ws prompts/archive/874-grok-startups-04-imagine-reference-image-lane.md; 852; 854; 879

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:promote-a-model-lane-only-on-a-measured-eval-win provenance names 'nirholas three ws'
