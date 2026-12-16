# Derive URDF and MJCF from a CAD model's declared joints

Method · `method:derive-a-robot-description-from-cad-joints`

When a CAD model holds the mechanism, export URDF/MJCF with frames, limits, masses and inertias from the kernel and never hand-edit the output; hand-author only when no model exists.

- Source: https://github.com/earthtojake/text-to-cad/blob/f288a308c42cac6fcc26f9a41a4338e6e85a653b/skills/robot-simulation/SKILL.md
- Licence: MIT
- First published 2026-04-22 (day; repository created on GitHub) · [source](https://api.github.com/repos/earthtojake/text-to-cad)
- Also called: cad to mjcf, cad to urdf

## When to use

A robot or mechanism must go to ROS, MoveIt or MuJoCo.

## Decide

CAD as source of truth -> regenerate; no CAD or SRDF/scene -> XML is the source, review frames, axis signs, units, mesh scale and inertials.

## Inputs

CAD model with named frames, joints, materials; or vendor STEP

## Method

Declare links and joints on the model, export the robot file, add collision shapes, dynamics and actuators in a MuJoCo function, compose scenes with MjSpec; for a vendor STEP group parts into links and find each axis before declaring.

## Expected artifact

URDF, SRDF, MJCF with meshes

## Check

File loads in MuJoCo/RViz and joints move about the expected axes with plausible inertias.

## Failure clue

A file passes every schema check but a joint sits in the wrong place; mesh scale off by 1000.

## Provenance

https://github.com/earthtojake/text-to-cad@f288a308c42c skills/robot-simulation/SKILL.md

## Links

- part of [text-to-cad](../repo/earthtojake--text-to-cad.md) (`repo:earthtojake/text-to-cad`): method:derive-a-robot-description-from-cad-joints provenance names 'earthtojake text to cad'
- requires [MIT](../licence/mit.md) (`licence:mit`): licence field: MIT
- requires [mujoco](../tool/mujoco.md) (`tool:mujoco`): method:derive-a-robot-description-from-cad-joints method names 'mujoco'
- uses [mjcf](../format/mjcf.md) (`format:mjcf`): method:derive-a-robot-description-from-cad-joints summary names 'mjcf'
- uses [urdf](../format/urdf.md) (`format:urdf`): method:derive-a-robot-description-from-cad-joints summary names 'urdf'
