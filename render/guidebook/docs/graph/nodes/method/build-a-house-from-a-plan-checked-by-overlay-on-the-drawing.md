# Build a house from a plan, checked by overlay on the drawing

Method · `method:build-a-house-from-a-plan-checked-by-overlay-on-the-drawing`

Read a house plan into a structured plan file with inferred items listed, check and overlay it on the drawing before building, build real wall thicknesses and frames in Blender headless, score the as-built section against the drawing, then preview small and hunt fake-looking faults.

- Source: https://github.com/codepawl/creator-generalist/blob/8d0e48ff552a804745e40123d19e9b540df8f40e/plugins/3d-generalist/skills/build-house-from-plan/SKILL.md
- First published 2026-11-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/codepawl/creator-generalist)
- Also called: blueprint to blender, fit-out clash check, floor plan to 3d
- 'floor plan to 3d' also names, in rank order: `project:floor-plan-to-space-skill`

## When to use

A 2D floor plan or blueprint should become a photoreal 3D house, street or fit-out.

## Decide

The drawing is the judge: nothing ships unless the built plan lands on its ink.

## Inputs

plan image with scale, photos of the building or type, licence status

## Method

Calibrate and read the drawing into plan.json; anything not read off the drawing goes into an inferred list repeated in the final report. Run the plan check and overlay; reconcile mixed units for fit-outs and list clashes. Build headless in Blender, write the as-built section and score it. Preview at low samples and scale, compare with reference photos, fix realism faults, then render finals.

## Expected artifact

a .blend house, stills or a walls-rising film, and a report listing inferences

## Check

overlay of plan on drawing aligned; as-built section score passes; no red clash volumes

## Failure clue

walls off the ink after a unit mistake; inferred rooms presented as read from the plan

## Provenance

codepawl/creator-generalist@8d0e48ff55 plugins/3d-generalist/skills/build-house-from-plan/SKILL.md; codepawl/creator-generalist@8d0e48ff55 plugins/3d-generalist/skills/build-house-from-plan/examples/

## Links

- part of [creator-generalist](../repo/codepawl--creator-generalist.md) (`repo:codepawl/creator-generalist`): method:build-a-house-from-a-plan-checked-by-overlay-on-the-drawing provenance names 'codepawl creator generalist'
- requires [blender](../tool/blender.md) (`tool:blender`): method:build-a-house-from-a-plan-checked-by-overlay-on-the-drawing method names 'blender'
