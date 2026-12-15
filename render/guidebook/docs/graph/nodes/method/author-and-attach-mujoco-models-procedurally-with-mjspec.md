# Author and attach MuJoCo models procedurally with MjSpec

Method · `method:author-and-attach-mujoco-models-procedurally-with-mjspec`

Build or edit MJCF models in code: bodies, geoms, joints, sites, cameras, actuators, defaults, collision masks, procedural meshes; attach sub-models with prefixes; recompile in place.

- Source: https://github.com/google-deepmind/mujoco/blob/241af7b8080906ff837d2e710216ec79b7dcd407/python/mjspec.ipynb
- First published 2021-08-27 (day; repository created on GitHub) · [source](https://api.github.com/repos/google-deepmind/mujoco)
- Also called: attach submodel, mjspec, procedural mjcf, recompile

## When to use

A model must be generated or varied by a program (assets, robots, scenes) rather than hand-written XML.

## Decide

Use MjSpec over string-templating XML; namespace attached models with prefixes; set baseline options (implicitfast, elliptic cones) explicitly.

## Inputs

Parts list, joint and actuator plan, sub-model files.

## Method

1) Create a spec; set option/default overrides. 2) Add bodies, geoms, joints and actuators; set contype/conaffinity and friction. 3) Attach sub-models with a prefix. 4) Compile; after edits call recompile to keep state. 5) Export XML if needed.

## Expected artifact

A compiled MjModel and its XML.

## Check

Compiles without warnings; a short rollout is stable.

## Failure clue

Name collisions without prefixes; self-collision from unset bitmasks.

## Provenance

google-deepmind/mujoco doc/skills/spec_editing/SKILL.md

## Links

- part of [mujoco](../repo/google-deepmind--mujoco.md) (`repo:google-deepmind/mujoco`): method:author-and-attach-mujoco-models-procedurally-with-mjspec provenance names 'google deepmind mujoco'
- uses [mjcf](../format/mjcf.md) (`format:mjcf`): method:author-and-attach-mujoco-models-procedurally-with-mjspec summary names 'mjcf'
