# Map each failing agent eval metric to its fix

Method · `method:map-each-failing-agent-eval-metric-to-its-fix`

Run an evaluation loop (prepare data, infer, grade, analyse, change) where each failing metric points at one kind of change, thresholds are never lowered and flaky cases are made deterministic instead of skipped.

- Source: https://github.com/google/skills/blob/a7d165b0d1c11f0de1ed7cbc95443c586d40367c/skills/cloud/agent-platform-eval-flywheel/SKILL.md
- First published 2026-03-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/google/skills)
- Also called: agent evaluation loop, eval flywheel, failure analysis, loss clusters

## When to use

An agent or generation pipeline has an eval set and scores below target after a change.

## Decide

Fix the agent, not the bar: task-success failures change orchestration, trajectory failures change planning prompts, tool-use failures change tool descriptions, grounding failures add cite-from-context rules.

## Inputs

An eval dataset (traces, table or synthesized scenarios), the agent or model under test, chosen metrics.

## Method

Always grade with the evaluator rather than eyeballing traces. Read summary metrics and per-case results; filter to failures. Map each failing metric to its change class and edit only that. For ten or more failures on one metric, cluster the failures into themes before reading traces. Re-run the whole set after each fix and compare before and after; expect five to ten rounds.

## Expected artifact

A before/after comparison table per metric and the change log that produced it.

## Check

All cases pass, not just the one targeted; no metric regressed between runs.

## Failure clue

Threshold lowered, a flaky case skipped, or expected outputs keep moving instead of the agent changing.

## Provenance

google/skills skills/cloud/agent-platform-eval-flywheel/SKILL.md

## Links

- part of [Google agent skills](../repo/google--skills.md) (`repo:google/skills`): method:map-each-failing-agent-eval-metric-to-its-fix provenance names 'google skills'
- uses [Build an autorater from trajectory-grounded criteria](build-an-autorater-from-trajectory-grounded-criteria.md) (`method:build-an-autorater-from-trajectory-grounded-criteria`): read in google/skills at a7d165b0d1c1: skills/cloud/agent-platform-eval-flywheel/SKILL.md names 'autorater'
