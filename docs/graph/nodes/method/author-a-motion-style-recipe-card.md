# Author a motion style as a recipe card

Method · `method:author-a-motion-style-recipe-card`

Write one reusable motion style as a short card: look table with starting values, timed motion rules, required inputs, things to avoid and a review check.

- Source: https://github.com/nexu-io/opengame/tree/main/library/skills
- Licence: Apache-2.0
- Also called: look motion avoid review, motion recipe, openmotion style skill, style card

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

- part of [opengame](../repo/nexu-io--opengame.md) (`repo:nexu-io/opengame`)
- requires [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`)
