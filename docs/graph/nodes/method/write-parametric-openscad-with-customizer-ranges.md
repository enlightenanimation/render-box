# Write parametric OpenSCAD with customizer ranges

Method · `method:write-parametric-openscad-with-customizer-ranges`

Generate CAD from a text prompt as OpenSCAD whose top variables carry customizer ranges and groups, with derived values hidden and geometry corrections (such as wall compensation) computed.

- Source: https://github.com/adam-cad/cadam/blob/03323af4a2b7bad6cd460fd4193a4ce5a8654ffd/src/server/aiChat.ts
- First published 2025-09-01 (day; repository created on GitHub) · [source](https://api.github.com/repos/Adam-CAD/CADAM)
- Also called: LLM CAD, customizer parameters, parametric OpenSCAD

## When to use

A user describes a printable object in words and wants an editable model.

## Decide

Expose only the dimensions a person would tune, each with a min:step:max range; hide derived geometry.

## Inputs

Prompt with key dimensions; units (mm); printability constraints.

## Method

Declare grouped parameters with range comments at the top; compute derived values below a hidden group; build with extrude, twist and boolean operations; correct for polygon flats so wall thickness is true; give a closed printable floor; render an orbit preview.

## Expected artifact

A .scad file with slider-ready parameters, an STL export and an orbit GIF.

## Check

Compile to STL without CGAL errors; sweep each parameter to its range ends and confirm a manifold solid; measure wall thickness on a slice.

## Failure clue

Walls thinner on flats than specified, non-manifold result at range ends, magic numbers not exposed.

## Provenance

Adam-CAD/CADAM benchmarks/*.md and *.scad @03323af4

## Links

- part of [CADAM](../repo/adam-cad--cadam.md) (`repo:adam-cad/cadam`): method:write-parametric-openscad-with-customizer-ranges provenance names 'adam cad cadam'
- uses [OpenSCAD](../format/scad.md) (`format:scad`): method:write-parametric-openscad-with-customizer-ranges summary names 'openscad'
- uses [STL](../format/stl.md) (`format:stl`): method:write-parametric-openscad-with-customizer-ranges expected_artifact names 'stl'

## Linked from

- [Grow a parametric OpenSCAD model one frozen part at a time](grow-a-parametric-openscad-model-one-frozen-part-at-a-time.md) (`method:grow-a-parametric-openscad-model-one-frozen-part-at-a-time`) alternative to this
