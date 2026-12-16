# Delegate to subagents with a typed yield contract

Method · `method:delegate-to-subagents-with-a-typed-yield-contract`

Give each worker a role, context, plan reference and isolated worktree; require one structured yield per item and minimal reports, so the parent reads results instead of transcripts.

- Source: https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/coding-agent/src/prompts/system/subagent-system-prompt.md
- First published 2025-12-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/can1357/oh-my-pi)
- Also called: subagents, task tool, worker pool

## When to use

A parent agent hands bounded work to many workers (pools, background agents, forks).

## Decide

Workers return structured per-item results through a yield tool; parent context receives only those.

## Inputs

Assignment text, shared context, optional approved plan, worker pool of items.

## Method

Render a subagent system prompt with role, context and plan; tell the worker the user cannot see it and to hyperfocus; for pools, require one yield per item with key and data or error and never batch items; forked agents treat the parent's plans as reference only; the parent waits on async results and handles stalled waiters.

## Expected artifact

Per-item structured results in the parent context.

## Check

Check every item key returned once; compare parent context growth with and without delegation.

## Failure clue

Workers return transcripts or batch several items in one yield; forks resume the parent's unfinished edits.

## Provenance

https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/coding-agent/src/prompts/system/subagent-system-prompt.md ; packages/coding-agent/src/prompts/tools/workpool-batch.md

## Links

- part of [oh-my-pi](../repo/can1357--oh-my-pi.md) (`repo:can1357/oh-my-pi`): method:delegate-to-subagents-with-a-typed-yield-contract provenance names 'can1357 oh my pi'
