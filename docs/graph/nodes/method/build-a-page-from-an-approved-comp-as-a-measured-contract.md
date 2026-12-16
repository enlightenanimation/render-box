# Build a page from an approved comp as a measured contract

Method · `method:build-a-page-from-an-approved-comp-as-a-measured-contract`

Treat an approved mockup image as a spatial contract: map its visible regions, decide per region whether code draws it or a cleaned raster plate ships, produce plates from crops, review plates and plan before code, then measure fidelity.

- Source: https://github.com/pbakaus/impeccable/blob/866676875ba92d3c60f4db37c2da0766d5f57f0b/docs/COMP-FIDELITY.md
- First published 2025-11-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/pbakaus/impeccable)
- Also called: asset plates, comp-led build, mockup to code, region map

## When to use

A generated or designed comp exists and the page must match it.

## Decide

Only the user may downgrade the comp's authority; painted regions ship as plates, not recreated in CSS/SVG (models overrate their recreations).

## Inputs

Approved comp PNG; image generation for plates; the page code base.

## Method

Grid the comp and write a region map (ids, bounds, kind); for raster regions prompt a plate from the crop (same drawing, no UI text, no background band); score plates at a gate; show plates and the code/raster plan to the user before page code; build; compare build against comp.

## Expected artifact

regions.json, approved plate images, and a page whose layout matches the comp.

## Check

Plates pass the plates gate; parity tests compare rendered build regions with comp regions.

## Failure clue

A painted region planned as code; plates carrying letterboxing or UI text.

## Provenance

pbakaus/impeccable .claude/skills/impeccable/reference/new-work-comp.md, visualize.md, region-map.md, component-review.md; .claude/agents/impeccable-asset-producer.md

## Links

- part of [impeccable](../repo/pbakaus--impeccable.md) (`repo:pbakaus/impeccable`): method:build-a-page-from-an-approved-comp-as-a-measured-contract provenance names 'pbakaus impeccable'
- uses [PNG](../format/png.md) (`format:png`): method:build-a-page-from-an-approved-comp-as-a-measured-contract inputs names 'png'
