# Fall through a generation provider ladder with breakers

Method · `method:fall-through-a-generation-provider-ladder-with-breakers`

Order providers as rungs; each rung has a timeout, honours a stated Retry-After, trips a breaker that escalates its cooldown on repeated failure, and is probed back automatically so the next rung serves meanwhile.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/prompts/archive/103-forge-hardening-03-image-ladder-outage-contract.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: circuit breaker, failover ladder, provider fallback

## When to use

A text-to-image or image-to-3D step depends on several hosted or self-hosted providers that fail differently.

## Decide

Fail fast and fall through; never retry a provider that just said how long to wait.

## Inputs

Ordered rung list, per-rung timeout, breaker store.

## Method

For each request walk the rungs; skip a rung whose breaker is open; on timeout, auth, billing or quota error open its breaker with a cooldown that doubles up to a cap; record Retry-After as the cooldown; let a cheap probe close it; make LLM helper steps such as prompt direction fail open within a second.

## Expected artifact

A result from the first healthy rung plus a record of rungs skipped and why.

## Check

Simulate each rung down, slow and billing-blocked and confirm the request still returns within the bound and the breaker reopens on its own.

## Failure clue

Whole pipeline stalls on one silent endpoint or hammers a provider during its stated wait.

## Provenance

repo:nirholas/three.ws prompts/archive/103-forge-hardening-03-image-ladder-outage-contract.md; 101; 110; 115; awaiting-owner/114; 108

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:fall-through-a-generation-provider-ladder-with-breakers provenance names 'nirholas three ws'
