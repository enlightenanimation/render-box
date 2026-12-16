# Derive a personal skill from the user's own history

Method · `method:derive-a-personal-skill-from-the-users-own-history`

Inventory the user's past sessions and outputs, find recurring choices with evidence, and write them as a reusable skill instead of deciding their preferences in advance.

- Source: https://github.com/thu-maic/openmaic/blob/1e614b3d203abe1058fa049a56866b15d201429c/CHANGELOG.md
- First published 2026-03-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/THU-MAIC/OpenMAIC)
- Also called: learn from history, personal skill, skill authoring
- 'skill authoring' also names, in rank order: `method:article-prompts-to-skills`, `method:write-host-neutral-agent-skills`

## When to use

A user asks to turn their past work into a personal reusable skill.

## Decide

Keep only patterns backed by several items of evidence; ask when evidence conflicts.

## Inputs

Search tools over past classrooms and chats.

## Method

List all history with empty queries, paging fully; read candidates; extract recurring decisions with citations; draft the skill; confirm with the user.

## Expected artifact

A skill file whose rules each cite past examples.

## Check

Each rule traces to at least one past item.

## Failure clue

Generic best practice presented as the user's preference.

## Provenance

thu-maic/openmaic skills/agent-runtime/build-personal-skill/SKILL.md

## Links

- alternative to [Extract and consolidate durable agent memories](extract-and-consolidate-durable-agent-memories.md) (`method:extract-and-consolidate-durable-agent-memories`): writes a skill file from cited history rather than memory entries
- part of [OpenMAIC](../repo/thu-maic--openmaic.md) (`repo:thu-maic/openmaic`): method:derive-a-personal-skill-from-the-users-own-history provenance names 'thu maic openmaic'
