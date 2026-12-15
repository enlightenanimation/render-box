# Author a motion style as a recipe card

Method · `method:author-a-motion-style-recipe-card`

Write one reusable motion style as a short card: look table with starting values, timed motion rules, required inputs, things to avoid and a review check.

- Source: https://github.com/nexu-io/opengame/blob/9c3754a931cd9733df3e8177aed914b1a8eb9301/library/README.md
- Licence: Apache-2.0
- First published 2026-11-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/nexu-io/opengame)
- Also called: look motion avoid review, motion recipe, openmotion style skill, style card
- 'motion recipe' also names, in rank order: `method:compile-sprite-animation-prompts-and-qa-from-one-versioned-motion-recipe`
- 'style card' also names, in rank order: `method:teach-a-design-style-through-its-own-motion`

## When to use

A recurring short-video look (poster, explainer, logo sting, product promo) must be reproducible by an agent from a name.

## Decide

Pin palette, type, layout and every motion timing as starting values the brand kit may override; keep the card text-only with no executable template.

## Inputs

Style name, brand kit or colours, the user's copy, real product images or screenshots.

## Method

Write sections in fixed order: Look (table of element to starting value with hex colours, weights, radii), Motion (each move with duration, delay and easing; name the one always-moving layer), Inputs (required versus optional, never invented facts), Avoid (concrete failure looks), Review (a checkable condition such as contrast over every background position), Provenance (what was studied, licence). Build the film as an HTML/CSS/JS composition that follows the card.

## Expected artifact

An editable HTML motion composition and its MP4 that match the card's look and timings.

## Check

Run the card's Review line on rendered frames: contrast at every moving-layer position, legibility of the held UI, motion not stopping before the final second.

## Failure clue

Generic fades instead of the card's moves; invented metrics on screen; more accent colours than the card allows.

## Provenance

nexu-io/opengame library/skills/openmotion-*/SKILL.md (pin c8dd9739)

## Links

- part of [opengame](../repo/nexu-io--opengame.md) (`repo:nexu-io/opengame`): method:author-a-motion-style-recipe-card provenance names 'nexu io opengame'
- requires [Apache-2.0](../licence/apache-2.0.md) (`licence:apache-2.0`): licence field: Apache-2.0
