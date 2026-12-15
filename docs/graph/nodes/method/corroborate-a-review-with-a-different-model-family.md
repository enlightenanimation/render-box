# Corroborate a review with a different model family

Method · `method:corroborate-a-review-with-a-different-model-family`

Run a council review of a change with parallel subagents per dimension, then, for high-stakes changes, add external coding agents from other model families as independent reviewers and fold their verdicts into one synthesis.

- Source: https://github.com/ffroliva/gflow-cli/blob/4e1821b303ce87f7408ff015fcd91421fb1e6816/skills/llm-council/SKILL.md
- First published 2026-05-09 (day; repository created on GitHub) · [source](https://api.github.com/repos/ffroliva/gflow-cli)
- Also called: llm council, multi-model review, pr council

## When to use

A GREEN review verdict on a security-sensitive or architectural change could share one model family's blind spot.

## Decide

Tier the review: internal dimensions only, plus one external agent, or plus two.

## Inputs

The PR or branch diff, review dimensions, external agent CLIs.

## Method

Detect dimensions from the diff; dispatch one subagent per dimension; run external agents on the same diff with the same rubric; triage every finding; synthesise a single verdict.

## Expected artifact

A review report with per-dimension and per-model findings and one verdict.

## Check

Every finding is answered; disagreements between model families are resolved explicitly.

## Failure clue

All reviewers agree because they share a model, and the defect ships.

## Provenance

https://github.com/ffroliva/gflow-cli skills/llm-council/SKILL.md; skills/pr-council-review/SKILL.md

## Links

- part of [gflow-cli](../repo/ffroliva--gflow-cli.md) (`repo:ffroliva/gflow-cli`): method:corroborate-a-review-with-a-different-model-family provenance names 'ffroliva gflow cli'
