# Chart only numbers the speaker says

Method · `method:chart-only-numbers-the-speaker-says`

Animated data visuals use only numbers present in the speech or plan, with values labelled on the marks and D3 doing geometry.

- Source: https://github.com/erhanmeydan/kilnframe/blob/73678b69a24b003370a42dbbd9953d5814d20064/packages/core/prompts/techniques/data-viz.md
- First published 2026-10-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/erhanmeydan/kilnframe)
- Also called: animated chart, counter, data viz animation
- 'animated chart' also names, in rank order: `skill:render-box-data-and-documentary-story`

## When to use

A narrated video mentions figures that deserve a chart.

## Decide

One spoken number gets one big number with a simple supporting visual; never invent data to fill a chart.

## Inputs

Spoken numbers with their word times; style tokens.

## Method

Build bars, arcs or lines with D3 scales; animate with setters so counters seek; label values directly; skip legends and grid lines unless the style asks.

## Expected artifact

A seekable chart scene.

## Check

Every displayed number appears in the transcript or plan.

## Failure clue

Invented comparison values; legends where labels would fit.

## Provenance

erhanmeydan/kilnframe packages/core/prompts/techniques/data-viz.md

## Links

- part of [Kilnframe](../repo/erhanmeydan--kilnframe.md) (`repo:erhanmeydan/kilnframe`): method:chart-only-numbers-the-speaker-says provenance names 'erhanmeydan kilnframe'
