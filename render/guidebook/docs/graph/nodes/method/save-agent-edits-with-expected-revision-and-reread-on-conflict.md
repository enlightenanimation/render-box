# Save agent edits with an expected revision and re-read on conflict

Method · `method:save-agent-edits-with-expected-revision-and-reread-on-conflict`

An agent writing to a project a person may also edit sends the revision and version it read; the server refuses stale writes and the agent re-reads instead of overwriting.

- Source: https://github.com/nexu-io/openmotion/blob/7b923c4a8fd6176c15906c49ec31f05b5ea561ac/studio/src/motion/skill-prompts.json
- First published 2026-05-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/nexu-io/openmotion)
- Also called: GUI and agent co-editing, edit conflict, expectedRevision, optimistic concurrency

## When to use

An agent and a person edit the same project through an API and a GUI.

## Decide

Never last-write-wins; a conflict means re-read and reapply, not overwrite.

## Inputs

Project id, revision and version id from the last read, the edit.

## Method

Create the project with a stable request id. Read it to get revision and current version id. Submit each edit with both as expectations. On conflict, read again, reapply the intended change to the new state and resubmit. Keep edits ordered and keep later edits responsive while receipts are pending.

## Expected artifact

Saved project versions whose history contains both the person's and the agent's edits.

## Check

Replaying the same edits through the GUI path and the API path gives identical saved results and undo behaviour.

## Failure clue

A GUI change disappears after an agent save.

## Provenance

nexu-io/openmotion studio/src/motion/skill-prompts.json; AGENTS.md project editing; docs/product/edit-core.md

## Links

- part of [OpenMotion](../repo/nexu-io--openmotion.md) (`repo:nexu-io/openmotion`): method:save-agent-edits-with-expected-revision-and-reread-on-conflict provenance names 'nexu io openmotion'
