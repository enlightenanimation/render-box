# Answer a data question with saved SQLite queries and checks

Method · `method:answer-a-data-question-with-saved-sqlite-queries-and-checks`

Import CSVs with explicit typed mappings into SQLite, answer one question with saved SQL, keep check queries, and export portable results that reopen and rerun.

- Source: https://github.com/autonomous-ai/openharness/blob/3a347819fc7c4cd2089b728e0cc3d3d3670b15a2/store/agents/data-studio/AGENTS.md
- First published 2026-08-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/autonomous-ai/openharness)
- Also called: csv import, data analysis, repeatable analysis, sqlite
- 'sqlite' also names, in rank order: `tool:sqlite`

## When to use

A question over user CSVs must be rerunnable on the next file.

## Decide

Keep IDs as text, money as integer minor units, rates from matched totals.

## Inputs

CSV files, question, field meanings, units.

## Method

Write analysis.json (question, mappings, keys, joins, limits); load; write queries/*.sql and checks/*.sql; chart; export and reopen.

## Expected artifact

analysis.json, SQL files, exports.

## Check

All checks pass; export reopens with same numbers.

## Failure clue

Average of ratios, numeric-looking IDs losing zeros, implicit rounding.

## Provenance

github.com/autonomous-ai/openharness store/agents/data-studio

## Links

- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`): method:answer-a-data-question-with-saved-sqlite-queries-and-checks provenance names 'autonomous ai openharness'
- uses [SQLite](../tool/sqlite.md) (`tool:sqlite`): method:answer-a-data-question-with-saved-sqlite-queries-and-checks summary names 'sqlite'
