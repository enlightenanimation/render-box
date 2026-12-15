# Draft with full context, then review with fresh subagents

Method · `method:draft-with-full-context-then-review-with-fresh-subagents`

Have one agent draft a plan with all context, then hand only the draft to new subagents with no shared history to review it.

- Source: https://github.com/google/elephant-goldfish-model/blob/5c230f522a840bbdfdf4efdaa1bdfc5cb4cef803/docs/claude.md
- First published 2026-09-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/google/elephant-goldfish-model)
- Also called: fresh context review, independent reviewer
- 'fresh context review' also names, in rank order: `method:review-a-diff-intent-blind-in-a-fresh-context`
- 'independent reviewer' also names, in rank order: `method:director-review-rounds-on-contact-sheets-then-on-the-exported-video`

## When to use

A plan, spec or shot card is about to drive costly work and its author may be anchored on its own assumptions.

## Decide

Separate the drafter (full context) from reviewers (draft only, fresh context).

## Inputs

Project context; the drafted spec.

## Method

Drafter writes the spec; spawn reviewers seeded only with the spec and the goal; collect their objections; drafter revises; repeat once.

## Expected artifact

A revised spec plus a list of reviewer findings and how each was settled.

## Check

Every reviewer finding is either fixed in the spec or answered with a reason.

## Failure clue

Reviewers echo the drafter's wording, a sign context leaked into them.

## Provenance

repo:google/elephant-goldfish-model; saved reference

## Links

- cites [Elephant-Goldfish Model](../repo/google--elephant-goldfish-model.md) (`repo:google/elephant-goldfish-model`): method:draft-with-full-context-then-review-with-fresh-subagents provenance names 'google elephant goldfish model'

## Linked from

- [Attack a proposal with independent seats, then distill](attack-a-proposal-with-independent-seats-then-distill.md) (`method:attack-a-proposal-with-independent-seats-then-distill`) alternative to this
