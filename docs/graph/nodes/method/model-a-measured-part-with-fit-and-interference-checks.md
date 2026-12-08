# Model a measured part with fit and interference checks

Method · `method:model-a-measured-part-with-fit-and-interference-checks`

Turn measurements or an existing part into an editable FreeCAD project, check bores, clearances, interference and fastener access, and deliver separate STEP/STL parts and drawings.

- Also called: bracket, clearance check, enclosure, freecad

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

- implements [STEP (ISO 10303)](../format/step.md) (`format:step`)
- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`)
- requires [FreeCAD](../tool/freecad.md) (`tool:freecad`)
