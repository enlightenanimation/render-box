# Hold agent context prose to a measured budget by deleting first

Method · `method:hold-agent-context-prose-to-a-measured-budget-by-deleting-first`

Measure the prose an agent loads (docs, comments) with a script and keep it under a target; cut narrative history, second copies of a law, comments that restate code and closing summaries before compressing wording.

- Source: https://github.com/trinity-works/frostwind/blob/537ed51d215096df54ab45770f4f811481a2986b/.claude/rules/caveman.md
- First published 2026-11-19 (day; repository created on GitHub) · [source](https://api.github.com/repos/trinity-works/frostwind)
- Also called: caveman, context budget, prose budget

## When to use

Agent instruction and doc files keep growing and cost context every session.

## Decide

Deletion is the lever; compression of wording saves at most about a tenth.

## Inputs

Context-stat script; the docs and comments in scope.

## Method

1) Run the context measure. 2) Delete history narration, duplicate laws, code-restating comments and announcements. 3) Keep measured numbers, drop tense. 4) Re-measure and keep the number in the test.

## Expected artifact

Smaller loaded prose with the same laws.

## Check

The context test passes with a lower count; no law lost (owners still cite it).

## Failure clue

Deleting the only copy of a law while cutting duplicates.

## Provenance

https://github.com/trinity-works/frostwind/blob/537ed51d215096df54ab45770f4f811481a2986b/.claude/rules/caveman.md

## Links

- part of [Frostwind](../repo/trinity-works--frostwind.md) (`repo:trinity-works/frostwind`): method:hold-agent-context-prose-to-a-measured-budget-by-deleting-first provenance names 'trinity works frostwind'
