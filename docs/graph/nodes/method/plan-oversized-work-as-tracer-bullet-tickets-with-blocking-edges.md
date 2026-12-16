# Plan oversized work as tracer-bullet tickets with blocking edges

Method · `method:plan-oversized-work-as-tracer-bullet-tickets-with-blocking-edges`

When work exceeds one agent session, turn the plan or spec into thin end-to-end tickets that declare what blocks them, and resolve open decisions one ticket at a time.

- Source: https://github.com/forget-c/jellyfish/blob/f85abf5bae79ab5bc17f2a2ea0d13b5e647e51ff/.agents/skills/to-tickets/SKILL.md
- First published 2026-03-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/Forget-C/Jellyfish)
- Also called: decision tickets, spec to tickets, to tickets, tracer bullet, wayfinder

## When to use

A feature or migration is larger than one context window or needs several agents.

## Decide

Slice vertically (each ticket runs end to end); record blocking edges explicitly; unresolved choices become decision tickets.

## Inputs

Conversation or spec, issue tracker or local folder.

## Method

Synthesise the discussion into a spec; break it into tracer-bullet tickets each with goal, acceptance and blocked-by list; publish to the tracker or one file per ticket; work the map one ticket at a time, updating it as decisions land; implement each ticket test-first.

## Expected artifact

A ticket map with blocking edges and a spec.

## Check

Every ticket is independently verifiable; no ticket depends on an undeclared one.

## Failure clue

Horizontal layer tickets that cannot be tested alone, hidden dependencies discovered mid-work.

## Provenance

forget-c/jellyfish .agents/skills/{to-tickets,wayfinder,to-spec,implement-spec}/SKILL.md

## Links

- part of [Jellyfish](../repo/forget-c--jellyfish.md) (`repo:forget-c/jellyfish`): method:plan-oversized-work-as-tracer-bullet-tickets-with-blocking-edges provenance names 'forget c jellyfish'
