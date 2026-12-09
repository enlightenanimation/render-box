# Build articulated assets with a physics-checked review agent

Method · `method:build-articulated-assets-with-a-physics-checked-review-agent`

Write the object as procedural code and accept it only after a review agent sees physics simulation feedback on its joints.

- Source: repo:physicalvision/artisan
- Status: proposed
- Also called: build articulated assets with a physics-checked review agent

## When to use

An object must have parts that open, slide or rotate, not just a static mesh.

## Decide

Write the object as procedural code and accept it only after a review agent sees physics simulation feedback on its joints.

## Inputs

Text description, optional reference images.

## Method

A design agent plans parts and joints; a coding agent writes the object as procedural geometry with joint definitions; a review agent runs a physics simulation moving each joint and returns failures to the coder until joints move cleanly.

## Expected artifact

Articulated asset with named parts and joint limits.

## Check

Drive every joint through its range in simulation; no interpenetration, no detached parts, motion matches the description.

## Failure clue

Doors that pass through frames, parts that fall off, joints with the wrong axis.

## Provenance

repo:physicalvision/artisan; post:2118350120538255664

## Linked from

- [Plan and repair USD physics articulation from part boxes with simulation feedback](plan-and-repair-usd-physics-articulation-from-part-boxes-with-sim-feedback.md) (`method:plan-and-repair-usd-physics-articulation-from-part-boxes-with-sim-feedback`) alternative to this
- [Repair a generated model only for listed review defects](repair-a-generated-model-only-for-listed-review-defects.md) (`method:repair-a-generated-model-only-for-listed-review-defects`) uses this
- [Artisan](../repo/physicalvision--artisan.md) (`repo:physicalvision/artisan`) implements this
- [Articulated asset collision, stability and mass benchmark](../verifier/articulated-asset-collision-stability-mass-benchmark.md) (`verifier:articulated-asset-collision-stability-mass-benchmark`) verifies this
