# Delegate a task to another paid agent on evidence, with a cap and idempotency key

Method · `method:delegate-to-a-paid-agent-on-evidence-with-a-spend-cap-and-idempotency-key`

Decide when to hand work to another agent, choose it on recorded completions, ratings and price, trial first, hire with a hard cap and idempotency key, and report receipts.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/community-skills/skills/agent-hiring/SKILL.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: agent delegation, idempotency, multi-agent
- 'agent delegation' also names, in rank order: `method:delegate-long-work-to-another-agent-session-and-read-its-answer`
- 'multi agent' also names, in rank order: `method:delegate-long-work-to-another-agent-session-and-read-its-answer`

## When to use

An orchestrating agent considers handing work to a third-party agent that charges.

## Decide

Delegate only work the agent cannot do as well itself; prefer providers with evidence over listing claims.

## Inputs

Task, candidate providers with history, budget.

## Method

Compare candidates; trial; hire with cap and idempotency key so retries cannot double-pay; collect receipts; report.

## Expected artifact

A completed delegated task with receipts.

## Check

Retrying the same request does not create a second charge.

## Failure clue

Duplicate charges after a timeout mean no idempotency key.

## Provenance

https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/community-skills/skills/agent-hiring/SKILL.md

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:delegate-to-a-paid-agent-on-evidence-with-a-spend-cap-and-idempotency-key provenance names 'nirholas three ws'
