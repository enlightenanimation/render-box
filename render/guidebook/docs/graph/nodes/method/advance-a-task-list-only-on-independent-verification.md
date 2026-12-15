# Advance a task list only on independent verification

Method · `method:advance-a-task-list-only-on-independent-verification`

Let a worker agent take one task at a time and move on only after a separate verifier, with its own tools, confirms the result.

- Source: https://github.com/lovekeshanand/excudra/blob/55139e8453fa95c00946abee33d9bcb28c6dcccd/README.md
- First published 2026-11-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/LovekeshAnand/excudra)
- Also called: reject stubs, verifier gate per task

## When to use

A long list of agent tasks where a false "done" would compound.

## Decide

The worker never marks its own task done; a verifier with fresh context does.

## Inputs

Task list; the worker's diff and outputs; runnable tests or renders.

## Method

Worker attempts task; verifier builds, runs tests or renders, reads the diff for stubs and placeholders; on reject, the reasons go back to the worker; on accept, next task.

## Expected artifact

Per-task verdict log with the verifier's evidence.

## Check

Each accepted task has a passing run recorded by the verifier, not the worker.

## Failure clue

Tasks accepted with TODOs, mocked outputs or no run recorded.

## Provenance

repo:lovekeshanand/excudra; saved reference

## Links

- cites [excudra](../repo/lovekeshanand--excudra.md) (`repo:lovekeshanand/excudra`): method:advance-a-task-list-only-on-independent-verification provenance names 'lovekeshanand excudra'
