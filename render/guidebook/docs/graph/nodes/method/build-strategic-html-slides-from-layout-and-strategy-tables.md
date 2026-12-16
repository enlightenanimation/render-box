# Build strategic HTML slides from layout and strategy tables

Method · `method:build-strategic-html-slides-from-layout-and-strategy-tables`

Choose each slide's strategy, layout, chart, copy formula and background from searchable tables, render it as token-styled HTML with Chart.js, and validate tokens before delivery.

- Source: https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/blob/a3cceff753ff78e86908584bf1c36e4fbfb4365b/.claude/skills/design-system/SKILL.md
- First published 2025-11-30 (day; repository created on GitHub) · [source](https://api.github.com/repos/nextlevelbuilder/ui-ux-pro-max-skill)
- Also called: chart.js slides, html slides, pitch deck, slide strategy
- 'pitch deck' also names, in rank order: `skill:render-box-slide-deck-and-presentation`

## When to use

A pitch or marketing deck must be produced as HTML with data charts.

## Decide

Strategy first (what the slide must make the audience believe), then layout and chart from the tables.

## Inputs

Topic, slide count, audience, data, design tokens.

## Method

Plan the deck story; for each slide search the strategy, layout-logic, copy and chart tables; write copy with a named formula; build from the HTML template using only tokens; add charts; run the token validator; screenshot to check.

## Expected artifact

One HTML deck with Chart.js charts.

## Check

Token validator clean; each slide carries one message; charts labelled.

## Failure clue

Bullet-dump slides, raw colours, charts without labels.

## Provenance

nextlevelbuilder/ui-ux-pro-max-skill .claude/skills/design-system/data/slide-*.csv, .claude/skills/design/references/slides*.md

## Links

- part of [ui-ux-pro-max-skill](../repo/nextlevelbuilder--ui-ux-pro-max-skill.md) (`repo:nextlevelbuilder/ui-ux-pro-max-skill`): method:build-strategic-html-slides-from-layout-and-strategy-tables provenance names 'nextlevelbuilder ui ux pro max skill'
- uses [HTML](../format/html.md) (`format:html`): method:build-strategic-html-slides-from-layout-and-strategy-tables summary names 'html'
- uses [HTML asset design-token conformance check](../verifier/html-asset-design-token-conformance.md) (`verifier:html-asset-design-token-conformance`): method:build-strategic-html-slides-from-layout-and-strategy-tables method names 'token validator'
