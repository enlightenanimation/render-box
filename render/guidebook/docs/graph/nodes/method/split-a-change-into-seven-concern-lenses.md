# Split a change into seven concern lenses

Method · `method:split-a-change-into-seven-concern-lenses`

Classify a request along structure, execution, data and state, UI, platform, performance and correctness lenses (primary, touched, clear with evidence) to decide which checks and skills a change needs, or walk a system lens by lens at increasing zoom.

- Source: https://github.com/n1m21n/infinite/blob/39ec718d970ba72913176c8c6ee0b07e9a7e9381/.claude/skills/codebase-lenses/SKILL.md
- First published 2026-08-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/n1m21n/Infinite)
- Also called: codebase lenses, concern map, deep dive

## When to use

Planning a non-trivial change or a deep dive.

## Decide

Each lens marked primary, touched or clear; clear needs stated evidence.

## Inputs

The request, the codebase map.

## Method

Run each lens trigger questions; mark lenses; load the skills owning each touched lens; for deep dives zoom from system to code per lens.

## Expected artifact

A lens map that routes to skills and checks.

## Check

No lens left unmarked; clear lenses cite evidence.

## Failure clue

Only the obvious lens examined; platform or state effects found after merge.

## Provenance

n1m21n/infinite .claude/skills/codebase-lenses/SKILL.md and lenses/*.md

## Links

- part of [Infinite](../repo/n1m21n--infinite.md) (`repo:n1m21n/infinite`): method:split-a-change-into-seven-concern-lenses provenance names 'n1m21n infinite'
