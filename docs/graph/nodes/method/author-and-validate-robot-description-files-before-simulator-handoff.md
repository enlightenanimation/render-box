# Author and validate robot description files before simulator handoff

Method · `method:author-and-validate-robot-description-files-before-simulator-handoff`

Write URDF, SDFormat and MoveIt SRDF with explicit frames, limits, inertials and mesh references, validate each, and only then hand them to a simulator or planner.

- Also called: gazebo, moveit, sdformat, srdf, urdf

## When to use

A robot or world must load in a simulator or motion planner.

## Decide

Keep frame conventions explicit; pair SRDF groups with the URDF they describe.

## Inputs

Links, joints, limits, meshes, inertials, planning groups.

## Method

Write the description; check joint tree, limits and positive-definite inertials; resolve mesh URIs; write SRDF groups, end effectors and disabled collisions; validate with the format tools; review in a CAD/robot viewer.

## Expected artifact

robot.urdf, robot.srdf, world.sdf.

## Check

Validators pass; every mesh URI resolves; inertia tensors valid.

## Failure clue

Zero or negative inertia, broken mesh paths, collision pairs left enabled that always touch.

## Provenance

github.com/autonomous-ai/openharness store/agents/text-to-cad/skills/urdf, srdf, sdf

## Links

- implements [SDFormat (Simulation Description Format)](../format/sdformat.md) (`format:sdformat`)
- implements [SRDF](../format/srdf.md) (`format:srdf`)
- implements [urdf](../format/urdf.md) (`format:urdf`)
- part of [text-to-cad](../repo/earthtojake--text-to-cad.md) (`repo:earthtojake/text-to-cad`)
