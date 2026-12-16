# Choose physics engine, solver, integration and learning framework as separate decisions

Method · `method:choose-physics-engine-solver-integration-and-learning-framework-separately`

For a new simulation workflow, decide engine, solver, stage integration and learning framework independently, keep any engine the user already chose, and verify setup with a first run.

- Source: https://github.com/NVIDIA/skills/blob/27b6f9cdf524edaaabdd6a35a7eba42aecd76421/skills/physical-ai-physics-selection/SKILL.md
- Licence: Apache-2.0
- First published 2026-02-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/NVIDIA/skills)
- Also called: simulator choice, which physics engine

## When to use

Starting robot learning, manipulation, assembly or differentiable optimization in simulation.

## Decide

Compare Newton, PhysX, MuJoCo/MJX, Bullet, Genesis, Drake on the task's physics needs; a vendor default is a starting policy, not evidence of accuracy or speed.

## Inputs

task physics requirements (contacts, deformables, differentiability), scale, existing stack

## Method

List requirements; pick engine; pick solver within it; decide whether a shared stage integration adds value; pick the learning framework; run a minimal scene to verify; record why each was chosen.

## Expected artifact

engine/solver/integration/framework decision record and a running first scene

## Check

First scene runs and reproduces a known physical quantity.

## Failure clue

Choosing by brand; conflating solver choice with engine choice.

## Provenance

https://github.com/NVIDIA/skills@27b6f9cdf524 skills/physical-ai-physics-selection/SKILL.md

## Links

- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`): method:choose-physics-engine-solver-integration-and-learning-framework-separately provenance names 'nvidia skills'
- requires [Apache-2.0](../licence/apache-2.0.md) (`licence:apache-2.0`): licence field: Apache-2.0
- uses [Newton](../tool/newton-physics.md) (`tool:newton-physics`): method:choose-physics-engine-solver-integration-and-learning-framework-separately decision names 'newton'
