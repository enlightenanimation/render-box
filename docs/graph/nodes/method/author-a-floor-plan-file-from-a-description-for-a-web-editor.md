# Author a floor plan file from a description for a web editor

Method · `method:author-a-floor-plan-file-from-a-description-for-a-web-editor`

Write a floor-plan project (rooms, walls, doors, windows, furniture) as JSON in the editor's interchange format, following its own validators, so it opens and edits in 2D and 3D.

- Source: https://github.com/laanlabs/openplan3d
- Also called: floor plan json, house layout, openplan3d

## When to use

A user wants a house layout or room arrangement from words or a sketch.

## Decide

Interchange (prepared room plan) format for new plans; full web project JSON when editing an export.

## Inputs

Description or sketch with dimensions.

## Method

Choose format; lay out rooms with units and shared walls; place openings on walls; add furniture; validate against the editor's rules; open in the editor.

## Expected artifact

A plan JSON that loads in the editor.

## Check

Editor validator accepts the file; areas match the description.

## Failure clue

Rooms overlapping or gaps between walls; openings off their wall.

## Provenance

laanlabs/openplan3d docs/skills/openplan3d-plan-authoring/SKILL.md and examples

## Links

- alternative to [Trace a scanned floor plan at calibrated scale](trace-a-scanned-floor-plan-at-calibrated-scale.md) (`method:trace-a-scanned-floor-plan-at-calibrated-scale`): authors from a description rather than tracing a scan
- part of [openPlan3D](../repo/laanlabs--openplan3d.md) (`repo:laanlabs/openplan3d`)
- uses [JSON](../format/json.md) (`format:json`)
