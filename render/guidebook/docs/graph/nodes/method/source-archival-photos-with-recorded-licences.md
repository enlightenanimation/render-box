# Record each archival photo's licence when sourcing

Method · `method:source-archival-photos-with-recorded-licences`

When an agent pulls photos from Wikimedia Commons for a documentary, store each file's licence and attribution beside it and refuse files without a reusable licence.

- Source: https://github.com/Moh4696/cinematic-skill/blob/bf435561c6203f90f971300efe952b68b5ec3417/README.md
- First published 2026-11-09 (day; repository created on GitHub) · [source](https://api.github.com/repos/Moh4696/cinematic-skill)
- Also called: photo attribution, wikimedia licence check

## When to use

A film uses third-party archival or reference photos.

## Decide

Only files with a recorded reusable licence enter the cut; attributions are generated from the record.

## Inputs

Search terms, Wikimedia API metadata.

## Method

1. Search Commons. 2. Read licence and author fields per file. 3. Keep only allowed licences. 4. Save licence, author and URL in a manifest. 5. Generate credits from the manifest.

## Expected artifact

Film plus a credits manifest listing every photo.

## Check

Every image in the timeline has a manifest entry with an allowed licence.

## Failure clue

An image in the cut lacks a manifest row.

## Provenance

repo:moh4696/cinematic-skill (saved reference)

## Linked from

- [cinematic-skill](../repo/moh4696--cinematic-skill.md) (`repo:moh4696/cinematic-skill`) implements this
