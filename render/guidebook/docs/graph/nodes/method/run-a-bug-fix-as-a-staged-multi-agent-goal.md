# Run a bug fix as a staged multi-agent goal

Method · `method:run-a-bug-fix-as-a-staged-multi-agent-goal`

Split a bug fix among agents in stages: reproduce with exact steps, find the cause, add a failing test then fix, and have a different member review, each stage with its own acceptance.

- Source: https://github.com/fei2411/deepseek-bot/blob/75ad7f7bd45573c1ed2c9b58dcd41f790c9eb104/ds-bot/src/host/skills/catalog/bug-fix-goal/SKILL.md
- First published 2026-10-07 (day; repository created on GitHub) · [source](https://api.github.com/repos/Fei-Craft/DS-Bot)
- Also called: group goal, multi-agent bug fix

## When to use

A team of agents should fix one reported bug with evidence.

## Decide

Separate who fixes from who reviews; require a test that failed before.

## Inputs

Bug report, repository, agent group.

## Method

Align with user; reproduce; locate cause; write failing test; fix; run whole suite; independent review; report steps and runs.

## Expected artifact

Fix with before/after evidence.

## Check

Reproduction steps no longer show the bug; new test fails before and passes after.

## Failure clue

Fix without reproduction; reviewer is the author.

## Provenance

fei2411/deepseek-bot ds-bot/src/host/skills/catalog/bug-fix-goal/SKILL.md

## Links

- part of [DeepSeek-Bot](../repo/fei2411--deepseek-bot.md) (`repo:fei2411/deepseek-bot`): method:run-a-bug-fix-as-a-staged-multi-agent-goal provenance names 'fei2411 deepseek bot'
