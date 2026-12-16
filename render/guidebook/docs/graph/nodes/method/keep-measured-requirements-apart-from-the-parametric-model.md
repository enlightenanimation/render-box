# Keep measured requirements apart from the parametric model

Method · `method:keep-measured-requirements-apart-from-the-parametric-model`

Record the brief, measurements, tolerances and variants in a design file separate from the OpenSCAD source; build each part family variant from it and never relax a requirement to make a model pass.

- Source: https://github.com/autonomous-ai/openharness/blob/3a347819fc7c4cd2089b728e0cc3d3d3670b15a2/store/agents/openscad/AGENTS.md
- First published 2026-08-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/autonomous-ai/openharness)
- Also called: design.json, fit coupon, openscad, parametric part
- 'openscad' also names, in rank order: `tool:openscad`, `format:scad`
- 'parametric part' also names, in rank order: `skill:render-box-3d-print-and-cad-part`

## When to use

A physical part must fit measured things.

## Decide

Variants for a mating fit differ only in clearance; print a small coupon before a full part; choose B-rep CAD for STEP deliverables.

## Inputs

User measurements, process (FDM etc.), fit needs.

## Method

Write design.json (brief, dims, tolerances, variants, probes); implement module part(id, named params); build each variant to STL; run probes; ask only for measurements that change the result.

## Expected artifact

Checked STLs per variant and a portable project.

## Check

Probe checks against requirements pass for each variant.

## Failure clue

Requirement loosened to pass, an STL relabelled as STEP, coupon reported as a physical test.

## Provenance

github.com/autonomous-ai/openharness store/agents/openscad

## Links

- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`): method:keep-measured-requirements-apart-from-the-parametric-model provenance names 'autonomous ai openharness'
- uses [OpenSCAD](../tool/openscad.md) (`tool:openscad`): method:keep-measured-requirements-apart-from-the-parametric-model summary names 'openscad'
