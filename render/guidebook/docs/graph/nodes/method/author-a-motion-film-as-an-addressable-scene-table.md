# Author a motion film as an addressable scene table

Method · `method:author-a-motion-film-as-an-addressable-scene-table`

Build a reusable motion film as one canvas driven by a GSAP master clock, with a config holding total duration as the single source and a scene table (id, duration, build, reuse slots) from which scene starts are accumulated, so any time can be addressed and content swapped without retiming.

- Source: https://github.com/nexu-io/open-design/blob/cfd8c4fa3a1eafcbc229808d1c55dd8de086924b/docs/motion-templates/README.md
- First published 2026-04-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/nexu-io/open-design)
- Also called: gsap master timeline, motion template, scene table
- 'motion template' also names, in rank order: `method:rebrand-a-finished-motion-template`, `method:fill-a-tested-animation-recipe-with-content-data`

## When to use

Making motion templates that others will re-skin and render frame-accurately.

## Decide

Total duration lives in one place; scene starts are derived, never hand-typed; each scene lists which variables are swappable.

## Inputs

Scene list with durations, brand variables, assets.

## Method

1) Write CFG with duration and scenes. 2) Derive each scene's start by accumulation. 3) Drive everything from one paused master timeline seekable to any time. 4) Document per scene what to replace and what structure to keep. 5) Render by seeking frame times.

## Expected artifact

A single example.html film plus a scene table in its SKILL.md.

## Check

Seek to each scene start and capture: the expected scene is on screen; total duration equals the sum of scenes.

## Failure clue

Hand-typed scene starts drift after a duration edit; animations driven by wall-clock time render differently per run.

## Provenance

nexu-io/open-design plugins/_official/examples/motion-*/SKILL.md and docs/motion-templates/README.md @cfd8c4fa

## Links

- part of [Open Design](../repo/nexu-io--open-design.md) (`repo:nexu-io/open-design`): method:author-a-motion-film-as-an-addressable-scene-table provenance names 'nexu io open design'
- uses [HTML](../format/html.md) (`format:html`): method:author-a-motion-film-as-an-addressable-scene-table expected_artifact names 'html'
