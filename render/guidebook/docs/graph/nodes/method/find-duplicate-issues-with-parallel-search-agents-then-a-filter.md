# Find duplicate issues with parallel search agents, then a filter

Method · `method:find-duplicate-issues-with-parallel-search-agents-then-a-filter`

Check eligibility, summarize the issue with one agent, search with several agents using different keywords, then a separate agent removes false positives before commenting.

- Source: https://github.com/anthropics/claude-code/blob/c068eb9daee2cfc131507abe755b05bfddd334d1/CHANGELOG.md
- First published 2025-02-22 (day; repository created on GitHub) · [source](https://api.github.com/repos/anthropics/claude-code)
- Also called: false positive filter, issue dedupe, parallel agents
- 'false positive filter' also names, in rank order: `method:re-verify-upstream-agent-findings-against-source-evidence`
- 'parallel agents' also names, in rank order: `method:run-parallel-fix-agents-on-file-disjoint-batches-with-one-coordinator-verify`

## When to use

An issue tracker receives many duplicates.

## Decide

Skip closed, broad or already-handled issues; report at most three candidates.

## Inputs

Issue number, restricted gh wrapper.

## Method

Eligibility agent, summary agent, five parallel search agents with varied queries, filter agent, then one comment.

## Expected artifact

Up to three likely duplicates posted once.

## Check

Sample precision of posted duplicates.

## Failure clue

Single-query search missing paraphrased duplicates; repeat comments.

## Provenance

anthropics/claude-code .claude/commands/dedupe.md

## Links

- part of [Claude Code](../repo/anthropics--claude-code.md) (`repo:anthropics/claude-code`): method:find-duplicate-issues-with-parallel-search-agents-then-a-filter provenance names 'anthropics claude code'
