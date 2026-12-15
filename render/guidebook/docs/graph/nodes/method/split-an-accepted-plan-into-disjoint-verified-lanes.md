# Split an accepted plan into disjoint verified lanes

Method · `method:split-an-accepted-plan-into-disjoint-verified-lanes`

Choose single-owner, ordered or parallel execution for an accepted plan; parallel lanes must have disjoint write scopes, their own acceptance criteria, verification commands and owner, with one active item at a time on a phase checklist.

- Source: https://github.com/rlaope/oh-my-hermes/blob/e81ff2fc33afcd0282de64d82258d94419424f71/.claude/agent-skills/ulw-work/references/dependency-topology.md
- First published 2026-06-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/rlaope/oh-my-hermes)
- Also called: parallel lanes, ultrawork, worktree lanes

## When to use

An accepted implementation plan large enough to parallelise.

## Decide

Conflicting writers go single-owner or ordered; no lane starts without an accepted plan.

## Inputs

Accepted plan, dependency topology.

## Method

Declare numbered phases (bootstrap, implement/verify/deliver per lane, independent review, evidence close); isolate lanes in worktrees; run each lane's verification; close with evidence and cleanup.

## Expected artifact

Per-lane results with verification output and a final gate.

## Check

Each lane's acceptance check passes and no two lanes touched the same files.

## Failure clue

Parallel writers on shared files; concurrency blurring who verified what.

## Provenance

rlaope/oh-my-hermes skills/ulw-work/SKILL.md

## Links

- part of [oh-my-hermes](../repo/rlaope--oh-my-hermes.md) (`repo:rlaope/oh-my-hermes`): method:split-an-accepted-plan-into-disjoint-verified-lanes provenance names 'rlaope oh my hermes'
