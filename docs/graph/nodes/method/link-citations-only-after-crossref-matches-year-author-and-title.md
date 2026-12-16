# Link a citation only after Crossref matches year, first author and title

Method · `method:link-citations-only-after-crossref-matches-year-author-and-title`

Cite works from a verified list built from the source's own reference list; look each up and accept a DOI only when year, first author and title all match, else fall back to an ISBN lookup or leave it unlinked.

- Source: https://github.com/DozenTwelve/Papermorph/blob/f8b453fbeee73e9d8c8d365dd6a9be3169b0ab34/.claude/skills/papermorph/scripts/refs.py
- First published 2026-10-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/DozenTwelve/Papermorph)
- Also called: citation verification, doi lookup, reference linking

## When to use

Generated educational or documentary material shows citations on screen.

## Decide

Never link from memory; a partial match is no match.

## Inputs

The source book's reference list.

## Method

1) Record each work with authors, year and full title from the source. 2) Query Crossref; accept only a three-field match. 3) Try Open Library for books. 4) Verify again before publishing and write the links.

## Expected artifact

A verified reference file with live links.

## Check

Verify pass reports every linked work matched on all three fields.

## Failure clue

A DOI for a different edition or a namesake paper.

## Provenance

DozenTwelve/Papermorph scripts/refs.py, references/lessons/courses.md

## Links

- part of [Papermorph](../repo/dozentwelve--papermorph.md) (`repo:dozentwelve/papermorph`): method:link-citations-only-after-crossref-matches-year-author-and-title provenance names 'dozentwelve papermorph'
