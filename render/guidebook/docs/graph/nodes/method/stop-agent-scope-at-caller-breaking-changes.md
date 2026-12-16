# Let an agent finish local changes and pause only at caller-breaking scope

Method · `method:stop-agent-scope-at-caller-breaking-changes`

A worker carries focused changes through checks and review without size limits, and pauses with an honest draft only when callers break, module roles change or approaches keep failing.

- Source: https://github.com/deepseek-ai/dsh-superagent-prototype/blob/8c32a9dc5d72c033816c6a8110b37f40cf94fba4/prompts/team/scope.md
- First published 2026-10-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/deepseek-ai/dsh-superagent-prototype)
- Also called: agent scope policy, draft PR on blocker, when should an agent stop

## When to use

An autonomous coding agent must decide whether to keep going or stop and ask.

## Decide

Size, file count and failing tests are not reasons to stop; changed public interfaces, module responsibilities, coordinated multi-module redesign, open design direction or repeated failure are.

## Inputs

Original request, code inspection result, check results.

## Method

1) Recheck the original request and design standard; orchestrator acceptance is not proof. 2) Fix and validate ordinary defects. 3) If the change breaks caller expectations or needs a design decision, name the interface and impact. 4) Keep useful partial work as an explicitly incomplete draft PR with real check results; never fabricate a PR. 5) Resume by itself when a later human message resolves the blocker within scope.

## Expected artifact

Either a finished, checked PR or a labelled incomplete draft naming the blocker.

## Check

Paused tickets name a concrete interface or prerequisite; finished ones show passing checks.

## Failure clue

Agent stops because a diff is 'large'; agent silently redesigns styling from subjective feedback; empty draft PRs.

## Provenance

https://github.com/deepseek-ai/dsh-superagent-prototype (prompts/team/scope.md, prompts/work.md)

## Links

- part of [dsh-superagent](../repo/deepseek-ai--dsh-superagent-prototype.md) (`repo:deepseek-ai/dsh-superagent-prototype`): method:stop-agent-scope-at-caller-breaking-changes provenance names 'deepseek ai dsh superagent prototype'

## Linked from

- [Before/after UI captures and a small-PR auto-merge gate](../verifier/before-after-ui-evidence-and-small-pr-merge-gate.md) (`verifier:before-after-ui-evidence-and-small-pr-merge-gate`) verifies this
