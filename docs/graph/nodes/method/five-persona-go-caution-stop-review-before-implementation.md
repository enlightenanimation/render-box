# Five-persona GO/CAUTION/STOP review before implementation

Method · `method:five-persona-go-caution-stop-review-before-implementation`

Before coding a high-stakes change, have five expert personas (architect, security, performance, UX, devil's advocate) assess the proposal independently, debate conflicts, and converge on GO, CAUTION or STOP with a confidence score.

- Source: https://github.com/ffroliva/gflow-cli/blob/4e1821b303ce87f7408ff015fcd91421fb1e6816/skills/predict/SKILL.md
- First published 2026-05-09 (day; repository created on GitHub) · [source](https://api.github.com/repos/ffroliva/gflow-cli)
- Also called: adversarial design review, pre-mortem, predict

## When to use

A new transport, auth change, schema migration, API surface change or any backlog item gated on investigation.

## Decide

Skip for small isolated fixes and doc changes.

## Inputs

One-paragraph proposal and repository context.

## Method

Run each persona separately; collect risks and mitigations; resolve conflicts; issue verdict, confidence and mandatory mitigations; feed into scenario and plan steps.

## Expected artifact

A verdict record with risks and required mitigations.

## Check

Plan tasks cite the mitigations; STOP blocks coding.

## Failure clue

Personas run in one context and echo each other.

## Provenance

https://github.com/ffroliva/gflow-cli skills/predict/SKILL.md

## Links

- part of [gflow-cli](../repo/ffroliva--gflow-cli.md) (`repo:ffroliva/gflow-cli`): method:five-persona-go-caution-stop-review-before-implementation provenance names 'ffroliva gflow cli'
