# Write a canvas chart plugin as a custom series or a primitive

Method · `method:write-a-canvas-chart-plugin-as-custom-series-or-primitive`

Decide what a chart idea is before drawing: a new way to draw data is a custom series, a decoration of one series a series primitive, of the pane a pane primitive, DOM overlays go on the pane; scaffold, reuse the toolkit, and test with unit, screenshot and interaction layers.

- Source: https://github.com/tradingview/lightweight-charts/blob/a7beaab2bb758e247b3298e98e2d89d8b0004453/.github/skills/lightweight-charts-plugin-authoring/SKILL.md
- First published 2019-05-24 (day; repository created on GitHub) · [source](https://api.github.com/repos/tradingview/lightweight-charts)
- Also called: custom series, financial chart overlay, lightweight charts plugin, pane primitive, series primitive

## When to use

A person wants a chart to show or draw something the built-in series cannot (bands, heatmaps, stacks, drawing tools, watermarks, legends).

## Decide

Default to a primitive; choose a custom series only when the idea is itself a series (own data, autoscale, last value); drawing tools are primitives with click and crosshair subscriptions.

## Inputs

Installed library version and typings; the idea; a reference plugin of the same type.

## Method

Check the installed version exposes the hooks needed. Scaffold from the template. Draw crisp marks in bitmap coordinates scaled by pixel ratio, text in media coordinates; save and restore context state; skip points whose price maps to null; draw only the visible range widened by one bar; rebuild off-range x from a visible anchor; handle whitespace and conflation; implement hit tests for hover.

## Expected artifact

A plugin package with an example page and tests.

## Check

Unit tests for the maths; graphics cases (empty visible range, scrolled off, whitespace run, conflation, inverted scale) compared to the previous build; interaction pages that throw on wrong outcomes.

## Failure clue

Blurry lines on HiDPI from mixed coordinate spaces; whole path lost after drawing to NaN; autoscale wrong after options change.

## Provenance

https://github.com/tradingview/lightweight-charts/blob/a7beaab2bb758e247b3298e98e2d89d8b0004453/.github/skills/lightweight-charts-plugin-authoring/SKILL.md

## Links

- part of [Lightweight Charts](../repo/tradingview--lightweight-charts.md) (`repo:tradingview/lightweight-charts`): method:write-a-canvas-chart-plugin-as-custom-series-or-primitive provenance names 'tradingview lightweight charts'

## Linked from

- [Chart screenshot, interaction and coverage end-to-end tests](../verifier/chart-screenshot-interaction-and-coverage-e2e.md) (`verifier:chart-screenshot-interaction-and-coverage-e2e`) verifies this
