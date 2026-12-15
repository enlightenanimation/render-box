# Draw a parametric object consistently in plan, elevations and 3D

Method · `method:draw-a-parametric-object-consistently-in-plan-elevation-and-3d`

An object is drawn by three unrelated lists (plan symbol, front/side/back elevations, 3D solids); hold each to a drafting standard (architect's symbol at 1:50-1:100, correct line weights, a back view), look at every view at several sizes.

- Source: https://github.com/laurent512/opencalque/blob/62e18ad8b7b5ce7480b623ca8985686bd66b1266/.claude/skills/objects/SKILL.md
- First published 2026-10-09 (day; repository created on GitHub) · [source](https://api.github.com/repos/laurent512/opencalque)
- Also called: floor plan symbol, parametric furniture, plan elevation consistency

## When to use

Adding or changing furniture, fixtures, trees or cars in a plan editor, or a view looks wrong or vanishes.

## Decide

Plan shows outline plus one to three identifying features, as in manufacturer CAD blocks; write the object as data when expressions suffice.

## Inputs

Object parameters, the declarative object schema.

## Method

Write plan draw, elevations (including back) and solids; render each view at several sizes; run the cross-view consistency test; add translations.

## Expected artifact

An object definition with matching plan, elevations and 3D.

## Check

Cross-view test passes; each view checked at multiple sizes.

## Failure clue

Object right in plan but wrong in 3D; missing back elevation drawn as a rectangle.

## Provenance

laurent512/opencalque .claude/skills/objects/SKILL.md

## Links

- part of [OpenCalque](../repo/laurent512--opencalque.md) (`repo:laurent512/opencalque`): method:draw-a-parametric-object-consistently-in-plan-elevation-and-3d provenance names 'laurent512 opencalque'
- uses [OpenCalque drawing](../format/opencalque.md) (`format:opencalque`): method:draw-a-parametric-object-consistently-in-plan-elevation-and-3d provenance names 'opencalque'
