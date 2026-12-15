# Write a project verification skill and feature map

Method · `method:write-a-project-verification-skill-and-feature-map`

For a project checked repeatedly, write a skill saying how to install, start and reach the real app, a map of user features, and how to walk each path while keeping re-checkable evidence.

- Source: https://github.com/3dstreet/3dstreet/blob/b20637533c8db7c27953c3304f5c0e799afc29ec/.claude/skills/verify/SKILL.md
- First published 2017-06-23 (day; repository created on GitHub) · [source](https://api.github.com/repos/3DStreet/3dstreet)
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

- part of [3dstreet](../repo/3dstreet--3dstreet.md) (`repo:3dstreet/3dstreet`): graph-locators.json: definition read in 3dstreet/3dstreet at b20637533c8db7c27953c3304f5c0e799afc29ec, .claude/skills/verify/SKILL.md
- part of [DeepSeek-Bot](../repo/fei2411--deepseek-bot.md) (`repo:fei2411/deepseek-bot`): method:write-a-project-verification-skill-and-feature-map provenance names 'fei2411 deepseek bot'
