# Ingest sources into an agent knowledge vault with snapshot manifests

Method · `method:ingest-sources-into-an-agent-knowledge-vault-with-snapshot-manifests`

Keep agent memory as sourced claims on subject pages: retain originals, record each source's snapshot manifest, diff on re-ingest, and answer recall with citations.

- Source: https://github.com/openclaw/openclaw/blob/a3c522651af3e6a1e92916c157bca27931b73d08/taxonomy.yaml
- First published 2025-11-24 (day; repository created on GitHub) · [source](https://api.github.com/repos/openclaw/openclaw)
- Also called: agent memory, incremental ingest, knowledge vault, memory wiki
- 'agent memory' also names, in rank order: `repo:thedotmack/claude-mem`, `method:keep-agent-session-memory-on-disk-for-resumption`, `method:compress-agent-tool-activity-into-typed-observations-with-an-observer-agent`, `method:distill-a-working-profile-from-agent-memories`, `method:extract-and-consolidate-durable-agent-memories`, `method:record-modding-field-notes-in-a-shared-searchable-knowledge-base`, `paper:arxiv:2408.03615`, `paper:evidence-linked-memory-llm-agents`, `project:clawvault`

## When to use

An agent must remember documents, meetings or feeds across sessions and stay correctable.

## Decide

Every saved claim keeps its source; re-ingestion diffs against the last manifest rather than re-adding.

## Inputs

Source enumeration (files, feeds, transcripts), vault of subject pages.

## Method

Give each source a canonical identity; store the original and a manifest of items with hashes; on each run diff manifests to find new, changed and deleted items; extract claims and entities onto their most specific page with source notes; reconcile deletions; answer questions only from pages, citing sources; corrections withdraw claims with provenance kept.

## Expected artifact

Vault pages with cited claims, source notes and per-source manifests.

## Check

Re-running ingest on an unchanged source adds nothing; every answer cites a stored source.

## Failure clue

Duplicate claims after re-ingest, claims without sources, summaries treated as verified meeting records.

## Provenance

repo:openclaw/openclaw extensions/knowledge/skills/knowledge-source-ingest/SKILL.md, knowledge-ingest, knowledge-recall

## Links

- part of [OpenClaw](../repo/openclaw--openclaw.md) (`repo:openclaw/openclaw`): method:ingest-sources-into-an-agent-knowledge-vault-with-snapshot-manifests provenance names 'openclaw openclaw'
