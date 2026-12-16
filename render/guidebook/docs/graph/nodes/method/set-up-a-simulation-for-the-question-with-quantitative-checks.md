# Set up a structural, heat or flow analysis for the question and check it quantitatively

Method · `method:set-up-a-simulation-for-the-question-with-quantitative-checks`

Start from the quantity needed, fix units, record material sources, choose the lowest-dimensional idealisation keeping that quantity, model real supports, and check balance, hand estimates and convergence.

- Source: https://github.com/tangency-labs/fieldcraft/blob/1d681a15f6e7744cc322491b7e80ca91e523df63/skills/fieldcraft-modelling/SKILL.md
- First published 2026-10-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/tangency-labs/fieldcraft)
- Also called: engineering analysis, fea setup, simulation checks

## When to use

Setting up or judging any simulation result before calling it an engineering conclusion.

## Decide

Rod, beam, shell, 2D or solid by the behaviour needed; tet4 is not a default for bending stress; singular stiffness means a missing support, not a reason for arbitrary clamps.

## Inputs

Geometry, operating conditions, material data with sources.

## Method

Set units; record material sources; choose idealisation; draw the load path and free body; restrain only rigid-body freedoms; distribute loads over real footprints; solve; check reactions, hand estimates and mesh convergence; save variants separately.

## Expected artifact

A solved model with its assumptions and quantitative checks recorded.

## Check

Reaction balance closes; result matches a hand estimate order of magnitude; converges under refinement.

## Failure clue

Stress peaks at fixtures or point loads; displays in one unit system with inputs in another.

## Provenance

https://github.com/tangency-labs/fieldcraft/blob/1d681a15f6e7744cc322491b7e80ca91e523df63/skills/fieldcraft-modelling/SKILL.md

## Links

- part of [fieldcraft](../repo/tangency-labs--fieldcraft.md) (`repo:tangency-labs/fieldcraft`): method:set-up-a-simulation-for-the-question-with-quantitative-checks provenance names 'tangency labs fieldcraft'

## Linked from

- [Simulation results checked against published benchmark cases](../verifier/fea-results-against-published-benchmark-oracle.md) (`verifier:fea-results-against-published-benchmark-oracle`) verifies this
