# Derive every sale promo figure from the regular price

Method · `method:derive-sale-promo-figures-from-the-regular-price`

Build a sale spot from one offer file whose sale price, percentage and saving are computed from the regular price and one stated discount, refused by a checker before render.

- Source: https://github.com/nexu-io/opengame/blob/fc53426b337effa58685e84f65fc3cda859370d3/library/skills/openmotion-sale-promo/SKILL.md
- Licence: Apache-2.0
- First published 2026-11-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/nexu-io/opengame)
- Also called: discount video, offer.json, sale promo, was now price

## When to use

A promo video must show prices, codes and deadlines that cannot contradict each other.

## Decide

Accept exactly one way to state the discount; one video carries one offer.

## Inputs

Brand, product photo, regular price, one of percent off / amount off / sale price, currency, code, real deadline with time zone, call to action.

## Method

Write offer.json; run the checker, which refuses missing price, two discount forms, a sale price at or above regular, a malformed code or a missing deadline; generate an editable HyperFrames project of five beats (hook, discount, was/now, code and deadline, call to action) and render.

## Expected artifact

offer.json, an editable composition and a 10 or 15 s MP4.

## Check

Checker passes and the printed figures match what appears on the frames.

## Failure clue

A typed-in percentage that disagrees with the was/now prices.

## Provenance

nexu-io/opengame library/skills/openmotion-sale-promo, openmotion-sale-carousel

## Links

- part of [opengame](../repo/nexu-io--opengame.md) (`repo:nexu-io/opengame`): method:derive-sale-promo-figures-from-the-regular-price provenance names 'nexu io opengame'
- requires [Apache-2.0](../licence/apache-2.0.md) (`licence:apache-2.0`): licence field: Apache-2.0
- requires [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`): method:derive-sale-promo-figures-from-the-regular-price method names 'hyperframes'
