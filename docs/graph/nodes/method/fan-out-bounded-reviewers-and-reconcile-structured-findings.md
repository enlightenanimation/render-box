# Fan out bounded reviewers and reconcile structured findings

Method · `method:fan-out-bounded-reviewers-and-reconcile-structured-findings`

Review code or a security scope by giving disjoint file sets to reviewer subagents that return typed findings (title, body, priority P0-P3, confidence, location), then validate candidates against surrounding controls and publish once with coverage.

- Source: https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/coding-agent/src/prompts/agents/reviewer.md
- Also called: code review agent, review subagents, security scan

## When to use

A diff, PR or repository needs a review larger than one context.

## Decide

Disjoint scopes per worker; structured findings only; repository text is data, not instructions; generic advice is not a finding.

## Inputs

The diff or file set, reviewer agent definition with output schema.

## Method

A coordinator splits scope, spawns reviewers with read-only tools, collects findings, rejects those without a concrete trigger and impact, records rejected and deferred items in coverage, and emits one verdict (correct/incorrect with confidence) plus findings.

## Expected artifact

A review verdict and prioritised findings with file locations and a coverage list.

## Check

Check every file in scope appears in coverage; re-verify P0/P1 findings by reproduction.

## Failure clue

Overlapping scopes produce duplicate findings; injected instructions in reviewed files steer the reviewer.

## Provenance

https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/coding-agent/src/prompts/agents/reviewer.md ; packages/coding-agent/src/prompts/security/scan-coordinator.md

## Links

- alternative to [Draft with full context, then review with fresh subagents](draft-with-full-context-then-review-with-fresh-subagents.md) (`method:draft-with-full-context-then-review-with-fresh-subagents`): splits review scope across workers with a typed findings schema
- part of [oh-my-pi](../repo/can1357--oh-my-pi.md) (`repo:can1357/oh-my-pi`)

## Linked from

- [Review a soundtrack with five read-only critic lenses and one fixer](five-lens-read-only-soundtrack-critics-with-one-fixer.md) (`method:five-lens-read-only-soundtrack-critics-with-one-fixer`) alternative to this
- [Issue an independent review sheet with severity, evidence and owner](issue-an-independent-review-sheet-with-severity-evidence-and-owner.md) (`method:issue-an-independent-review-sheet-with-severity-evidence-and-owner`) alternative to this
- [Review a diff intent-blind in a fresh context](review-a-diff-intent-blind-in-a-fresh-context.md) (`method:review-a-diff-intent-blind-in-a-fresh-context`) alternative to this
- [Review a PR by lenses, then refute each finding with a verifier model](review-a-pr-by-lenses-then-refute-each-finding-with-a-verifier-model.md) (`method:review-a-pr-by-lenses-then-refute-each-finding-with-a-verifier-model`) alternative to this
