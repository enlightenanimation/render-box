# Ask only open decisions in one numbered round

Method · `method:ask-only-open-decisions-in-one-numbered-round`

Before a long task, find facts yourself, then ask the person only the undecided choices in one numbered list, each with a recommended answer, and write the goal with checks and stages.

- Source: https://github.com/fei2411/deepseek-bot/blob/75ad7f7bd45573c1ed2c9b58dcd41f790c9eb104/ds-bot/src/host/skills/goal-grill/SKILL.md
- First published 2026-10-07 (day; repository created on GitHub) · [source](https://api.github.com/repos/Fei-Craft/DS-Bot)
- Also called: goal grill, sharpen the ask

## When to use

A long-running or costly task starts from a vague request.

## Decide

Spend the person's time only on decisions you cannot look up.

## Inputs

Request, files, history.

## Method

Research; restate as a result; list scope edges; ask numbered open decisions with recommendations once; write goal with acceptance checks.

## Expected artifact

A goal statement with done-conditions and stages.

## Check

Every question asked was not answerable from files.

## Failure clue

Many rounds of questions; scope growing instead of deepening.

## Provenance

fei2411/deepseek-bot ds-bot/src/host/skills/goal-grill/SKILL.md; catalog/sharpen-ask/SKILL.md

## Links

- part of [DeepSeek-Bot](../repo/fei2411--deepseek-bot.md) (`repo:fei2411/deepseek-bot`): method:ask-only-open-decisions-in-one-numbered-round provenance names 'fei2411 deepseek bot'
