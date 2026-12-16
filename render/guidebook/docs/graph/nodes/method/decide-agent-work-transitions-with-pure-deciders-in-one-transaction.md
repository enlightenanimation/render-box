# Decide agent work transitions with pure deciders in one transaction

Method · `method:decide-agent-work-transitions-with-pure-deciders-in-one-transaction`

Model what happens to agent threads, follow-ups, asks and tasks as events, each decided by one pure function and written in one database transaction; a run registry owns live run lifetime.

- Source: https://github.com/new-altitude/oddboro/blob/653d92456fc8970c562beaccd250a87470a3667e/packages/ledger/CLAUDE.md
- First published 2026-11-02 (day; repository created on GitHub) · [source](https://api.github.com/repos/New-Altitude/Oddboro)
- Also called: agent task state machine, pure decider, work events

## When to use

An agent office must keep task state honest across retries, approvals and restarts.

## Decide

One decider per event type; no hidden state in call order.

## Inputs

Event types, current records.

## Method

1) Define events. 2) Write a pure decider per event. 3) Apply decisions in one transaction. 4) Track live runs in a registry with reserve/release.

## Expected artifact

Event-sourced work records.

## Check

Decider unit tests; no transition outside the apply function.

## Failure clue

State changed by side paths; orphaned live runs.

## Provenance

https://github.com/New-Altitude/Oddboro/blob/653d92456fc8970c562beaccd250a87470a3667e/packages/ledger/CLAUDE.md

## Links

- part of [Oddboro](../repo/new-altitude--oddboro.md) (`repo:new-altitude/oddboro`): method:decide-agent-work-transitions-with-pure-deciders-in-one-transaction provenance names 'new altitude oddboro'
