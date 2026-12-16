# Choose an article cover palette from a numbered library

Method · `method:choose-an-article-cover-palette-from-a-numbered-library`

Read an article's purpose, subject and mood, then recommend one palette (background, title, small text, accent) from a fixed library of 100 numbered sets, with at most two clearly different alternates and a handoff sheet for the cover maker.

- Source: https://github.com/WoYun520/gif-factory/blob/e89003a4a6ca4fd0e9e39c8859851b58c82bc368/skills/article-cover-palette/SKILL.md
- First published 2026-11-05 (day; repository created on GitHub) · [source](https://api.github.com/repos/WoYun520/gif-factory)
- Also called: article colour scheme, cover colour palette, palette handoff

## When to use

An article or post cover needs colours chosen before a separate tool designs the layout.

## Decide

Pick by the article's use first, then topic and mood; colour choice only, no layout or image generation.

## Inputs

article text, optional existing style or HEX values, the palette catalogue

## Method

Classify the article into a small set of uses, then refine by subject and emotion. Choose one main palette and give the role of each colour; add up to two distinct alternates only when useful. Evaluate a supplied palette against the same rules. Fill the handoff template for the cover skill.

## Expected artifact

a palette recommendation with roles, card image and handoff sheet

## Check

title colour reads on the background at cover size; recommendation cites article content

## Failure clue

recommending many near-identical palettes; changing the user's chosen composition

## Provenance

WoYun520/gif-factory@e89003a4a6 skills/article-cover-palette/SKILL.md

## Links

- part of [gif-factory](../repo/woyun520--gif-factory.md) (`repo:woyun520/gif-factory`): method:choose-an-article-cover-palette-from-a-numbered-library provenance names 'woyun520 gif factory'
