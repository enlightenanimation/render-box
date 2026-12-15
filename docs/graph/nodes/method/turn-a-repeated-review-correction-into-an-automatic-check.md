# Turn a repeated review correction into an automatic check

Method · `method:turn-a-repeated-review-correction-into-an-automatic-check`

When the same correction is made on agent output more than once, encode it as a test, lint rule, hook, CI step or project rule so it stops coming back, and watch whether review capacity keeps up with output.

- Source: https://github.com/minimax-ai/mcode-stack/blob/0db1b4fb3b6270e173080d87b72c28516b299ddd/stacks/ronny/skills/taste-to-checks/SKILL.md
- First published 2026-10-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/MiniMax-AI/mcode-stack)
- Also called: encode review feedback, lint rule from review, review capacity, taste to checks

## When to use

Reviewers keep correcting agents on the same mistake, or finished work piles up faster than it can be reviewed.

## Decide

Prefer the most mechanical enforcement that catches it; tighten checks or run fewer sessions rather than adding parallel work.

## Inputs

Recurring correction examples, available enforcement points.

## Method

Name the rule precisely with a bad and good example; choose the enforcement (test, lint, hook, CI, rule file); add it with a failing example proving it fires; record it; check review backlog and reduce parallel sessions if it grows.

## Expected artifact

A check that fails on the old mistake.

## Check

The check fires on the recorded bad example and passes the good one.

## Failure clue

Rules that exist only in someone's memory; checks nobody runs.

## Provenance

MiniMax-AI/mcode-stack stacks/ronny/skills/{taste-to-checks,review-capacity-check}/SKILL.md

## Links

- part of [mcode-stack](../repo/minimax-ai--mcode-stack.md) (`repo:minimax-ai/mcode-stack`): method:turn-a-repeated-review-correction-into-an-automatic-check provenance names 'minimax ai mcode stack'

## Linked from

- [Lift the user out of manual agent loops](lift-the-user-out-of-manual-agent-loops.md) (`method:lift-the-user-out-of-manual-agent-loops`) uses this
