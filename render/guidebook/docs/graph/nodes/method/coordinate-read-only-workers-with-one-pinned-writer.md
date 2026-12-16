# Coordinate read-only workers with one worktree-pinned writer

Method · `method:coordinate-read-only-workers-with-one-pinned-writer`

Run a small agent team where workers are enforced read-only and at most one writer edits a pinned worktree, with a shared task list and peer messages.

- Source: https://github.com/QwenLM/qwen-code/blob/529b461041ec48bc8286b53f285b2182f08a1c94/packages/core/src/skills/bundled/coordinate/SKILL.md
- First published 2025-06-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/QwenLM/qwen-code)
- Also called: agent team, read only workers, single writer

## When to use

Several agents should investigate in parallel but edits must not collide.

## Decide

Many readers, one writer; tasks shared, results reported back to the lead.

## Inputs

Task list, worktree for the writer.

## Method

Create tasks; start read-only workers on research tasks; pin one writer to a worktree; route findings to the writer through messages; the lead merges and verifies.

## Expected artifact

One coherent change plus worker reports.

## Check

Only the pinned worktree has edits.

## Failure clue

Workers attempt writes or two writers touch the same files.

## Provenance

https://github.com/QwenLM/qwen-code/blob/529b461041ec48bc8286b53f285b2182f08a1c94/packages/core/src/skills/bundled/coordinate/SKILL.md

## Links

- alternative to [Coordinate role-specialist agents through one owner with a handoff contract](coordinate-role-specialist-agents-through-one-owner-with-a-handoff-contract.md) (`method:coordinate-role-specialist-agents-through-one-owner-with-a-handoff-contract`): both centralise ownership; this one enforces read-only workers by permission
- part of [Qwen Code](../repo/qwenlm--qwen-code.md) (`repo:qwenlm/qwen-code`): method:coordinate-read-only-workers-with-one-pinned-writer provenance names 'qwenlm qwen code'
