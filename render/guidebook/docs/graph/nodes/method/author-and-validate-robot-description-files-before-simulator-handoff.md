# Author and validate robot description files before simulator handoff

Method · `method:author-and-validate-robot-description-files-before-simulator-handoff`

Write URDF, SDFormat and MoveIt SRDF with explicit frames, limits, inertials and mesh references, validate each, and only then hand them to a simulator or planner.

- Source: https://github.com/autonomous-ai/openharness/blob/3a347819fc7c4cd2089b728e0cc3d3d3670b15a2/store/agents/text-to-cad/skills/sdf/SKILL.md
- First published 2026-08-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/autonomous-ai/openharness)
- Also called: gazebo, moveit, sdformat, srdf, urdf
- 'gazebo' also names, in rank order: `repo:gazebosim/gz-sim`
- 'srdf' also names, in rank order: `format:srdf`
- 'urdf' also names, in rank order: `format:urdf`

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

- implements [SDFormat (Simulation Description Format)](../format/sdformat.md) (`format:sdformat`): method:author-and-validate-robot-description-files-before-simulator-handoff summary names 'sdformat'
- implements [SRDF](../format/srdf.md) (`format:srdf`): method:author-and-validate-robot-description-files-before-simulator-handoff summary names 'srdf'
- implements [urdf](../format/urdf.md) (`format:urdf`): method:author-and-validate-robot-description-files-before-simulator-handoff summary names 'urdf'
- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`): graph-locators.json: definition read in autonomous-ai/openharness at 3a347819fc7c4cd2089b728e0cc3d3d3670b15a2, store/agents/text-to-cad/skills/sdf/SKILL.md
- part of [text-to-cad](../repo/earthtojake--text-to-cad.md) (`repo:earthtojake/text-to-cad`): method:author-and-validate-robot-description-files-before-simulator-handoff provenance names 'text to cad'
