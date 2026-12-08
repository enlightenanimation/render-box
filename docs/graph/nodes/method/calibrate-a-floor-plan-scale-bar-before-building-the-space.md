# Calibrate a floor-plan scale bar before building the space

Method · `method:calibrate-a-floor-plan-scale-bar-before-building-the-space`

Measure the drawing's own scale bar in pixels and cross-check it with a known dimension before extruding walls from a plan image.

- Status: proposed
- Also called: pixels per metre, plan scale calibration

## When to use

Building 3D geometry from a raster floor plan.

## Decide

Trust a measured pixels-per-metre over the printed bar length when they disagree with known sizes.

## Inputs

Plan image; its scale bar; one known dimension such as a door width.

## Method

Measure the scale bar in pixels; compute pixels per metre; check against a door or room dimension; if off, rescale; then trace walls and openings.

## Expected artifact

A scale factor recorded with the generated scene.

## Check

Doors near 0.8 to 1 m and ceilings at plausible heights in the built scene.

## Failure clue

Furniture looks oversized or doors too wide: the bar was misread.

## Provenance

post:2126025129738277333

## Links

- implements [Floor plan to walkable space skill](../project/floor-plan-to-space-skill.md) (`project:floor-plan-to-space-skill`)
