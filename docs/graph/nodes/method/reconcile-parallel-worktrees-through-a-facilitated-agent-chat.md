# Reconcile parallel worktrees through a facilitated agent chat

Method · `method:reconcile-parallel-worktrees-through-a-facilitated-agent-chat`

Each git worktree or PR joins one shared markdown chat as its own agent; a facilitator runs rounds where they compare changes and agree one consolidation plan, read-only until the plan is accepted.

- Source: https://github.com/thedotmack/claude-mem/blob/0714da95abbb43b5158215275f6e5583562152e8/plugin/skills/standup/SKILL.md
- Also called: branch agents, standup, worktree consolidation

## When to use

Several branches or agent sessions changed overlapping code and must be merged into one.

## Decide

Let branch agents argue from their own diffs in rounds; the facilitator only convenes and records.

## Inputs

List of worktrees or PRs; a shared markdown file.

## Method

1) Open the shared chat file and seat one agent per worktree with its diff summary. 2) Run rounds: each states what it changed and why, then responds to conflicts. 3) The facilitator records agreements and open conflicts. 4) End with one consolidation plan naming which hunk wins. 5) Apply in one consolidated worktree.

## Expected artifact

A consolidation plan and one merged worktree.

## Check

Every changed file in any branch appears in the plan with a decision.

## Failure clue

Agents editing during the chat, or a plan that silently drops a branch's change.

## Provenance

https://github.com/thedotmack/claude-mem/blob/0714da95abbb43b5158215275f6e5583562152e8/plugin/skills/standup/SKILL.md

## Links

- alternative to [Split an accepted plan into disjoint verified lanes](split-an-accepted-plan-into-disjoint-verified-lanes.md) (`method:split-an-accepted-plan-into-disjoint-verified-lanes`): reconciles after divergence instead of splitting before work
- part of [claude-mem](../repo/thedotmack--claude-mem.md) (`repo:thedotmack/claude-mem`)
