# Route subagent tasks up a cost ladder with an outcome ledger

Method · `method:route-subagent-tasks-up-a-cost-ladder-with-an-outcome-ledger`

Split big work into subagent tasks, send each to the cheapest configured model route that reliably passes it, escalate only when the model was the cause, and record outcomes in a local ledger that informs later route choices.

- Source: https://github.com/nousresearch/hermes-official-plugins/blob/006253fa6fd766b05461b44b28aa613111be701b/advanced-delegation/skills/model-routing/SKILL.md
- First published 2026-10-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/NousResearch/hermes-official-plugins)
- Also called: cheapest model that passes, model routing, subagent delegation ladder

## When to use

Work has three or more independent parts or mechanical implement-test-fix loops and several model routes of different cost exist.

## Decide

Start at the cheapest route whose description fits; escalate one rung only when the failure is the model's, not the spec's or the environment's.

## Inputs

Routes ordered cheapest to strongest with one-line descriptions; task specs with a verifiable test.

## Method

Sync the route ladder from configuration. For each task pick the lowest route the ledger and description suggest, delegate with a self-contained spec, run the task's test, and log pass/fail with the route. On failure decide the cause: unclear spec or broken environment gets fixed and retried on the same rung; model weakness climbs one rung. Skip delegation for small or tightly coupled work.

## Expected artifact

Completed tasks plus a ledger of route outcomes per task kind.

## Check

Every delegated task has a passing test result and a ledger row; escalations name their cause.

## Failure clue

Strong model used for everything, or repeated escalation for a spec problem.

## Provenance

nousresearch/hermes-official-plugins advanced-delegation/skills/model-routing/SKILL.md

## Links

- part of [Hermes official plugins](../repo/nousresearch--hermes-official-plugins.md) (`repo:nousresearch/hermes-official-plugins`): method:route-subagent-tasks-up-a-cost-ladder-with-an-outcome-ledger provenance names 'nousresearch hermes official plugins'
