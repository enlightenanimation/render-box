# Write a project verification skill and feature map

Method · `method:write-a-project-verification-skill-and-feature-map`

For a project checked repeatedly, write a skill saying how to install, start and reach the real app, a map of user features, and how to walk each path while keeping re-checkable evidence.

- Also called: feature map, verification skill

## When to use

The same app will be verified across many changes or agents.

## Decide

Verify through the running app as a user would, with test data only.

## Inputs

Project files, sample data.

## Method

Run setup steps yourself noting fixes; list features; for each, write the walk and expected evidence; store as a skill.

## Expected artifact

A verification skill file plus feature map.

## Check

Another agent follows it cold and reproduces the evidence.

## Failure clue

Steps that only worked with the author's local state.

## Provenance

fei2411/deepseek-bot ds-bot/src/host/skills/catalog/verification-skill/SKILL.md

## Links

- part of [DeepSeek-Bot](../repo/fei2411--deepseek-bot.md) (`repo:fei2411/deepseek-bot`)
