# Keep script host state as JSON cursors so scripts survive suspend and resume

Method · `method:keep-script-host-state-as-json-cursors-for-suspend-and-resume`

When agent-written programs run in a snapshot-able VM, expose long-running host APIs as calls taking a plain JSON cursor instead of live iterators, so a suspended program resumes without lost handles.

- Source: https://github.com/anomalyco/opencode/blob/a93e3ba50506ca25f701c7630b2a48f16f6d44a3/packages/codemode/AGENTS.md
- First published 2025-04-30 (day; repository created on GitHub) · [source](https://api.github.com/repos/anomalyco/opencode)
- Also called: code mode, durable scripts, snapshot vm, suspend resume

## When to use

An agent writes programs that call host tools and may run long enough to be suspended, snapshotted and resumed in another process.

## Decide

Make every resumable host API pure-data: progress lives in VM state as a cursor or id; use a non-durable stream only when the API is explicitly short-lived.

## Inputs

Host tool functions, a VM with suspend/resume.

## Method

Design each paging or streaming host call as fn({after: cursor}) returning items plus the next cursor. Keep only JSON values and handle ids in program variables. Test by suspending mid-iteration and resuming in a fresh runtime.

## Expected artifact

Host API whose scripts continue correctly after resume.

## Check

Suspend a script mid-loop, resume it, and compare the final output with an uninterrupted run.

## Failure clue

A resumed script fails with a lost native handle or repeats or skips items.

## Provenance

anomalyco/opencode packages/codemode/AGENTS.md

## Links

- part of [opencode (source)](../repo/anomalyco--opencode.md) (`repo:anomalyco/opencode`): method:keep-script-host-state-as-json-cursors-for-suspend-and-resume provenance names 'anomalyco opencode'
