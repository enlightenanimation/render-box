# Author a floor plan file from a description for a web editor

Method · `method:author-a-floor-plan-file-from-a-description-for-a-web-editor`

Write a floor-plan project (rooms, walls, doors, windows, furniture) as JSON in the editor's interchange format, following its own validators, so it opens and edits in 2D and 3D.

- Source: https://github.com/laanlabs/openplan3d/blob/c8097c1d0fa0db2f7d3d3bc51f1e18c990391e74/docs/skills/openplan3d-plan-authoring/SKILL.md
- First published 2026-02-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/laanlabs/openPlan3D)
- Also called: floor plan json, house layout, openplan3d
- 'openplan3d' also names, in rank order: `repo:laanlabs/openplan3d`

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

- part of [openPlan3D](../repo/laanlabs--openplan3d.md) (`repo:laanlabs/openplan3d`): method:author-a-floor-plan-file-from-a-description-for-a-web-editor provenance names 'laanlabs openplan3d'
- uses [JSON](../format/json.md) (`format:json`): method:author-a-floor-plan-file-from-a-description-for-a-web-editor summary names 'json'
