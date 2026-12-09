# Map each rig need to a capability and an observable test

Method · `method:map-each-rig-need-to-a-capability-and-an-observable-test`

Before building or promising an action, list every required motion range, space, deformation and contact, map it to an existing or new rig capability, and give each an observable test, owner and status.

- Source: https://github.com/remi-kailli/blender-procedural-animation-skill
- Also called: rig validation, rigging matrix

## When to use

A rig is built, adapted or validated for specific shots.

## Decide

No need without a test; interface changes need a version and a migration for existing actions.

## Inputs

Requested actions, editable source, units and frame rate.

## Method

Build a need/capability/test matrix; audit rest pose, hierarchy and pivots on an openable copy; test extremes not only rest; expose anchors without taking the animator's channels; record gaps to the pilot.

## Expected artifact

A tested rig interface and its matrix.

## Check

Run each test pose at its extreme and inspect deformation; IK/FK switch without pops.

## Failure clue

Controls added without tests; pole flips found only during animation.

## Provenance

https://github.com/remi-kailli/blender-procedural-animation-skill skills/three-d-rigging/SKILL.md

## Links

- part of [blender-procedural-animation-skill](../repo/remi-kailli--blender-procedural-animation-skill.md) (`repo:remi-kailli/blender-procedural-animation-skill`)
- requires [blender](../tool/blender.md) (`tool:blender`)
