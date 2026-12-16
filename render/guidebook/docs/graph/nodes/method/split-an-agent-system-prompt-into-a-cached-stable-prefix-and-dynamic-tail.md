# Split an agent system prompt into a cached stable prefix and a dynamic tail

Method · `method:split-an-agent-system-prompt-into-a-cached-stable-prefix-and-dynamic-tail`

Render the system prompt from a fixed section manifest; stable policy sections sit above a cache-boundary marker, session facts below, runtime facts last, each with a byte budget.

- Source: https://github.com/openclaw/openclaw/blob/a3c522651af3e6a1e92916c157bca27931b73d08/taxonomy.yaml
- First published 2025-11-24 (day; repository created on GitHub) · [source](https://api.github.com/repos/openclaw/openclaw)
- Also called: cache boundary, deferred tools, prompt caching, system prompt manifest
- 'prompt caching' also names, in rank order: `method:order-system-prompt-layers-from-stable-to-volatile-for-prompt-caching`, `method:append-system-prompt-changes-in-history-to-keep-the-cached-prefix`

## When to use

A long-running agent harness pays for a large system prompt on every turn, or prompt-cache hit rates drop after small edits.

## Decide

Order sections by volatility: stable (identity, policy, tool rules) above a boundary marker, per-session facts below, per-turn runtime last; admit each by a capability fact, never a model name.

## Inputs

Section list with owner file, region, admission condition and byte budget; tool catalogue split into visible and deferred tools.

## Method

Keep one manifest that lists every section in render order with its region and budget. Render stable sections byte-identically across sessions and insert a boundary marker; providers place the cache breakpoint there. Freeze dynamic sections per prompt series; list deferred tools by name only and let a search tool return schemas on demand.

## Expected artifact

A prompt whose prefix bytes are identical across sessions, with a per-section size report.

## Check

Snapshot the full prompt for fixed install shapes and assert per-section byte budgets; render twice with different session facts and diff the prefix (must be equal).

## Failure clue

Timestamps, random ids or reordered maps above the boundary; a model name in an admission rule; a section growing past its budget unnoticed.

## Provenance

repo:openclaw/openclaw src/agents/system-prompt-manifest.ts, src/agents/system-prompt.ts, packages/ai/src/utils/system-prompt-cache-boundary.ts, docs/reference/prompt-caching.md

## Links

- part of [OpenClaw](../repo/openclaw--openclaw.md) (`repo:openclaw/openclaw`): method:split-an-agent-system-prompt-into-a-cached-stable-prefix-and-dynamic-tail provenance names 'openclaw openclaw'

## Linked from

- [System prompt byte-budget snapshot test](../verifier/system-prompt-byte-budget-snapshot.md) (`verifier:system-prompt-byte-budget-snapshot`) verifies this
