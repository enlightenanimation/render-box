# Model a measured part with fit and interference checks

Method · `method:model-a-measured-part-with-fit-and-interference-checks`

Turn measurements or an existing part into an editable FreeCAD project, check bores, clearances, interference and fastener access, and deliver separate STEP/STL parts and drawings.

- Source: https://github.com/autonomous-ai/openharness/blob/3a347819fc7c4cd2089b728e0cc3d3d3670b15a2/store/agents/freecad/AGENTS.md
- First published 2026-08-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/autonomous-ai/openharness)
- Also called: bracket, clearance check, enclosure, freecad
- 'freecad' also names, in rank order: `tool:freecad`, `repo:freecad/freecad`

## When to use

A non-CAD person needs a part that attaches to something real.

## Decide

Capture brief and measured dimensions before modeling; use user-derived acceptance values.

## Inputs

Measurements, sketch or existing part, process and material.

## Method

Write design.json; model parametric solids; run interference and clearance checks between parts and mates; check fastener tool access; export each part to STEP and STL and drawings.

## Expected artifact

FreeCAD project, per-part STEP/STL, reference drawings.

## Check

Zero interference volume; clearances within tolerance; holes match fastener sizes.

## Failure clue

Parts that collide in assembly, unreachable screws.

## Provenance

github.com/autonomous-ai/openharness store/agents/freecad

## Links

- implements [STEP (ISO 10303)](../format/step.md) (`format:step`): method:model-a-measured-part-with-fit-and-interference-checks summary names 'step'
- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`): method:model-a-measured-part-with-fit-and-interference-checks provenance names 'autonomous ai openharness'
- uses [FreeCAD](../tool/freecad.md) (`tool:freecad`): method:model-a-measured-part-with-fit-and-interference-checks summary names 'freecad'
