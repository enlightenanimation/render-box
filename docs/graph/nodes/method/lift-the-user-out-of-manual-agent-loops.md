# Lift the user out of manual agent loops

Method · `method:lift-the-user-out-of-manual-agent-loops`

Find loops where a person keeps acting as a step for agents (retrying, judging output, approving, carrying context, restarting the same task) and remove each by deleting a stale rule, changing a skill or instructions, or adding a check or schedule.

- Also called: automation of approvals, human in the loop audit, lifting loops

## When to use

A person notices they do the same manual step for agents repeatedly.

## Decide

Lift only steps that need no human judgement; keep real decisions with people.

## Inputs

Recent sessions and the person's repeated actions.

## Method

List repeated manual actions from sessions; classify each loop; for each propose the smallest change that removes it (rule deletion, skill edit, check, scheduled run); apply and watch whether the loop recurs.

## Expected artifact

A loop list with applied changes.

## Check

The person stops repeating the step in later sessions.

## Failure clue

Removing a judgement that needed a human.

## Provenance

MiniMax-AI/mcode-stack stacks/jiachen/skills/lifting-loops/SKILL.md

## Links

- part of [mcode-stack](../repo/minimax-ai--mcode-stack.md) (`repo:minimax-ai/mcode-stack`)
- uses [Turn a repeated review correction into an automatic check](turn-a-repeated-review-correction-into-an-automatic-check.md) (`method:turn-a-repeated-review-correction-into-an-automatic-check`)
