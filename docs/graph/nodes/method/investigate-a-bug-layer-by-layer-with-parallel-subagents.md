# Investigate a bug layer by layer with parallel subagents

Method · `method:investigate-a-bug-layer-by-layer-with-parallel-subagents`

Split a bug across its layers (store, generation/geometry, UI, persistence), send one focused investigator per layer that reports OK, suspicious or bug with file:line evidence, then fix every implicated layer after reproducing.

- Source: https://github.com/andymai/gridfinity-layout-tool/blob/804cda0c5e6a218125f66e640fa76365502598d6/.claude/agents/bugfix-investigator.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/andymai/gridfinity-layout-tool)
- Also called: bugfix workflow, multi-layer investigation, parallel investigators

## When to use

A symptom has no obvious cause and could sit in several layers.

## Decide

Reproduce first; investigate all layers in parallel; fix every layer implicated, not only the first found.

## Inputs

Bug description; feature area.

## Method

1) State expected vs actual. 2) Reproduce with a failing test. 3) Launch one investigator per layer with a structured report format. 4) Merge findings; check git history for earlier fixes of the same trap. 5) Fix and keep the test.

## Expected artifact

Layer reports and a fix with its regression test.

## Check

Reproducing test fails before and passes after.

## Failure clue

Fixing the UI symptom while the store still emits bad state.

## Provenance

andymai/gridfinity-layout-tool .claude/commands/investigate.md; bugfix.md; .claude/agents/bugfix-investigator.md

## Links

- part of [gridfinity-layout-tool](../repo/andymai--gridfinity-layout-tool.md) (`repo:andymai/gridfinity-layout-tool`): method:investigate-a-bug-layer-by-layer-with-parallel-subagents provenance names 'andymai gridfinity layout tool'
