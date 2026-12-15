# Split a request into coupled subtasks and delegate in parallel

Method · `method:split-a-request-into-coupled-subtasks-and-delegate-in-parallel`

Classify each item of a multi-part request as context, task or wrap-up, group tasks that touch the same code, then delegate independent groups to parallel subagents and run the wrap-up yourself.

- Source: https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/coding-agent/src/auto-parallel/planner.ts
- First published 2025-12-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/can1357/oh-my-pi)
- Also called: auto parallel, task fan-out

## When to use

A user request lists several changes that could be worked on concurrently.

## Decide

Parallelise only items a judge marks uncoupled; keep coupled items in one worker; keep tests/commit as a final wrap-up.

## Inputs

The request split into numbered items; a judge model.

## Method

Ask a typed judge for each item's role (context, task, wrapup) and for each pair whether they are coupled (same file, function, component or ordered dependency). Union coupled tasks into subtasks; settle any cross-subtask contract first; launch all subtasks in one parallel delegation call with the shared context in each assignment; after all finish, run the wrap-up items.

## Expected artifact

Parallel subagent results plus one integrated wrap-up.

## Check

Check for merge conflicts or duplicated edits between workers; compare wall time to sequential.

## Failure clue

Two workers edit the same file because coupling was missed.

## Provenance

https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/coding-agent/src/prompts/judge/auto-parallel.json ; packages/coding-agent/src/prompts/system/auto-parallel.md

## Links

- part of [oh-my-pi](../repo/can1357--oh-my-pi.md) (`repo:can1357/oh-my-pi`): method:split-a-request-into-coupled-subtasks-and-delegate-in-parallel provenance names 'can1357 oh my pi'
