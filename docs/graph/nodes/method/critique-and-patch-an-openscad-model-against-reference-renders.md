# Critique and patch an OpenSCAD model against reference renders

Method · `method:critique-and-patch-an-openscad-model-against-reference-renders`

Alternate a reviewer that renders chosen views and lists every discrepancy by severity without writing code, and a patcher that fixes only the highest-severity issue, until the critic finds nothing major.

- Source: https://github.com/spatiaos/procedura/blob/2bbbbccb891a4c53a96de24750b7b366eebee574/src/pipeline/diagnose-prompt.md
- First published 2026-08-27 (day; repository created on GitHub) · [source](https://api.github.com/repos/SpatiaOS/Procedura)
- Also called: CAD self-correction, SCAD refine loop, render critique patch

## When to use

A compiled CAD model is close but differs from the reference image or text spec.

## Decide

Separate diagnosis from editing; fix one top issue per cycle so regressions are attributable.

## Inputs

Current SCAD, reference image, text spec, renders from views the agent picks.

## Method

Each cycle: render 1-20 chosen views; the reviewer compares to reference and spec and outputs a prioritised structured issue list; the patcher rewrites only the code responsible for the top issue; recompile and re-render; stop when no high-severity issue remains or the cycle budget is spent.

## Expected artifact

A revised SCAD and the issue history per cycle.

## Check

Issue count and severity fall cycle over cycle; no new issues introduced by a patch.

## Failure clue

Patcher rewrites large unrelated sections; reviewer reports issues invisible from the views chosen.

## Provenance

spatiaos/procedura src/pipeline/diagnose-prompt.md, refine-prompt.md, refine-patch-prompt.md

## Links

- part of [Procedura](../repo/spatiaos--procedura.md) (`repo:spatiaos/procedura`): method:critique-and-patch-an-openscad-model-against-reference-renders provenance names 'spatiaos procedura'
- requires [OpenSCAD](../tool/openscad.md) (`tool:openscad`): method:critique-and-patch-an-openscad-model-against-reference-renders inputs names 'scad'
- uses [OpenSCAD](../format/scad.md) (`format:scad`): method:critique-and-patch-an-openscad-model-against-reference-renders inputs names 'scad'
