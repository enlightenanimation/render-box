# Patch files with hash-anchored line edits

Method · `method:patch-files-with-hash-anchored-line-edits`

Have an agent edit files through a compact op language keyed to a short content hash from its latest read and original line numbers, so stale or ambiguous edits are refused instead of silently misapplied.

- Source: https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/crates/edit/prompts/hashline.md
- First published 2025-12-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/can1357/oh-my-pi)
- Also called: edit tool, hashline, patch format

## When to use

An agent edits code or text files and must not apply changes to a version it has not read.

## Decide

Anchor every edit to a snapshot tag plus original line numbers; use cut/paste registers for moves; refuse when the tag is stale.

## Inputs

The file's latest read with its 4-hex tag and numbered lines.

## Method

Each file block names path and tag. Ops replace an inclusive line range, insert before/after a line or block, cut ranges into named registers and paste them, delete or move the file. Bodies are verbatim lines with indentation. Only lines actually displayed may be touched; unseen lines require a re-read first.

## Expected artifact

Minimal, exact edits applied to the intended version.

## Check

Score with an exact-text edit benchmark; count refused stale-tag edits versus misapplied edits.

## Failure clue

Edits that rebuild whole files, or ranges that start mid-block.

## Provenance

https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/crates/edit/prompts/hashline.md

## Links

- part of [oh-my-pi](../repo/can1357--oh-my-pi.md) (`repo:can1357/oh-my-pi`): method:patch-files-with-hash-anchored-line-edits provenance names 'can1357 oh my pi'

## Linked from

- [Exact-text code edit benchmark](../verifier/exact-text-code-edit-benchmark.md) (`verifier:exact-text-code-edit-benchmark`) verifies this
