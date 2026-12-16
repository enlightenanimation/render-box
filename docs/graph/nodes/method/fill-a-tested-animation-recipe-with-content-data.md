# Fill a tested animation recipe with content data

Method · `method:fill-a-tested-animation-recipe-with-content-data`

Use pre-built, tested animated recipes (quote, stat bars, steps, callout list) where the model supplies only short texts and word indices.

- Source: https://github.com/erhanmeydan/kilnframe/blob/73678b69a24b003370a42dbbd9953d5814d20064/packages/core/prompts/fill.md
- First published 2026-10-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/erhanmeydan/kilnframe)
- Also called: animation recipe, motion template, template fill
- 'motion template' also names, in rank order: `method:rebrand-a-finished-motion-template`, `method:author-a-motion-film-as-an-addressable-scene-table`

## When to use

A scene type recurs and a reliable look matters more than novelty.

## Decide

Let the recipe own drawing, motion and style; the model returns only the declared data fields within limits.

## Inputs

Recipe field schema and limits, numbered word list, scene plan.

## Method

Return one JSON object with exactly the requested fields; texts true to the speech; each timed item given as the index of the word where it is said.

## Expected artifact

Recipe data that renders through the recipe kit in every style.

## Check

Schema validation; word indices within range and increasing.

## Failure clue

Invented facts or numbers; text longer than the field limit.

## Provenance

erhanmeydan/kilnframe prompts/fill.md; recipes/*/recipe.json

## Links

- part of [Kilnframe](../repo/erhanmeydan--kilnframe.md) (`repo:erhanmeydan/kilnframe`): method:fill-a-tested-animation-recipe-with-content-data provenance names 'erhanmeydan kilnframe'
