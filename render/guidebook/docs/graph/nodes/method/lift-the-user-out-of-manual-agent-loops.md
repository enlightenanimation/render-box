# Lift the user out of manual agent loops

Method · `method:lift-the-user-out-of-manual-agent-loops`

Find loops where a person keeps acting as a step for agents (retrying, judging output, approving, carrying context, restarting the same task) and remove each by deleting a stale rule, changing a skill or instructions, or adding a check or schedule.

- Source: https://github.com/minimax-ai/mcode-stack/blob/0db1b4fb3b6270e173080d87b72c28516b299ddd/stacks/jiachen/skills/lifting-loops/SKILL.md
- First published 2026-10-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/MiniMax-AI/mcode-stack)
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

- part of [mcode-stack](../repo/minimax-ai--mcode-stack.md) (`repo:minimax-ai/mcode-stack`): method:lift-the-user-out-of-manual-agent-loops provenance names 'minimax ai mcode stack'
- uses [Turn a repeated review correction into an automatic check](turn-a-repeated-review-correction-into-an-automatic-check.md) (`method:turn-a-repeated-review-correction-into-an-automatic-check`): read in minimax-ai/mcode-stack at 0db1b4fb3b62: stacks/jiachen/skills/lifting-loops/SKILL.md
