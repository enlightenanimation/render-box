# Stage a disagreeing fixture before trusting an exporter

Method · `method:stage-a-disagreeing-fixture-before-trusting-an-exporter`

Test an exporter with a fixture whose inputs deliberately disagree (such as continuous heights versus voxel columns), so a rounding defect can actually fail, and check it against a real downstream run.

- Source: https://github.com/kunifujiwara/voxcity/blob/6a17c8839698a2fe8cc883ae47e174bf9757bcaf/tests/palm_alignment/README.md
- First published 2024-08-24 (day; repository created on GitHub) · [source](https://api.github.com/repos/kunifujiwara/VoxCity)
- Also called: fixture that can fail, palm alignment

## When to use

Validating that exported data lands cell for cell in another simulator.

## Decide

A tidy fixture would pass whatever the exporter does; build one that can fail.

## Inputs

Small synthetic scene with terraces, water, buildings and trees.

## Method

Give each building a continuous height that disagrees with its voxel column; self-check the disagreement before staging; export; run the real downstream solver; compare its terrain and buildings with the voxel grid cell by cell.

## Expected artifact

Alignment report from a real run.

## Check

Every exported height is an exact multiple of the cell size and the solver grid matches.

## Failure clue

Double-rounding shifts buildings by a cell yet tests stay green.

## Provenance

repo:kunifujiwara/voxcity tests/palm_alignment/README.md

## Links

- part of [VoxCity](../repo/kunifujiwara--voxcity.md) (`repo:kunifujiwara/voxcity`): method:stage-a-disagreeing-fixture-before-trusting-an-exporter provenance names 'kunifujiwara voxcity'
