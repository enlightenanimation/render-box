# Keep measured requirements apart from the parametric model

Method · `method:keep-measured-requirements-apart-from-the-parametric-model`

Record the brief, measurements, tolerances and variants in a design file separate from the OpenSCAD source; build each part family variant from it and never relax a requirement to make a model pass.

- Also called: design.json, fit coupon, openscad, parametric part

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

- alternative to [cad.build](../op/cad.build.md) (`op:cad.build`): mesh-only OpenSCAD path; use B-rep CAD when STEP is needed
- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`)
- requires [OpenSCAD](../tool/openscad.md) (`tool:openscad`)
