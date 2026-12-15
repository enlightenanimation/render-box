# Protect measured working generation lanes while fixing others

Method · `method:protect-measured-working-generation-lanes-while-fixing-others`

Before changing a multi-backend generation router, measure each lane; lanes with enough recent successes are frozen, and new engines only go behind them as fallbacks.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/prompts/awaiting-owner/130-forge-hardening-30-rig-tool.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: do not touch working backend, fallback behind working rung, protected lanes

## When to use

Fixing or adding a backend in a router that already serves some requests well.

## Decide

Freeze any lane with >=20 finished jobs and >=85% success in 7 days; new or unproven lanes may only sit behind it, taken after it fails.

## Inputs

Per-lane job stats for the last 7 days; the router order; the fix to make.

## Method

Re-measure lane stats first; pin protected lanes with tests of current behaviour; allow reads, metrics and fallbacks placed after a failure; a real bug inside a protected lane gets a failing test and fix held for owner approval; never promote a lane on configuration alone.

## Expected artifact

A Step-0 table of lanes with counts and success rates, and a diff that leaves protected request bodies unchanged.

## Check

Protected-lane test suites pass before and after; commit stats show no edits to protected files.

## Failure clue

A "configured default" lane with zero recent jobs being treated as proven; success rate dropping on a lane nobody meant to touch.

## Provenance

nirholas/three.ws@3c76d24 prompts/awaiting-owner/130-forge-hardening-30-rig-tool.md (Protected lanes section)

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:protect-measured-working-generation-lanes-while-fixing-others provenance names 'nirholas three ws'
