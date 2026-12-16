# Retrieve a bounded set of component schemas and patterns per generation

Method · `method:retrieve-a-bounded-set-of-component-schemas-and-patterns-per-generation`

Index every registered component and design pattern with short bilingual terms, rank them against the current edit, and inject only a few schemas and recipes instead of the whole catalogue.

- Source: https://github.com/pireel/pireel/blob/51fb48795c671411a9210b1c5b26038550270e54/packages/studio-engine/src/prompts/component-retrieval.ts
- First published 2026-07-20 (day; repository created on GitHub) · [source](https://api.github.com/repos/pireel/pireel)
- Also called: component retrieval, dynamic tool catalogue, pattern retrieval, schema retrieval

## When to use

A generator can use many typed components or recipes and the catalogue keeps growing.

## Decide

Derive the prompt vocabulary from schemas at query time, capped in count; keep an open capability map so the model is not bound to the retrieved list.

## Inputs

Component registry with schemas and index terms; the current edit (text, box, beats).

## Method

Index components from the registry itself (no second list). Score against the edit text only, not the whole script. Take at most a fixed number of candidates and render their props from the schemas, with caps and enums. Make the props grammar clamp out-of-range values instead of failing. Add a short open map of visual families plus retrieved pattern recipes; allow a custom escape when no component fits, and a null answer when none is earned.

## Expected artifact

A prompt section listing a few component schemas and pattern recipes for this moment.

## Check

Unit test that every registered component is indexed and that sample queries in each language retrieve the expected types; prompt length stays flat as the registry grows.

## Failure clue

Model always picks the same few components; prompt grows with every new component; invalid props crash rendering.

## Provenance

pireel/pireel packages/studio-engine/src/prompts/{component-retrieval.ts,l4-catalog.ts,l1-props-spec.ts,motion-graphic-patterns.ts}

## Links

- part of [pireel](../repo/pireel--pireel.md) (`repo:pireel/pireel`): method:retrieve-a-bounded-set-of-component-schemas-and-patterns-per-generation provenance names 'pireel pireel'
