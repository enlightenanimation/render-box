# Consolidate agent memory in a scheduled dream pass

Method · `method:consolidate-agent-memory-in-a-scheduled-dream-pass`

Periodically run an agent over its own memory folder: orient on the index, gather recent signal from session logs and narrow transcript greps, merge into topic files, fix contradicted facts, and prune the index under a size cap.

- Source: https://github.com/zai-org/zcode/blob/82a618d43999f50b22115cfba5d602ec2c6b9e8b/apps/zcode-cli/packages/core/tests/fixtures/memory/dream-prompt.md
- First published 2026-09-20 (day; repository created on GitHub) · [source](https://api.github.com/repos/zai-org/ZCode)
- Also called: MEMORY.md index pruning, auto memory, dream memory consolidation, memory extraction subagent

## When to use

An agent keeps file memory across sessions and the files drift, duplicate or grow past what fits in context.

## Decide

Merge into existing topic files before creating new ones; delete facts that today's evidence disproves; keep the index an index.

## Inputs

Memory directory with an index file, recent session logs, transcript JSONL files.

## Method

1) Orient: list the memory folder, read the index, skim topic files. 2) Gather: read the last few days of session logs; grep transcripts only for terms already suspected to matter. 3) Consolidate: update or create topic files, turn relative dates into absolute ones, remove contradicted facts at the source. 4) Prune: keep the index under a line and byte cap, one short line per entry. A separate light extraction subagent can update memory from the last couple of messages between dreams.

## Expected artifact

Updated topic files and an index under its cap.

## Check

Index within its line/byte limits; no two topic files on the same subject; spot-check a corrected fact against the code.

## Failure clue

The index becomes a dump; near-duplicate topic files; relative dates that lose meaning; whole transcripts read into context.

## Provenance

https://github.com/zai-org/ZCode/tree/82a618d43999f50b22115cfba5d602ec2c6b9e8b/apps/zcode-cli/packages/core/tests/fixtures/memory/dream-prompt.md ; extraction-prompt.md

## Links

- part of [ZCode](../repo/zai-org--zcode.md) (`repo:zai-org/zcode`): method:consolidate-agent-memory-in-a-scheduled-dream-pass provenance names 'zai org zcode'
