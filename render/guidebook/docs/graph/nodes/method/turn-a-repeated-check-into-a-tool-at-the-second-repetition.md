# Turn a repeated check into a tool at the second repetition

Method · `method:turn-a-repeated-check-into-a-tool-at-the-second-repetition`

Write a script the moment a check repeats, reuse existing headless tools first, and turn eyeball judgements (looks, sounds, stays the same) into numbers.

- Source: https://github.com/n1m21n/infinite/blob/39ec718d970ba72913176c8c6ee0b07e9a7e9381/.claude/skills/tool-first/SKILL.md
- First published 2026-08-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/n1m21n/Infinite)
- Also called: measure instead of eyeball, script it, tool first

## When to use

A task repeats per file, node or commit, spans many items, or relies on visual judgement.

## Decide

Extend an existing tool before writing a new one.

## Inputs

The repeated check and available headless commands.

## Method

Inventory existing tools; at the second repetition write the script; output a measurable number per item; replace manual UI clicking with headless commands; fold the tool into the skill instead of a long manual procedure.

## Expected artifact

A reusable script with numeric output.

## Check

Running the tool reproduces the manual verdicts.

## Failure clue

Ten rounds of manual screenshots; procedures written as prose that a command could do.

## Provenance

n1m21n/infinite .claude/skills/tool-first/SKILL.md

## Links

- part of [Infinite](../repo/n1m21n--infinite.md) (`repo:n1m21n/infinite`): method:turn-a-repeated-check-into-a-tool-at-the-second-repetition provenance names 'n1m21n infinite'
