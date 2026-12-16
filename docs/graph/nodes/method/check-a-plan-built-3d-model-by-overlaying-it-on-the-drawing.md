# Check a 3D build from a 2D plan by overlaying it on the drawing

Method · `method:check-a-plan-built-3d-model-by-overlaying-it-on-the-drawing`

Read a house plan into a plan.json with inferred items recorded, check it and overlay it on the drawing before building, then build real wall thickness and frames in Blender and ship only if the built floor plan lands on the ink.

- Source: https://github.com/codepawl/viz3d/blob/d53c16336f8f4704658d7d3591e32e10f326caf6/README.md
- First published 2026-10-21 (day; repository created on GitHub) · [source](https://api.github.com/repos/codepawl/viz3d)
- Also called: floor plan overlay check, plan to 3D house

## When to use

A 2D floor plan must become an accurate 3D building or fit-out.

## Decide

The drawing is the judge; anything not read off it is listed as inferred and reported.

## Inputs

Plan image, scale calibration, reference photos.

## Method

Calibrate and read the sheet into plan.json; run the check and overlay scripts and fix failures; build walls, openings and frames; dress with scanned materials; render a top view and overlay on the drawing; check equipment clearances and clashes for fit-outs.

## Expected artifact

Blender scene, stills or film, overlay images, inferred-items list.

## Check

Overlay of the built plan on the drawing aligns walls and openings.

## Failure clue

Wall thickness drawn on the wrong side of the ink line, shifting rooms.

## Provenance

plugins/build-house-from-plan/skills/build-house-from-plan/SKILL.md

## Links

- part of [viz3d](../repo/codepawl--viz3d.md) (`repo:codepawl/viz3d`): method:check-a-plan-built-3d-model-by-overlaying-it-on-the-drawing locator names 'codepawl viz3d'
- uses [blender](../tool/blender.md) (`tool:blender`): method:check-a-plan-built-3d-model-by-overlaying-it-on-the-drawing summary names 'blender'
