# Build procedural buildings from typology dimension sheets

Method · `method:build-procedural-buildings-from-typology-dimension-sheets`

Write one sheet per building type with metric dimension ranges, sampling weights and the proportional rules most often missed, then generate buildings by sampling the sheet instead of free-form modelling.

- Source: https://github.com/mkturkcan/valdrada/blob/30009f588ae152f3e193cea253b10b42450b7a00/docs/typology/04-prewar-apartment.md
- First published 2026-09-24 (day; repository created on GitHub) · [source](https://api.github.com/repos/mkturkcan/valdrada)
- Also called: brownstone proportions, building typology, procedural city
- 'procedural city' also names, in rank order: `repo:jeantimex/tokyo`

## When to use

A city or street must look like a specific real place across thousands of buildings.

## Decide

Encode real proportions as data with ranges and weights; flag the critical rule per type.

## Inputs

Public records and surveys for lot sizes, storeys, floor heights, facade elements.

## Method

For each type: lot width and depth ranges, building depth, setbacks, party walls, row lengths, storey-count weights, floor-to-floor heights per level (e.g. a diminishing stack), openings and ornament; sample per lot with a seed; check rows share cornice and floor lines.

## Expected artifact

Generated buildings whose massing matches the typology.

## Check

Measure generated samples against the sheet's ranges; compare street views with photos.

## Failure clue

Uniform floor heights where real ones diminish upward; side windows on party walls.

## Provenance

github.com/mkturkcan/valdrada docs/typology

## Links

- part of [Valdrada](../repo/mkturkcan--valdrada.md) (`repo:mkturkcan/valdrada`): method:build-procedural-buildings-from-typology-dimension-sheets provenance names 'mkturkcan valdrada'
