# Profile a render server cold, warm and by RSS before tuning caches

Method · `method:profile-a-render-server-cold-warm-and-rss-before-tuning-caches`

Measure first-render and repeat-render time and the process memory series under representative load, move setup out of the request, then change cache budgets only with before/after cache statistics.

- Source: https://github.com/kane50613/takumi/blob/ff33d6d5ca6320e387c0236da664d65713cc9a2a/.agents/skills/takumi-performance/SKILL.md
- First published 2025-06-01 (day; repository created on GitHub) · [source](https://api.github.com/repos/kane50613/takumi)
- Also called: cache stats, cold start, memory leak render server, render performance

## When to use

A render route is slow or its memory grows until restart.

## Decide

Change a cache budget only when its hit/miss/eviction numbers and timings show the change helps.

## Inputs

The slow template; representative inputs and concurrency; cache statistics API.

## Method

Time a cold render in a fresh process and warm renders in the same process; record RSS over a few hundred renders. Ensure renderer and fonts are created once at module level. Read cache stats for images, glyphs and fonts; raise the pool when a kind evicts under steady traffic, disable kinds nothing reuses. If RSS still climbs with bounded caches, try allocator settings and record again.

## Expected artifact

Cold time, warm time, RSS series and cache stats before and after each change.

## Check

Warm time drops or RSS levels off with a recorded before/after.

## Failure clue

Per-request renderer creation; a cache enlarged with no change in hits; unbounded RSS growth from the allocator.

## Provenance

kane50613/takumi .agents/skills/takumi-performance/SKILL.md @ff33d6d5

## Links

- part of [takumi](../repo/kane50613--takumi.md) (`repo:kane50613/takumi`): method:profile-a-render-server-cold-warm-and-rss-before-tuning-caches provenance names 'kane50613 takumi'
