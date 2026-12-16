# Prototype one mechanic question with keep and kill signals

Method · `method:prototype-one-mechanic-question-with-keep-kill-signals`

Write a one-question brief with the core verb, keep and kill signals and a timebox; build a throwaway greybox in a contained folder with a debug HUD; have the user play; record keep, kill or retune.

- Source: https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/38c4a0267b7fc7e454a53186992ba30d209f04ac/skills/workflows/prototype-fast/SKILL.md
- First published 2026-06-24 (day; repository created on GitHub) · [source](https://api.github.com/repos/gamedev-skills/awesome-gamedev-agent-skills)
- Also called: greybox mechanic, is it fun, keep kill retune, rapid prototype

## When to use

Someone wants to know quickly whether a mechanic or idea is worth building.

## Decide

One question per prototype; default to throwaway code; the player's report decides.

## Inputs

An idea, an engine, about an hour.

## Method

Write the brief to a prototypes folder and confirm it. Hard-code values in one file, isolated from the main game. Greybox everything except the verb; add a debug HUD that exposes the tuning numbers. Ask the user to play and report against the signals. Write the decision back to the brief.

## Expected artifact

A playable greybox and a written keep, kill or retune decision.

## Check

The brief's keep or kill signal is observed in the playtest.

## Failure clue

A prototype testing several questions, or prototype code that drifts into the shipping codebase.

## Provenance

https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/38c4a0267b7fc7e454a53186992ba30d209f04ac/skills/workflows/prototype-fast/SKILL.md

## Links

- part of [Awesome GameDev Agent Skills](../repo/gamedev-skills--awesome-gamedev-agent-skills.md) (`repo:gamedev-skills/awesome-gamedev-agent-skills`): method:prototype-one-mechanic-question-with-keep-kill-signals provenance names 'gamedev skills awesome gamedev agent skills'
