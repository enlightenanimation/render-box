# Measure mesh printability per process before slicing

Verifier · `verifier:measure-mesh-printability-per-process-before-slicing`

A fact-only geometry tool measures overhangs, wall thickness and support volume of a mesh; the workflow compares those facts with per-process DfAM limits (FDM, SLS, SLA, metal PBF, MJF) and suggests an orientation.

- Also called: design for additive manufacturing, dfam, overhang check, wall thickness

## Links

- part of [text-to-cad](../repo/earthtojake--text-to-cad.md) (`repo:earthtojake/text-to-cad`)
- verifies [STL](../format/stl.md) (`format:stl`)
- verifies [Dry-run and statically check slicer output before printing](../method/dry-run-and-statically-check-slicer-output-before-printing.md) (`method:dry-run-and-statically-check-slicer-output-before-printing`)
