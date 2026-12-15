# Generate DXF cut profiles from build123d sources

Method · `method:generate-dxf-cut-profiles-from-build123d-sources`

Write 2D outlines (panels, gaskets, flat patterns) as build123d Python, regenerate DXF from source, and validate it for laser, plasma or waterjet cutting.

- Source: https://github.com/autonomous-ai/openharness/blob/3a347819fc7c4cd2089b728e0cc3d3d3670b15a2/store/agents/text-to-cad/skills/dxf/SKILL.md
- First published 2026-08-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/autonomous-ai/openharness)
- Also called: build123d 2d, dxf, flat pattern, laser cut
- 'dxf' also names, in rank order: `format:dxf`

## When to use

A flat part or cut layout is needed.

## Decide

Keep the Python source as the truth; regenerate rather than edit DXF.

## Inputs

Profile dimensions, holes, kerf, material.

## Method

Write the drawing script; export DXF; validate closed contours, units and layers; review in a CAD viewer.

## Expected artifact

part.dxf plus its .py source.

## Check

All contours closed; units millimetres; no duplicate overlapping lines.

## Failure clue

Open contours a cutter skips, inch/mm mismatch.

## Provenance

github.com/autonomous-ai/openharness store/agents/text-to-cad/skills/dxf (from earthtojake/text-to-cad)

## Links

- implements [DXF](../format/dxf.md) (`format:dxf`): method:generate-dxf-cut-profiles-from-build123d-sources summary names 'dxf'
- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`): graph-locators.json: definition read in autonomous-ai/openharness at 3a347819fc7c4cd2089b728e0cc3d3d3670b15a2, store/agents/text-to-cad/skills/dxf/SKILL.md
- part of [text-to-cad](../repo/earthtojake--text-to-cad.md) (`repo:earthtojake/text-to-cad`): method:generate-dxf-cut-profiles-from-build123d-sources provenance names 'earthtojake text to cad'
- uses [build123d](../tool/build123d.md) (`tool:build123d`): method:generate-dxf-cut-profiles-from-build123d-sources summary names 'build123d'
