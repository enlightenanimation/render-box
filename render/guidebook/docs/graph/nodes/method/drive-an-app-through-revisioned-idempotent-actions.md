# Drive an app through revisioned, idempotent actions and wait for terminal stages

Method · `method:drive-an-app-through-revisioned-idempotent-actions`

An embedded agent first reads the job context (allowed actions, stage ids, latest revision), changes state only through one apply-action tool carrying the expected revision and a unique idempotency key, waits on async stage runs until a terminal state, and re-reads context after a conflict or argument error.

- Source: https://github.com/krillinai/OpenCreator/blob/27776a28fe33deec428a5a87625039eced2ddd05/apps/daemon/runtime/opencreator-runtime/SKILL.md
- First published 2024-12-17 (day; repository created on GitHub) · [source](https://api.github.com/repos/krillinai/OpenCreator)
- Also called: agent tool contract, async stage wait, idempotency key, optimistic concurrency agent

## When to use

A model agent operates a creative app whose jobs have stages, revisions and long-running renders.

## Decide

Never write outside the action tool; never report success before the stage reaches success, failure, cancel or interruption.

## Inputs

Job id; context tool; action tool; wait tool.

## Method

Read context. Build the action with the exact stage id from the context and a non-empty patch where required. Send with expectedRevision and a fresh idempotencyKey. For async stages, wait on the returned run id until terminal. On a revision conflict or schema error, re-read context and retry with corrected input once; read large artifacts in segments only when needed.

## Expected artifact

State changes that apply exactly once and an answer grounded in the terminal stage result.

## Check

Replay the same command twice: second is a no-op; inject a stale revision: agent re-reads and retries.

## Failure clue

Agent answers "done" while the stage is still running, or duplicates work on retry.

## Provenance

https://github.com/krillinai/OpenCreator/blob/27776a28fe33deec428a5a87625039eced2ddd05/apps/daemon/runtime/opencreator-runtime/SKILL.md

## Links

- part of [OpenCreator](../repo/krillinai--opencreator.md) (`repo:krillinai/opencreator`): method:drive-an-app-through-revisioned-idempotent-actions provenance names 'krillinai opencreator'
