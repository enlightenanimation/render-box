# Check the blast radius before shipping

Method · `method:check-the-blast-radius-before-shipping`

Before finishing a shared change, list every user of it, name what could go wrong for each, state the one fact that makes it safe and check that fact directly.

- Also called: blast radius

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

- part of [DeepSeek-Bot](../repo/fei2411--deepseek-bot.md) (`repo:fei2411/deepseek-bot`)

## Linked from

- [Trace a reported bug to its shared helper before fixing](trace-a-reported-bug-to-its-shared-helper-before-fixing.md) (`method:trace-a-reported-bug-to-its-shared-helper-before-fixing`) alternative to this
