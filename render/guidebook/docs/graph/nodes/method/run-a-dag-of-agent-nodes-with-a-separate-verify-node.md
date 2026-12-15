# Run a DAG of agent nodes with a separate verify node

Method · `method:run-a-dag-of-agent-nodes-with-a-separate-verify-node`

Plan a large job as a validated graph of small nodes with dependencies and write scopes, run ready nodes in parallel on child agents, accept the goal by a distinct verify node, and repair failed nodes before reporting.

- Source: https://github.com/rlaope/oh-my-hermes/blob/e81ff2fc33afcd0282de64d82258d94419424f71/skills/dag-ulw/SKILL.md
- First published 2026-06-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/rlaope/oh-my-hermes)
- Also called: agent task graph, dag-ulw, parallel subagents

## When to use

A big multi-part job the person wants run end to end without steering.

## Decide

Small jobs (<=3 build, <=6 nodes, one light verify) run in fast mode where the parent settles the verify itself; full-suite work uses a normal run.

## Inputs

One-line goal, acceptance criteria naming the requested state, any accepted plan.

## Method

Define nodes (id, prompt, depends_on, write_scope, role build/baseline/verify/review) and fix every lint refusal before delegating; dispatch ready nodes in parallel; a verify node checks the goal, not that checks were run; repair and re-verify failed nodes.

## Expected artifact

Validated graph, node results and a verify verdict.

## Check

Verify node passes against the stated criteria; no overlapping write scopes.

## Failure clue

Delegating before the graph validates; criteria phrased as 'a check ran'.

## Provenance

rlaope/oh-my-hermes skills/dag-ulw/SKILL.md

## Links

- part of [oh-my-hermes](../repo/rlaope--oh-my-hermes.md) (`repo:rlaope/oh-my-hermes`): method:run-a-dag-of-agent-nodes-with-a-separate-verify-node provenance names 'rlaope oh my hermes'

## Linked from

- [Orchestrate subagents with a deterministic workflow script](orchestrate-subagents-with-a-deterministic-workflow-script.md) (`method:orchestrate-subagents-with-a-deterministic-workflow-script`) alternative to this
