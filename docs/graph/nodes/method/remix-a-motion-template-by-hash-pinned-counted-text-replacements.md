# Remix a motion template by hash-pinned, counted text replacements

Method · `method:remix-a-motion-template-by-hash-pinned-counted-text-replacements`

Describe a remix as the source file's SHA-256 plus an ordered list of exact from/to string swaps, each with the number of matches it must hit, so a remix fails loudly when the template changes.

- Source: https://github.com/nexu-io/openmotion/blob/7b923c4a8fd6176c15906c49ec31f05b5ea561ac/library/skills/openmotion-design-remix/scripts/materialize.mjs
- First published 2026-05-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/nexu-io/openmotion)
- Also called: counted replacement, remix preset, template preset

## When to use

A tested template should be re-skinned with new words or labels many times without hand edits.

## Decide

Store presets as data against one pinned source hash rather than as forked copies of the template.

## Inputs

Template source file, its SHA-256, list of replacements with expected counts.

## Method

Hash the template source and refuse if it differs from the preset's pinned hash. Apply each replacement in order and count matches; refuse if any count differs from the declared one. Write the result as a new composition and render it.

## Expected artifact

A remixed composition file and its render.

## Check

Source hash equal to the pin; every replacement hit exactly its count; render succeeds.

## Failure clue

A hash mismatch after a template edit, or a replacement whose string now appears twice.

## Provenance

nexu-io/openmotion library/skills/openmotion-design-remix/presets/*.json

## Links

- part of [OpenMotion](../repo/nexu-io--openmotion.md) (`repo:nexu-io/openmotion`): method:remix-a-motion-template-by-hash-pinned-counted-text-replacements provenance names 'nexu io openmotion'
- uses [JSON](../format/json.md) (`format:json`): method:remix-a-motion-template-by-hash-pinned-counted-text-replacements provenance names 'json'
