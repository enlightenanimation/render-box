# Gate a generated model before a print handoff

Method · `method:gate-a-generated-model-before-a-print-handoff`

Before sending a generated mesh to a slicer or print service, check it is closed, has printable wall thickness and the intended physical size, and show problems on screen first.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/prompts/archive/141-forge-hardening-41-print-pipeline.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: 3d print check, printability

## When to use

Users turn generated models into physical prints.

## Decide

Fail early on holes, thin walls and scale; never place or pay for an order automatically.

## Inputs

Mesh, target size in millimetres, material minimum wall.

## Method

Analyze watertightness and non-manifold edges; measure minimum wall thickness; scale to the requested size; export STL or 3MF; request a free quote only.

## Expected artifact

Printable STL or 3MF with an analysis report.

## Check

Report lists zero open edges, wall above the minimum and bounding box equal to the request.

## Failure clue

Print fails hours in because of a hole or paper-thin wall.

## Provenance

repo:nirholas/three.ws prompts/archive/141-forge-hardening-41-print-pipeline.md

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:gate-a-generated-model-before-a-print-handoff provenance names 'nirholas three ws'
- uses [3MF](../format/3mf.md) (`format:3mf`): method:gate-a-generated-model-before-a-print-handoff method names '3mf'
- uses [STL](../format/stl.md) (`format:stl`): method:gate-a-generated-model-before-a-print-handoff method names 'stl'
