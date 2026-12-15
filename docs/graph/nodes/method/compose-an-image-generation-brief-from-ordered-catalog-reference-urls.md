# Compose an image-generation brief from ordered catalog reference URLs

Method · `method:compose-an-image-generation-brief-from-ordered-catalog-reference-urls`

Search a reference catalog (poses, outfits, hair, lighting), pick items and view angles, and compose an ordered brief whose reference URLs feed a model's image inputs in the same order as the text describes them.

- Source: https://github.com/atuizz/posewear/blob/8dbc8815d059f3b42ce196fd757657b23f2cc8a9/.agents/skills/posewear/SKILL.md
- First published 2026-10-30 (day; repository created on GitHub) · [source](https://api.github.com/repos/atuizz/posewear)
- Also called: multi reference image prompt, pose reference, reference board
- 'multi reference image prompt' also names, in rank order: `method:compose-an-image-from-role-tagged-references`
- 'pose reference' also names, in rank order: `method:pick-pose-costume-and-face-references-from-a-tagged-catalog`

## When to use

An image model that accepts several reference images should combine pose, outfit and setting.

## Decide

Keep the user's wording when given; order references as the brief names them.

## Inputs

Search terms, catalog collections, chosen items and angles.

## Method

Search per collection, inspect candidates and their angles, compose the brief with chosen records in order, then pass the ordered URLs to the model's reference inputs; ask for paid-generation approval.

## Expected artifact

A text brief plus ordered reference URLs.

## Check

Each reference in the brief maps to one URL in the same position.

## Failure clue

References reordered so the model applies an outfit to the wrong subject.

## Provenance

atuizz/posewear .agents/skills/posewear/SKILL.md

## Links

- part of [PoseWear](../repo/atuizz--posewear.md) (`repo:atuizz/posewear`): method:compose-an-image-generation-brief-from-ordered-catalog-reference-urls provenance names 'atuizz posewear'
