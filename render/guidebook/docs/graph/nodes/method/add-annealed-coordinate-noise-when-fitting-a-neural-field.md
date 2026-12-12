# Add annealed coordinate noise when fitting a neural field

Method · `method:add-annealed-coordinate-noise-when-fitting-a-neural-field`

When fitting a neural field or grid representation, jitter the query coordinates with Gaussian noise whose scale anneals to zero; this acts like blurring the field and eases optimisation.

- Source: known only from saved posts, which the public graph never names; no public page was found
- Status: proposed
- Also called: neural field fitting, stochastic preconditioning

## When to use

An SDF, radiance field or hash-grid fit gets stuck in poor local minima or noisy surfaces.

## Decide

Use coordinate noise instead of extra regularisers or coarse-to-fine schedules.

## Inputs

Training samples; an initial noise scale and schedule.

## Method

At each step add noise to input coordinates scaled by sigma; decay sigma to zero over training; keep everything else unchanged.

## Expected artifact

Fitted field with cleaner geometry.

## Check

Compare final loss and surface quality against the same fit without noise.

## Failure clue

Over-smooth result: sigma decayed too late.

## Provenance

paper:stochastic-preconditioning-for-neural-field-optimization (SIGGRAPH 2025); post:1927764145383887107

## Links

- part of [Stochastic Preconditioning for Neural Field Optimization](../paper/stochastic-preconditioning-for-neural-field-optimization.md) (`paper:stochastic-preconditioning-for-neural-field-optimization`): method:add-annealed-coordinate-noise-when-fitting-a-neural-field provenance names 'stochastic preconditioning for neural field optimization'
