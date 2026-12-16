# Coordinate role-specialist agents through one owner with a handoff contract

Method · `method:coordinate-role-specialist-agents-through-one-owner-with-a-handoff-contract`

A coordinator agent owns the human's request and delegates bounded tasks to researcher, writer and reviewer agents, each returning verifiable artifacts; specialists never loop on each other.

- Source: https://github.com/openclaw/openclaw/blob/a3c522651af3e6a1e92916c157bca27931b73d08/docs/reference/templates/roles/coordinator/workspace/AGENTS.md
- First published 2025-11-24 (day; repository created on GitHub) · [source](https://api.github.com/repos/openclaw/openclaw)
- Also called: chief of staff agent, multi-agent team, researcher writer reviewer, subagent spawn

## When to use

A task needs evidence gathering, drafting and independent review by separate agents.

## Decide

One coordinator is the single point of contact; each artifact has one owner; specialists do not delegate further.

## Inputs

Outcome, constraints, acceptance criteria, list of available specialist agents.

## Method

Coordinator states outcome and acceptance; looks up specialists; spawns each with objective, inputs, artifact path, verification step, limits and stop condition; runs independent tasks in parallel only when outputs do not conflict; routes every follow-up through itself; checks returned claims against cited evidence before reporting once.

## Expected artifact

One consolidated result citing each specialist's artifact, checks performed and remaining uncertainty.

## Check

Every specialist reply carries paths or links, the check it ran and stated uncertainty; coordinator re-verifies key claims.

## Failure clue

Two specialists editing the same artifact; reviewer silently rewriting; coordinator duplicating a blocked specialist's work.

## Provenance

repo:openclaw/openclaw docs/reference/templates/roles/*/workspace/AGENTS.md, docs/cli/agents.md, src/agents/subagents/spawn/subagent-system-prompt.ts

## Links

- part of [OpenClaw](../repo/openclaw--openclaw.md) (`repo:openclaw/openclaw`): method:coordinate-role-specialist-agents-through-one-owner-with-a-handoff-contract provenance names 'openclaw openclaw'

## Linked from

- [Coordinate read-only workers with one worktree-pinned writer](coordinate-read-only-workers-with-one-pinned-writer.md) (`method:coordinate-read-only-workers-with-one-pinned-writer`) alternative to this
