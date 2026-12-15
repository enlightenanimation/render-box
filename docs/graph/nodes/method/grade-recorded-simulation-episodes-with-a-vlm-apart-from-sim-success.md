# Grade recorded simulation episodes with a VLM, kept apart from simulator success

Method · `method:grade-recorded-simulation-episodes-with-a-vlm-apart-from-sim-success`

Sample camera frames from each recorded episode, ask a vision model against a written success criterion, store its verdict as a separate label, and compare counts with the simulator's own success.

- Source: https://github.com/NVIDIA/skills/blob/27b6f9cdf524edaaabdd6a35a7eba42aecd76421/skills/i4h-workflow-dataset-annotate/SKILL.md
- Licence: Apache-2.0
- First published 2026-02-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/NVIDIA/skills)
- Also called: demo filtering, vlm episode grading

## When to use

Filtering or labelling demonstrations or rollouts for training.

## Decide

VLM labels never overwrite simulator success; disagreement is a finding.

## Inputs

episode recordings, camera names, criterion text, vision endpoint

## Method

Test frame sampling and the endpoint on one episode; grade every episode; optionally filter; tabulate VLM verdicts against simulator success and replay disagreements.

## Expected artifact

per-episode VLM labels and filtered set

## Check

Verdict counts reconcile with simulator success; disagreements reviewed by replay.

## Failure clue

Labels from a broken camera stream; criterion too vague to judge.

## Provenance

https://github.com/NVIDIA/skills@27b6f9cdf524 skills/i4h-workflow-dataset-annotate/SKILL.md

## Links

- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`): method:grade-recorded-simulation-episodes-with-a-vlm-apart-from-sim-success provenance names 'nvidia skills'
- requires [Apache-2.0](../licence/apache-2.0.md) (`licence:apache-2.0`): licence field: Apache-2.0
