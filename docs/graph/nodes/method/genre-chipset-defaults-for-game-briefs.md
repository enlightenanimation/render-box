# Seed a game brief from per-genre default sheets

Method · `method:genre-chipset-defaults-for-game-briefs`

One sheet per genre holds camera, first-minute defaults, feel rules with reasons and break-it-when conditions, variants and what a first build must not attempt; mashups split systems between parent genres.

- Source: https://github.com/donchitos/claude-code-game-studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/docs/templates/game-brief.md
- First published 2026-02-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/Donchitos/Claude-Code-Game-Studios)
- Also called: game feel defaults, genre chipsets, genre mashup seam

## When to use

Turning a vague game idea into a buildable first-minute brief for an agent.

## Decide

Match genres by meaning, take their defaults unless the person’s words break them, and say plainly what is not tested yet.

## Inputs

The person’s idea, the genre sheets, research sources keyed per line.

## Method

1. Match the idea to one or more genre sheets. 2. Copy camera and card defaults into the brief. 3. Apply feel rules unless a break-it-when condition holds. 4. For a mashup, assign each system to one parent and design the seam where one parent’s verb changes the other’s system. 5. Push later systems to change, grow or feature steps.

## Expected artifact

A one-page brief whose first minute ends on the core feel or mashup seam.

## Check

Every feel rule in the brief traces to a sheet line or to the person’s words.

## Failure clue

Brief promises deep simulation or online play that the sheet marks not tested or needs a server.

## Provenance

donchitos/claude-code-game-studios .claude/genres/chipsets.yaml, chipsets/*.md, mashups.md

## Links

- part of [Claude Code Game Studios](../repo/donchitos--claude-code-game-studios.md) (`repo:donchitos/claude-code-game-studios`): method:genre-chipset-defaults-for-game-briefs provenance names 'donchitos claude code game studios'

## Linked from

- [Build a playable browser game from a one-page brief, then change or grow it](one-shot-browser-game-from-a-brief.md) (`method:one-shot-browser-game-from-a-brief`) uses this
