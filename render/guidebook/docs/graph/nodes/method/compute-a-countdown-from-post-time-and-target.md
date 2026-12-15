# Compute a countdown from post time and target time

Method · `method:compute-a-countdown-from-post-time-and-target`

A countdown video cannot know when it is watched, so compute the number from the post time and the sale start or end, round down, and re-render per day.

- Source: https://github.com/nexu-io/opengame/blob/fc53426b337effa58685e84f65fc3cda859370d3/library/skills/openmotion-sale-countdown/SKILL.md
- Licence: Apache-2.0
- First published 2026-11-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/nexu-io/opengame)
- Also called: countdown video, days left, teaser countdown

## When to use

A teaser says how long until or how long left in a sale.

## Decide

Choose days or hours from the span; never overstate time left.

## Inputs

Target date with time zone, starts or ends, planned post time, product cutouts, teaser line.

## Method

Write countdown.json; the checker refuses a target before the post time, less than one unit left, more than 99 units or text that will not fit, and prints the number; confirm it, render, and post a fresh render each day.

## Expected artifact

A countdown MP4 whose number is true at posting.

## Check

Printed number equals floor of (target minus post time) in the chosen unit.

## Failure clue

Reusing yesterday's render; rounding up.

## Provenance

nexu-io/opengame library/skills/openmotion-sale-countdown

## Links

- part of [opengame](../repo/nexu-io--opengame.md) (`repo:nexu-io/opengame`): method:compute-a-countdown-from-post-time-and-target provenance names 'nexu io opengame'
- requires [Apache-2.0](../licence/apache-2.0.md) (`licence:apache-2.0`): licence field: Apache-2.0
- uses [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`): read in nexu-io/opengame at c8dd973959ca: library/skills/openmotion-sale-countdown/SKILL.md names 'hyperframes'
