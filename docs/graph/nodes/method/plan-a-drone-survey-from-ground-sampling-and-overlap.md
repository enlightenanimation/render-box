# Plan a drone survey from ground sampling and overlap

Method · `method:plan-a-drone-survey-from-ground-sampling-and-overlap`

Translate ground sampling distance and overlap requirements into altitude, spacing and routes over a GeoJSON site with exclusions, then compare flight logs with the plan.

- Also called: drone survey, flight plan, gsd, photogrammetry plan

## When to use

Images for mapping or photogrammetry must be captured over a site.

## Decide

Derive altitude and line spacing from camera geometry; treat example geometry as unauthorised.

## Inputs

Boundary GeoJSON, exclusions, camera sensor and lens, GSD and overlap targets.

## Method

Compute altitude from GSD; spacing from side overlap; trigger distance from front overlap; route lines and split sorties; export GIS layers and tables; compare recorded flight CSV.

## Expected artifact

Route layers, capture tables, offline report.

## Check

Achieved overlap from logs meets targets.

## Failure clue

Wrong sensor width, routes through exclusions.

## Provenance

github.com/autonomous-ai/openharness store/agents/drone-pilot

## Links

- implements [GeoJSON](../format/geojson.md) (`format:geojson`)
- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`)
