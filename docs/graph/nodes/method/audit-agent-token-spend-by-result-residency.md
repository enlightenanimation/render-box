# Audit agent token spend by result residency

Method · `method:audit-agent-token-spend-by-result-residency`

Judge a session's token efficiency by how long each tool result stays in context (its size times later requests), since an early large result is re-sent on every turn; move such work into subagents.

- Source: https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/scripts/session-stats/audit-prompt.md
- First published 2025-12-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/can1357/oh-my-pi)
- Also called: context cost, token audit

## When to use

Agent sessions cost more than expected.

## Decide

Rank waste by residency, not raw size.

## Inputs

Per-session digest of tool results, request counts, cache reads.

## Method

Compute residency for each result; flag large early results, repeated reads and full-file dumps; recommend delegating or narrowing reads; aggregate verdicts across sessions.

## Expected artifact

A structured audit naming the costliest habits.

## Check

Compare spend of sessions before and after the recommended change.

## Failure clue

Optimising raw output size while large early results remain.

## Provenance

https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/scripts/session-stats/audit-prompt.md

## Links

- part of [oh-my-pi](../repo/can1357--oh-my-pi.md) (`repo:can1357/oh-my-pi`): method:audit-agent-token-spend-by-result-residency provenance names 'can1357 oh my pi'
