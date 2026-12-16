# Give skills scripted fact tables instead of having the model read every file

Method · `method:replace-model-document-reads-with-deterministic-fact-scripts`

Where a skill would open many files to count, check sections or compute dates, run a small script that prints a table (section present/missing, statuses, counts, IDs); the model reasons over the table and cannot hallucinate a missing section.

- Source: https://github.com/donchitos/claude-code-game-studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/docs/context-management.md
- First published 2026-02-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/Donchitos/Claude-Code-Game-Studios)
- Also called: deterministic checks for agents, fact scripts, structure check

## When to use

An agent skill repeatedly greps or reads whole documents to extract a few facts.

## Decide

Move counting, presence checks and arithmetic into scripts; keep judgement in the model.

## Inputs

Document folders (design docs, ADRs, stories, bugs), required section lists.

## Method

1. List the facts the skill needs. 2. Write one script per fact family printing TSV rows with FOUND/EMPTY/ABSENT style values. 3. Inject the output into the skill before the model reads it. 4. Let the model act only on rows.

## Expected artifact

Short tables (ADR status and dependency order, GDD section presence, story readiness lint, artifact checks).

## Check

Delete a required section from a test doc: the script reports it missing every time.

## Failure clue

Model reports a section missing that exists: it still read text instead of the table.

## Provenance

donchitos/claude-code-game-studios .claude/scripts/gdd-structure-check.sh, adr-status.sh, inputs-check.sh, artifact-check.sh, story-facts.sh

## Links

- part of [Claude Code Game Studios](../repo/donchitos--claude-code-game-studios.md) (`repo:donchitos/claude-code-game-studios`): method:replace-model-document-reads-with-deterministic-fact-scripts provenance names 'donchitos claude code game studios'
