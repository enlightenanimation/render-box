# Write a verified file-and-line fix brief

Method · `method:write-a-verified-file-and-line-fix-brief`

Turn a bug report, review findings or feature idea into an implementation prompt for a fresh agent session only after confirming each claim in the code and pinning exact files, lines and functions.

- Source: https://github.com/n1m21n/infinite/blob/39ec718d970ba72913176c8c6ee0b07e9a7e9381/.claude/skills/write-fix-brief/SKILL.md
- First published 2026-08-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/n1m21n/Infinite)
- Also called: fix brief, implementation prompt, triage
- 'triage' also names, in rank order: `method:groom-a-public-request-into-its-underlying-need`

## When to use

Raw findings or an idea need to become work for another agent.

## Decide

Reject claims the code does not support; never restate input at face value.

## Inputs

The report, the codebase.

## Method

Classify the request; investigate each claim; record evidence with file and line; drop or correct false claims; write the brief with scope, exact locations, the fix shape, tests and done checks.

## Expected artifact

A precise implementation prompt.

## Check

Every claim in the brief has a code citation.

## Failure clue

Briefs that repeat unverified review findings.

## Provenance

n1m21n/infinite .claude/skills/write-fix-brief/SKILL.md, .claude/agents/triage.md

## Links

- part of [Infinite](../repo/n1m21n--infinite.md) (`repo:n1m21n/infinite`): method:write-a-verified-file-and-line-fix-brief provenance names 'n1m21n infinite'
