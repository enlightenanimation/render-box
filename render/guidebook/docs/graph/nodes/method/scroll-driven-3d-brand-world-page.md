# Build a landing page whose 3D scene carries the whole page

Method · `method:scroll-driven-3d-brand-world-page`

Twenty fictional brand pages where one three.js scene carries every section: a shared core engine, a fixed boot order (loader, compile, start, intro), scroll choreography, HTML cards projected from 3D, one signature interaction per world, judged against a named benchmark.

- Source: https://github.com/blendi-remade/dioramas/blob/868539fb5b64a843071a2247d5d8bacb706a07b1/docs/ENGINE.md
- First published 2026-09-30 (day; repository created on GitHub) · [source](https://api.github.com/repos/blendi-remade/dioramas)
- Also called: 3D landing page, dioramas, immersive brand site, three.js landing
- '3d landing page' also names, in rank order: `repo:blendi-remade/dioramas`
- 'dioramas' also names, in rank order: `repo:blendi-remade/dioramas`

## When to use

A landing page should be a single cinematic 3D world rather than a hero canvas above ordinary sections.

## Decide

Keep a frozen shared core and copy functions into the page to change them; give each world one signature interaction tied to scroll or cursor.

## Inputs

A brief per world (brand, signature interaction, zones, models), GLB assets, the shared engine.

## Method

Read the reference page; write the brief (signature interaction, scene zones, copy); boot with loader, shader compile, start and intro; map scroll to camera and scene state; project HTML cards from 3D anchors; add postprocessing and ambient occlusion; capture after render for review.

## Expected artifact

A self-contained page folder (index.html, main.js, style.css) per world.

## Check

Compare captured frames against the benchmark site and the brief's signature interaction; check every section is carried by the scene.

## Failure clue

Hero-only 3D with plain sections below; shader compile stalls at first scroll; edits to the shared core breaking sibling pages.

## Provenance

https://github.com/blendi-remade/dioramas (docs/ENGINE.md, docs/briefs/)

## Links

- part of [Dioramas](../repo/blendi-remade--dioramas.md) (`repo:blendi-remade/dioramas`): method:scroll-driven-3d-brand-world-page provenance names 'blendi remade dioramas'
- uses [web.capture](../op/web.capture.md) (`op:web.capture`): read in blendi-remade/dioramas at 868539fb5b64: docs/ENGINE.md names 'three', which op:web.capture runs (tool:three)
- uses [three](../tool/three.md) (`tool:three`): method:scroll-driven-3d-brand-world-page summary names 'three'
