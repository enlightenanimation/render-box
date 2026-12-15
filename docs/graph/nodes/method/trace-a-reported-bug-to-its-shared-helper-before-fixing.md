# Trace a reported bug to its shared helper before fixing

Method · `method:trace-a-reported-bug-to-its-shared-helper-before-fixing`

Before fixing a reported bug, answer a fixed set of impact questions: owning unit, the logic actually at fault, other callers, silently degraded siblings, repeated pattern, platform differences, loopholes the fix opens, when it began, and why tests missed it.

- Source: https://github.com/n1m21n/infinite/blob/39ec718d970ba72913176c8c6ee0b07e9a7e9381/.claude/skills/bug-blast-radius/SKILL.md
- First published 2026-08-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/n1m21n/Infinite)
- Also called: bug blast radius, impact analysis, nine questions

## When to use

A user shows a bug, crash, trace or wrong output.

## Decide

Fix the shared helper or pattern, not only the surface where it showed.

## Inputs

Bug report, codebase, test harness.

## Method

Answer each question with file and line evidence; list all callers of the faulty logic; grep for the same shape elsewhere; check each platform path; check the fix against documented invariants; note the introducing change and the missing test; output an analysis, then a fix plan.

## Expected artifact

Written impact analysis with evidence.

## Check

Every question answered with evidence; missing test added with the fix.

## Failure clue

Fix applied only where the screenshot pointed; same bug returns via a sibling caller.

## Provenance

n1m21n/infinite .claude/skills/bug-blast-radius/SKILL.md

## Links

- part of [Infinite](../repo/n1m21n--infinite.md) (`repo:n1m21n/infinite`): method:trace-a-reported-bug-to-its-shared-helper-before-fixing provenance names 'n1m21n infinite'
