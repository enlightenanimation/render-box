# Teach a design style through its own way of moving

Method · `method:teach-a-design-style-through-its-own-motion`

Make a film that delivers a subject in a named design style by planning scenes where each demonstrates one rule of the style and moves the way the style itself moves.

- Source: https://github.com/nexu-io/opengame/blob/fc53426b337effa58685e84f65fc3cda859370d3/library/skills/openmotion-design-styles/SKILL.md
- Licence: Apache-2.0
- First published 2026-11-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/nexu-io/opengame)
- Also called: bauhaus motion, design styles, neo brutalism animation, style card, swiss grid motion
- 'style card' also names, in rank order: `method:author-a-motion-style-recipe-card`

## When to use

Someone asks for a video in a style such as Swiss, Bauhaus or Neo-Brutalism.

## Decide

Pick the style card (offer two or three whose fit matches the subject); warn when the card needs WebGL and can only be approximated in HTML.

## Inputs

Style name or subject, headlines, brand colours.

## Method

List and show style cards (palette, typefaces, five rules, motion, avoid, fits); write plan.json mapping each scene to the style rule it demonstrates; run the plan checker; fetch subset fonts; build each scene from the style's native motion (a circle rolls, type snaps to the grid, a block presses onto its shadow) rather than generic fades; review against the card's avoid list.

## Expected artifact

plan.json, an editable HTML composition with subset fonts, optional MP4.

## Check

Plan checker passes; every scene names a rule and shows it.

## Failure clue

Generic fades; brand colours replacing more than the accents.

## Provenance

nexu-io/opengame library/skills/openmotion-design-styles (studied guanmo-ai/design-style)

## Links

- part of [opengame](../repo/nexu-io--opengame.md) (`repo:nexu-io/opengame`): method:teach-a-design-style-through-its-own-motion provenance names 'nexu io opengame'
- requires [Apache-2.0](../licence/apache-2.0.md) (`licence:apache-2.0`): licence field: Apache-2.0
- uses [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`): read in nexu-io/opengame at c8dd973959ca: library/skills/openmotion-design-styles/SKILL.md names 'hyperframes'

## Linked from

- [Make a style film around the material's own motion](make-a-style-film-around-the-materials-own-motion.md) (`method:make-a-style-film-around-the-materials-own-motion`) alternative to this
