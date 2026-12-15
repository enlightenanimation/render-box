# Compose an image from role-tagged references

Method · `method:compose-an-image-from-role-tagged-references`

Write a multi-reference image prompt that gives each attached picture one role (edge map for layout, style source, object to insert, region circled for replacement) and states removals and no-text rules.

- Source: https://github.com/kiteretsu77/codecopsd/tree/9a0e06b8d7b27ca5fa401c444006d5ace9d1fdad
- First published 2026-11-22 (day; repository created on GitHub) · [source](https://api.github.com/repos/Kiteretsu77/CodecOPSD)
- Also called: edge map, multi-reference image prompt, object replace, style reference
- 'multi reference image prompt' also names, in rank order: `method:compose-an-image-generation-brief-from-ordered-catalog-reference-urls`

## When to use

Image generation or editing with several reference pictures.

## Decide

One role per picture; name it by its label.

## Inputs

Labelled pictures and their roles.

## Method

Name the output style with its reference label; say which picture fixes layout; insert named objects from their labels; for edits name the marked region and ask to remove the marker; add constraints such as no text.

## Expected artifact

A short role-tagged prompt.

## Check

Output follows the layout map and style; markers removed.

## Failure clue

Ambiguous references; marker left in the image.

## Provenance

kiteretsu77/codecopsd assets/examples/minimax_h3_image/*/prompt.txt

## Links

- part of [CodecOPSD](../repo/kiteretsu77--codecopsd.md) (`repo:kiteretsu77/codecopsd`): method:compose-an-image-from-role-tagged-references provenance names 'kiteretsu77 codecopsd'
- uses [MiniMax H3](../model/minimax-h3.md) (`model:minimax-h3`): method:compose-an-image-from-role-tagged-references provenance names 'minimax h3'
