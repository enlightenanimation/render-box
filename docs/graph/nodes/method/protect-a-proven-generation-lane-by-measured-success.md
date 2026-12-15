# Protect a proven generation lane by measured success

Method · `method:protect-a-proven-generation-lane-by-measured-success`

Mark a lane protected when its recent success is proven (for example at least 20 jobs in 7 days at 85% or more) and pin its exact request with contract tests so other changes cannot alter it.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/prompts/archive/106-forge-hardening-06-protected-lane-contract-tests.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: contract test for provider request, protected lane

## When to use

Several engines can serve a job and one of them works reliably while others are being fixed.

## Decide

Changes may add lanes or fallbacks but must not move traffic off, or alter the request of, a protected lane.

## Inputs

Per-lane job outcomes for the last 7 days.

## Method

Compute success rate and volume per lane; flag protected when thresholds hold; snapshot the protected lane request body in a contract test; diagnose other lanes without routing traffic to them.

## Expected artifact

A protected-lane list and contract tests that fail on any request change.

## Check

Edit the request builder in a test branch and confirm the contract test goes red.

## Failure clue

A refactor silently changes parameters of the only working lane and success drops.

## Provenance

repo:nirholas/three.ws prompts/archive/106-forge-hardening-06-protected-lane-contract-tests.md; prompts/archive/107

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:protect-a-proven-generation-lane-by-measured-success provenance names 'nirholas three ws'
