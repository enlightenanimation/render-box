# Generate UI concepts and cutout assets before frontend code

Method · `method:generate-ui-concepts-and-cutout-assets-before-frontend-code`

For vague UI briefs, read the design context into a mini DESIGN.md, set explicit style dials, generate visual concept mockups and cutout assets with an image model, then implement with objective gates (accessibility, performance) kept separate from style samples.

- Source: https://github.com/lidge-ai/ima2-gen/tree/37592256f03469cb8ee1065ebca2764ef20a125b
- First published 2026-04-21 (day; repository created on GitHub) · [source](https://api.github.com/repos/lidge-ai/ima2-gen)
- Also called: design dials, ui concept generation

## When to use

A frontend request says 'make it look good' with no direction.

## Decide

Objective gates are hard; style samples are defaults the brief can override.

## Inputs

Brief, existing UI, image generation.

## Method

Run the design read and dial setting; generate concept passes; choose; generate cutout assets on keyed backgrounds; implement with anti-slop and accessibility rules; persist DESIGN.md.

## Expected artifact

Concept images, assets and implemented UI with a DESIGN.md.

## Check

Gates pass; implemented page matches the chosen concept.

## Failure clue

Hero sections with generic generated-UI tells.

## Provenance

lidge-ai/ima2-gen skills/ima2-uiux/SKILL.md and skills/ima2-front/SKILL.md

## Links

- alternative to [Design a frontend by visitor mode, then build to a craft floor](design-a-frontend-by-visitor-mode-then-build-to-a-craft-floor.md) (`method:design-a-frontend-by-visitor-mode-then-build-to-a-craft-floor`): image-model concept passes drive direction instead of a mode-led world choice
- part of [ima2-gen](../repo/lidge-ai--ima2-gen.md) (`repo:lidge-ai/ima2-gen`): method:generate-ui-concepts-and-cutout-assets-before-frontend-code provenance names 'lidge ai ima2 gen'
