# Write per-asset specs with generation prompts from the design docs

Method · `method:asset-spec-with-generation-prompts`

Build an inventory of entities and screens from design docs, then for each asset write a spec (purpose, size, format, palette, budget, references) plus an image-generation prompt, reviewed by art-direction and technical-art lenses.

- Source: https://github.com/donchitos/claude-code-game-studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/skills/asset-spec/SKILL.md
- First published 2026-02-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/Donchitos/Claude-Code-Game-Studios)
- Also called: asset inventory, asset spec, generation prompt sheet

## When to use

A game or film needs many consistent assets and the art bible exists.

## Decide

Derive specs from the art bible and docs; calling an image generator always needs a fresh yes.

## Inputs

Art bible, design docs, character profiles, entity inventory.

## Method

1. Build or read the entity and screen inventory. 2. Pick the next unspecced item. 3. Gather the source docs for its type. 4. Draft spec and prompt; run art-director and technical-artist reviews in parallel. 5. Write ASSET-NNN entries.

## Expected artifact

design/assets spec files with an ID, spec fields and a prompt per asset.

## Check

Every asset in the inventory has a spec; formats and sizes pass the asset budget scan.

## Failure clue

Assets drift in style: specs were written without the art bible lens.

## Provenance

donchitos/claude-code-game-studios .claude/skills/asset-spec/SKILL.md, art-bible/

## Links

- part of [Claude Code Game Studios](../repo/donchitos--claude-code-game-studios.md) (`repo:donchitos/claude-code-game-studios`): method:asset-spec-with-generation-prompts provenance names 'donchitos claude code game studios'
- uses [Asset naming and budget scan](../verifier/asset-budget-scan.md) (`verifier:asset-budget-scan`): method:asset-spec-with-generation-prompts check names 'asset budget scan'
