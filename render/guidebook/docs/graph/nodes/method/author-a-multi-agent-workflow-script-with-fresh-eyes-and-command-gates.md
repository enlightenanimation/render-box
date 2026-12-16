# Author a multi-agent workflow script with fresh eyes, typed results and command gates

Method · `method:author-a-multi-agent-workflow-script-with-fresh-eyes-and-command-gates`

Write a large agent job as a compiled workflow script: size the topology to the stakes, give every plan and draft a reviewer with no shared context, type each subagent result, gate loops on real commands, test pieces before submitting.

- Source: https://github.com/zai-org/zcode/blob/82a618d43999f50b22115cfba5d602ec2c6b9e8b/apps/zcode-cli/packages/dynamic-workflow/docs/analysis.md
- First published 2026-09-20 (day; repository created on GitHub) · [source](https://api.github.com/repos/zai-org/ZCode)
- Also called: CreateWorkflow, dynamic workflow, planner reviewer loop, subagent fan-out script, workflow holes
- 'dynamic workflow' also names, in rank order: `method:orchestrate-subagents-with-a-deterministic-workflow-script`

## When to use

A request needs many subagents (fan-out over files, plan-review rounds, long verification) rather than one delegation.

## Decide

Use a script only when one Agent call or a few lookups will not do; pipeline by default and join only where the next stage needs every item; put an independent check where a wrong claim would cost the user.

## Inputs

The task, the files or git range to fan over, the deterministic commands that decide success, the deliverable the user wants.

## Method

1) Decide size: how many subagents the stakes deserve. 2) Choose topology and which actors share context; every plan and draft gets a fresh-context reviewer. 3) Declare a typed result for each subagent. 4) Pull the world in (files, globs, git) explicitly. 5) Try each piece with a snippet evaluator before the full run. 6) Group stages into named phases; gate loops on commands that exit 0/1. 7) Leave tail holes when the shape is unknown and fill them as the run learns (propose, judge, then build). 8) Finish with a report saying what was verified and what was not.

## Expected artifact

A submitted workflow script whose run produces typed per-item results, a phase log and a verified final report.

## Check

The compiler and analyzer accept the script; each loop exit is a command result, not a model opinion; the report lists checks run versus skipped.

## Failure clue

Reviewers read the same context as the author and agree; untyped prose results that the next stage cannot parse; a loop that ends because a model said done.

## Provenance

https://github.com/zai-org/ZCode/tree/82a618d43999f50b22115cfba5d602ec2c6b9e8b/apps/zcode-cli/packages/bundled-skills/skills/dynamic-workflows/SKILL.md ; apps/zcode-cli/packages/dynamic-workflow/tests/workflows/ (planner-reviewer.ts, lean-prover-loop.ts)

## Links

- alternative to [Loop fresh agents until a round reports the goal met (Ralph loop)](loop-fresh-agents-until-a-round-reports-the-goal-met.md) (`method:loop-fresh-agents-until-a-round-reports-the-goal-met`): a compiled script with typed results and holes instead of an open loop of fresh agents
- part of [ZCode](../repo/zai-org--zcode.md) (`repo:zai-org/zcode`): method:author-a-multi-agent-workflow-script-with-fresh-eyes-and-command-gates provenance names 'zai org zcode'
