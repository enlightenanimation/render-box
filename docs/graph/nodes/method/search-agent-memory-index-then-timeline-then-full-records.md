# Search agent memory index first, then timeline, then full records

Method · `method:search-agent-memory-index-then-timeline-then-full-records`

Three-layer memory retrieval that keeps tokens low: search returns ids and titles, a timeline around one anchor gives neighbours, and only the chosen ids are fetched in full; raw tool bodies are a last resort.

- Source: https://github.com/thedotmack/claude-mem/blob/0714da95abbb43b5158215275f6e5583562152e8/plugin/skills/mem-search/SKILL.md
- First published 2025-08-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/thedotmack/claude-mem)
- Also called: did we already solve this, mem-search, memory retrieval layers, progressive disclosure memory

## When to use

An agent must find how a problem was solved in an earlier session without loading the whole memory.

## Decide

Filter on the index before fetching any full record; fetch original tool input and output only when summaries are not enough.

## Inputs

A query; a memory store with search, timeline and get-by-id calls.

## Method

1) search(query) to get an index of ids with titles, types and dates. 2) Pick an anchor id and call timeline(anchor) for the observations around it. 3) get_observations(ids) for the few that matter. 4) Only if those summaries fall short, fetch the original tool calls for specific ids. 5) Cite ids in the answer.

## Expected artifact

An answer grounded in a handful of cited past observations.

## Check

Count tokens spent: full records fetched should be a small subset of the ids the search returned.

## Failure clue

Dumping all search hits in full, or reading raw tool bodies first.

## Provenance

https://github.com/thedotmack/claude-mem/blob/0714da95abbb43b5158215275f6e5583562152e8/plugin/skills/mem-search/SKILL.md

## Links

- part of [claude-mem](../repo/thedotmack--claude-mem.md) (`repo:thedotmack/claude-mem`): method:search-agent-memory-index-then-timeline-then-full-records provenance names 'thedotmack claude mem'
