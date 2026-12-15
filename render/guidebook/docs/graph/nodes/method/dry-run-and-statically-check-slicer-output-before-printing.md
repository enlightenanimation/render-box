# Dry-run and statically check slicer output before printing

Method · `method:dry-run-and-statically-check-slicer-output-before-printing`

Slice a mesh with a real slicer CLI only from an explicit printer profile: inspect the mesh, dry-run the command, slice, then statically validate the G-code and keep an editable 3MF.

- Source: https://github.com/autonomous-ai/openharness/blob/3a347819fc7c4cd2089b728e0cc3d3d3670b15a2/store/agents/orca-slicer/AGENTS.md
- First published 2026-08-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/autonomous-ai/openharness)
- Also called: 3mf, gcode, orcaslicer, slicer cli
- '3mf' also names, in rank order: `format:3mf`
- 'gcode' also names, in rank order: `format:gcode`, `tool:orcaslicer`
- 'orcaslicer' also names, in rank order: `tool:orcaslicer`

## When to use

A mesh needs printer-ready G-code.

## Decide

Never invent a real printer profile; without one, label the result an example.

## Inputs

STL/OBJ/3MF/GLB mesh, printer, nozzle, filament, goal.

## Method

Discover slicer backends; inspect mesh slice-readiness; build the command and dry-run it; slice; parse G-code for bounds, temperatures, layer count and time; keep the 3MF project and effective profiles.

## Expected artifact

model.gcode, project.3mf, profile JSON, a report.

## Check

Static check: moves within the bed, temperatures match filament, layer count plausible.

## Failure clue

G-code out of bed bounds, profile for the wrong nozzle, unsliceable non-manifold mesh.

## Provenance

github.com/autonomous-ai/openharness store/agents/text-to-cad/skills/gcode and store/agents/orca-slicer (from earthtojake/text-to-cad)

## Links

- implements [3MF](../format/3mf.md) (`format:3mf`): method:dry-run-and-statically-check-slicer-output-before-printing summary names '3mf'
- implements [G-code](../format/gcode.md) (`format:gcode`): method:dry-run-and-statically-check-slicer-output-before-printing summary names 'g code'
- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`): method:dry-run-and-statically-check-slicer-output-before-printing provenance names 'autonomous ai openharness'
- part of [text-to-cad](../repo/earthtojake--text-to-cad.md) (`repo:earthtojake/text-to-cad`): method:dry-run-and-statically-check-slicer-output-before-printing provenance names 'earthtojake text to cad'
- requires [OrcaSlicer](../tool/orcaslicer.md) (`tool:orcaslicer`): method:dry-run-and-statically-check-slicer-output-before-printing method names 'slicer'

## Linked from

- [Measure mesh printability per process before slicing](../verifier/measure-mesh-printability-per-process-before-slicing.md) (`verifier:measure-mesh-printability-per-process-before-slicing`) verifies this
