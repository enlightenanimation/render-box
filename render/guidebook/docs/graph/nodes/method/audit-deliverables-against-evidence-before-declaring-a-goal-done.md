# Audit deliverables against evidence before declaring a goal done

Method · `method:audit-deliverables-against-evidence-before-declaring-a-goal-done`

Before an autonomous agent marks a goal complete, map the objective to concrete deliverables, bind each to fresh evidence from the current state, and run consistency, scope and full-module test checks.

- Source: https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/coding-agent/src/prompts/goals/goal-continuation.md
- First published 2025-12-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/can1357/oh-my-pi)
- Also called: definition of done, goal mode, prewalk checklist
- 'definition of done' also names, in rank order: `method:self-contained-agent-work-order-with-step-zero-remeasure`, `method:carry-a-requirement-from-verifiable-expected-effect-to-evidenced-outcome`

## When to use

An agent runs toward a persistent objective across turns and is about to report completion.

## Decide

Completion needs a deliverable-by-deliverable audit of the current state; never shrink the objective to a finished subset.

## Inputs

The objective, token and time budget, the working tree.

## Method

List deliverables (files, behaviours, tests, gates, artifacts). For each, read the actual file or run the command now; do not trust earlier memory. Verification scope must match the claim scope. Then check: every duplicate call site got the same change; the diff is minimal; the whole test module passes, not only the target test. Only then complete.

## Expected artifact

A completion report with evidence per deliverable.

## Check

Re-run the evidence commands; look for sibling call sites that were not updated.

## Failure clue

Goal declared done on a narrower subset, or a sibling test broken by the fix.

## Provenance

https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/coding-agent/src/prompts/goals/goal-continuation.md ; packages/coding-agent/src/prompts/system/prewalk-checklist.md

## Links

- part of [oh-my-pi](../repo/can1357--oh-my-pi.md) (`repo:can1357/oh-my-pi`): method:audit-deliverables-against-evidence-before-declaring-a-goal-done provenance names 'can1357 oh my pi'

## Linked from

- [Agent scope-discipline task suite](../verifier/agent-scope-discipline-tasks.md) (`verifier:agent-scope-discipline-tasks`) verifies this
