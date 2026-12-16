# Source licensed archive footage with a record per clip

Method · `method:source-licensed-archive-footage-with-per-clip-records`

For documentary styles cut from real material, search public archives, fetch with licence and author captured, log which source span lands where in the film, and generate a sources page.

- Source: https://github.com/lemomo-ai/lemo-opuscar/blob/439b98af08b04400f8fd8a8dd19cd773c0c96532/styles/caption-news/demo/tools/footage.py
- First published 2026-09-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/lemomo-ai/lemo-opuscar)
- Also called: SOURCES.jsonl, archive footage sourcing, public domain footage

## When to use

A film is cut from real archive footage, photos or documents rather than drawn.

## Decide

Use only material whose licence is known; keep provenance per clip from fetch to final cut.

## Inputs

Search terms; archives such as Internet Archive, Wikimedia Commons, NASA, Library of Congress.

## Method

Search each archive; fetch an item with an id and short name, recording licence, credit and source page (fill gaps by hand); log each use as source span to film span; generate SOURCES.md from the records; gather material before writing the treatment.

## Expected artifact

SOURCES.jsonl and SOURCES.md listing every clip, licence, credit and use.

## Check

Every clip in the edit has a record with a licence; no unclear-licence items.

## Failure clue

'No known restrictions' treated as public domain; uses not logged, so credits cannot be rebuilt.

## Provenance

lemo-opuscar styles/*/demo/tools/footage.py (e.g. caption-news)

## Links

- part of [lemo-opuscar](../repo/lemomo-ai--lemo-opuscar.md) (`repo:lemomo-ai/lemo-opuscar`): method:source-licensed-archive-footage-with-per-clip-records provenance names 'lemo opuscar'
