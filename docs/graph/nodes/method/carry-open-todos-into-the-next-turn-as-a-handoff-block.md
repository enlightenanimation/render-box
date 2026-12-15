# Carry open todos into the next turn as a handoff block

Method · `method:carry-open-todos-into-the-next-turn-as-a-handoff-block`

Agents without native session resume lose the task list written as a tool call, so the host renders the unfinished todos into a per-turn handoff block; the agent keeps atomic todos, marks them done only when the artifact lands, and surfaces blockers as todos.

- Source: https://github.com/nexu-io/open-design/blob/cfd8c4fa3a1eafcbc229808d1c55dd8de086924b/packages/contracts/src/prompts/todo-recall.ts
- First published 2026-04-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/nexu-io/open-design)
- Also called: task list handoff, todo recall

## When to use

Multi-turn generation with agent CLIs that start each turn from a plain-text transcript.

## Decide

Put the recall block in the per-turn tail, not the cache-stable head.

## Inputs

Last turn's todo list and statuses.

## Method

1) Require a numbered plan before writing files, one verb per todo. 2) At turn end, capture open todos. 3) Next turn, inject them as an unfinished-work block. 4) Tick items only after the matching file exists; add blockers explicitly.

## Expected artifact

A todo list that survives across turns and matches produced files.

## Check

Every completed todo has a produced artifact; no todo silently disappears between turns.

## Failure clue

Agent restarts the plan from scratch each turn; todos marked done before files exist.

## Provenance

nexu-io/open-design packages/contracts/src/prompts/todo-recall.ts and plugins/_official/atoms/todo-write/SKILL.md @cfd8c4fa

## Links

- part of [Open Design](../repo/nexu-io--open-design.md) (`repo:nexu-io/open-design`): method:carry-open-todos-into-the-next-turn-as-a-handoff-block provenance names 'nexu io open design'
