# Fold seeds into each engine accepted range

Method · `method:fold-seeds-into-each-engine-accepted-range`

A seed passes through a chain of engines with different accepted ranges; normalize it once and fold it into each hop range so no hop rejects it and the same seed stays repeatable.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/prompts/archive/107-forge-hardening-07-seed-range-end-to-end.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: int32 seed, seed overflow

## When to use

A page or API forwards a user seed to image, multi-view and 3D engines.

## Decide

Fold deterministically per engine rather than clamp or drop the seed.

## Inputs

User seed, list of engine seed ranges.

## Method

List every hop that consumes the seed; record its accepted range; apply a deterministic fold (for example modulo into a signed 32-bit range) at each hop; include the original seed in the cache key; test the extremes.

## Expected artifact

Every hop receives a valid seed; same seed gives same output where the engine supports it.

## Check

Send 0, 2^31-1, 2^31 and 2^53 through each path and confirm no provider rejects it.

## Failure clue

A large seed rejected by one provider spends a scarce generation slot.

## Provenance

repo:nirholas/three.ws prompts/archive/107-forge-hardening-07-seed-range-end-to-end.md

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:fold-seeds-into-each-engine-accepted-range provenance names 'nirholas three ws'
