# Turn an expected behaviour into a physics simulation check

Method · `method:turn-an-expected-behaviour-into-a-physics-simulation-check`

State a behaviour (stands, holds on a slope, floats), pick an engine and world scene, declare and run the simulation without a validation, then write the validation from its report; measured loads can seed a stress analysis.

- Source: https://github.com/partcad/partcad/blob/1e358c3fe054f065ba7e69f849b0ecbd3fc46286/ai-agents/common/skills/gen-assembly/SKILL.md
- Licence: Apache-2.0
- First published 2023-08-17 (day; repository created on GitHub) · [source](https://api.github.com/repos/partcad/partcad)
- Also called: fea from simulation, mujoco check, simulation test

## When to use

A design requirement is about behaviour in the world rather than geometry.

## Decide

Default world is the object on a floor under gravity; write a custom scene only when the behaviour needs it; validation comes after a first unvalidated run.

## Inputs

Object, behaviour in words, engine plugin, scene, start offset, duration and samples.

## Method

1) Work out the case. 2) Pick engine and world; lift the object by half its height if centred. 3) Declare and run without validation. 4) Read the report. 5) Write the validation. 6) Re-run and check. 7) Optionally read forces on one body in its frame and add an FEA scenario from them.

## Expected artifact

A declared simulation test with a validation and its report.

## Check

The simulation passes for the design and fails for a deliberately broken variant.

## Failure clue

Validation written before seeing any report; object starts intersecting the floor.

## Provenance

partcad/partcad ai-agents/common/skills/qual-sim-add, cae-fea-from-sim, cae-add (SKILL.md)

## Links

- part of [partcad](../repo/partcad--partcad.md) (`repo:partcad/partcad`): method:turn-an-expected-behaviour-into-a-physics-simulation-check provenance names 'partcad partcad'
- requires [Apache-2.0](../licence/apache-2.0.md) (`licence:apache-2.0`): licence field: Apache-2.0
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): read in partcad/partcad at 79ccf448fb07: docs/design/cmf.md names 'mujoco'
