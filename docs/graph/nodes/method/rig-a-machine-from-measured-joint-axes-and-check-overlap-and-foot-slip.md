# Rig a machine from measured joint axes, then check overlap and foot slip

Method · `method:rig-a-machine-from-measured-joint-axes-and-check-overlap-and-foot-slip`

Derive hinge and joint axes from the mesh itself, rebuild moving parts around them, and gate the rig on triangle overlap and foot slip after a GLB round trip.

- Source: https://github.com/apekshik/anymachine/blob/d7b9bbdba880cad7ea654f561956b08ac1252d23/README.md
- First published 2026-11-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/apekshik/anymachine)
- Also called: foot slip check, joint axis from mesh, machine rig validation

## When to use

An agent must turn a reference image or static mesh of a machine into an animated rig.

## Decide

Measure joint axes from geometry instead of guessing; split and rebuild parts that would interpenetrate.

## Inputs

Reference sheets (whole machine plus close-ups of each joint), static mesh or generated mesh.

## Method

Generate reference sheets; segment moving parts; fit each joint axis from the mesh; rebuild parts around the axis; animate cycles; export GLB and re-import it to validate.

## Expected artifact

A rigged GLB with named joints and an animation cycle, plus a validation report.

## Check

Count intersecting triangles across the cycle (must be zero) and measure planted-foot drift per contact (below a tolerance); re-import GLB matches.

## Failure clue

Parts passing through each other at extreme poses, feet sliding during walk cycles, joints rotating off the visible hinge.

## Provenance

repo:apekshik/anymachine; saved reference; saved reference

## Links

- part of [AnyMachine](../repo/apekshik--anymachine.md) (`repo:apekshik/anymachine`): graph-locators.json: definition read in apekshik/anymachine at d7b9bbdba880cad7ea654f561956b08ac1252d23, README.md
- uses [blender.check](../op/blender.check.md) (`op:blender.check`): read in apekshik/anymachine at d7b9bbdba880: PIPELINE.md names 'blender', which op:blender.check runs (tool:blender)
