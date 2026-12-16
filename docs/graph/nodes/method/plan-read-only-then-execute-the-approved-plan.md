# Plan read-only, then execute the approved plan

Method · `method:plan-read-only-then-execute-the-approved-plan`

Put the agent in a read-only mode where it may only write a plan file, have the person approve it, then execute with subagents that each receive the approved plan as reference.

- Source: https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/coding-agent/src/prompts/system/plan-mode-active.md
- First published 2025-12-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/can1357/oh-my-pi)
- Also called: plan mode
- 'plan mode' also names, in rank order: `method:ask-async-questions-and-proceed-on-revisable-assumptions`

## When to use

A change is large or risky enough that the person should approve the approach first.

## Decide

No working-tree writes or state-changing commands until approval; one canonical plan file.

## Inputs

The request, the repository, a session-local plan path.

## Method

Explore read-only, write the plan to a session-local file, submit it for approval; on approval the plan is attached to every worker's prompt; on rejection, revise; compaction keeps the plan reference.

## Expected artifact

An approved plan file and its execution.

## Check

Check that no files changed during planning; diff execution against the plan's steps.

## Failure clue

Plan mode leaks writes, or workers ignore the plan's decisions.

## Provenance

https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/packages/coding-agent/src/prompts/system/plan-mode-active.md

## Links

- part of [oh-my-pi](../repo/can1357--oh-my-pi.md) (`repo:can1357/oh-my-pi`): method:plan-read-only-then-execute-the-approved-plan provenance names 'can1357 oh my pi'
