# Compose an image-generation brief from ordered catalog reference URLs

Method · `method:compose-an-image-generation-brief-from-ordered-catalog-reference-urls`

Search a reference catalog (poses, outfits, hair, lighting), pick items and view angles, and compose an ordered brief whose reference URLs feed a model's image inputs in the same order as the text describes them.

- Source: https://github.com/atuizz/posewear
- Also called: multi reference image prompt, pose reference, reference board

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

- part of [PoseWear](../repo/atuizz--posewear.md) (`repo:atuizz/posewear`)
