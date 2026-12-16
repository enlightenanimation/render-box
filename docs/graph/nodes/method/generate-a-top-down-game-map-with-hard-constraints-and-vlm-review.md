# Generate a top-down game map with hard constraints and VLM review

Method · `method:generate-a-top-down-game-map-with-hard-constraints-and-vlm-review`

Prompt an image model for a playable top-down map from a structured plan (regions, interactables) with hard rules, then have a VLM review it against the same rules and return pass, issues and prompt adjustments for a retry.

- Source: https://github.com/ygyooo/worldx/blob/edb4976de5963457dfbf5d2171355270a4ca1e79/generators/map/src/steps/step1-generate-map.mjs
- First published 2026-04-18 (day; repository created on GitHub) · [source](https://api.github.com/repos/YGYOOO/WorldX)
- Also called: game map generation, image generate and review loop, top-down map prompt

## When to use

A generated image will be used directly as a walkable game background.

## Decide

Near-90-degree top view; enterable buildings cut open with gap entrances; no characters or text; every region once and connected by clear paths; low roadside objects.

## Inputs

User idea, map plan, region and element summaries.

## Method

Fill the generation template; generate; run the review prompt with the same plan; if pass is false, apply promptAdjustments and regenerate; small flaws pass.

## Expected artifact

A map image plus a review JSON.

## Check

Review JSON pass true; regions and paths identifiable for later walkable-area extraction.

## Failure clue

Isometric or perspective output; doors with lintels blocking walk paths; trees covering roads; stray text.

## Provenance

ygyooo/worldx generators/map/prompts/step1-map-generation.md, step1-map-review.md

## Links

- part of [WorldX](../repo/ygyooo--worldx.md) (`repo:ygyooo/worldx`): method:generate-a-top-down-game-map-with-hard-constraints-and-vlm-review provenance names 'ygyooo worldx'

## Linked from

- [Top-down game map constraint review](../verifier/top-down-game-map-constraint-review.md) (`verifier:top-down-game-map-constraint-review`) verifies this
