# Keep an agent memory's write scope separate from its search scope

Method · `method:keep-memory-write-scope-separate-from-search-scope`

Stamp stored memories with application, agent and user ids, but set the retrieval filter explicitly and never let it inherit the write scope, so one agent can read a shared pool while writing to its own.

- Source: https://github.com/microsoft/agent-framework/blob/f862651e605ec254eb2387b2ddfff46343235a29/python/packages/mem0/AGENTS.md
- First published 2025-04-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/microsoft/agent-framework)
- Also called: long-term memory, mem0 scope, memory scoping
- 'long term memory' also names, in rank order: `method:extract-and-consolidate-durable-agent-memories`

## When to use

Agents share a long-term memory store across users or agents.

## Decide

Configure storage scope and search scope as two separate settings.

## Inputs

Application, agent and user ids for writing; the ids to filter reads by.

## Method

Write each memory with its storage ids; pass search ids separately on every retrieval; test that a missing search id fails rather than defaulting to the write scope.

## Expected artifact

A context provider whose reads and writes can differ in scope.

## Check

Write as agent A, search as a shared scope: the result set matches the intended pool and nothing from other users.

## Failure clue

Memories leaking across users because search silently reused write ids.

## Provenance

microsoft/agent-framework python/packages/mem0/AGENTS.md

## Links

- part of [agent-framework](../repo/microsoft--agent-framework.md) (`repo:microsoft/agent-framework`): method:keep-memory-write-scope-separate-from-search-scope provenance names 'microsoft agent framework'
