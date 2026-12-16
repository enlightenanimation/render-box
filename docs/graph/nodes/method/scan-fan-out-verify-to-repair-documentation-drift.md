# Scan, fan out, verify to repair documentation drift

Method · `method:scan-fan-out-verify-to-repair-documentation-drift`

A three-phase agent workflow: one agent maps what is missing or stale, one agent per item writes or refreshes it in parallel, and a verify phase checks each result and records the review so the check drains.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/.claude/workflows/docs-drift.js
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: docs drift workflow, parallel doc agents

## When to use

A large repo has many packages without READMEs or docs older than their code.

## Decide

Split scan, write and verify into separate agents with a limit per run.

## Inputs

Repository, required-doc rules, staleness check.

## Method

Scan: list required docs and compare with existing, rank by staleness. Write: spawn one agent per missing or stale doc. Verify: check runnable examples and claims against code; record each review so the freshness check stops flagging it.

## Expected artifact

New or refreshed docs plus a review ledger.

## Check

Freshness check count drops by the number reviewed; examples in new docs run.

## Failure clue

Docs rewritten from imagination or the same docs flagged every run.

## Provenance

repo:nirholas/three.ws .claude/workflows/docs-drift.js; docs-freshness.js

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:scan-fan-out-verify-to-repair-documentation-drift provenance names 'nirholas three ws'
