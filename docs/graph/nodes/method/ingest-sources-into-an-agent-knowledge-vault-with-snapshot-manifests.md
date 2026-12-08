# Ingest sources into an agent knowledge vault with snapshot manifests

Method · `method:ingest-sources-into-an-agent-knowledge-vault-with-snapshot-manifests`

Keep agent memory as sourced claims on subject pages: retain originals, record each source's snapshot manifest, diff on re-ingest, and answer recall with citations.

- Source: repo:openclaw/openclaw
- Also called: agent memory, incremental ingest, knowledge vault, memory wiki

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

- part of [OpenClaw](../repo/openclaw--openclaw.md) (`repo:openclaw/openclaw`)
