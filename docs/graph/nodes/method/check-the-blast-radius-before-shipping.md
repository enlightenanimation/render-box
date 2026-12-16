# Check the blast radius before shipping

Method · `method:check-the-blast-radius-before-shipping`

Before finishing a shared change, list every user of it, name what could go wrong for each, state the one fact that makes it safe and check that fact directly.

- Source: https://github.com/fei2411/deepseek-bot/blob/75ad7f7bd45573c1ed2c9b58dcd41f790c9eb104/ds-bot/src/host/skills/catalog/blast-radius/SKILL.md
- First published 2026-10-07 (day; repository created on GitHub) · [source](https://api.github.com/repos/Fei-Craft/DS-Bot)
- Also called: blast radius
- 'blast radius' also names, in rank order: `method:carry-a-requirement-from-verifiable-expected-effect-to-evidenced-outcome`, `method:preview-a-risky-shell-command-in-a-pre-tool-hook`

## When to use

A change touches shared code, settings, data formats or behaviour for every user.

## Decide

Ship only when the safety fact has been checked, not assumed.

## Inputs

Diff, codebase search, saved data samples.

## Method

Search callers, readers, writers, tests and old data; list failure per user; write the safety fact; verify it with a search or run.

## Expected artifact

A short note naming dependents and the checked fact.

## Check

The checked fact is reproducible by someone else.

## Failure clue

Old saved data no longer loading; changed defaults.

## Provenance

fei2411/deepseek-bot ds-bot/src/host/skills/catalog/blast-radius/SKILL.md

## Links

- part of [DeepSeek-Bot](../repo/fei2411--deepseek-bot.md) (`repo:fei2411/deepseek-bot`): method:check-the-blast-radius-before-shipping provenance names 'fei2411 deepseek bot'
