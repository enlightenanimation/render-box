# Pull library assets with their licence and provenance

Method · `method:pull-library-assets-with-their-licence-and-provenance`

Search an indexed local asset library, look at candidates, check licence and AI-generation status, and pull chosen files into the project with the licence and source recorded.

- Source: https://github.com/digitalhobbit/assetcat/blob/e778f0724f2a73a4ebb4ec90a71c7066826e525e/skills/assetcat/SKILL.md
- First published 2026-11-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/digitalhobbit/assetcat)
- Also called: asset library search, asset licence check, game asset provenance

## When to use

A game prototype needs sprites, tiles, sounds or models the user already owns.

## Decide

Search owned assets before generating; never copy files by hand.

## Inputs

Indexed library, query.

## Method

Search packs and files with JSON output; preview candidates; read licence and AI status; pull into the project, which copies licence and writes credits.

## Expected artifact

Assets in the project plus licence and credits files.

## Check

Credits list every pulled file with its pack and licence.

## Failure clue

Hand-copied files with no licence record.

## Provenance

digitalhobbit/assetcat skills/assetcat/SKILL.md

## Links

- alternative to [Search a CC0 asset catalog before generating a 3D model](search-a-cc0-asset-catalog-before-generating-a-3d-model.md) (`method:search-a-cc0-asset-catalog-before-generating-a-3d-model`): works over the user's purchased packs with per-pack licences
- part of [assetcat](../repo/digitalhobbit--assetcat.md) (`repo:digitalhobbit/assetcat`): method:pull-library-assets-with-their-licence-and-provenance provenance names 'digitalhobbit assetcat'
