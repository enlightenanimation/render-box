# Decide what to re-review from content-hash receipts

Method · `method:content-hash-receipts-for-incremental-review`

Stamp a receipt of byte hashes for every document a review read; on the next run re-review only documents whose hash changed. Hashes avoid git and mtime blind spots, so the only error left is a harmless extra review.

- Source: https://github.com/donchitos/claude-code-game-studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/scripts/review-receipts.sh
- First published 2026-02-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/Donchitos/Claude-Code-Game-Studios)
- Also called: hash baseline, incremental review, review receipts

## When to use

A costly cross-document review (all design docs, architecture) is rerun often.

## Decide

Hash bytes instead of trusting git diffs or file times; treat a missing hash tool as everything changed.

## Inputs

List of reviewed paths, previous receipt file.

## Method

1. After a review, hash every input and write a receipt. 2. On the next run, recompute hashes. 3. Mark changed, new and unchanged files. 4. Review only changed scope plus anything depending on it. 5. Re-stamp.

## Expected artifact

A receipt file plus a CHANGED/UNCHANGED list for the next review.

## Check

Restore an old-mtime file with new bytes: it must show CHANGED.

## Failure clue

Every file reads CHANGED: the hash tool is missing or changed between stamp and check.

## Provenance

donchitos/claude-code-game-studios .claude/scripts/review-receipts.sh, review-scope.sh

## Links

- part of [Claude Code Game Studios](../repo/donchitos--claude-code-game-studios.md) (`repo:donchitos/claude-code-game-studios`): method:content-hash-receipts-for-incremental-review provenance names 'donchitos claude code game studios'
