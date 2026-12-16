# Count the work and delete waste before adding a cache

Method · `method:count-the-work-and-delete-waste-before-adding-a-cache`

For a slow flow, write the acceptance rule first, measure a committed workload, remove work the request does not need, and add a cache only last.

- Source: https://github.com/openclaw/openclaw/blob/a3c522651af3e6a1e92916c157bca27931b73d08/AGENTS.md
- First published 2025-11-24 (day; repository created on GitHub) · [source](https://api.github.com/repos/openclaw/openclaw)
- Also called: benchmark first, performance, waste

## When to use

A render, agent turn, startup or test suite is slow or memory-heavy.

## Decide

Deleting unneeded work beats making it faster; a cache is a last resort because its key and invalidation can fail.

## Inputs

Flow, workload script, metric, cold or warm, sample count.

## Method

State flow, workload, metric and win threshold before the first run; run the committed benchmark on baseline and candidate; count operations (queries, renders, allocations) per request; remove redundant work; re-measure; only then consider a cache with explicit key and invalidation.

## Expected artifact

Before/after numbers on the same workload with the stated threshold met.

## Check

Repeat runs on the same machine; report median and spread; regression check holds the budget in CI.

## Failure clue

Win claimed from a single run, cache added that hides repeated work, metric changed after the fact.

## Provenance

repo:openclaw/openclaw .agents/skills/openclaw-performance/SKILL.md, .agents/skills/openclaw-test-performance/SKILL.md

## Links

- part of [OpenClaw](../repo/openclaw--openclaw.md) (`repo:openclaw/openclaw`): method:count-the-work-and-delete-waste-before-adding-a-cache provenance names 'openclaw openclaw'
