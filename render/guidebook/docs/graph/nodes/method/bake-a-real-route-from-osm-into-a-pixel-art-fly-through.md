# Bake a real route from OpenStreetMap into a pixel-art fly-through

Method · `method:bake-a-real-route-from-osm-into-a-pixel-art-fly-through`

Route between places, bake real building footprints, land cover, landmarks and elevation along the road from OSM and terrain data, generate pixel-art scenery at a quoted cost level, and play it as a scroll-driven first-person web viewer with a screenshot self-check.

- Source: https://github.com/jonwheatley/pixel-path/blob/74341a96bb81e95aa62137b435512c91d7355301/README.md
- First published 2026-10-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/jonwheatley/pixel-path)
- Also called: OSM to pixel art, pixel path, pixel road trip
- 'pixel path' also names, in rank order: `repo:jonwheatley/pixel-path`

## When to use

A stylised journey video or page must follow a real route with real landmarks.

## Decide

Only the art costs money: show the per-level estimate and let the person choose a level or free placeholders before baking.

## Inputs

Start, end and waypoints, detail level, art provider account.

## Method

Route the trip, sample the road, bake geometry and land cover from OSM and hills and horizon from elevation into data files, estimate art cost per level, generate scenery sprites, assemble the viewer (index.html plus road and layout scripts), and screenshot along the route to self-check. Each step resumes where it stopped.

## Expected artifact

A hostable folder with viewer, baked data and art.

## Check

Self-check screenshots show buildings and landmarks at expected places.

## Failure clue

Art generated before the person approved the cost; landmarks placed off-road from wrong coordinate order.

## Provenance

jonwheatley/pixel-path SKILL.md

## Links

- part of [pixel-path](../repo/jonwheatley--pixel-path.md) (`repo:jonwheatley/pixel-path`): method:bake-a-real-route-from-osm-into-a-pixel-art-fly-through provenance names 'jonwheatley pixel path'
- uses [HTML](../format/html.md) (`format:html`): method:bake-a-real-route-from-osm-into-a-pixel-art-fly-through method names 'html'
- uses [Playwright](../tool/playwright.md) (`tool:playwright`): read in jonwheatley/pixel-path at 74341a96bb81: README.md names 'playwright'
