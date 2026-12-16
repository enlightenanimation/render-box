# Design a printable part in phased, previewed CadQuery steps

Method · `method:design-a-printable-part-in-phased-previewed-cadquery-steps`

Source real dimensions, keep them as named parameters with fit clearance, build base shape, features and finish as three phases, each exported to STL, rendered to a multi-view preview, self-reviewed and shown before going on.

- Source: https://github.com/flowful-ai/cad-skill/blob/ebc80490a67b566b30c4a22407acd9f569650958/README.md
- First published 2026-02-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/flowful-ai/cad-skill)
- Also called: CadQuery enclosure, parametric 3D printing, printable bracket
- 'printable bracket' also names, in rank order: `skill:render-box-3d-print-and-cad-part`

## When to use

A user wants a physical part to print that must fit real products or spaces.

## Decide

Look up datasheet dimensions from two sources, or ask for a tape-measure photo per axis; add 0.3-0.5 mm clearance when unsure.

## Inputs

Target objects' dimensions, printer bed, material.

## Method

Write a parameters block with sources; phase 1 shell, phase 2 features, phase 3 fillets and cleanup; at each phase run the model headless in strict mode, render multi-view preview, review against a checklist, show the user; deliver STL/3MF with orientation, support and infill advice.

## Expected artifact

Parametric script, STL/3MF and preview images.

## Check

Run succeeds in strict mode within the bed; preview review passes; mating and fit tests pass.

## Failure clue

Guessed connector sizes; parts that do not fit by 1-2 mm.

## Provenance

flowful-ai/cad-skill SKILL.md

## Links

- part of [cad-skill](../repo/flowful-ai--cad-skill.md) (`repo:flowful-ai/cad-skill`): method:design-a-printable-part-in-phased-previewed-cadquery-steps provenance names 'flowful ai cad skill'
- uses [CadQuery](../tool/cadquery.md) (`tool:cadquery`): read in flowful-ai/cad-skill at ebc80490a67b: README.md names 'cadquery'
- verifies [STL](../format/stl.md) (`format:stl`): method:design-a-printable-part-in-phased-previewed-cadquery-steps summary names 'stl'
