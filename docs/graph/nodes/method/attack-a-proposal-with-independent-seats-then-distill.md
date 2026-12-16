# Attack a proposal with independent seats, then distill

Method · `method:attack-a-proposal-with-independent-seats-then-distill`

Seat 3-5 perspectives defined by the angle they attack from (skeptic, validator, researcher, architect, creative), collect findings before any seat reads another, then cross-attack, then defend/refine/concede, and hand a distilled bundle to a separate planner.

- Source: https://github.com/rlaope/oh-my-hermes/blob/e81ff2fc33afcd0282de64d82258d94419424f71/.claude/agent-skills/omh-adversarial-consensus/references/consensus-protocol.md
- First published 2026-06-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/rlaope/oh-my-hermes)
- Also called: adversarial consensus, multi-perspective review, red team planning

## When to use

A high-stakes technical proposal before approval.

## Decide

Two seats with the same angle are a duplicate; substitute a domain seat (security, cost, accessibility) when needed.

## Inputs

The proposal and its sources.

## Method

Round 1 independent findings; round 2 cross-attack; round 3 defend, refine or concede; distill surviving objections and changes for a planner that did not argue.

## Expected artifact

Distilled bundle of surviving risks and changes.

## Check

Round-1 findings were written before any seat saw another's.

## Failure clue

Seats echoing each other; a declared round with no recorded output.

## Provenance

rlaope/oh-my-hermes .claude/agent-skills/omh-adversarial-consensus/references/consensus-protocol.md

## Links

- alternative to [Draft with full context, then review with fresh subagents](draft-with-full-context-then-review-with-fresh-subagents.md) (`method:draft-with-full-context-then-review-with-fresh-subagents`): several independent attack angles and a fixed round order instead of one fresh reviewer
- part of [oh-my-hermes](../repo/rlaope--oh-my-hermes.md) (`repo:rlaope/oh-my-hermes`): method:attack-a-proposal-with-independent-seats-then-distill provenance names 'rlaope oh my hermes'
