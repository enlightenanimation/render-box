# Draft with full context, then review with fresh subagents

Method · `method:draft-with-full-context-then-review-with-fresh-subagents`

Have one agent draft a plan with all context, then hand only the draft to new subagents with no shared history to review it.

- Also called: fresh context review, independent reviewer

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

repo:google/elephant-goldfish-model; post:2117119514454172050

## Links

- cites [Elephant-Goldfish Model](../repo/google--elephant-goldfish-model.md) (`repo:google/elephant-goldfish-model`)

## Linked from

- [Attack a proposal with independent seats, then distill](attack-a-proposal-with-independent-seats-then-distill.md) (`method:attack-a-proposal-with-independent-seats-then-distill`) alternative to this
- [Author a multi-agent workflow script with fresh eyes, typed results and command gates](author-a-multi-agent-workflow-script-with-fresh-eyes-and-command-gates.md) (`method:author-a-multi-agent-workflow-script-with-fresh-eyes-and-command-gates`) uses this
- [Critic agent that judges against owner standards but never authorises](critic-agent-that-judges-against-owner-standards-but-never-authorises.md) (`method:critic-agent-that-judges-against-owner-standards-but-never-authorises`) alternative to this
- [Fan out bounded reviewers and reconcile structured findings](fan-out-bounded-reviewers-and-reconcile-structured-findings.md) (`method:fan-out-bounded-reviewers-and-reconcile-structured-findings`) alternative to this
- [Keep a contract README per directory: interface, invariants, side effects](keep-a-contract-readme-per-directory.md) (`method:keep-a-contract-readme-per-directory`) uses this
- [Run each plan task through implementer, spec-review and quality-review subagents](run-each-plan-task-through-implementer-spec-review-and-quality-review-subagents.md) (`method:run-each-plan-task-through-implementer-spec-review-and-quality-review-subagents`) uses this
